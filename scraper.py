import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from collections import Counter
import re
import warnings
from bs4 import XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

# =========================
# CONFIG
# =========================

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

KEYWORDS = [
    "healthcare", "health", "clinical", "clinician", "hospital", "medical",
    "ai", "artificial intelligence", "machine learning", "data",
    "workflow", "operations", "product", "analyst", "systems",
    "biomedical", "radiology", "patient", "ehr", "emr"
]

HIGH_VALUE_KEYWORDS = [
    "healthcare", "clinical", "hospital", "medical", "ai",
    "machine learning", "workflow", "product", "data", "operations",
    "ehr", "emr", "radiology"
]


# =========================
# HELPERS
# =========================

def clean_text(text):
    if not text:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip()


def keyword_match_score(text):
    text = text.lower()
    score = 0

    for keyword in KEYWORDS:
        if keyword in text:
            score += 5

    for keyword in HIGH_VALUE_KEYWORDS:
        if keyword in text:
            score += 5

    return min(score, 100)


def classify_role(title, description):
    text = f"{title} {description}".lower()

    if any(word in text for word in ["product manager", "product owner", "product analyst"]):
        return "Product"
    if any(word in text for word in ["data analyst", "data scientist", "analytics", "bi analyst"]):
        return "Data / Analytics"
    if any(word in text for word in ["ai", "machine learning", "ml engineer", "llm"]):
        return "AI / ML"
    if any(word in text for word in ["workflow", "operations", "implementation", "solutions"]):
        return "Workflow / Operations"
    if any(word in text for word in ["clinical", "healthcare", "hospital", "medical"]):
        return "Healthcare / Clinical Systems"

    return "General Remote Role"


def create_ai_summary(title, company, role_category, fit_score, description):
    text = description.lower()

    signals = []

    if "healthcare" in text or "clinical" in text or "medical" in text:
        signals.append("healthcare relevance")
    if "workflow" in text or "operations" in text:
        signals.append("workflow systems fit")
    if "ai" in text or "machine learning" in text or "data" in text:
        signals.append("AI/data alignment")
    if "product" in text:
        signals.append("product thinking relevance")

    if not signals:
        signals.append("general remote role fit")

    signal_text = ", ".join(signals)

    if fit_score >= 80:
        fit_level = "Strong fit"
    elif fit_score >= 60:
        fit_level = "Good fit"
    elif fit_score >= 40:
        fit_level = "Possible fit"
    else:
        fit_level = "Low fit"

    return f"{fit_level} for your healthcare AI/product systems profile. Main signals: {signal_text}. Role category: {role_category}."


def get_fit_status(score):
    if score >= 80:
        return "strong fit"
    if score >= 60:
        return "good fit"
    if score >= 40:
        return "possible fit"
    return "low fit"


# =========================
# POSTING FRESHNESS
# =========================

def calculate_posting_age_days(posted_date):
    if not posted_date:
        return None

    try:
        posted_date = str(posted_date).replace("Z", "+00:00")
        posted_dt = datetime.fromisoformat(posted_date)

        if posted_dt.tzinfo is None:
            posted_dt = posted_dt.replace(tzinfo=timezone.utc)

        now = datetime.now(timezone.utc)
        return max((now - posted_dt).days, 0)

    except Exception:
        return None


def get_freshness_status(age_days):
    if age_days is None:
        return "unknown"
    if age_days <= 3:
        return "very fresh"
    if age_days <= 7:
        return "fresh"
    if age_days <= 14:
        return "aging"
    return "probably stale"


def get_apply_urgency(age_days):
    if age_days is None:
        return "review manually"
    if age_days <= 3:
        return "apply today"
    if age_days <= 7:
        return "apply this week"
    if age_days <= 14:
        return "apply soon"
    return "low priority"


# =========================
# SCRAPERS
# =========================

def scrape_remoteok():
    jobs = []

    url = "https://remoteok.com/api"
    response = requests.get(url, headers=HEADERS, timeout=20)
    print(f"Remote OK status: {response.status_code}")

    if response.status_code != 200:
        return jobs

    data = response.json()

    for item in data[1:]:
        title = clean_text(item.get("position"))
        company = clean_text(item.get("company"))
        description = clean_text(item.get("description"))
        location = clean_text(item.get("location"))
        job_url = item.get("url", "")

        posted_date = item.get("date", "")

        jobs.append({
            "title": title,
            "company": company,
            "source": "Remote OK",
            "location": location,
            "description": description,
            "posted_date": posted_date,
            "url": job_url
        })

    return jobs


def scrape_remotive():
    jobs = []

    url = "https://remotive.com/api/remote-jobs"
    response = requests.get(url, headers=HEADERS, timeout=20)
    print(f"Remotive status: {response.status_code}")

    if response.status_code != 200:
        return jobs

    data = response.json().get("jobs", [])

    for item in data:
        title = clean_text(item.get("title"))
        company = clean_text(item.get("company_name"))
        description = clean_text(item.get("description"))
        location = clean_text(item.get("candidate_required_location"))
        job_url = item.get("url", "")

        posted_date = item.get("publication_date", "")

        jobs.append({
            "title": title,
            "company": company,
            "source": "Remotive",
            "location": location,
            "description": description,
            "posted_date": posted_date,
            "url": job_url
        })

    return jobs


