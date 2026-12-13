# Write mode

Write mode lets Claude act on your account the way you do with Moodle's buttons. It is off
by default. Without it the write tools are not registered, so Claude cannot call them.

## Turn it on

Set `ENAUCZANIE_ALLOW_WRITE=1` (or `true`) in `.env` or in the server's environment, then
start a new Claude Code session. The server reads the setting when it starts.
`get_token.py` keeps that line when it stores a new token.

```bash
echo "ENAUCZANIE_ALLOW_WRITE=1" >> .env
```

## Tools

| Moodle button | Tools |
|---|---|
| Add submission, Save changes | `save_assignment_submission` (files and/or online text) |
| Submit assignment | `submit_assignment` |
| Remove submission | `remove_submission` |
| Group sign-up (`choicegroup`) | `list_group_choices`, `join_group`, `leave_group` |
| Poll (`choice`) | `list_vote_options`, `submit_vote` |
| Survey (`feedback`) | `get_survey`, `submit_survey` |
| Quiz (`quiz`) buttons Attempt, Next page and Submit all and finish | `get_quiz_survey`, `next_quiz_page`, `submit_quiz_survey` |
| Submit attendance (`attendance`) | `mark_attendance` |
| Mark as done | `set_activity_done` |
| Notification read | `mark_notification_read` |

`list_group_choices`, `list_vote_options` and `get_survey` only read. They are registered in
write mode together with the tools they feed.

## Confirmation

`save_assignment_submission`, `submit_assignment`, `remove_submission`, `join_group`,
`leave_group`, `submit_vote`, `submit_survey`, `submit_quiz_survey` and `mark_attendance`
change nothing without `confirm=true`, and neither does `get_quiz_survey` when it would
start a new attempt. The first call only describes what would happen, so Claude can show it
to you before anything reaches Moodle. The server tells Claude to repeat the call with
`confirm=true` only after your explicit yes. See [Security](security.md) for what that gate
can and cannot guarantee.

- `set_activity_done` and `mark_notification_read` act at once.
- `next_quiz_page` has no `confirm`, because your own answers to the page Claude shows you
  are the approval.

## Assignments

- Many assignments have no draft stage. There, saving already hands the work in and the
  teacher sees it. The description before saving says which case applies.
- New files replace every file already in the submission. On a team assignment the change
  applies to the shared submission of the whole group.
- Online text is plain text. A blank line starts a new paragraph, other formatting such as
  bold or lists is not kept.
- When the server runs in Docker, `file_paths` are paths inside the container, so mount the
  folder that holds the files.

## Groups and attendance

- `join_group` keeps the groups you are already in where the sign-up allows several. Where
  it allows one, joining moves you out of your current group.
- `mark_attendance` records your attendance at the session that is open for self-marking
  now, so use it only when you are at that class. It does not open the attendance activity
  before `confirm=true`, because where the teacher set an automatic status without a
  password, opening the list of sessions already records it. Moodle still checks the
  password the teacher gives in class and may take marks only from the campus network.
  Where it offers several statuses, you choose one.

## Quizzes

- `get_quiz_survey` and `submit_quiz_survey` answer quizzes that Moodle lets you attempt
  now, including quizzes that give marks. Quizzes that ask for a password are not
  supported, because `get_quiz_survey` has no password parameter.
- `get_quiz_survey` continues an attempt already in progress. `submit_quiz_survey` first
  saves the answers and checks that Moodle took each one, and only then finishes the
  attempt.
- They handle questions with one answer (true/false too), with several answers, with a
  short text, essays and multianswer (cloze) questions, one answer per sub-question. Other
  question types are answered in the browser.
- A quiz is not anonymous, so the teacher sees your name with the answers.
- A quiz with sequential navigation shows one page at a time and never goes back. There
  `get_quiz_survey` shows only the current page, with its number, the time left and a
  warning about questions the tools cannot fill. `next_quiz_page` saves your answers to
  that page, checks them and moves on. Moving on cannot be undone, so a page with a
  question the tools cannot fill is answered in the browser unless you say to skip it. On
  the last page `submit_quiz_survey` sends the quiz. Sent from an earlier page, it leaves
  the later pages empty.

## Not supported

- Taking H5P exercises. The read tools can show an exercise and your earlier attempts, see
  [Tools](tools.md#exercises).
- Consent forms, because the Moodle mobile app does not support them.
