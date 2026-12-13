# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Write mode, off unless `ENAUCZANIE_ALLOW_WRITE=1` is set, with tools that work like Moodle's buttons for assignment submissions (save, submit, remove), group sign-ups, polls, surveys of type `feedback`, quizzes, attendance self-marking, manual completion and notifications. Tools that hand in, delete, send or free a spot first describe the change and act only with `confirm=true`.
- `next_quiz_page` answers quizzes with sequential navigation one page at a time, with the page number and the time left.

- `get_h5p_attempts` lists the user's own attempts at an H5P exercise with score, date and duration, and with `attempt` returns that attempt's results question by question, each answer next to the correct one.
- `get_calendar` lists calendar events in a time window, soonest first: assignment due dates, quiz opening and closing times and course, group or personal events, for every course or one.
- `get_my_groups` lists the groups the user belongs to, per course, and `get_course_teachers` returns the course contacts with role and e-mail. Moodle PG denies students the list of participants and of all groups of a course, so those are not offered.
- `get_conversations` and `get_conversation_messages` read the user's Moodle messages. They only read: nothing is sent and nothing is marked as read.

### Changed
- `get_token.py` keeps the other lines of `.env`, such as `ENAUCZANIE_ALLOW_WRITE`, when it stores a new token.

## [0.1.0] - 2026-10-25

### Added
- Read-only MCP server for eNauczanie PG with 14 tools for courses, homework, grades, forums, quizzes, H5P exercises and recent changes.
- `get_token.py`, which gets the web service token through the mobile-app login flow and can register the `moodlemobile://` handler on Linux.
- File downloads limited to `pluginfile.php` URLs of the configured instance.
- Docker image on GHCR, plus a wheel and an sdist attached to the release.

[Unreleased]: https://github.com/Zambrzyckii/Enauczanie-mcp/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Zambrzyckii/Enauczanie-mcp/releases/tag/v0.1.0