def scrape_weworkremotely():
    jobs = []

    urls = [
        "https://weworkremotely.com/categories/remote-programming-jobs",
        "https://weworkremotely.com/categories/remote-product-jobs",
        "https://weworkremotely.com/categories/remote-design-jobs",
        "https://weworkremotely.com/categories/remote-customer-support-jobs",
        "https://weworkremotely.com/categories/remote-sales-and-marketing-jobs",
        "https://weworkremotely.com/categories/remote-business-and-management-jobs"
    ]

    for url in urls:
        try:
            response = requests.get(url, headers=HEADERS, timeout=20)

            if response.status_code != 200:
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            job_sections = soup.select("section.jobs li:not(.view-all)")

            for job in job_sections:
                link = job.find("a", href=True)
                if not link:
                    continue

                spans = job.find_all("span")
                company = clean_text(spans[0].get_text()) if len(spans) > 0 else ""
                title = clean_text(spans[1].get_text()) if len(spans) > 1 else ""
                location = clean_text(spans[-1].get_text()) if len(spans) > 2 else "Remote"

                job_url = "https://weworkremotely.com" + link["href"]

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "We Work Remotely",
                    "location": location,
                    "description": f"{title} {company} {location}",
                    "posted_date": "",
                    "url": job_url
                })

        except Exception as e:
            print(f"We Work Remotely scrape error: {e}")

    unique_jobs = []
    seen = set()

    for job in jobs:
        key = (job["title"], job["company"], job["url"])
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    print(f"We Work Remotely jobs found: {len(unique_jobs)}")

    return unique_jobs


# =========================
# PROCESSING
# =========================

def process_jobs(raw_jobs):
    processed_jobs = []

    for job in raw_jobs:
        title = job.get("title", "")
        company = job.get("company", "")
        source = job.get("source", "")
        location = job.get("location", "")
        description = job.get("description", "")
        posted_date = job.get("posted_date", "")
        url = job.get("url", "")

        combined_text = f"{title} {company} {location} {description}"

        fit_score = keyword_match_score(combined_text)
        role_category = classify_role(title, description)
        fit_status = get_fit_status(fit_score)

        posting_age_days = calculate_posting_age_days(posted_date)
        freshness_status = get_freshness_status(posting_age_days)
        apply_urgency = get_apply_urgency(posting_age_days)

        ai_summary = create_ai_summary(
            title=title,
            company=company,
            role_category=role_category,
            fit_score=fit_score,
            description=description
        )

        processed_jobs.append({
            "title": title,
            "company": company,
            "source": source,
            "location": location,
            "role_category": role_category,
            "fit_score": fit_score,
            "fit_status": fit_status,
            "ai_summary": ai_summary,
            "posted_date": posted_date,
            "posting_age_days": posting_age_days,
            "freshness_status": freshness_status,
            "apply_urgency": apply_urgency,
            "url": url,
            "description": description
        })

    return processed_jobs


def save_outputs(scored_jobs):
    df = pd.DataFrame(scored_jobs)

    if df.empty:
        print("No jobs found.")
        return

    df = df.sort_values(
        by=["fit_score", "posting_age_days"],
        ascending=[False, True],
        na_position="last"
    )

    df.to_csv("remote_jobs_multisource_scored.csv", index=False)
    print(f"Saved {len(df)} scored jobs to remote_jobs_multisource_scored.csv")

    shortlist_df = df[df["fit_score"] >= 40]
    shortlist_df.to_csv("remote_jobs_multisource_shortlist.csv", index=False)
    print(f"Saved {len(shortlist_df)} shortlisted jobs to remote_jobs_multisource_shortlist.csv")

    application_ready_df = df[
        (df["fit_score"] >= 60) &
        (df["apply_urgency"].isin(["apply today", "apply this week", "review manually"]))
    ]

    application_ready_df.to_csv("remote_jobs_apply_today.csv", index=False)
    print(f"Saved {len(application_ready_df)} application-ready jobs to remote_jobs_apply_today.csv")

    urgency_rank = {
        "apply today": 4,
        "apply this week": 3,
        "review manually": 2,
        "apply soon": 1,
        "low priority": 0
    }

    top_priority_df = application_ready_df.copy()
    top_priority_df["urgency_rank"] = top_priority_df["apply_urgency"].map(urgency_rank)

    top_priority_df = top_priority_df.sort_values(
        by=["urgency_rank", "fit_score"],
        ascending=[False, False]
    ).drop(columns=["urgency_rank"]).head(30)

    top_priority_df.to_csv("remote_jobs_top_priority.csv", index=False)
    print(f"Saved {len(top_priority_df)} top-priority jobs to remote_jobs_top_priority.csv")

    source_counts = df["source"].value_counts().reset_index()
    source_counts.columns = ["source", "job_count"]
    source_counts.to_csv("source_count_summary.csv", index=False)
    print("Saved source counts to source_count_summary.csv")

    company_counts = df["company"].value_counts().reset_index()
    company_counts.columns = ["company", "job_count"]
    company_counts.to_csv("company_intelligence_summary.csv", index=False)
    print("Saved company intelligence summary to company_intelligence_summary.csv")


# =========================
# MAIN
# =========================

def main():
    all_jobs = []

    all_jobs.extend(scrape_remoteok())
    all_jobs.extend(scrape_remotive())
    all_jobs.extend(scrape_weworkremotely())

    scored_jobs = process_jobs(all_jobs)

    save_outputs(scored_jobs)


if __name__ == "__main__":
    main()
import subprocess

print("Starting Google Sheet export...")

subprocess.run(
    ["python", "export_to_sheets.py"],
    check=True
)

print("All scraping and Google Sheet export steps complete.")
print("Sending Telegram alert...")

subprocess.run(
    ["python", "send_telegram.py"],
    check=True
)

print("Telegram alert sent.")