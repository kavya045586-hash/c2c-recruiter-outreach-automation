"""Personalised outreach via Gmail SMTP (SSL 465, fallback STARTTLS 587)."""
import os
import smtplib
import ssl
import time
from datetime import datetime
from email.message import EmailMessage
from email.utils import make_msgid
from rich.console import Console
from config import (GMAIL_EMAIL, GMAIL_APP_PASSWORD, CANDIDATE, RESUME_PATH,
                    HISTORY_CSV, RECRUITERS_CSV)
from extractor import extract_skills
from storage import read_csv, write_csv, append_history, REC_FIELDS

console = Console()


def build_hook(job_description):
    skills = extract_skills(job_description, limit=3)
    if not skills:
        return "My background maps well to the requirements you have posted."
    if len(skills) == 1:
        joined = skills[0]
    else:
        joined = ", ".join(skills[:-1]) + f", and {skills[-1]}"
    return f"My hands-on experience with {joined} maps directly to what you are looking for."


def build_email(rec, to_addr):
    c = CANDIDATE
    msg = EmailMessage()
    msg["Subject"] = f"{rec['job_title'] or rec['role']} - {c['name']} (C2C) - {c['availability']} availability"
    msg["From"] = GMAIL_EMAIL
    msg["To"] = to_addr
    msg["Message-ID"] = make_msgid(domain="gmail.com")
    first = (rec.get("recruiter_name") or "there").split()[0]
    body = f"""Hi {first},

I came across your recent LinkedIn post for the {rec['job_title'] or rec['role']} position and wanted to reach out on a Corp-to-Corp basis.

{build_hook(rec.get('job_description', ''))}

Quick details:
- Candidate: {c['name']}
- Experience: {c['experience']}
- Work authorization: {c['work_auth']}
- Availability: {c['availability']}
- Phone: {c['phone']}
- LinkedIn: {c['linkedin']}

My resume is attached. If this role is still open, I would be glad to share more details or set up a quick call.

Best regards,
{c['name']}
"""
    msg.set_content(body)
    if os.path.exists(RESUME_PATH):
        with open(RESUME_PATH, "rb") as f:
            data = f.read()
        fname = f"{c['name'].replace(' ', '_')}_Resume_{int(time.time())}.pdf"
        msg.add_attachment(data, maintype="application", subtype="pdf", filename=fname)
    return msg


def _connect():
    ctx = ssl.create_default_context()
    last = None
    for mode in ("ssl465", "starttls587"):
        try:
            if mode == "ssl465":
                s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx, timeout=30)
            else:
                s = smtplib.SMTP("smtp.gmail.com", 587, timeout=30)
                s.starttls(context=ctx)
            s.login(GMAIL_EMAIL, GMAIL_APP_PASSWORD)
            return s
        except smtplib.SMTPAuthenticationError:
            raise RuntimeError("Gmail rejected the login. Put a 16-letter App Password in .env, not your normal password.")
        except Exception as e:
            last = e
    raise RuntimeError(f"Could not connect to Gmail: {last}")


def send_batch(mode="test", limit=5, dry_run=False):
    """mode='test': every email goes to YOUR OWN Gmail. mode='live': goes to recruiters."""
    recs = [r for r in read_csv(RECRUITERS_CSV) if r.get("email_sent_status") == "pending"]
    sent_before = {(h["recruiter_email"], h["candidate"]) for h in read_csv(HISTORY_CSV)
                   if h.get("mode") == "live" and h.get("email_sent_status") == "sent"}
    todo = [r for r in recs if (r["recruiter_email"], CANDIDATE["name"]) not in sent_before][:limit]
    if not todo:
        console.print("[yellow]No pending recruiters to email.[/yellow]")
        return 0
    console.print(f"[cyan]{len(todo)} email(s) queued - mode={mode}{' (dry run)' if dry_run else ''}[/cyan]")
    smtp = None
    if not dry_run:
        console.print("Connecting to Gmail...")
        smtp = _connect()
        console.print("[green]Gmail service ready[/green]")
    sent = 0
    all_rows = read_csv(RECRUITERS_CSV)
    for r in todo:
        to_addr = GMAIL_EMAIL if mode == "test" else r["recruiter_email"]
        msg = build_email(r, to_addr)
        status = "sent"
        if dry_run:
            console.rule(f"DRY RUN -> would send to {to_addr}")
            console.print(f"[bold]Subject:[/bold] {msg['Subject']}")
            console.print(msg.get_body(("plain",)).get_content())
            status = "dry_run"
        else:
            try:
                smtp.send_message(msg)
                console.print(f"[green]Sent[/green] to {to_addr} (recruiter: {r['recruiter_email']})")
                sent += 1
            except Exception as e:
                status = "failed"
                console.print(f"[red]Failed[/red] {r['recruiter_email']}: {e}")
            time.sleep(3)  # anti-throttle
        if status != "dry_run":
            append_history(HISTORY_CSV, {
                "recruiter_name": r["recruiter_name"], "recruiter_email": r["recruiter_email"],
                "role": r["role"], "post_url": r["post_url"], "candidate": CANDIDATE["name"],
                "email_sent_status": status, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "subject": msg["Subject"], "message_id": msg["Message-ID"], "sent_to": to_addr, "mode": mode,
            })
            if mode == "live":
                for row in all_rows:
                    if row["recruiter_email"] == r["recruiter_email"]:
                        row["email_sent_status"] = status
    if mode == "live":
        write_csv(RECRUITERS_CSV, all_rows, REC_FIELDS)
    if smtp:
        smtp.quit()
    return sent