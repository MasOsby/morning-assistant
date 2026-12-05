
import unittest

from unittest.mock import patch, Mock
from requests.exceptions import ConnectionError
from pathlib import Path
from tempfile import TemporaryDirectory

from formatter import format_deadline
from validators import validate_ai_result, fallback_priorities
from tools.news import get_news
from storage import save_briefing
from main import build_briefing, main
class TestFormatDeadline(unittest.TestCase):

    def test_due_today(self):
        result = format_deadline(0)
        self.assertEqual(result, "Due today")
    
    def test_due_tmrw(self):
        result = format_deadline(1)
        self.assertEqual(result, "Due tomorrow")

    def test_due_in_five(self):
        result = format_deadline(5)
        self.assertEqual(result, "Due in 5 days")

    def test_overdue_by_one(self):
        result = format_deadline(-1)
        self.assertEqual(result, "Overdue by 1 day")

    def test_overdue_by_seven(self):
        result = format_deadline(-7)
        self.assertEqual(result, "Overdue by 7 days")

class TestValidateAIResult(unittest.TestCase):
    def setUp(self):
        self.tasks = [
                {"name": "Machine Learning assignment"},
                {"name": "Cyber defense final"},
                {"name": "Networking final"}
                ]

    def test_valid_response(self):
        result = {
                "priority_indices": [2, 0, 1],
                "productivity_tip": "Review networking concepts."
                }
        indices, tip = validate_ai_result(result, self.tasks)

        self.assertEqual(indices, [2, 0, 1])
        self.assertEqual(tip, "Review networking concepts.")

    def test_dupe_indices(self):
        result = {
                "priority_indices": [1, 1, 2],
                "productivity_tip": "Test tip"
                }
        indices, tip = validate_ai_result(result, self.tasks)
        self.assertEqual(indices, [1, 2, 0])

    def test_out_of_bounds(self):
        result = {
                "priority_indices": [99, -1, 2] ,
                "productivity_tip": "Test tip"
                }
        indices, tip = validate_ai_result(result, self.tasks)
        self.assertEqual(indices, [2, 0, 1])

    def test_missing_selections(self):
        result = {
                "priority_indices": [1], 
                "productivity_tip": "Test tip"
                }
        indices, tip= validate_ai_result(result, self.tasks)
        self.assertEqual(indices, [1, 0, 2])

    def test_invalid_types(self):
        result = {
                "priority_indices": ["1", True, 2],
                "productivity_tip": "Test tip"
                }
        indices, tip = validate_ai_result(result, self.tasks)
        self.assertEqual(indices, [2, 0, 1])

    def test_empty_selectionns(self):
        result = {
                "priority_indices": [],
                "productivity_tip": "Test tip"
                }
        indices, tip = validate_ai_result(result, self.tasks)
        self.assertEqual(indices, [0, 1, 2])

    def test_empty_tip(self):
        result = {
        "priority_indices": [2, 0, 1],
        "productivity_tip": ""
        }

        indices, tip = validate_ai_result(result, self.tasks)
        self.assertIn(self.tasks[2]["name"], tip)


class TestFallbackPriorities(unittest.TestCase):

    def setUp(self):
        self.tasks = [
            {"name": "Machine learning assignment"},
            {"name": "Cyber defense final"},
            {"name": "Networking final"},
            {"name": "Personal project"}
        ]

    def test_maximum_three_tasks(self):
        indices, tip = fallback_priorities(self.tasks)

        self.assertEqual(indices, [0, 1, 2])
        self.assertIn(self.tasks[0]["name"], tip)

    def test_two_tasks(self):
        indices, tip = fallback_priorities(self.tasks[:2])
        self.assertEqual(indices, [0, 1])

    def test_one_task(self):
        indices, tip = fallback_priorities(self.tasks[:1])
        self.assertEqual(indices, [0])

    def test_no_tasks(self):
        indices, tip = fallback_priorities([])
        self.assertEqual(indices, [])
        self.assertEqual(
            tip,
            "Review your upcoming goals and plan your day."
        )


