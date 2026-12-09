"""Turns raw post text into structured recruiter records and applies strict filters."""
import re
from config import (NON_USA_INDICATORS, US_STATES, US_CITIES, US_TERMS,
                    BENCH_PHRASES, JD_KEYWORDS)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_BLOCKED_PREFIXES = ("noreply", "no-reply", "donotreply", "support@linkedin")


def extract_emails(text, mailtos=None):
    """mailto: links first, then regex over the text. Returns de-duplicated list."""
    found = []
    for m in (mailtos or []):
        m = m.replace("mailto:", "").split("?")[0].strip().lower()
        if EMAIL_RE.fullmatch(m):
            found.append(m)
    for m in EMAIL_RE.findall(text):
        found.append(m.strip(".").lower())
    out = []
    for e in found:
        if e.startswith(_BLOCKED_PREFIXES) or e.endswith((".png", ".jpg", ".gif")):
            continue
        if e not in out:
            out.append(e)
    return out


def is_usa_job(text):
    low = text.lower()
    if any(re.search(rf"\b{re.escape(w)}\b", low) for w in NON_USA_INDICATORS):
        return False
    if re.search(r"\b[A-Z][a-zA-Z .]+,\s*(%s)\b" % "|".join(US_STATES), text):
        return True
    if any(c in low for c in US_CITIES):
        return True
    return any(re.search(rf"\b{re.escape(t)}\b", low) for t in US_TERMS)


def is_bench_post(text):
    low = text.lower()
    return any(p in low for p in BENCH_PHRASES)


def extract_skills(text, limit=8):
    low = text.lower()
    skills = [k for k in JD_KEYWORDS if re.search(rf"(?<![A-Za-z]){re.escape(k.lower())}(?![A-Za-z])", low)]
    return skills[:limit]


def guess_job_title(text, fallback):
    for line in text.splitlines():
        l = line.strip()
        if re.search(r"(role|position|title|hiring|looking for)\s*[:\-]", l, re.I):
            return re.split(r"[:\-]", l, 1)[1].strip()[:80] or fallback
    return fallback


def guess_company(text):
    m = re.search(r"(?:client|company)\s*[:\-]\s*([^\n]{2,50})", text, re.I)
    return m.group(1).strip() if m else ""


def process_post(post, role):
    """post = {text, url, name, mailtos}. Returns (record|None, reason)."""
    text = post.get("text", "")
    emails = extract_emails(text, post.get("mailtos"))
    if not emails:
        return None, "no email"
    if is_bench_post(text):
        return None, "bench/marketing post"
    if not is_usa_job(text):
        return None, "not US-based"
    return {
        "recruiter_name": post.get("name") or "Hiring Manager",
        "company": guess_company(text),
        "recruiter_email": emails[0],
        "role": role,
        "job_title": guess_job_title(text, role),
        "skills": ", ".join(extract_skills(text)),
        "us_based": True,
        "post_url": post.get("url", ""),
        "job_description": " ".join(text.split())[:2000],
    }, "ok"
