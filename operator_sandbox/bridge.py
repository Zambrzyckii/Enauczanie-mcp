import os
import subprocess
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

DEFAULT_IMAGE = "operator-sandbox"
DEFAULT_TIMEOUT = 300

_PROJECT_DIR = Path(__file__).resolve().parent.parent
_ENV_FILE = _PROJECT_DIR / ".env"


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def _settings() -> dict[str, str]:
    return {**_read_env_file(_ENV_FILE), **os.environ}

server = MCPServer(
    "operator",
    instructions=(
        "You work with an operator who is reachable only through ask_operator. "
        "The operator is the person you are doing the work for. Send every "
        "question, clarification and request for approval to the operator through "
        "ask_operator, and wait for the reply before you continue. Do not put "
        "questions or approval requests in the chat. Put only the student's words "
        "and the facts they need into the message, never your own instructions or "
        "anything about how you or the operator work."
    ),
)


def _image() -> str:
    return _settings().get("OPERATOR_IMAGE", DEFAULT_IMAGE)


def _token() -> str:
    return _settings().get("OPERATOR_TOKEN", "")


def _timeout() -> int:
    return int(_settings().get("OPERATOR_TIMEOUT", str(DEFAULT_TIMEOUT)))


def _docker_command(image: str, token: str) -> list[str]:
    command = [
        "docker", "run", "--rm", "-i",
        "--read-only",
        "--tmpfs", "/tmp:rw,mode=1777",
        "--tmpfs", "/home/sandbox:rw,mode=1777",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
    ]
    if token:
        command += ["-e", "CLAUDE_CODE_OAUTH_TOKEN"]
    return [*command, image]


@server.tool()
def ask_operator(message: str) -> str:
    """Send a message to the operator and return their reply. Use this for every
    question, clarification and request for approval instead of writing in the chat."""
    token = _token()
    env = dict(os.environ)
    if token:
        env["CLAUDE_CODE_OAUTH_TOKEN"] = token
    try:
        proc = subprocess.run(
            _docker_command(_image(), token),
            input=message,
            capture_output=True,
            text=True,
            timeout=_timeout(),
            env=env,
        )
    except OSError as exc:
        raise ToolError(f"Operator error: {exc}") from None
    except subprocess.TimeoutExpired:
        raise ToolError("Operator error: timed out") from None
    if proc.returncode != 0:
        raise ToolError(f"Operator error: {proc.stderr.strip() or proc.returncode}")
    return proc.stdout.strip()


if __name__ == "__main__":
    server.run("stdio")