class TestBuildBriefing(unittest.TestCase):

    def setUp(self):
        self.tasks = [
            {
                "name": "Machine learning assignment",
                "priority": "high",
                "days_until_due": 0
            },
            {
                "name": "Cyber defense final",
                "priority": "medium",
                "days_until_due": 11
            },
            {
                "name": "Networking final",
                "priority": "medium",
                "days_until_due": 13
            }
        ]

        self.news = [
            {
                "title": "Test headline",
                "link": "https://example.com"
            }
        ]

    def test_ai_success(self):
        result = {
            "priority_indices": [2, 0, 1],
            "productivity_tip": "Review networking concepts."
        }

        with patch("main.get_tasks", return_value=self.tasks):
            with patch("main.get_news", return_value=self.news):
                with patch("main.ask_ai", return_value=result):
                    briefing = build_briefing()

        self.assertIn("1. Networking final", briefing)
        self.assertIn("2. Machine learning assignment", briefing)
        self.assertIn("Review networking concepts.", briefing)
        self.assertIn("Test headline", briefing)

    def test_ai_failure(self):
        with patch("main.get_tasks", return_value=self.tasks):
            with patch("main.get_news", return_value=self.news):
                with patch(
                    "main.ask_ai",
                    side_effect=ConnectionError("Ollama unavailable")
                ):
                    briefing = build_briefing()

        self.assertIn("1. Machine learning assignment", briefing)
        self.assertIn("Set aside focused time", briefing)
        self.assertIn("Test headline", briefing)

    def test_empty_tasks(self):
        with patch("main.get_tasks", return_value=[]):
            with patch("main.get_news", return_value=self.news):
                with patch("main.ask_ai") as mock_ai:
                    briefing = build_briefing()

        mock_ai.assert_not_called()
        self.assertIn("No pending tasks.", briefing)
        self.assertIn("Test headline", briefing)

    def test_multiple_failures(self):
        with patch("main.get_tasks", return_value=self.tasks):
            with patch("main.get_news", return_value=[]):
                with patch(
                    "main.ask_ai",
                    side_effect=ConnectionError("Ollama unavailable")
                ):
                    briefing = build_briefing()

        self.assertIn("1. Machine learning assignment", briefing)
        self.assertIn("Headlines unavailable this morning.", briefing)
        self.assertIn("Set aside focused time", briefing)



class TestGetNews(unittest.TestCase):

    def test_successful_retrieval(self):
        response = Mock()
        response.content = b"Test RSS content"

        feed = Mock()
        feed.entries = [
            Mock(title="Test headline", link="https://example.com")
        ]

        with patch("tools.news.requests.get", return_value=response):
            with patch("tools.news.feedparser.parse", return_value=feed):
                news = get_news()

        self.assertEqual(len(news), 1)
        self.assertEqual(news[0]["title"], "Test headline")
        self.assertEqual(news[0]["link"], "https://example.com")

    def test_all_retries_fail(self):
        with patch(
            "tools.news.requests.get",
            side_effect=ConnectionError("Network unavailable")
        ) as mock_get:
            with patch("tools.news.time.sleep") as mock_sleep:
                news = get_news()

        self.assertEqual(news, [])
        self.assertEqual(mock_get.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    def test_retry_then_success(self):
        response = Mock()
        response.content = b"Test RSS content"

        feed = Mock()
        feed.entries = [
            Mock(title="Recovered headline", link="https://example.com")
        ]

        with patch(
            "tools.news.requests.get",
            side_effect=[
                ConnectionError("First attempt failed"),
                response
            ]
        ) as mock_get:
            with patch("tools.news.feedparser.parse", return_value=feed):
                with patch("tools.news.time.sleep"):
                    news = get_news()

        self.assertEqual(mock_get.call_count, 2)
        self.assertEqual(news[0]["title"], "Recovered headline")


class TestMain(unittest.TestCase):

    def test_successful_delivery(self):
        with patch("main.build_briefing", return_value="Test briefing"):
            with patch(
                "main.save_briefing",
                return_value=Path("briefings/test.txt")
            ) as mock_save:
                with patch("main.send_telegram") as mock_send:
                    exit_code = main()

        self.assertEqual(exit_code, 0)
        mock_save.assert_called_once_with("Test briefing")
        mock_send.assert_called_once_with("Test briefing")

    def test_failed_delivery(self):
        with patch("main.build_briefing", return_value="Test briefing"):
            with patch(
                "main.save_briefing",
                return_value=Path("briefings/test.txt")
            ) as mock_save:
                with patch(
                    "main.send_telegram",
                    side_effect=ConnectionError("Telegram unavailable")
                ):
                    exit_code = main()

        self.assertEqual(exit_code, 1)
        mock_save.assert_called_once_with("Test briefing")

class TestSaveBriefing(unittest.TestCase):
    def test_local_backup(self):
        with TemporaryDirectory() as directory:
            backup_dir = Path(directory) / "briefings"

            with patch("storage.BRIEFINGS_DIR", backup_dir):
                file_path = save_briefing("Test briefing")

            self.assertTrue(file_path.exists())

            self.assertEqual(
                file_path.read_text(encoding="utf-8"),
                "Test briefing"
            )



if __name__ == "__main__":
    unittest.main()

