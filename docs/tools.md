# Tools

These tools are always on and never change anything in Moodle. The tools that do are in
[write mode](write-mode.md).

Start with `list_courses`. It gives the course ids that most other tools take. Module ids
come from `get_course_contents`, assignment ids from `list_assignments` (they differ from
module ids), discussion ids from `get_forum_discussions` and conversation ids from
`get_conversations`.

## Courses

| Tool | What it returns |
|---|---|
| `list_courses` | Your enrolled courses with id, short name, full name and end date. Courses you hid in Moodle are left out unless `include_hidden` is true. |
| `get_course_contents` | One course as a compact tree of sections, modules and files, with dates, completion and access restrictions. Descriptions are cut at 200 characters. |
| `get_module_text` | The full text of one module, which is the description, the body of a page or the instructions of an assignment, with link targets and the module's files. |
| `download_file` | Saves a course file into the download folder and returns its path. Files over 200 MiB are refused. |

## Homework

| Tool | What it returns |
|---|---|
| `list_deadlines` | Assignment due dates and quiz closing times across all courses, soonest first. It looks 1 day back and 14 days ahead unless you say otherwise. |
| `list_assignments` | The assignments of one course with instructions, deadlines and attachments. |
| `get_assignment_status` | Your submission state, submitted files, grade and teacher feedback for one assignment. |

## Grades

| Tool | What it returns |
|---|---|
| `get_grades` | The final grade of every course, or every grade item of one course with weight, range, feedback and grading time. |

## Forums

| Tool | What it returns |
|---|---|
| `get_forum_discussions` | The latest discussions of a course's forums, newest first, each with its first post. Announcements are forums of type `news`. |
| `get_discussion_posts` | All posts of one discussion, oldest first, in full. |

## Quizzes

| Tool | What it returns |
|---|---|
| `list_quizzes` | The quizzes of a course with opening and closing times, time limit, maximum grade and the number of attempts allowed. No number means unlimited. |
| `get_quiz_attempts` | Your attempts at one quiz, finished and in progress, with state, number, date and grade. |
| `get_quiz_review` | A finished attempt question by question, with the chosen answer marked, the mark and the correct answer, when the teacher allows review. The latest attempt unless you pick one. |

## Exercises

| Tool | What it returns |
|---|---|
| `get_h5p_content` | The text of an H5P exercise, such as questions, answers and flashcards. |
| `get_h5p_attempts` | Your own attempts at an H5P exercise with score, date and duration. With `attempt` it also returns the results of that attempt question by question, each answer next to the correct one. |

## What is new

| Tool | What it returns |
|---|---|
| `get_recent_changes` | What changed in your current courses in the last 7 days by default, per module, newest first. That covers new announcements and posts, new or changed files, submissions and grades. |
| `get_notifications` | Your latest Moodle notifications with the unread count, newest first. |

## Calendar

| Tool | What it returns |
|---|---|
| `get_calendar` | Events in a time window, soonest first. They are assignment due dates, quiz opening and closing times and any course, group or personal events, for every course or for one. |

## People

| Tool | What it returns |
|---|---|
| `get_my_groups` | The groups you belong to, per course. |
| `get_course_teachers` | The contacts Moodle lists for a course, with role and e-mail. |

Moodle gives students no list of the other participants, no members of a group and no list
of all groups of a course. Classmates and group members are therefore not available.

## Messages

| Tool | What it returns |
|---|---|
| `get_conversations` | Your Moodle chats (private, group and notes to self), most recent first, with the start of the last message and the unread count. |
| `get_conversation_messages` | The latest messages of one chat, oldest first, with who wrote each. |

Both only read. Nothing is sent and nothing is marked as read.

## Limits

- Long texts are cut at about 20,000 characters and HTML becomes plain text, so a course
  tree or a forum thread fits the model's context.
- Capped lists say how many items they left out in an `omitted` field. The caps are 100
  calendar events, 100 recent changes and 20 course contacts.
- An expired token comes back as Moodle error `invalidtoken` with a hint to run
  `get_token.py`.
