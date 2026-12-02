import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from zoneinfo import ZoneInfo

from eti import linkedin_autopost as autopost


class TestPlanParsing(unittest.TestCase):
    def test_reads_complete_future_drafts_and_skips_placeholders(self):
        posts = autopost.parse_plan(autopost.PLAN_PATH.read_text(encoding="utf-8"), 2026)
        by_day = {post["day"]: post for post in posts}

        self.assertEqual(by_day[14]["planned_on"], "2026-12-03")
        self.assertIn("Green on paper", by_day[14]["text"])
        self.assertNotIn(25, by_day)

    def test_only_posts_matching_the_plan_weekday_are_included(self):
        plan = (
            "**Day 1 (Thu 3 Dec) — Sample**\n"
            "> This is a complete post.\n\n"
            "**Day 2 (Fri 4 Dec) — Placeholder**\n"
            "> Figures arrive later ...\n"
        )
        posts = autopost.parse_plan(plan, 2026)
        self.assertEqual([post["day"] for post in posts], [1])


class TestLinkedInPublishing(unittest.TestCase):
    def test_sends_one_post_and_records_success(self):
        now = dt.datetime(2026, 12, 3, 8, 30, tzinfo=ZoneInfo("Europe/Amsterdam"))
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            response = MagicMock()
            response.status = 201
            response.headers = {"x-restli-id": "urn:li:share:123"}
            response.read.return_value = b""
            response.__enter__.return_value = response
            with patch.object(autopost.urllib.request, "urlopen", return_value=response) as send:
                result = autopost.publish_due(
                    state_path, "test-token", "urn:li:person:123", "202611", now
                )

            request = send.call_args.args[0]
            payload = json.loads(request.data)
            headers = {key.lower(): value for key, value in request.header_items()}
            self.assertEqual(request.full_url, autopost.API_URL)
            self.assertEqual(headers["authorization"], "Bearer test-token")
            self.assertEqual(headers["linkedin-version"], "202611")
            self.assertEqual(payload["author"], "urn:li:person:123")
            self.assertEqual(payload["lifecycleState"], "PUBLISHED")
            self.assertEqual(result, "Published day 14: Dashboard 20 Hourly carbon-free (urn:li:share:123).")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(len(state["published"]), 1)
            self.assertIsNone(state["in_flight"])

    def test_prevents_a_second_post_on_the_same_day(self):
        now = dt.datetime(2026, 12, 3, 8, 30, tzinfo=ZoneInfo("Europe/Amsterdam"))
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            response = MagicMock()
            response.status = 201
            response.headers = {"x-restli-id": "urn:li:share:123"}
            response.read.return_value = b""
            response.__enter__.return_value = response
            with patch.object(autopost.urllib.request, "urlopen", return_value=response):
                autopost.publish_due(
                    state_path, "test-token", "urn:li:person:123", "202611", now
                )
                result = autopost.publish_due(
                    state_path, "test-token", "urn:li:person:123", "202611", now
                )
            self.assertEqual(result, "A post is already recorded for 2026-12-03.")

    def test_weekends_do_not_publish(self):
        saturday = dt.datetime(2026, 12, 5, 9, 0, tzinfo=ZoneInfo("Europe/Amsterdam"))
        with tempfile.TemporaryDirectory() as directory:
            result = autopost.publish_due(
                Path(directory) / "state.json",
                "test-token",
                "urn:li:person:123",
                "202611",
                saturday,
            )
        self.assertEqual(result, "Weekend: no post scheduled.")

    def test_unconfirmed_network_result_blocks_automatic_retry(self):
        now = dt.datetime(2026, 12, 3, 8, 30, tzinfo=ZoneInfo("Europe/Amsterdam"))
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            with patch.object(
                autopost.urllib.request,
                "urlopen",
                side_effect=autopost.urllib.error.URLError("timeout"),
            ) as send:
                with self.assertRaisesRegex(RuntimeError, "response could not be confirmed"):
                    autopost.publish_due(
                        state_path, "test-token", "urn:li:person:123", "202611", now
                    )
                with self.assertRaisesRegex(RuntimeError, "uncertain result"):
                    autopost.publish_due(
                        state_path, "test-token", "urn:li:person:123", "202611", now
                    )
            self.assertEqual(send.call_count, 1)


if __name__ == "__main__":
    unittest.main()
