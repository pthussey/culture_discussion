"""Isolated workshop rehearsal. Never sends a real API request."""

import io
import json
import os
import runpy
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
        self.admin = {"key": "test-key-only-123456"}
        with patch.dict(
            os.environ,
            DB=tmp.name + "/test.db",
            OPENAI_API_KEY="mock",
            INSTRUCTOR_KEY=self.admin["key"],
            AI_SESSION_LIMIT="100",
        ):
            self.app = runpy.run_path(str(Path(__file__).with_name("app.py")))["app"]
        self.app.testing = True
        mock = patch("urllib.request.urlopen", side_effect=self.cited)
        self.api = mock.start()
        self.addCleanup(mock.stop)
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
            "setup", session=1, count=1, cases=["A"], assignments=[1], **self.admin
        )
        code = self.post("dashboard", **self.admin).json["code"]
        self.post(
            "save",
            code=code,
            session=2,
            token="a" * 32,
            group="1",
            country="Korea",
            unit="Sales",
            thought="=1+2",
        )
        self.assertEqual(download(1)["Responses"].max_row, 5)
        book = download("all")
        self.assertEqual(book["Responses"].max_row, 6)
        self.assertEqual(book["Responses"]["G4"].value, "Discuss")
        self.assertEqual(book["Responses"]["H4"].value, self.sample)
        self.assertEqual(book["Responses"]["G6"].data_type, "s")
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
        self.assertIn("General coaching", result["comment"])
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
