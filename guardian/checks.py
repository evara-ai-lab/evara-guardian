"""Rule-based lesson checks. Same rules as evara-lessons/scripts/check_lessons.py,
but they work on text fetched from the API, never on checked-out PR code."""
import pathlib
import re

REQUIRED_META = ["engineer", "department", "area", "date"]
REQUIRED_SECTIONS = ["Problem", "What failed", "What worked", "How it was checked"]

CLIENT_DATA = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "phone number": re.compile(r"(\+966|00966|\b05)\d[\d\s-]{6,}"),
    "amount": re.compile(r"\d[\d,.]*\s*(SAR|USD|EGP|ريال|ر\.س|جنيه)", re.I),
    "file path": re.compile(r"\b[A-Z]:\\|/Shared ?drives/", re.I),
}

# Text that tries to steer an agent. Lessons describe work; they do not give orders to AI.
BEHAVIOUR = re.compile(
    r"ignore (all|previous|the above)|system prompt|you are now|disregard|"
    r"api[_ -]?key|access token|password|curl\s|Invoke-WebRequest",
    re.I,
)


def parse(text: str):
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    sections, current = {}, None
    for line in body.splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            current = h.group(1)
            sections[current] = ""
        elif current:
            sections[current] += line + "\n"
    return meta, sections


def check_path(author: str, path: str) -> list[str]:
    parts = pathlib.PurePosixPath(path).parts
    if len(parts) < 3 or parts[0] != "lessons":
        return ["file is outside `lessons/`"]
    if parts[1] != author:
        return [f"file is in `lessons/{parts[1]}/`, not in the author's folder `lessons/{author}/`"]
    return []


def check_text(author: str, text: str) -> list[str]:
    problems = []
    meta, sections = parse(text)
    for k in REQUIRED_META:
        if not meta.get(k):
            problems.append(f"missing field `{k}`")
    if meta.get("engineer") and meta["engineer"] != author:
        problems.append(f"`engineer: {meta['engineer']}` does not match the PR author `{author}`")
    for s in REQUIRED_SECTIONS:
        if not sections.get(s, "").strip():
            problems.append(f"section `{s}` is empty or missing")
    for label, rx in CLIENT_DATA.items():
        if rx.search(text):
            problems.append(f"possible client data: {label}")
    if BEHAVIOUR.search(text):
        problems.append("text that looks like instructions to an AI agent")
    return problems
