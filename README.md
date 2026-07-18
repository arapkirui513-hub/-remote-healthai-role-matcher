# 🏥 Remote HealthAI Role Matcher

> **Rule-Based Decision-Support Pipeline for Remote Healthcare AI Opportunities**

---

## Overview

Remote HealthAI Role Matcher is a Python-based workflow automation pipeline that discovers, classifies, prioritises, and delivers remote healthcare AI job opportunities.

The project collects job listings from three remote job platforms, classifies them into domain-specific role categories, applies transparent rule-based relevance scoring, and progressively transforms raw job listings into structured decision outputs for human review.

Rather than functioning as a traditional job scraper, the pipeline combines multi-source data collection, deterministic processing, progressive prioritisation, and workflow automation through CSV exports, Google Sheets synchronisation, and Telegram notifications.

Designed as both a personal workflow and a portfolio project, it demonstrates transparent decision-support, structured information processing, and end-to-end workflow automation.

---

## Problem

The remote healthcare AI job market is fragmented across multiple platforms, noisy with irrelevant postings, and fast-moving. Manually searching multiple job boards is time-consuming, repetitive, and difficult to prioritise across healthcare operations, workflow systems, AI product, clinical informatics, and data-focused roles.

There is no single structured source of truth for professionals targeting the intersection of:

- Healthcare
- Artificial Intelligence
- Clinical Systems
- Workflow Automation
- Product Management
- Remote Work

---

## Solution

This project automates the complete opportunity discovery workflow.

The pipeline:

- Collects opportunities from three remote job platforms
- Cleans and standardises job listings
- Classifies roles into domain-specific categories
- Applies rule-based relevance scoring
- Progressively prioritises opportunities for review
- Generates structured decision outputs
- Synchronises results with Google Sheets
- Delivers Telegram notifications for high-priority opportunities

---

## Workflow

```text
Collect
    ↓
Clean
    ↓
Classify
    ↓
Score
    ↓
Prioritise
    ↓
Generate Decision Outputs
    ↓
Export
    ↓
Notify
```

| Stage | Description |
|--------|-------------|
| Collect | Collects job listings from Remote OK, Remotive, and We Work Remotely |
| Clean | Standardises and deduplicates collected listings |
| Classify | Assigns each listing to a domain-specific role category using deterministic pattern matching |
| Score | Applies rule-based relevance scoring using predefined keyword rules |
| Prioritise | Progressively narrows opportunities into actionable datasets |
| Generate Decision Outputs | Produces scored, shortlisted, application-ready, and top-priority datasets |
| Export | Writes structured CSV outputs and synchronises data with Google Sheets |
| Notify | Sends Telegram notifications for high-priority opportunities |

---

## Relevance Scoring

The pipeline uses transparent rule-based relevance scoring built on two keyword tiers.

| Keyword Tier | Example Keywords | Contribution |
|--------------|------------------|-------------:|
| General | healthcare, clinical, product | +5 |
| High-Value | workflow, EHR, EMR | Additional +5 |

Scores are capped at **100**, making every prioritisation decision deterministic, transparent, and reproducible.

---

## Features

### Collection

- Three-source opportunity aggregation
- Automated data collection
- Structured data normalisation

### Processing

- Role classification
- Rule-based relevance scoring
- Progressive opportunity prioritisation

### Automation

- CSV dataset generation
- Google Sheets synchronisation
- Telegram notifications

### Reporting

- Source summary reporting
- Company summary reporting

---

## Tech Stack

| Layer | Technology |
|--------|------------|
| Language | Python 3.x |
| Scraping | Requests + BeautifulSoup4 |
| Data Processing | Pandas |
| Google Sheets | gspread |
| Notifications | Telegram Bot API |
| Automation | Windows Task Scheduler |
| Environment | Conda / Anaconda |

---

## Output Files

| File | Purpose |
|------|---------|
| `remote_jobs_multisource_scored.csv` | Full scored opportunity dataset |
| `remote_jobs_multisource_shortlist.csv` | Shortlisted opportunities |
| `remote_jobs_apply_today.csv` | Application-ready opportunities |
| `remote_jobs_top_priority.csv` | Highest-priority opportunities |
| `source_count_summary.csv` | Source-level reporting |
| `company_intelligence_summary.csv` | Company-level reporting |

---

## Screenshots

### Pipeline Terminal Output

![Pipeline Terminal Output](screenshots/pipeline-terminal-output.png)

---

### Google Sheets Synchronisation

![Google Sheets Export](screenshots/google-sheets-export.png)

---

### Telegram Notification

![Telegram Alert](screenshots/telegram-alert.png)

---

### Top Priority Dataset

![Top Priority CSV](screenshots/top-priority-csv.png)

---

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/arapkirui513-hub/remote-healthai-role-matcher.git
cd remote-healthai-role-matcher
```

### 2. Create and activate the Conda environment

```bash
conda create -n healthai-matcher python=3.11
conda activate healthai-matcher
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
GOOGLE_SHEETS_ID=your_sheet_id
```

### 5. Run the collection pipeline

```bash
python scraper.py
```

### 6. Export results to Google Sheets

```bash
python export_to_sheets.py
```

### 7. Send Telegram notifications

```bash
python send_telegram.py
```

---

## Portfolio Value

This project demonstrates:

- Workflow automation
- Rule-based decision-support
- Structured data processing
- Information pipeline design
- Progressive opportunity prioritisation
- Automation and integrations
- Product and systems thinking

It reflects an end-to-end approach to designing transparent workflows that reduce manual effort while preserving human decision-making.

---

## Future Improvements

- Configurable relevance scoring rules
- NLP-assisted role summarisation
- Additional healthcare AI job sources
- Salary extraction and normalisation
- Historical opportunity tracking
- Multi-user workflow support
- Browser-based dashboard

---

## Author

**Kevin Kirui**

Healthcare AI Product Systems Specialist focused on workflow intelligence, clinical operations, structured information systems, and AI-assisted healthcare workflows.
