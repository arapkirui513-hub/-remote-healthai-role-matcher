import warnings

import requests
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from config import HEADERS, SOURCE_SEARCH_TERMS
from text_utils import clean_text, dedupe_jobs, extract_job_list, html_to_text, list_item_to_text

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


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
            "url": job_url,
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
            "url": job_url,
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
        "https://weworkremotely.com/categories/remote-business-and-management-jobs",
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
                    "url": job_url,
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


def scrape_himalayas():
    jobs = []
    url = "https://himalayas.app/jobs/api/search"

    for term in SOURCE_SEARCH_TERMS:
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                params={"q": term, "sort": "recent", "page": 1},
                timeout=20,
            )
            print(f"Himalayas '{term}' status: {response.status_code}")

            if response.status_code != 200:
                continue

            for item in extract_job_list(response.json()):
                title = clean_text(item.get("title"))
                company = clean_text(item.get("companyName"))
                description = html_to_text(item.get("description") or item.get("excerpt"))
                posted_date = item.get("pubDate", "")
                job_url = item.get("applicationLink") or item.get("url") or ""

                location_parts = []
                for field in ["locationRestrictions", "timezoneRestriction"]:
                    values = item.get(field) or []
                    if isinstance(values, list):
                        location_parts.extend(list_item_to_text(value) for value in values)

                location = ", ".join(part for part in location_parts if part) or "Remote"

                if not title or not company:
                    continue

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "Himalayas",
                    "location": location,
                    "description": description,
                    "posted_date": posted_date,
                    "url": job_url,
                })

        except Exception as e:
            print(f"Himalayas scrape error for '{term}': {e}")

    unique_jobs = dedupe_jobs(jobs)
    print(f"Himalayas jobs found: {len(unique_jobs)}")
    return unique_jobs


def scrape_jobicy():
    jobs = []
    url = "https://jobicy.com/api/v2/remote-jobs"

    queries = [
        {"industry": "healthcare", "count": 50},
        {"tag": "healthcare ai", "count": 50},
        {"tag": "clinical ai", "count": 50},
        {"tag": "medical data", "count": 50},
    ]

    for params in queries:
        try:
            response = requests.get(url, headers=HEADERS, params=params, timeout=20)
            query_label = params.get("industry") or params.get("tag")
            print(f"Jobicy '{query_label}' status: {response.status_code}")

            if response.status_code != 200:
                continue

            for item in extract_job_list(response.json()):
                title = clean_text(item.get("jobTitle"))
                company = clean_text(item.get("companyName"))
                description = html_to_text(item.get("jobDescription") or item.get("jobExcerpt"))
                location = clean_text(item.get("jobGeo")) or "Remote"
                posted_date = item.get("pubDate", "")
                job_url = item.get("url", "")

                if not title or not company:
                    continue

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "Jobicy",
                    "location": location,
                    "description": description,
                    "posted_date": posted_date,
                    "url": job_url,
                })

        except Exception as e:
            print(f"Jobicy scrape error for {params}: {e}")

    unique_jobs = dedupe_jobs(jobs)
    print(f"Jobicy jobs found: {len(unique_jobs)}")
    return unique_jobs


def scrape_remotejobs_org():
    jobs = []
    url = "https://remotejobs.org/api/v1/jobs"

    for term in SOURCE_SEARCH_TERMS:
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                params={"q": term, "limit": 50},
                timeout=20,
            )
            print(f"RemoteJobs.org '{term}' status: {response.status_code}")

            if response.status_code != 200:
                continue

            for item in extract_job_list(response.json()):
                company_data = item.get("company") or {}

                title = clean_text(item.get("title"))
                company = clean_text(company_data.get("name"))
                description = html_to_text(item.get("description"))
                location = clean_text(item.get("location")) or "Remote"
                posted_date = item.get("posted_at", "")
                job_url = item.get("apply_url") or item.get("url") or ""

                if not title or not company:
                    continue

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "RemoteJobs.org",
                    "location": location,
                    "description": description,
                    "posted_date": posted_date,
                    "url": job_url,
                })

        except Exception as e:
            print(f"RemoteJobs.org scrape error for '{term}': {e}")

    unique_jobs = dedupe_jobs(jobs)
    print(f"RemoteJobs.org jobs found: {len(unique_jobs)}")
    return unique_jobs
