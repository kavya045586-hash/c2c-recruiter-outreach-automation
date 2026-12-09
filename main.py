"""API C2C recruiter outreach pipeline - interactive CLI."""
import sys
from rich.console import Console
from rich.table import Table
from config import ROLES, RECRUITERS_CSV, HISTORY_CSV, GMAIL_EMAIL, GMAIL_APP_PASSWORD
from extractor import process_post
from storage import read_csv, save_recruiters
import linkedin_login
import linkedin_scraper
import gmail_sender

console = Console()
BANNER = "[bold cyan]C2C Recruiter Outreach Automation[/bold cyan]"


def pick_role():
    t = Table(title="Select target role")
    t.add_column("#"); t.add_column("Role"); t.add_column("Search keywords")
    for k, v in ROLES.items():
        t.add_row(k, v["name"], ", ".join(v["queries"]))
    console.print(t)
    choice = input("Role number: ").strip()
    return ROLES.get(choice, ROLES["1"])


def show_table(rows, limit=15):
    t = Table(title=f"Recruiters ({len(rows)})")
    for c in ["recruiter_name", "recruiter_email", "job_title", "skills", "email_sent_status"]:
        t.add_column(c)
    for r in rows[:limit]:
        t.add_row(r["recruiter_name"], r["recruiter_email"], r["job_title"][:30],
                  r["skills"][:35], r.get("email_sent_status", ""))
    console.print(t)


def run_scrape(role_cfg):
    console.print(f"[bold]Role:[/bold] {role_cfg['name']}")
    records, stats = linkedin_scraper.scrape(role_cfg)
    added = save_recruiters(RECRUITERS_CSV, records)
    console.print(f"[green]Scraped {stats.get('scraped', 0)} posts, kept {stats.get('kept', 0)}, saved {added} new -> {RECRUITERS_CSV}[/green]")


def run_demo(role_cfg):
    from demo_data import DEMO_POSTS
    console.print("[yellow]DEMO MODE: using sample posts, no LinkedIn access[/yellow]")
    recs = []
    for i, post in enumerate(DEMO_POSTS, 1):
        rec, why = process_post(post, role_cfg["name"])
        if rec:
            console.print(f"  Post {i}/{len(DEMO_POSTS)} [green]kept[/green] {rec['recruiter_email']} | skills: {rec['skills']} | US-based: True")
            recs.append(rec)
        else:
            console.print(f"  Post {i}/{len(DEMO_POSTS)} skipped ({why})")
    console.print(f"Saved {save_recruiters(RECRUITERS_CSV, recs)} new -> {RECRUITERS_CSV}")


def run_send():
    if not (GMAIL_EMAIL and GMAIL_APP_PASSWORD):
        console.print("[red]Set GMAIL_EMAIL and GMAIL_APP_PASSWORD in .env first.[/red]")
        return
    mode = input("Mode - [t]est (sends to YOUR OWN inbox) or [l]ive (sends to recruiters): ").strip().lower()
    mode = "live" if mode.startswith("l") else "test"
    limit = int(input("Max emails this run [5]: ").strip() or 5)
    if mode == "live":
        console.print("[bold red]LIVE mode will email real recruiters.[/bold red]")
        if input('Type SEND to confirm: ').strip() != "SEND":
            console.print("Cancelled."); return
    try:
        gmail_sender.send_batch(mode=mode, limit=limit)
    except Exception as e:  
        console.print(f"[red]{e}[/red]")


def menu():
    while True:
        console.print(f"\n{BANNER}")
        console.print("1) Setup / test LinkedIn login\n2) Scrape recruiters from LinkedIn\n3) Demo scrape (sample posts)\n"
                      "4) View recruiters\n5) Preview emails (dry run)\n6) Send emails (test or live)\n7) View sent history\n0) Exit")
        c = input("> ").strip()
        if c == "1": linkedin_login.login()
        elif c == "2": run_scrape(pick_role())
        elif c == "3": run_demo(pick_role())
        elif c == "4": show_table(read_csv(RECRUITERS_CSV))
        elif c == "5": gmail_sender.send_batch(mode="test", limit=2, dry_run=True)
        elif c == "6": run_send()
        elif c == "7":
            rows = read_csv(HISTORY_CSV)
            for r in rows[-15:]:
                console.print(f"{r['timestamp']} | {r['mode']} | {r['recruiter_email']} -> {r['sent_to']} | {r['email_sent_status']}")
        elif c == "0": break


if __name__ == "__main__":
    console.print("[bold]python main.py[/bold] - starting automated recruitment pipeline")
    if "--demo" in sys.argv:
        run_demo(ROLES["1"]); gmail_sender.send_batch(mode="test", limit=2, dry_run=True)
    else:
        menu()
