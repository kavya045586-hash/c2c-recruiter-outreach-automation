# C2C Recruiter Outreach Automation

A command-line Python pipeline that finds recent US Corp-to-Corp (C2C) hiring posts on LinkedIn, extracts recruiter contact details and required skills, and sends personalised outreach emails through Gmail.

Built for the API C2C internship assessment.

## Features

- **LinkedIn search** using role keywords (for example `Java Developer C2C`), restricted to posts from the **last 24 hours** and the **United States**
- **Exclusion terms** (Bench, Sales, W2, Full-Time, Hotlist) so results are real hiring posts
- **Recruiter extraction**: name, email, job title, skills and post URL
- **Strict filters**: skips non-US posts, bench-marketing posts, posts with no email, and duplicates
- **Personalised emails** with a hook built from the top 3 skills found in each job post, plus your resume attached
- **Test mode**: sends every email to your own inbox instead of recruiters
- **Live mode**: needs you to type `SEND` before real recruiters are contacted
- **De-duplication and history** in CSV files, with a 3-second delay between sends
- **Demo mode** with built-in sample posts for testing the filters offline

## How it works

```
Login (session.json) -> LinkedIn search + scroll -> Extract + filter -> recruiters.csv
                                                                          |
                                      Gmail SMTP  <-  personalise email <-+
                                          |
                                email_sent_history.csv
```

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Interactive menu and pipeline orchestration |
| `config.py` | Roles, search keywords, filters, candidate details |
| `linkedin_login.py` | Saves your LinkedIn session to `session.json` |
| `linkedin_scraper.py` | Playwright search, scrolling and post collection |
| `extractor.py` | Email, skills and title extraction; US and bench filters |
| `gmail_sender.py` | Email personalisation and Gmail SMTP sending |
| `storage.py` | CSV read/write helpers |
| `demo_data.py` | Sample posts for demo mode |

## Requirements

- Python 3.10+
- Google Chrome
- A Gmail account with 2-Step Verification and an **App Password**

## Setup

```bash
git clone https://github.com/kavya045586-hash/c2c-recruiter-outreach-automation.git
cd c2c-recruiter-outreach-automation

pip install -r requirements.txt
python -m playwright install chromium
```

Create your environment file and fill it in:

```bash
copy .env.example .env      # Windows
cp .env.example .env        # macOS / Linux
```

Put your resume at `resume/resume.pdf`.

### Environment variables

| Variable | Description |
|---|---|
| `LINKEDIN_EMAIL`, `LINKEDIN_PASSWORD` | Optional, used to prefill login |
| `GMAIL_EMAIL` | Gmail address that sends the emails |
| `GMAIL_APP_PASSWORD` | 16-letter Google App Password (not your normal password) |
| `CANDIDATE_NAME`, `CANDIDATE_PHONE`, `CANDIDATE_LINKEDIN` | Details used in the email template |
| `CANDIDATE_EXPERIENCE`, `CANDIDATE_WORK_AUTH`, `CANDIDATE_AVAILABILITY` | More template details |
| `HEADLESS` | `false` shows the browser while scraping |

## LinkedIn login

LinkedIn and Google can block logins in browsers controlled by automation. The reliable method is to attach to your own Chrome:

1. Close all Chrome windows, then start Chrome in debug mode:
   ```powershell
   & "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-c2c"
   ```
2. Log in to LinkedIn in that window.
3. Run the app and choose option **1** to save the session.

## Usage

```bash
python main.py
```

| Option | Action |
|---|---|
| 1 | Set up LinkedIn session |
| 2 | Scrape recruiters from LinkedIn |
| 3 | Demo scrape using sample posts |
| 4 | View extracted recruiters |
| 5 | Preview emails (dry run) |
| 6 | Send emails (`t` = test mode, `l` = live mode) |
| 7 | View sent history |

Recommended flow: **1 -> 2 -> 4 -> 5 -> 6 (test)**.

## Customising

- **Add a role:** edit `ROLES` in `config.py`
- **Change exclusions or filters:** edit `EXCLUDE_TERMS`, `NON_USA_INDICATORS` and `BENCH_PHRASES` in `config.py`
- **Edit the email text:** edit `build_email()` in `gmail_sender.py`

## Troubleshooting

| Problem | Fix |
|---|---|
| `0 posts found` | LinkedIn changed its layout. Check `debug_search.png` and `debug_page.html`, then adjust `JS_COLLECT` in `linkedin_scraper.py` |
| `Session expired` | Log in again in the debug Chrome window and rerun option 1 |
| `Gmail rejected the login` | Use a 16-letter App Password, not your account password |
| `ERR_NAME_NOT_RESOLVED` or `ERR_INTERNET_DISCONNECTED` | Check your internet connection and any VPN |

## Responsible use

- Automated scraping may violate LinkedIn's Terms of Service. Use low volumes, and preferably a test account.
- Keep `.env`, `session.json` and the CSV files out of version control. They contain credentials and other people's personal data.
- Use live mode sparingly, and only to contact recruiters who posted their email for applicants.
- This project was built for learning and an internship assessment.

## Author

Kavya K N, [LinkedIn](https://www.linkedin.com/in/kavyak-n)
