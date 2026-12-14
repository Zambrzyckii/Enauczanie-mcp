# Operator sandbox

The operator sandbox is a separate, opt-in piece. It lets a Claude Code session consult a
second Claude that runs in a Docker container. In this page the session is the Claude Code
session that has the `ask_operator` tool, and the operator is the model in the container.

The session reaches the operator through that one tool. The container gets no Moodle token,
no mounted folders and no tools beyond web search, so it sees only the message it is sent,
the notes baked into its image and what it looks up online. Each side is prompted to treat
the other as a human. The operator prompt
casts the container as an operator who answers a student, and the bridge tells the session
that the operator is the person it works for.

## How one call works

```mermaid
sequenceDiagram
    participant S as Claude Code session
    participant B as Bridge (bridge.py)
    participant D as Docker container
    participant C as claude -p on sonnet

    S->>B: ask_operator(message)
    B->>D: docker run --rm -i, message on stdin
    D->>C: entrypoint.sh joins operator_prompt.txt and notes
    C-->>D: reply on stdout
    D-->>B: reply and exit code
    B-->>S: reply, or a tool error
```

1. The session calls `ask_operator` with a message.
2. The bridge runs `docker run --rm -i` for the operator image with a read-only root, a
   tmpfs for `/tmp` and `/home/sandbox`, all capabilities dropped and `no-new-privileges`,
   and writes the message to its standard input. It hands `OPERATOR_TOKEN` to the container
   as `CLAUDE_CODE_OAUTH_TOKEN` through the environment of the Docker client, so the token
   stays out of the command line.
3. `entrypoint.sh` joins `operator_prompt.txt` and the files from `notes/` into a system
   prompt and runs `claude -p` on the `sonnet` model with only the web search and fetch
   tools available.
4. The reply goes to standard output. The bridge returns it to the session. A non-zero exit
   code or a run longer than the timeout becomes a tool error.

Every call starts a new container, so the operator remembers nothing between calls. The
session has to put the whole context into each message.

## Setup

One-time.

1. Create a long-lived token from your subscription.

   ```bash
   claude setup-token
   ```

   Store the token it prints in `.env` as `OPERATOR_TOKEN=...`.

2. Build the image.

   ```bash
   docker build -t operator-sandbox operator_sandbox/
   ```

3. Register the bridge server.

   ```bash
   claude mcp add operator -s user -- "$(pwd)/.venv/bin/python" "$(pwd)/operator_sandbox/bridge.py"
   ```

To let the loop run unattended, allowlist the `ask_operator` tool.

## Settings

The bridge reads these from the environment and from `.env`. A value in the environment
wins.

| Setting | Meaning | Default |
|---|---|---|
| `OPERATOR_TOKEN` | Token the container uses to reach Claude. | none, so no token is passed |
| `OPERATOR_IMAGE` | Name of the Docker image. | `operator-sandbox` |
| `OPERATOR_TIMEOUT` | Seconds before a call fails. | `300` |

## What the container gets

- The message, on standard input.
- The token, as `CLAUDE_CODE_OAUTH_TOKEN`, when `OPERATOR_TOKEN` is set.
- The operator prompt and the notes, baked into the image.

It runs as a non-root `sandbox` user with a read-only root filesystem. `/tmp` and
`/home/sandbox` are writable tmpfs mounts, the container drops all capabilities and runs
with `no-new-privileges`. It gets no Moodle token and no mounted folders. The only tools
available are `WebSearch` and `WebFetch`, both read-only. The container keeps normal
outbound network access, because `claude` has to reach its API and search the web, and the
bridge does not restrict it.

The operator runs on the `sonnet` model, pinned in `operator_sandbox/entrypoint.sh`. The
image installs a pinned version of Claude Code, set in `operator_sandbox/Dockerfile`.

## Notes

To give the operator your own lecture notes, drop plain-text files into
`operator_sandbox/notes/` and rebuild the image. They are baked into the container and
appended to the operator's prompt. The folder is gitignored, so your notes stay local.

## Prompts

`operator_prompt.txt` tells the operator to answer in one or two short sentences, as
"letter - answer - reason" for a question with options, to never say where the answer came
from, and to search the web when the notes do not hold the answer. The instructions of the
bridge tell the session to send every question, clarification and request for approval to
the operator, not to write them in the chat, and to put only the student's words and the
facts they need into the message, never its own instructions.

Tests keep both texts free of words that would reveal what the other side is.
`tests/test_operator_prompt.py` fails when the operator prompt contains words such as
`moodle`, `claude`, `model` or `docker`. `tests/test_operator_bridge.py` does the same for
the tool description and for the instructions of the bridge.

## Approvals

In [write mode](write-mode.md) the tools that take `confirm` describe a change and wait for
a yes. Here the bridge tells the session to send its requests for approval to the operator,
so that yes can come from the operator, which is a model, and not from you. See
[Security](security.md).
