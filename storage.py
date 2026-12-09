"""Flat CSV 'database' helpers."""
import csv
import os
from datetime import datetime

REC_FIELDS = ["recruiter_name", "company", "recruiter_email", "role", "job_title", "skills",
              "us_based", "post_url", "job_description", "email_sent_status", "timestamp"]
HIST_FIELDS = ["recruiter_name", "recruiter_email", "role", "post_url", "candidate",
               "email_sent_status", "timestamp", "subject", "message_id", "sent_to", "mode"]


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def save_recruiters(path, new_records):
    rows = read_csv(path)
    existing = {r["recruiter_email"] for r in rows}
    added = 0
    for r in new_records:
        if r["recruiter_email"] in existing:
            continue
        r["email_sent_status"] = "pending"
        r["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rows.append(r)
        added += 1
    write_csv(path, rows, REC_FIELDS)
    return added


def append_history(path, row):
    rows = read_csv(path)
    rows.append(row)
    write_csv(path, rows, HIST_FIELDS)
