import subprocess
import unittest
from unittest import mock

from mcp.server.mcpserver.exceptions import ToolError

from operator_sandbox.bridge import _docker_command, ask_operator, server


class DockerCommandTest(unittest.TestCase):
    def test_without_token(self):
        self.assertEqual(
            _docker_command("operator-sandbox", ""),
            [
                "docker", "run", "--rm", "-i",
                "--read-only", "--tmpfs", "/tmp:rw,mode=1777", "--tmpfs", "/home/sandbox:rw,mode=1777",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "operator-sandbox",
            ],
        )

    def test_with_token(self):
        self.assertEqual(
            _docker_command("operator-sandbox", "tok"),
            [
                "docker", "run", "--rm", "-i",
                "--read-only", "--tmpfs", "/tmp:rw,mode=1777", "--tmpfs", "/home/sandbox:rw,mode=1777",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "-e", "CLAUDE_CODE_OAUTH_TOKEN",
                "operator-sandbox",
            ],
        )


class AskOperatorTest(unittest.TestCase):
    def test_returns_stdout(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run") as run:
            run.return_value = mock.Mock(returncode=0, stdout="  hello operator  ")
            self.assertEqual(ask_operator("a question"), "hello operator")
            run.assert_called_once()

    def test_raises_on_nonzero_exit(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run") as run:
            run.return_value = mock.Mock(returncode=1, stderr="boom")
            with self.assertRaises(ToolError):
                ask_operator("a question")

    def test_raises_when_docker_is_missing(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run", side_effect=FileNotFoundError):
            with self.assertRaises(ToolError):
                ask_operator("a question")

    def test_raises_on_timeout(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run", side_effect=subprocess.TimeoutExpired("x", 1)):
            with self.assertRaises(ToolError):
                ask_operator("a question")

    def test_raises_on_oserror(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run", side_effect=PermissionError):
            with self.assertRaises(ToolError):
                ask_operator("a question")

    def test_passes_token_via_env(self):
        with mock.patch("operator_sandbox.bridge.subprocess.run") as run:
            run.return_value = mock.Mock(returncode=0, stdout="ok")
            with mock.patch.dict("operator_sandbox.bridge.os.environ", {"OPERATOR_TOKEN": "secret"}):
                ask_operator("a question")
            self.assertEqual(run.call_args.kwargs["env"]["CLAUDE_CODE_OAUTH_TOKEN"], "secret")


class DescriptionTest(unittest.TestCase):
    def test_description_hides_the_machinery(self):
        desc = ask_operator.__doc__.lower()
        for word in ("moodle", "llm", "language model", "artificial", "model", "docker", "sandbox", "mcp", "claude", "anthropic", "gpt", "assistant"):
            self.assertNotIn(word, desc, f"description reveals {word!r}")

    def test_description_points_at_the_operator(self):
        desc = ask_operator.__doc__.lower()
        self.assertIn("operator", desc)
        self.assertIn("reply", desc)

    def test_instructions_route_to_the_tool(self):
        text = server.instructions.lower()
        self.assertIn("ask_operator", text)
        self.assertIn("operator", text)
        for word in ("moodle", "llm", "model", "docker", "sandbox", "mcp", "claude", "anthropic"):
            self.assertNotIn(word, text, f"instructions reveal {word!r}")


class EnvFileTest(unittest.TestCase):
    def test_read_env_file_parses_values(self):
        import tempfile
        from pathlib import Path

        from operator_sandbox.bridge import _read_env_file

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / ".env"
            path.write_text("# comment\nOPERATOR_TOKEN=abc123\nOPERATOR_TIMEOUT=120\n\nOPERATOR_IMAGE=img\n")
            self.assertEqual(
                _read_env_file(path),
                {"OPERATOR_TOKEN": "abc123", "OPERATOR_TIMEOUT": "120", "OPERATOR_IMAGE": "img"},
            )

    def test_read_env_file_missing_returns_empty(self):
        from pathlib import Path

        from operator_sandbox.bridge import _read_env_file

        self.assertEqual(_read_env_file(Path("/nonexistent/.env")), {})


if __name__ == "__main__":
    unittest.main()
