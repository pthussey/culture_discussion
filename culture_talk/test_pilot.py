"""Isolated workshop rehearsal. Never sends a real API request."""

import io
import json
import os
import runpy
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError


class Pilot(unittest.TestCase):
    sample = "한국어\n동료에게 필요한 지원을 물어보세요.\n\nEnglish\nAsk your colleague what support they need."

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db_path = tmp.name + "/test.db"
        self.admin = {"key": "test-key-only-123456"}
        with patch.dict(
            os.environ,
            DB=self.db_path,
            OPENAI_API_KEY="mock",
            INSTRUCTOR_KEY=self.admin["key"],
            AI_SESSION_LIMIT="100",
        ):
            self.app = runpy.run_path(str(Path(__file__).with_name("app.py")))["app"]
        self.app.testing = True
        mock = patch("urllib.request.urlopen", side_effect=self.cited)
        self.api = mock.start()
        self.addCleanup(mock.stop)
        self.initial = self.post("dashboard", **self.admin).json
        self.initial_load = self.post("load", token="x" * 32, **self.admin).json
        self.initial_join = self.post("join", pin="123456")
        self.post("setup", session=0, count=10, cases=["A", "B"],
                  assignments=[1] * 10, **self.admin)
        self.code = self.post("dashboard", **self.admin).json["code"]

    def cited(self, req, timeout):
        payload = json.loads(req.data)
        self.assertEqual(payload["tools"], [{"type": "web_search"}])
        self.assertEqual(payload["tool_choice"], "auto")
        self.assertFalse(payload["store"])
        content = {
            "text": self.sample,
            "annotations": [{"url": "https://example.org/"}],
        }
        return io.BytesIO(json.dumps({"output": [{"content": [content]}]}).encode())

    def post(self, action, **data):
        return self.app.test_client().post("/", json=dict(action=action, **data))

    def save(self, i):
        return self.post(
            "save",
            token=str(i).zfill(32),
            session=1,
            code=self.code,
            group="1",
            home_country="South Korea / 대한민국",
            country="Japan / 일본",
            unit="Sales",
            thought="Discuss",
        )

    def test_pin_join_and_rotation(self):
        pin = self.post("dashboard", **self.admin).json["pin"]
        self.assertRegex(pin, r"^[0-9]{6}$")
        self.assertEqual(self.post("join", pin=pin).json["code"], self.code)
        self.assertEqual(self.post("dashboard", code=self.code).status_code, 403)
        self.assertEqual(self.post("load", code=pin, token="1" * 32).status_code, 403)
        self.assertNotIn("pin", self.post("load", code=self.code, token="1" * 32).json)
        for _ in range(30):
            self.assertEqual(self.post("join", pin="wrong").status_code, 403)
        self.assertEqual(self.post("join", pin=pin).status_code, 429)
        self.assertEqual(
            self.post("load", code=self.code, token="1" * 32).status_code, 200
        )
        with patch("secrets.randbelow", return_value=7 if pin != "000007" else 8):
            self.post(
                "setup", session=1, count=1, cases=["A"], assignments=[1], **self.admin
            )
        new = self.post("dashboard", **self.admin).json
        self.assertTrue(new["pin"].startswith("00000"))
        self.assertEqual(self.post("join", pin=pin).status_code, 403)
        self.assertEqual(self.post("join", pin=new["pin"]).json["code"], new["code"])
        self.assertFalse(self.api.called)

    def test_empty_start_and_reactivation(self):
        self.assertEqual(self.initial["sessions"], [])
        self.assertEqual(self.initial_load["cases"], [""])
        self.assertNotIn("pin", self.initial)
        self.assertEqual(self.initial_join.status_code, 403)
        self.save(1)
        first = self.post("dashboard", **self.admin).json
        self.post("setup", session=1, name="Later", count=1, cases=["B"],
                  assignments=[1], **self.admin)
        second = self.post("dashboard", sid=1, **self.admin).json
        self.assertEqual(second["latest"], 2)
        args = dict(session=2, sid=1, confirm=True)
        self.assertEqual(self.post("reactivate", **args).status_code, 403)
        self.assertEqual(self.post("reactivate", session=2, sid=1, **self.admin).status_code, 409)
        self.assertEqual(self.post("reactivate", **args, **self.admin).status_code, 200)
        self.assertEqual(self.post("reactivate", **args, **self.admin).status_code, 409)
        with patch.dict(os.environ, DB=self.db_path, INSTRUCTOR_KEY=self.admin["key"]):
            self.app = runpy.run_path(str(Path(__file__).with_name("app.py")))["app"]
        active = self.post("dashboard", **self.admin).json
        self.assertEqual(active["latest"], 1)
        self.assertEqual(active["rows"], first["rows"])
        self.assertEqual(active["used"], first["used"])
        for old in (first, second):
            self.assertNotEqual(active["pin"], old["pin"])
            self.assertEqual(self.post("load", token="x"*32, code=old["code"]).status_code, 403)
        self.assertEqual(self.post("join", pin=active["pin"]).json["code"], active["code"])
        self.assertEqual(self.post("clear_history", session=1, confirm=True,
                                   **self.admin).json["deleted"], 1)
        self.assertEqual(self.post("dashboard", **self.admin).json["rows"], first["rows"])
        self.post("setup", session=1, name="Third", count=1, cases=["C"],
                  assignments=[1], **self.admin)
        self.assertEqual(self.post("dashboard", **self.admin).json["latest"], 3)

    def test_named_history_cleanup(self):
        self.save(1)
        def create(sid, name):
            return self.post("setup", session=sid, name=name, count=1,
                             cases=["Sample"], assignments=[1], **self.admin)

        for bad in (" ", "x" * 81, 123):
            self.assertEqual(create(1, bad).status_code, 400)
        self.assertEqual(create(1, "First rehearsal").status_code, 200)
        self.assertEqual(create(2, "  서울 & Tokyo  ").status_code, 200)
        d = self.post("dashboard", **self.admin).json
        self.assertEqual(d["sessions"][0], {"id": 3, "name": "서울 & Tokyo"})
        self.assertEqual(d["sessions"][-1]["name"], "Session 1")
        self.assertEqual(self.post("save", code=d["code"], session=3, token="b"*32,
                                   group="1", home_country="Japan / 일본", country="South Korea / 대한민국", unit="Sales",
                                   thought="Keep this").status_code, 200)
        self.assertEqual(self.post("clear_history", session=3, confirm=True).status_code, 403)
        for sid, confirm in [(2, True), (3, False)]:
            self.assertEqual(self.post("clear_history", session=sid, confirm=confirm,
                                       **self.admin).status_code, 409)
        self.assertEqual(self.post("clear_history", session=3, confirm=True,
                                   **self.admin).json["deleted"], 2)
        self.assertEqual(self.post("dashboard", sid=1, **self.admin).status_code, 404)
        self.assertEqual(self.post("export", sid=1, **self.admin).status_code, 400)
        with sqlite3.connect(self.db_path) as db:
            for table in ("answers", "presenters", "attempts", "access", "pins",
                          "assignments", "session_names"):
                self.assertFalse(db.execute(f"SELECT 1 FROM {table} WHERE session < 3").fetchone())
        db.close()
        with patch.dict(os.environ, DB=self.db_path, INSTRUCTOR_KEY=self.admin["key"]):
            self.app = runpy.run_path(str(Path(__file__).with_name("app.py")))["app"]
        after = self.post("dashboard", **self.admin).json
        self.assertEqual(after["sessions"], d["sessions"][:1])
        self.assertEqual(after["pin"], d["pin"])
        self.assertEqual(after["rows"][0]["thought"], "Keep this")
        self.assertEqual(create(3, "Next").status_code, 200)
        self.assertEqual(self.post("dashboard", **self.admin).json["latest"], 4)

    def test_one_presenter_per_group(self):
        self.save(1)
        self.save(2)
        def present(i, active):
            return self.post("notes", token=str(i).zfill(32), session=1,
                             code=self.code, active=active, notes="Group ideas")

        self.assertEqual(present(1, True).status_code, 200)
        self.assertEqual(present(2, True).status_code, 409)
        for i, expected in [(1, "Group ideas"), (2, None)]:
            loaded = self.post("load", token=str(i).zfill(32), code=self.code)
            self.assertEqual(loaded.json["notes"], expected)
        self.assertEqual(present(1, False).status_code, 200)
        self.assertEqual(present(2, True).status_code, 200)

    def test_excel_export(self):
        from openpyxl import load_workbook

        def download(sid):
            with self.post("export", sid=sid, **self.admin) as response:
                self.assertEqual(response.status_code, 200)
                self.assertIn(".xlsx", response.headers["Content-Disposition"])
                return load_workbook(io.BytesIO(response.data))

        self.assertEqual(
            self.post("export", sid="all", code=self.code).status_code, 403
        )
        self.assertEqual(self.post("export", sid=999, **self.admin).status_code, 400)
        self.assertEqual(download(1)["Responses"].max_row, 3)
        self.save(1)
        self.save(2)
        self.post(
            "notes",
            session=1,
            code=self.code,
            token=str(1).zfill(32),
            active=True,
            notes="=1+2\n발표 내용",
        )
        self.post(
            "setup", session=1, name="=Seoul", count=1, cases=["A"], assignments=[1], **self.admin
        )
        code = self.post("dashboard", **self.admin).json["code"]
        self.post(
            "save",
            code=code,
            session=2,
            token="a" * 32,
            group="1",
            home_country="Japan / 일본", country="South Korea / 대한민국",
            unit="Sales",
            thought="=1+2",
        )
        self.assertEqual(download(1)["Responses"].max_row, 5)
        book = download("all")
        self.assertEqual(book["Responses"].max_row, 6)
        self.assertEqual(book["Responses"]["D4"].value, "South Korea / 대한민국")
        self.assertEqual(book["Responses"]["E4"].value, "Japan / 일본")
        self.assertEqual(book["Responses"]["M4"].value, "Session 1")
        self.assertEqual(book["Responses"]["M6"].value, "=Seoul")
        self.assertEqual(book["Responses"]["M6"].data_type, "s")
        self.assertEqual(book["Responses"]["H4"].value, "Discuss")
        self.assertEqual(book["Responses"]["I4"].value, self.sample)
        self.assertEqual(book["Responses"]["H6"].data_type, "s")
        self.assertEqual(book["Presenter notes"]["E4"].value, "=1+2\n발표 내용")
        self.assertEqual(book["Presenter notes"]["E4"].data_type, "s")
        self.assertEqual(book["Sources"]["E4"].value, "https://example.org/")
        self.assertEqual(self.api.call_count, 3)

    def test_workshop(self):
        client = self.app.test_client()
        self.assertEqual(client.get("/healthz").status_code, 200)
        with client.get("/") as page:
            self.assertIn(b"Culture Talk", page.data)
        for action in ["dashboard", "setup", "test", "qr", "save", "load"]:
            self.assertEqual(self.post(action).status_code, 403)
        self.assertFalse(self.api.called)
        self.assertIn(
            "svg",
            self.post(
                "qr", url="https://example.org/#join=" + self.code, **self.admin
            ).json,
        )
        self.assertIn("urls", self.post("test", **self.admin).json)
        self.assertEqual(self.save(1).json["comment"], self.sample)
        self.assertEqual(self.save(1).status_code, 429)
        self.assertEqual(
            self.post(
                "setup",
                session=1,
                count=2,
                cases=["A", "B"],
                assignments=[2, 1],
                **self.admin,
            ).status_code,
            200,
        )
        self.assertEqual(
            self.post("load", code=self.code, token="1" * 32).status_code, 403
        )
        new = self.post("dashboard", **self.admin).json
        self.assertEqual(new["used"], 0)
        self.assertEqual(
            self.post("load", code=new["code"], token="1" * 32).json["assignments"],
            [2, 1],
        )
        self.assertEqual(
            len(self.post("dashboard", sid=1, **self.admin).json["rows"]), 1
        )

    def test_country_pair_and_legacy_response(self):
        token = "1".zfill(32)
        self.assertEqual(self.save(1).status_code, 200)
        payload = json.loads(self.api.call_args.args[0].data)
        context = json.loads(payload["input"])
        self.assertEqual(context["home_country"], "South Korea / 대한민국")
        self.assertEqual(context["comparison_country"], "Japan / 일본")
        self.assertEqual(context["thought"], "Discuss")
        self.assertIn("candid appraisal", payload["instructions"])
        self.assertIn("exactly two numbered actions", payload["instructions"])
        self.assertNotIn("one specific strength", payload["instructions"])
        saved = self.post("load", code=self.code, token=token).json["answer"]
        self.assertEqual(saved["home_country"], context["home_country"])
        self.assertEqual(saved["country"], context["comparison_country"])
        fields = dict(group="1", unit="Sales", thought="Try again", session=1,
                      token=token, code=self.code, country=saved["country"])
        for home in ("", "Unknown", "Japan / 일본"):
            self.assertEqual(self.post("save", home_country=home, **fields).status_code, 400)
        # Simulate a saved reflection from before the home field existed.
        del saved["home_country"]
        with sqlite3.connect(self.db_path) as db:
            db.execute("UPDATE answers SET data=?", (json.dumps(saved),))
            db.execute("DELETE FROM attempts")
        db.close()
        self.assertNotIn("home_country", self.post("dashboard", **self.admin).json["rows"][0])
        result = self.post("save", home_country="Japan / 일본", **fields)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["home_country"], result.json["country"])

    def test_feedback_formats(self):
        def reply(parts, **fields):
            data = {
                "output": [{"type": "web_search_call"}, {"content": parts}],
                **fields,
            }
            self.api.side_effect = None
            self.api.return_value = io.BytesIO(json.dumps(data).encode())
            return self.post("test", **self.admin).json

        for single in [
            "한국어\nEnglish\nAsk a colleague.",
            "한국어\n동료에게 물어보세요.\nEnglish",
        ]:
            self.assertIn("Bilingual", reply([{"text": single}])["issue"])
        plain = reply([{"text": self.sample}])
        self.assertIn(self.sample, plain["comment"])
        self.assertIn("Ask your colleague", plain["comment"])
        self.assertNotIn("issue", plain)
        start = {"text": self.sample + "\n<<<RESEARCH>>>"}
        result = reply([start, {"text": "Unsupported observation"}])
        self.assertTrue(result["comment"].startswith("피드백 및 제안 / Feedback and Suggestions"))
        self.assertNotIn("Unsupported", result["comment"])
        source = {"url": "https://example.org", "end_index": 4}
        result = reply(
            [start, {"text": "Test", "annotations": [source, {"url_citation": source}]}]
        )
        self.assertEqual(result["urls"], ["https://example.org"])
        self.assertEqual(result["citations"][0]["at"], len(result["comment"]))
        self.assertNotIn("<<<", result["comment"])
        for parts, reason in [
            ([], "no feedback text"),
            ([{"text": "UNSOURCED"}], "insufficient"),
            ([{"type": "refusal"}], "declined"),
        ]:
            self.assertIn(reason, reply(parts)["issue"])
        self.assertIn(
            "output limit",
            reply(
                [start],
                status="incomplete",
                incomplete_details={"reason": "max_output_tokens"},
            )["issue"],
        )

    def test_api_error_preserves_reflection(self):
        self.api.side_effect = HTTPError("mock", 401, "invalid", {}, None)
        self.assertEqual(self.save(2).json["issue"], "Authentication failed")
        answer = self.post("load", code=self.code, token=str(2).zfill(32)).json[
            "answer"
        ]
        self.assertEqual(answer["thought"], "Discuss")

    def test_concurrent_saves_and_limit(self):
        with ThreadPoolExecutor(max_workers=24) as pool:
            results = list(pool.map(self.save, range(105)))
        self.assertTrue(all(r.status_code == 200 for r in results))
        self.assertEqual(sum("comment" in r.json for r in results), 100)
        self.assertEqual(len(self.post("dashboard", **self.admin).json["rows"]), 105)
        self.assertEqual(self.api.call_count, 100)


if __name__ == "__main__":
    unittest.main()
