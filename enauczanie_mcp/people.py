from .formatting import compact, strip_multilang


def summarize_group(group: dict) -> dict:
    return {"group_id": group["id"], "name": strip_multilang(group["name"])}


def summarize_teacher(contact: dict, profile: dict) -> dict:
    roles = [r.get("name") or r.get("shortname") for r in profile.get("roles") or []]
    return compact(
        {
            "user_id": contact["id"],
            "name": contact["fullname"],
            "role": ", ".join(r for r in roles if r),
            "email": profile.get("email"),
        }
    )
