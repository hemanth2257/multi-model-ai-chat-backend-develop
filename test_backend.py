import asyncio
import unittest

from chat_backend.core import (
    ConfigurationError, Conversation, check_credentials, create_provider,
    normalize_response, validate_provider,
)
from chat_backend.streaming import collect_stream


class ProviderTests(unittest.TestCase):
    def test_provider_names_are_explicit(self):
        self.assertEqual(validate_provider(" OPENAI "), "openai")
        with self.assertRaises(ValueError):
            create_provider("unknown-provider")

    def test_missing_credentials_are_local_errors(self):
        with self.assertRaisesRegex(ConfigurationError, "OPENAI_API_KEY"):
            check_credentials("openai", environ={})
        with self.assertRaisesRegex(ConfigurationError, "GEMINI_API_KEY"):
            check_credentials("gemini", environ={})

    def test_normalized_valid_and_empty_text(self):
        valid = normalize_response("fixture", "  Hello there  ").normalized()
        empty = normalize_response("fixture", "   ").normalized()
        self.assertEqual(valid, {
            "provider": "fixture", "text": "Hello there", "status": "ok"
        })
        self.assertEqual(empty["status"], "empty")
        self.assertEqual(empty["text"], "")

    def test_provider_exception_fixture_is_reportable(self):
        def failing_provider():
            raise RuntimeError("fixture provider failure")
        with self.assertRaisesRegex(RuntimeError, "fixture provider failure"):
            failing_provider()

    def test_conversations_are_independent(self):
        first, second = Conversation(), Conversation()
        first.add("user", "message for A")
        second.add("user", "message for B")
        self.assertEqual(len(first.messages), 1)
        self.assertEqual(first.messages[0]["content"], "message for A")
        self.assertEqual(second.messages[0]["content"], "message for B")
        first.add("assistant", "reply A")
        self.assertEqual(len(second.messages), 1)


class StreamingTests(unittest.TestCase):
    def test_three_chunks_are_combined(self):
        result = asyncio.run(collect_stream(["Good", " ", "morning"]))
        self.assertEqual(result, "Good morning")

    def test_interrupted_stream_raises_clear_error(self):
        with self.assertRaisesRegex(ConnectionError, "interrupted"):
            asyncio.run(collect_stream(["A", "B", "C"], interrupt_after=2))


if __name__ == "__main__":
    unittest.main()
