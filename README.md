# 🏥 Remote HealthAI Role Matcher

> **Workflow Intelligence Pipeline for Remote Healthcare AI Opportunities**

---

## Overview

Remote HealthAI Role Matcher is a Python-based workflow automation system that continuously identifies, scores, and surfaces the most relevant remote healthcare AI job opportunities from multiple sources.

The system goes beyond a traditional job scraper, it functions as an operational intelligence pipeline that collects raw job postings, classifies them for domain relevance, applies multi-factor fit scoring, and delivers structured, prioritised outputs via CSV exports, Google Sheets, and real-time Telegram notifications.

Designed to support both active job-seekers and portfolio demonstration, this project reflects the kind of end-to-end systems thinking required in healthcare AI operations and product roles.

---

## Problem

The remote healthcare AI job market is fragmented across multiple platforms, noisy with irrelevant postings, and fast-moving. Manual searching is time-intensive, inconsistent, and difficult to prioritise across healthcare operations, workflow intelligence, AI product, and clinical systems roles.

There is no single structured source of truth for professionals targeting the intersection of:
- healthcare
- AI
- workflow systems
- operational intelligence
- remote work

---

## Solution

This system automates the full discovery-to-decision pipeline.

It:
- scrapes multiple remote job sources
- cleans and standardises data
- filters for healthcare AI relevance
- applies weighted fit-scoring logic
- prioritises workflow and operational intelligence roles
- exports structured outputs to Google Sheets
- sends Telegram notifications for top opportunities

---

## Workflow

```text
collect → clean → classify → filter → score → summarize → export → notify
```

| Stage | Description |
|---|---|
| Collect | Scrapes remote job listings from multiple sources |
| Clean | Deduplicates and standardises raw listing data |
| Classify | Tags jobs by AI, healthcare, operations, workflow, and product relevance |
| Filter | Removes low-relevance listings |
| Score | Applies weighted fit-scoring logic |
| Summarize | Generates company and source intelligence summaries |
| Export | Writes structured CSV outputs and syncs to Google Sheets |
| Notify | Sends Telegram alerts with top-priority roles |

---

## Features

- Multi-source scraping pipeline
- Healthcare AI role classification
- Workflow and operational relevance scoring
- Posting freshness intelligence
- Tiered shortlist generation
- Google Sheets export automation
- Telegram alert integration
- Company intelligence summaries
- Recruiter-ready structured outputs

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.x |
| Scraping | requests + BeautifulSoup4 |
| Data Processing | pandas |
| Google Sheets Export | gspread |
| Notifications | Telegram Bot API |
| Automation | Windows Task Scheduler |
| Environment | Conda / Anaconda |

---

## Output Files

| File | Purpose |
|---|---|
| remote_jobs_multisource_scored.csv | Full scored dataset |
| remote_jobs_multisource_shortlist.csv | Shortlisted roles |
| remote_jobs_apply_today.csv | Fresh high-priority listings |
| remote_jobs_top_priority.csv | Highest scoring opportunities |
| source_count_summary.csv | Source-level statistics |
| company_intelligence_summary.csv | Company-level insights |

---

## Screenshots

### Pipeline Terminal Output

![Pipeline Terminal Output](screenshots/pipeline-terminal-output.png)

---

### Google Sheets Export

![Google Sheets Export](screenshots/google-sheets-export.png)

---

### Telegram Alert

![Telegram Alert](screenshots/telegram-alert.png)

---

### Top Priority CSV Preview

![Top Priority CSV](screenshots/top-priority-csv.png)
---

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/arapkirui513-hub/remote-healthai-role-matcher.git
cd remote-healthai-role-matcher
```

### 2. Create and activate Conda environment

```bash
conda create -n healthai-matcher python=3.11
conda activate healthai-matcher
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file and add:

```env
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
GOOGLE_SHEETS_ID=your_sheet_id
```

### 5. Run the scraper

```bash
python scraper.py
```

### 6. Export to Google Sheets

```bash
python export_to_sheets.py
```

### 7. Send Telegram notification

```bash
python send_telegram.py
```

---

## Portfolio Value

This project demonstrates:

- workflow automation
- healthcare AI operational thinking
- structured information pipelines
- data workflow engineering
- automation and integrations
- prioritisation systems
- operational intelligence workflows
- product and systems thinking

It reflects the type of end-to-end thinking used in healthcare AI operations and workflow-focused product environments.

---

## Future Improvements

- NLP-based role summarisation
- Lightweight web dashboard
- ML-based relevance scoring
- Additional healthcare job boards
- Salary extraction and normalisation
- Multi-user profile support
- Historical trend tracking

---

## Author

Built by Kevin Kirui — Healthcare AI Product Systems Specialist focused on workflow intelligence, operational systems, and AI-assisted healthcare workflows.

