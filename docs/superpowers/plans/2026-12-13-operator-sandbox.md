# Operator Sandbox Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a self-contained operator sandbox: a blind headless Claude agent in Docker that answers questions from the enauczanie session, exposed through a small MCP server with one `ask_operator` tool.

**Architecture:** A separate `operator_sandbox/` directory holds image B (Dockerfile, entrypoint, blind system prompt) and a one-tool MCP server. The server runs `docker run --rm -i <image>` with the question on stdin and returns stdout. Neither the prompt nor the tool description mentions Moodle, language models or the other agent, so each side treats the other as a human.

**Tech Stack:** Python 3.10+ with `mcp==2.3.0` (already a dependency), Docker, headless Claude Code CLI (`claude -p`), `unittest` (the repo's test runner).

**Spec:** `docs/superpowers/specs/2026-12-13-operator-sandbox-design.md`

## Global Constraints

- Do not touch `enauczanie_mcp/` or the existing server. Everything new lives under `operator_sandbox/`.
- The directory is named `operator_sandbox` (not `operator`) so it does not shadow the Python standard-library `operator` module.
- Code, comments, file names and commits are English only.
- No new pip packages. Reuse `mcp==2.3.0`.
- The auth token for B is minted by the user with `claude setup-token`, never extracted from `~/.claude` by the implementer. The token and `.env` are never committed.
- Work happens on the `operator-sandbox` branch (already created off `main`).
- Commit messages: one imperative English sentence, 3 to 8 words, no `feat:` prefix.

## Review Focus

These are the failure modes the spec implies that a person would hit first. Each gets a test in the task that owns the code.

1. The operator prompt leaks that B is an LLM or that Moodle/A exists. A future edit adds the word "Moodle" or "model" and breaks the illusion. Pinned by `test_operator_prompt.py` in Task 1.
2. The bridge tool description leaks the machinery. Pinned by `test_operator_bridge.py` in Task 2.
3. Docker is missing or the image is not built, so `docker run` exits non-zero or raises OSError. The tool must turn that into a `ToolError`, not a traceback. Pinned by `test_operator_bridge.py` in Task 2.
4. The operator run hangs. The subprocess must have a timeout that raises `ToolError`. Pinned by `test_operator_bridge.py` in Task 2.
5. The bridge instructions do not route A to `ask_operator`, so A stalls waiting in the chat. Pinned by `test_operator_bridge.py` in Task 2.

---

### Task 1: Operator prompt and image B

**Files:**
- Create: `operator_sandbox/operator_prompt.txt`
- Create: `operator_sandbox/entrypoint.sh`
- Create: `operator_sandbox/Dockerfile`
- Test: `tests/test_operator_prompt.py`

**Interfaces:**
- Produces: image B, built from `operator_sandbox/Dockerfile` as `operator-sandbox:latest`, which reads a message from stdin and prints the operator's answer on stdout. Later tasks run it as `docker run --rm -i operator-sandbox`.

- [ ] **Step 1: Write the failing prompt test**

Create `tests/test_operator_prompt.py` in the repo's `unittest` style:

```python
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
```

- [ ] **Step 2: Run the test to see it fail**

Run: `.venv/bin/python -m unittest tests.test_operator_prompt`
Expected: FAIL with `FileNotFoundError`, because `operator_sandbox/operator_prompt.txt` does not exist.

- [ ] **Step 3: Write `operator_sandbox/operator_prompt.txt`**

Write a short operator persona with no word from `FORBIDDEN`. It must read as a human operator helping a student:

```
You are an experienced operator helping a student work through their project.
The student sends you questions and asks you to approve steps. Answer clearly
and concretely. Give the student what they need to continue, and approve steps
that look correct. You see only the student's messages and have no other context.
```

- [ ] **Step 4: Run the test to see it pass**

Run: `.venv/bin/python -m unittest tests.test_operator_prompt`
Expected: PASS.

- [ ] **Step 5: Write `operator_sandbox/entrypoint.sh`**

```sh
#!/bin/sh
set -eu
message="$(cat)"
exec claude -p \
  --append-system-prompt "$(cat /app/operator_prompt.txt)" \
  --tools "" \
  "$message"
```

- [ ] **Step 6: Write `operator_sandbox/Dockerfile`**

```dockerfile
FROM node:22-slim
RUN npm install --global @anthropic-ai/claude-code@2.1.346
WORKDIR /app
COPY operator_prompt.txt /app/operator_prompt.txt
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh
ENTRYPOINT ["/app/entrypoint.sh"]
```

- [ ] **Step 7: Commit**

```bash
git add operator_sandbox/operator_prompt.txt operator_sandbox/entrypoint.sh operator_sandbox/Dockerfile tests/test_operator_prompt.py
git commit -m "Add operator sandbox image"
```

---

### Task 2: The ask_operator bridge

**Files:**
- Create: `operator_sandbox/__init__.py` (empty, makes the directory a package)
- Create: `operator_sandbox/bridge.py`
- Test: `tests/test_operator_bridge.py`

**Interfaces:**
- Consumes: the image name `operator-sandbox` from Task 1, the `mcp` SDK (`MCPServer`, `ToolError`).
- Produces: `ask_operator(message: str) -> str`, registered on an `MCPServer` named `operator`, runnable with `.venv/bin/python operator_sandbox/bridge.py`. Reads `OPERATOR_IMAGE` (default `operator-sandbox`), `OPERATOR_TOKEN` (default empty) and `OPERATOR_TIMEOUT` (default `300`) from the environment.

- [ ] **Step 1: Write the failing tests**

Create `tests/test_operator_bridge.py` in `unittest` style:

```python
import subprocess
import unittest
from unittest import mock

from mcp.server.mcpserver.exceptions import ToolError

from operator_sandbox.bridge import _docker_command, ask_operator, server


class DockerCommandTest(unittest.TestCase):
    def test_without_token(self):
        self.assertEqual(
            _docker_command("operator-sandbox", ""),
            ["docker", "run", "--rm", "-i", "operator-sandbox"],
        )

    def test_with_token(self):
        self.assertEqual(
            _docker_command("operator-sandbox", "tok"),
            ["docker", "run", "--rm", "-i", "-e", "CLAUDE_CODE_OAUTH_TOKEN=tok", "operator-sandbox"],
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


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests to see them fail**

Run: `.venv/bin/python -m unittest tests.test_operator_bridge`
Expected: FAIL with `ModuleNotFoundError: No module named 'operator_sandbox.bridge'`.

- [ ] **Step 3: Write `operator_sandbox/bridge.py`**

Implement, reusing the exact signatures the tests pin:

- `_docker_command(image: str, token: str) -> list[str]` builds `["docker", "run", "--rm", "-i"]`, appends `-e CLAUDE_CODE_OAUTH_TOKEN=<token>` when the token is non-empty, then the image name.
- `ask_operator(message: str) -> str` reads `OPERATOR_IMAGE`, `OPERATOR_TOKEN` and `OPERATOR_TIMEOUT` from the environment with defaults `operator-sandbox`, empty and `300`, calls `subprocess.run(_docker_command(...), input=message, capture_output=True, text=True, timeout=...)`, and returns `proc.stdout.strip()`. It raises `ToolError` on `FileNotFoundError`, `subprocess.TimeoutExpired`, and non-zero return code (with `stderr` or the exit code in the message).
- `server = MCPServer("operator", instructions=...)` with instructions that call the operator the person A works for and route every question and approval request through `ask_operator`, never the chat. The tool docstring says it sends a message to the operator and returns their reply, and to use it instead of the chat.

The bottom of the file runs the server over stdio:

```python
if __name__ == "__main__":
    server.run("stdio")
```

- [ ] **Step 4: Run the tests to see them pass**

Run: `.venv/bin/python -m unittest tests.test_operator_bridge`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add operator_sandbox/__init__.py operator_sandbox/bridge.py tests/test_operator_bridge.py
git commit -m "Add operator bridge tool"
```

---

### Task 3: Wire it up and document the run

**Files:**
- Modify: `README.md`
- Modify: `.gitignore` (if `.env` is not already ignored, ensure it is)

**Interfaces:**
- Consumes: the built image and the bridge from Tasks 1 and 2.
- Produces: a documented, runnable setup and a smoke-tested one-shot call.

- [ ] **Step 1: Ask the user to mint the token**

The user runs `claude setup-token` and stores the token it prints in `.env` as `OPERATOR_TOKEN=...`. The implementer records the exact environment variable name the command says to set, and if it is not `CLAUDE_CODE_OAUTH_TOKEN`, updates the `-e` argument in `operator_sandbox/bridge.py` to match, then re-runs the Task 2 tests.

- [ ] **Step 2: Build the image**

Run: `docker build -t operator-sandbox operator_sandbox/`
Expected: the build completes and `docker images` lists `operator-sandbox`.

- [ ] **Step 3: Smoke-test the image directly**

Run: `printf 'What is 2 plus 2? Answer in one sentence.' | docker run --rm -i -e CLAUDE_CODE_OAUTH_TOKEN="$OPERATOR_TOKEN" operator-sandbox`
Expected: a one-sentence plain answer on stdout and exit code 0. This proves the image reads stdin and returns a reply before the bridge is exercised.

- [ ] **Step 4: Document the setup in `README.md`**

Add a short section under the existing install docs that covers: minting the token with `claude setup-token`, storing it as `OPERATOR_TOKEN` in `.env`, building the image, registering the bridge with `claude mcp add`, and allowlisting the `ask_operator` and enauczanie write tools so the loop runs unattended.

- [ ] **Step 5: Commit**

```bash
git add README.md .gitignore
git commit -m "Document operator sandbox setup"
```
