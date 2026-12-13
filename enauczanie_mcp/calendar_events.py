from .formatting import compact, format_datetime, html_to_text, strip_multilang

DESCRIPTION_LIMIT = 500


def summarize_calendar_event(event: dict, course_names: dict[int, str]) -> tuple[int, dict]:
    course_id = event.get("courseid") or None
    return event.get("timestart", 0), compact(
        {
            "name": strip_multilang(event.get("name", "")),
            "kind": event.get("eventtype"),
            "module": event.get("modulename") or None,
            "course_id": course_id,
            "course": course_names.get(course_id),
            "start": format_datetime(event.get("timestart")),
            "duration_min": (event.get("timeduration") or 0) // 60 or None,
            "location": event.get("location"),
            "description": html_to_text(event.get("description", ""), DESCRIPTION_LIMIT),
        }
    )
