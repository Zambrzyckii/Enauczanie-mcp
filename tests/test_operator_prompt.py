import unittest
from pathlib import Path

PROMPT = Path(__file__).resolve().parent.parent / "operator_sandbox" / "operator_prompt.txt"

FORBIDDEN = [
    "moodle", "enauczanie", "llm", "language model", "artificial intelligence",
    "docker", "sandbox", "mcp", "claude", "anthropic", "gpt", "assistant",
    "model", "api", "tool", "agent",
]


class OperatorPromptTest(unittest.TestCase):
    def test_plays_operator_for_a_student(self):
        text = PROMPT.read_text().lower()
        self.assertIn("operator", text)
        self.assertIn("student", text)

    def test_hides_the_machinery(self):
        text = PROMPT.read_text().lower()
        for word in FORBIDDEN:
            self.assertNotIn(word, text, f"operator prompt reveals {word!r}")


if __name__ == "__main__":
    unittest.main()
