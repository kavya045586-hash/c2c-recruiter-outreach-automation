"""Attaches to a Chrome you started yourself and saves its LinkedIn session."""
import time
from playwright.sync_api import sync_playwright
from rich.console import Console
from config import SESSION_FILE

console = Console()


def login():
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
        except Exception:
            console.print("[red]Could not connect to Chrome on port 9222.[/red]")
            console.print("Start Chrome with:\n"
                          '& "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" '
                          '--remote-debugging-port=9222 --user-data-dir="C:\\chrome-c2c"')
            return False
        ctx = browser.contexts[0]
        page = ctx.new_page()
        for attempt in range(3):
            try:
                page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=60000)
                break
            except Exception as e:
                console.print(f"[yellow]Network error ({attempt + 1}/3): {str(e).splitlines()[0]}[/yellow]")
                time.sleep(4)
        time.sleep(4)
        if any(x in page.url for x in ("login", "authwall", "checkpoint", "signup")):
            console.print("[red]Not logged in yet. Log in to LinkedIn in that Chrome window, then choose 1 again.[/red]")
            page.close()
            return False
        ctx.storage_state(path=SESSION_FILE)
        console.print(f"[green]Login OK. Session saved to {SESSION_FILE}[/green]")
        page.close()
        return True