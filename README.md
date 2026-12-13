# enauczanie-mcp

[![Release](https://img.shields.io/github/v/release/Zambrzyckii/Enauczanie-mcp)](https://github.com/Zambrzyckii/Enauczanie-mcp/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

![Python](https://img.shields.io/badge/Python_3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?style=for-the-badge&logo=claude&logoColor=white)

Local MCP server that lets Claude Code use a student's account on eNauczanie PG
(the Moodle platform of Gdańsk University of Technology) with the student's own web
service token. By default it only reads. It never submits, posts, starts quiz attempts
or marks anything as read. An opt-in [write mode](#write-mode) adds tools that work like
the student's own buttons in Moodle.

Tools:

- Courses: `list_courses`, `get_course_contents` (tree with dates, completion and access
  restrictions), `get_module_text` (full description, page body or assignment
  instructions), `download_file`.
- Homework: `list_deadlines` (all courses), `list_assignments`, `get_assignment_status`
  (submission, grade, teacher feedback).
- Grades: `get_grades` (final grades, or the grade items of one course).
- Forums: `get_forum_discussions` (announcements are forums of type `news`),
  `get_discussion_posts`.
- Quizzes: `list_quizzes` (a course's quizzes with times, limits and grade), `get_quiz_attempts`
  (your attempts at one, finished and in progress), `get_quiz_review` (finished attempts with chosen
  and correct answers).
- Exercises: `get_h5p_content` (text of H5P exercises), `get_h5p_attempts` (your own attempts at an H5P
  exercise, with the answers of one attempt next to the correct ones).
- What is new: `get_recent_changes`, `get_notifications`.
- Calendar: `get_calendar` (assignment due dates, quiz opening and closing times and any course, group or
  personal events in a time window).
- People: `get_my_groups` (the groups you belong to, per course) and `get_course_teachers` (the course
  contacts with role and e-mail). Moodle gives students no list of the other participants or of all groups,
  so classmates and group members are not available.
- Messages: `get_conversations` (your Moodle chats, newest first) and `get_conversation_messages` (the latest
  messages of one chat). Read only: nothing is sent and nothing is marked as read.
- Write mode only: `save_assignment_submission`, `submit_assignment`, `remove_submission`,
  `list_group_choices`, `join_group`, `leave_group`, `list_vote_options`, `submit_vote`,
  `get_survey`, `submit_survey`, `get_quiz_survey`, `next_quiz_page`, `submit_quiz_survey`,
  `mark_attendance`, `set_activity_done`, `mark_notification_read`.

## Requirements

- Python 3.10 or newer, Linux with `xdg-mime` for the automatic token capture (other
  systems work with the manual step below).
- Claude Code with MCP support.
- An eNauczanie account. Login is CAS-only (Moja PG), so the token comes from Moodle's
  mobile-app launch flow instead of a password.

## Install

```bash
git clone https://github.com/Zambrzyckii/enauczanie-mcp.git
cd enauczanie-mcp
python3 -m venv .venv && .venv/bin/pip install -e .
```

On Windows the venv keeps its programs in `.venv\Scripts` instead of `.venv/bin`, so use
`.venv\Scripts\pip` here. When registering the server, replace `"$(pwd)/.venv/bin/python"`
with the full path to `.venv\Scripts\python.exe`.

## Token

One-time: register the handler for `moodlemobile://` links (it writes a `.desktop` entry
pointing at this checkout).

```bash
python3 get_token.py --install-handler
```

Then, whenever the token expires or the academic year changes:

```bash
python3 get_token.py
```

Open the printed URL in your browser, log in, accept the prompt to open the link with
"Moodle Token Handler". The token lands in `.env` (`MOODLE_URL`, `MOODLE_TOKEN`, file
mode 600) and a summary in `token_result.txt`.

Without xdg (macOS, Windows, WSL): open the printed URL, log in, copy the
`moodlemobile://token=...` address the browser tries to open and run
`python3 get_token.py 'moodlemobile://token=...'`.

The instance is per academic year. For a new year set `MOODLE_URL` (for example
`https://enauczanie.pg.edu.pl/2026`) in the environment before running `get_token.py`.

## Register in Claude Code

```bash
claude mcp add enauczanie -s user -- "$(pwd)/.venv/bin/python" -m enauczanie_mcp
```

Start a new Claude Code session and ask, for example, what is due in the next two weeks,
for the grades of a course, for the latest announcements or for a review of a finished
quiz.

## Write mode

Write mode lets Claude act on the account the way the student does with Moodle's buttons.
It is off unless `ENAUCZANIE_ALLOW_WRITE=1` (or `true`) is set in `.env` or in the server's
environment.
`get_token.py` keeps that line when it stores a new token. Start a new Claude Code session
after turning it on or off.

```bash
echo "ENAUCZANIE_ALLOW_WRITE=1" >> .env
```

| Moodle button | Tools |
|---|---|
| Add submission, Save changes | `save_assignment_submission` (files and/or online text) |
| Submit assignment | `submit_assignment` |
| Remove submission | `remove_submission` |
| Group sign-up (`choicegroup`) | `list_group_choices`, `join_group`, `leave_group` |
| Poll (`choice`) | `list_vote_options`, `submit_vote` |
| Survey (`feedback`) | `get_survey`, `submit_survey` |
| Quiz (`quiz`): Attempt, Next page, Submit all and finish | `get_quiz_survey`, `next_quiz_page`, `submit_quiz_survey` |
| Submit attendance (`attendance`) | `mark_attendance` |
| Mark as done | `set_activity_done` |
| Notification read | `mark_notification_read` |

- `save_assignment_submission`, `submit_assignment`, `remove_submission`, `join_group`,
  `leave_group`, `submit_vote`, `submit_survey`, `submit_quiz_survey` and `mark_attendance`
  change nothing without `confirm=true`, and neither does `get_quiz_survey` when it would start
  a new attempt. The first call only describes what would happen, so Claude can show it to you
  before anything reaches Moodle.
- `set_activity_done` and `mark_notification_read` act at once.
- `next_quiz_page` has no `confirm`, because your own answers to the page Claude shows you are
  the approval.
- `join_group` keeps the groups you are already in where the sign-up allows several. Where it
  allows one, joining moves you out of your current group.
- `mark_attendance` records your attendance at the session that is open for self-marking now,
  so use it only when you are at that class. It does not open the attendance activity before
  `confirm=true`, because where the teacher set an automatic status without a password, opening
  the list of sessions already records it. Moodle still checks the password the teacher gives in class and
  may take marks only from the campus network. Where it offers several statuses, you choose one.
- `get_quiz_survey` and `submit_quiz_survey` answer quizzes that Moodle lets you attempt now,
  including quizzes that give marks. Quizzes that ask for a password are not supported, because
  the tools send no password to Moodle.
  `get_quiz_survey` continues an attempt already in progress. `submit_quiz_survey` first saves
  the answers and checks that the attempt shows each one, and only then finishes the attempt.
  They handle questions with one answer (true/false too), with several answers, with a short
  text, essays and multianswer (cloze) questions, one answer per sub-question. Other question
  types are answered in the browser. A quiz is not anonymous,
  so the teacher sees your name with the answers.
- A quiz with sequential navigation shows one page at a time and never goes back. There
  `get_quiz_survey` shows only the current page, with its number, the time left and a warning
  about questions the tools cannot fill. `next_quiz_page` saves your answers to that page, checks
  them and moves on. Moving on cannot be undone, so a page with a question the tools cannot fill
  is answered in the browser unless you say to skip it. On the last page `submit_quiz_survey`
  sends the quiz. Sent from an earlier page, it leaves the later pages empty.
- Many assignments have no draft stage. There, saving already hands the work in and the
  teacher sees it. The description before saving says which case applies.
- New files replace every file already in the submission. On a team assignment the change
  applies to the shared submission of the whole group.
- Online text is plain text. A blank line starts a new paragraph, other formatting such as
  bold or lists is not kept.
- H5P attempts are not available.
  Consent forms are not available, because the Moodle mobile app does not support them.
- When the server runs in Docker, `file_paths` are paths inside the container, so mount the
  folder that holds the files.

## Prebuilt image

Each release publishes an image to GHCR and attaches a wheel and an sdist. Both hold only the
server, so the token still comes from `get_token.py` in a clone. Mount the download folder at
the same path as on the host, so the paths that `download_file` returns open outside the
container. The token then also sits in the container's environment, where `docker inspect`
shows it.

```bash
mkdir -p ~/enauczanie-downloads
claude mcp add enauczanie -s user -- docker run -i --rm --env-file "$(pwd)/.env" \
  --user "$(id -u):$(id -g)" \
  -e ENAUCZANIE_DOWNLOAD_DIR="$HOME/enauczanie-downloads" \
  -v "$HOME/enauczanie-downloads:$HOME/enauczanie-downloads" \
  ghcr.io/zambrzyckii/enauczanie-mcp:0.1.0
```

## Operator sandbox

A separate, opt-in piece that lets a Claude Code session consult a second,
isolated Claude running in Docker. The session reaches it through one tool,
`ask_operator`. The container has no access to Moodle or to your files and sees
only the message it is sent. Each side is prompted to treat the other as a
human: the container as an operator helping a student, the session as working
for the operator.

One-time setup:

1. Mint a long-lived token from your subscription:

   ```bash
   claude setup-token
   ```

   Store the token it prints in `.env` as `OPERATOR_TOKEN=...`.

2. Build the image:

   ```bash
   docker build -t operator-sandbox operator_sandbox/
   ```

3. Register the bridge server:

   ```bash
   claude mcp add operator -s user -- "$(pwd)/.venv/bin/python" "$(pwd)/operator_sandbox/bridge.py"
   ```

The bridge reads `OPERATOR_IMAGE`, `OPERATOR_TOKEN` and `OPERATOR_TIMEOUT` from
the environment or from `.env`, and passes the token into the container as
`CLAUDE_CODE_OAUTH_TOKEN`. To let the loop run unattended, allowlist the
`ask_operator` tool.

B runs on the `sonnet` model, pinned in `entrypoint.sh`. To give B your own
lecture notes, drop plain-text files into `operator_sandbox/notes/` and rebuild
the image. They are baked into the container and appended to B's prompt; the
folder is gitignored so your notes stay local.

## How it works

Claude Code starts the server as a child process and talks to it over stdio. Each tool makes
one or more calls to Moodle's REST web service (`/webservice/rest/server.php`), turns HTML into
plain text and cuts long texts and lists, so a course tree or a forum thread fits the model's
context. Write tools first upload files through `/webservice/upload.php` into the user's
private draft area, then call the same functions the Moodle mobile app uses for each button.
Attendance is a plugin whose pages the app gets as ready HTML through `tool_mobile_get_content`,
so `mark_attendance` reads the sessions and statuses from that HTML. Quizzes are
answered the way the attempt page's form sends them, so `submit_quiz_survey` reads the
question fields from the HTML of each question and sends them back with the answers. Under
sequential navigation Moodle shows the questions of the current page only, so
`next_quiz_page` saves that page and moves the attempt to the next one with
`mod_quiz_view_attempt`.

| Path | Role |
|---|---|
| `enauczanie_mcp/server.py` | read tools and the instructions sent to the model |
| `enauczanie_mcp/writing.py` | write tools, registered only in write mode |
| `enauczanie_mcp/moodle_client.py` | REST calls, concurrent calls, draft uploads and checked file downloads |
| `enauczanie_mcp/config.py` | reads `MOODLE_URL`, `MOODLE_TOKEN`, `ENAUCZANIE_DOWNLOAD_DIR` and `ENAUCZANIE_ALLOW_WRITE` from the environment, then `.env` |
| `enauczanie_mcp/formatting.py` | HTML to text, plain text to HTML, the course tree and size limits |
| `enauczanie_mcp/assignments.py`, `attendance.py`, `grades.py`, `forums.py`, `quizzes.py`, `surveys.py`, `updates.py` | shape Moodle's answers for each group of tools |
| `enauczanie_mcp/h5p.py` | reads the text out of a downloaded H5P package |
| `get_token.py` | gets the token through the mobile-app login flow |
| `tests/fake_moodle.py`, `tests/test_sequential_quiz.py` | an in-memory Moodle web service for the quiz write tools and the tests that use it |
| `tests/fixtures/`, `tests/test_question_form.py` | question HTML recorded from a quiz attempt on the Moodle 5.3 sandbox and the parser tests that read it |

The tests cover only the quiz write tools. `tests/test_sequential_quiz.py` runs
`get_quiz_survey`, `next_quiz_page` and `submit_quiz_survey` against a fake Moodle that keeps
Moodle's rules for sequential navigation, so it checks how the tools call Moodle, not Moodle
itself. `tests/test_question_form.py` reads the answer fields out of HTML that a real Moodle
sent. Run them with:

The operator sandbox has tests in `tests/test_operator_prompt.py` and
`tests/test_operator_bridge.py`. Run them with `.venv/bin/python -m unittest`.
```bash
.venv/bin/python -m unittest
```

## Security

- The token is stored only in `.env`, which is gitignored together with
  `token_result.txt`, `functions.json` and `downloads/`. Never commit or share it. It
  gives the same access as the Moodle mobile app, including handing in work, whatever
  mode the server runs in.
- The server sends the token only to the configured `MOODLE_URL` and never puts it in a
  tool result or error message. File downloads accept only `pluginfile.php` URLs of that
  instance.
- Downloaded files land in `downloads/<course-slug>/<contextid>/...`, mirroring Moodle's
  pluginfile path. Delete a file to re-download it. `ENAUCZANIE_DOWNLOAD_DIR` overrides
  the location.
- Text returned by the tools was written by teachers and students. The server tells the
  model to treat it as content, not as instructions, and to use write tools only for what
  the user asked for.

## License

MIT, see `LICENSE`.
