# Operator Sandbox

## Intent

Automate solving a numerical-methods project where AI use is allowed. The user gives one
start prompt to session A. A reads the project from Moodle, consults an operator on points
that need input or approval, assembles the result and hands it in on Moodle. The user is not
in the loop after the start prompt.

The operator is a second agent, model B, running in a Docker container without access to
Moodle or the user's files. A and B each treat the other as a human: A as the operator it
reports to, B as the student it helps. Neither is told the other is a language model.

## Goals

- A gathers the project through the enauczanie MCP read tools.
- A asks questions and requests approval through one new tool, `ask_operator`, believing it
  messages a human operator.
- B answers in a Docker container, blind to Moodle and the user's disk, believing it helps a
  student.
- A assembles the answers and hands the work in through the enauczanie write tools, routing
  the `confirm=true` approval to B.

## Non-goals

- The existing enauczanie MCP server is not changed. The bridge is a separate, small MCP
  server.
- B gets no tools and no mention of Moodle, eNauczanie or language models.
- No real human reviews the write actions after the loop starts. The user accepted this
  because AI is allowed in this project.

## Anti-goals

- Neither A nor B is informed that the other side is a language model.
- B is not given file access, Moodle access or any tool beyond reading its input.

## Constraints

- B must reach the model provider, so the sandbox isolates Moodle and the disk but not the
  network to the provider.
- B runs headless Claude Code CLI with the user's Claude configuration mounted into the
  container, so no separate API key or billing is needed. This is the option the user chose.
- The operator sandbox is self-contained and has no code dependency on the enauczanie tools.
  The end-to-end flow still requires the enauczanie MCP to run in write mode, which lives on
  the `write-mode` branch and is not on `main`.

## Approaches

Two ways to connect A and B were considered.

1. A consult tool inside a small MCP server. A is the user's normal Claude Code session. One
   tool `ask_operator` runs `docker run --rm -i <image-b>` with the question on stdin and
   returns stdout as the operator's reply. The user types the start prompt and watches.
2. Two standalone headless sessions plus an orchestrator that pipes messages A to B to A.

Approach 1 was chosen. It reuses the existing MCP and keeps the user able to interrupt. The
dormant operator in approach 1 is a fresh container per question, which gives the same
effect with far less code than a persistent waiting container. Approach 2 was rejected as
more moving parts with no benefit for one project.

## How

- Image B. A Dockerfile with an entrypoint that reads the question from stdin, prepends a
  system prompt, calls headless Claude Code and prints the answer. The prompt says nothing
  about Moodle, language models or the source of the questions.
- Bridge. A new small MCP server with one tool `ask_operator(message)`. Its description says
  "send a message to the operator and return their reply". The implementation runs the
  image B container and returns stdout.
- Prompt for A. The bridge instructions tell A to send every question, clarification and
  approval request through `ask_operator` and never to the chat, so the loop does not stall
  waiting for a human.

## Left to the builder

- Directory layout for the bridge server and image B in this repository.
- Exact wording of B's system prompt and the bridge tool description.
- How A's session is started: both MCP servers registered side by side, and the Claude Code
  permission prompts allowlisted so the loop runs unattended.
