"""Playwright scraper: LinkedIn content search, last 24h, US geo-filter."""
import os
import random
import time
from urllib.parse import urlencode, quote
from playwright.sync_api import sync_playwright
from rich.console import Console
from config import EXCLUDE_TERMS, US_GEO_URN, SESSION_FILE
from extractor import process_post

console = Console()

# Finds each post card WITHOUT relying on LinkedIn's class names:
# locate every "Comment" button, then climb to the largest ancestor that holds exactly one.
JS_COLLECT = r"""
() => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim().toLowerCase();
  const isBtn = (b, re) => re.test(norm(b.getAttribute('aria-label'))) || re.test(norm(b.innerText));
  const countIn = (el, re) => Array.from(el.querySelectorAll('button')).filter(b => isBtn(b, re)).length;
  const getCards = (re) => {
    const cards = [];
    for (const b of document.querySelectorAll('button')) {
      if (!isBtn(b, re)) continue;
      let el = b, card = null;
      while (el.parentElement && el.parentElement !== document.body) {
        const p = el.parentElement;
        if (p.tagName === 'MAIN' || countIn(p, re) > 1) break;
        el = p; card = p;
      }
      if (card && !cards.includes(card)) cards.push(card);
    }
    return cards;
  };
  let cards = getCards(/^comment$/);
  if (!cards.length) cards = getCards(/^repost$/);
  if (!cards.length) cards = getCards(/^like$|^react like$/);

  const out = [], seen = new Set();
  for (const n of cards) {
    const text = (n.innerText || '').trim();
    if (text.length < 40) continue;
    const key = text.slice(0, 200);
    if (seen.has(key)) continue;
    seen.add(key);
    let urn = '';
    for (const el of [n, ...n.querySelectorAll('[data-urn],[data-id]')]) {
      const v = el.getAttribute('data-urn') || el.getAttribute('data-id') || '';
      if (/urn:li:(activity|share|ugcPost)/.test(v)) { urn = v; break; }
    }
    const link = n.querySelector('a[href*="/feed/update/"], a[href*="/posts/"]');
    const href = link ? link.href.split('?')[0] : '';
    const prof = n.querySelector('a[href*="/in/"]');
    const name = prof ? (prof.innerText || '').split('\n')[0].trim() : '';
    const mailtos = Array.from(n.querySelectorAll('a[href^="mailto:"]')).map(a => a.getAttribute('href'));
    out.push({text, urn, href, name, mailtos});
  }
  if (!out.length) {   // last resort: split the page text on LinkedIn's hidden post markers
    document.body.innerText.split(/Feed post number \d+/i).slice(1).forEach(t => {
      t = t.trim();
      if (t.length > 40) out.push({text: t, urn: '', href: '', name: '', mailtos: []});
    });
  }
  return out;
}
"""

JS_EXPAND = r"""
() => {
  document.querySelectorAll('button, span[role="button"]').forEach(b => {
    const t = (b.innerText || '').trim().toLowerCase();
    if (t === '…more' || t === '...more' || t === 'see more' || t === '… more' || t === '... more') {
      try { b.click(); } catch (e) {}
    }
  });
}
"""


def build_search_url(query):
    excl = " ".join(f"NOT {t}" for t in EXCLUDE_TERMS)
    params = {
        "keywords": f"{query} {excl}",
        "datePosted": '"past-24h"',
        "sortBy": '"date_posted"',
        "geoUrn": f'["{US_GEO_URN}"]',
        "origin": "FACETED_SEARCH",
    }
    return "https://www.linkedin.com/search/results/content/?" + urlencode(params, quote_via=quote)


def scrape(role_cfg, scrolls=6, headless=None):
    """Returns (records, stats). Requires session.json from linkedin_login."""
    if not os.path.exists(SESSION_FILE):
        console.print("[red]No session.json. Run the login option first.[/red]")
        return [], {}
    if headless is None:
        headless = os.getenv("HEADLESS", "true").lower() != "false"
    records, stats, seen_emails = [], {"scraped": 0, "kept": 0}, set()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(storage_state=SESSION_FILE, viewport={"width": 1366, "height": 900})
        page = ctx.new_page()
        for q in role_cfg["queries"]:
            console.print(f"[cyan]Searching:[/cyan] {q}")
            console.print("[dim]Opening search URL...[/dim]")
            try:
                page.goto(build_search_url(q), wait_until="domcontentloaded", timeout=60000)
            except Exception as e:
                console.print(f"[yellow]Network error: {str(e).splitlines()[0]}[/yellow]")
                continue
            time.sleep(6)
            if any(x in page.url for x in ("login", "authwall", "checkpoint")):
                console.print("[red]Session expired. Re-run the login option.[/red]")
                break
            console.print("[dim]Scrolling to load posts...[/dim]")
            for _ in range(scrolls):
                page.evaluate(JS_EXPAND)
                page.mouse.move(600, 500)
                page.mouse.wheel(0, 2200)
                time.sleep(random.uniform(2.0, 3.0))
            page.evaluate(JS_EXPAND)
            time.sleep(1.5)
            posts = page.evaluate(JS_COLLECT)
            console.print(f"[green]Posts scraped:[/green] {len(posts)}")
            if not posts:
                page.screenshot(path="debug_search.png")
                with open("debug_page.html", "w", encoding="utf-8") as f:
                    f.write(page.content())
                console.print("[red]0 posts found. Saved debug_search.png and debug_page.html.[/red]")
            for i, post in enumerate(posts, 1):
                stats["scraped"] += 1
                urn = post.get("urn", "")
                post["url"] = post.get("href") or (f"https://www.linkedin.com/feed/update/{urn}/" if urn else "")
                rec, why = process_post(post, role_cfg["name"])
                if not rec or rec["recruiter_email"] in seen_emails:
                    console.print(f"  Post {i}/{len(posts)} skipped ({why if not rec else 'duplicate'})")
                    continue
                seen_emails.add(rec["recruiter_email"])
                records.append(rec)
                stats["kept"] += 1
                console.print(f"  Post {i}/{len(posts)} [green]kept[/green] {rec['recruiter_email']}")
        browser.close()
    return records, stats