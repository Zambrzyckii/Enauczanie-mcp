# How it works

The server is a Python process that Claude Code starts and talks to over stdio. It turns the
answers of Moodle's web service into compact text that fits the model's context. The
optional operator sandbox is a second, separate server next to it.

## Overview

```mermaid
flowchart TB
    you(["You"]) <-->|"chat"| cc["Claude Code"]

    subgraph mcp ["enauczanie MCP server"]
        read["Read tools<br/>server.py"]
        write["Write tools<br/>writing.py<br/>only with ENAUCZANIE_ALLOW_WRITE=1"]
    end

    subgraph sandbox ["Operator sandbox, optional"]
        bridge["Bridge<br/>ask_operator"]
        container["Docker container<br/>claude -p on sonnet<br/>no tools, no mounts,<br/>no Moodle token"]
        bridge <-->|"docker run -i"| container
    end

    cc <-->|"stdio"| mcp
    cc <-->|"stdio"| bridge
    mcp -->|"HTTPS, web service token"| moodle[("eNauczanie PG<br/>Moodle web service")]
    container -.->|"HTTPS"| api["Claude API"]
```

Solid lines show the path of a request, from you through Claude Code to Moodle or to the
container. The dotted line is the container's own connection to its API. Only the
enauczanie server uses the Moodle token. Both servers read their settings from the
environment and from `.env`. See [Setup](setup.md#settings) and
[Operator sandbox](operator-sandbox.md#settings).

## What happens on a call

1. Claude Code starts `python -m enauczanie_mcp` as a child process. `__main__.py` loads
   the settings and registers the write tools only when write mode is on.
2. A tool makes one or more calls to Moodle's REST web service
   (`/webservice/rest/server.php`). Independent calls run concurrently.
3. The module for that group of tools shapes the answer, turns HTML into plain text and
   cuts long texts and lists, so a course tree or a forum thread fits the model's context.
4. Write tools first upload files through `/webservice/upload.php` into your private draft
   area, then call the same functions the Moodle mobile app uses for each button.

Attendance is a plugin whose pages the app gets as ready HTML through
`tool_mobile_get_content`, so `mark_attendance` reads the sessions and statuses from that
HTML. Quizzes are answered the way the attempt page's form sends them, so
`submit_quiz_survey` reads the question fields from the HTML of each question and sends
them back with the answers. Under sequential navigation Moodle shows the questions of the
current page only, so `next_quiz_page` saves that page and moves the attempt to the next
one with `mod_quiz_view_attempt`.

The operator sandbox has its own flow, shown in [Operator sandbox](operator-sandbox.md).

## Source layout

| Path | Role |
|---|---|
| `enauczanie_mcp/__main__.py` | starts the server and registers the write tools in write mode |
| `enauczanie_mcp/server.py` | read tools and the instructions sent to the model |
| `enauczanie_mcp/writing.py` | write tools, registered only in write mode |
| `enauczanie_mcp/moodle_client.py` | REST calls, concurrent calls, draft uploads and checked file downloads |
| `enauczanie_mcp/config.py` | reads `MOODLE_URL`, `MOODLE_TOKEN`, `ENAUCZANIE_DOWNLOAD_DIR` and `ENAUCZANIE_ALLOW_WRITE` from the environment and `.env` |
| `enauczanie_mcp/formatting.py` | HTML to text, plain text to HTML, the course tree and size limits |
| `enauczanie_mcp/assignments.py`, `attendance.py`, `calendar_events.py`, `forums.py`, `grades.py`, `messages.py`, `people.py`, `quizzes.py`, `surveys.py`, `updates.py` | shape Moodle's answers for each group of tools |
| `enauczanie_mcp/h5p.py` | reads the text out of a downloaded H5P package and shapes H5P attempts |
| `get_token.py` | gets the token through the mobile-app login flow |
| `operator_sandbox/` | the optional [operator sandbox](operator-sandbox.md) with its bridge, Dockerfile, prompt and notes |
| `tests/fake_moodle.py`, `tests/test_sequential_quiz.py` | an in-memory Moodle web service for the quiz write tools and the tests that use it |
| `tests/fixtures/`, `tests/test_question_form.py` | question HTML recorded from a quiz attempt on the Moodle 5.3 sandbox and the parser tests that read it |
| `tests/test_operator_bridge.py`, `tests/test_operator_prompt.py` | the bridge command and errors, and the wording of the operator texts |

## Tests

The tests cover the quiz write tools and the operator sandbox. The read tools have no
automated tests, so [CONTRIBUTING.md](../CONTRIBUTING.md) asks you to call every tool you
changed on a real course.

`tests/test_sequential_quiz.py` runs `get_quiz_survey`, `next_quiz_page` and
`submit_quiz_survey` against a fake Moodle that keeps Moodle's rules for sequential
navigation, so it checks how the tools call Moodle, not Moodle itself.
`tests/test_question_form.py` reads the answer fields out of HTML that a real Moodle sent.
The operator tests replace `subprocess.run`, so they need no Docker. Run all of them with
the command below.

```bash
.venv/bin/python -m unittest
```
