import logging
import warnings

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from config import (
    BACKOFF_FACTOR,
    HEADERS,
    MAX_RETRIES,
    REQUEST_TIMEOUT,
    SOURCE_SEARCH_TERMS,
)
from text_utils import clean_text, dedupe_jobs, extract_job_list, html_to_text, list_item_to_text

# Suppress benign BeautifulSoup warnings
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

logger = logging.getLogger(__name__)

# ==============================================================================
# Step 3: Create one shared HTTP session with retry strategy
# ==============================================================================
session = requests.Session()

retry_strategy = Retry(
    total=MAX_RETRIES,
    backoff_factor=BACKOFF_FACTOR,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)


# ==============================================================================
# Step 4: Create one helper function for all HTTP GET requests
# ==============================================================================
def fetch(url, **kwargs):
    """Centralized HTTP GET request with shared session, headers, and timeout."""
    response = session.get(
        url,
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT,
        **kwargs,
    )
    # Step 7: raise_for_status() handles non-200 codes automatically
    response.raise_for_status()
    return response


# ==============================================================================
# Scraping Functions
# ==============================================================================

def scrape_remoteok():
    logger.info("Scraping Remote OK...")
    url = "https://remoteok.com/api"
    jobs = []

    try:
        # Step 5: Replace requests.get with fetch()
        response = fetch(url)
        data = response.json()

        for item in data[1:]:  # Index 0 is status, jobs start at 1
            jobs.append({
                "title": clean_text(item.get("position")),
                "company": clean_text(item.get("company")),
                "source": "Remote OK",
                "location": clean_text(item.get("location")),
                "description": clean_text(item.get("description")),
                "posted_date": str(item.get("date", "")),
                "url": item.get("url", ""),
            })
        logger.info("Remote OK: collected %d jobs", len(jobs))

    # Step 6: Specific exception handling for network requests
    except requests.RequestException as e:
        logger.error("Remote OK failed: %s", e)

    return jobs


def scrape_remotive():
    logger.info("Scraping Remotive...")
    url = "https://remotive.com/api/remote-jobs"
    jobs = []

    try:
        response = fetch(url)
        data = response.json().get("jobs", [])

        for item in data:
            jobs.append({
                "title": clean_text(item.get("title")),
                "company": clean_text(item.get("company_name")),
                "source": "Remotive",
                "location": clean_text(item.get("candidate_required_location")),
                "description": clean_text(item.get("description")),
                "posted_date": item.get("publication_date", ""),
                "url": item.get("url", ""),
            })
        logger.info("Remotive: collected %d jobs", len(jobs))

    except requests.RequestException as e:
        logger.error("Remotive failed: %s", e)

    return jobs


def scrape_weworkremotely():
    logger.info("Scraping We Work Remotely...")
    urls = [
        "https://weworkremotely.com/categories/remote-programming-jobs",
        "https://weworkremotely.com/categories/remote-product-jobs",
        "https://weworkremotely.com/categories/remote-design-jobs",
        "https://weworkremotely.com/categories/remote-customer-support-jobs",
        "https://weworkremotely.com/categories/remote-sales-and-marketing-jobs",
        "https://weworkremotely.com/categories/remote-business-and-management-jobs",
    ]
    jobs = []

    for url in urls:
        try:
            response = fetch(url)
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
        except requests.RequestException as e:
            logger.warning("We Work Remotely category failed (%s): %s", url, e)

    unique_jobs = dedupe_jobs(jobs)
    logger.info("We Work Remotely: collected %d unique jobs", len(unique_jobs))
    return unique_jobs


def scrape_himalayas():
    logger.info("Scraping Himalayas...")
    url = "https://himalayas.app/jobs/api/search"
    jobs = []

    for term in SOURCE_SEARCH_TERMS:
        try:
            response = fetch(url, params={"q": term, "sort": "recent", "page": 1})

            for item in extract_job_list(response.json()):
                title = clean_text(item.get("title"))
                company = clean_text(item.get("companyName"))
                if not title or not company:
                    continue

                location_parts = []
                for field in ["locationRestrictions", "timezoneRestriction"]:
                    values = item.get(field) or []
                    if isinstance(values, list):
                        location_parts.extend(list_item_to_text(value) for value in values)

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "Himalayas",
                    "location": ", ".join(part for part in location_parts if part) or "Remote",
                    "description": html_to_text(item.get("description") or item.get("excerpt")),
                    "posted_date": item.get("pubDate", ""),
                    "url": item.get("applicationLink") or item.get("url") or "",
                })
        except requests.RequestException as e:
            logger.warning("Himalayas search term '%s' failed: %s", term, e)

    unique_jobs = dedupe_jobs(jobs)
    logger.info("Himalayas: collected %d unique jobs", len(unique_jobs))
    return unique_jobs


def scrape_jobicy():
    logger.info("Scraping Jobicy...")
    url = "https://jobicy.com/api/v2/remote-jobs"
    jobs = []

    queries = [
        {"industry": "healthcare", "count": 50},
        {"tag": "healthcare ai", "count": 50},
        {"tag": "clinical ai", "count": 50},
        {"tag": "medical data", "count": 50},
    ]

    for params in queries:
        try:
            response = fetch(url, params=params)

            for item in extract_job_list(response.json()):
                title = clean_text(item.get("jobTitle"))
                company = clean_text(item.get("companyName"))
                if not title or not company:
                    continue

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "Jobicy",
                    "location": clean_text(item.get("jobGeo")) or "Remote",
                    "description": html_to_text(item.get("jobDescription") or item.get("jobExcerpt")),
                    "posted_date": item.get("pubDate", ""),
                    "url": item.get("url", ""),
                })
        except requests.RequestException as e:
            query_label = params.get("industry") or params.get("tag")
            logger.warning("Jobicy query '%s' failed: %s", query_label, e)

    unique_jobs = dedupe_jobs(jobs)
    logger.info("Jobicy: collected %d unique jobs", len(unique_jobs))
    return unique_jobs


def scrape_remotejobs_org():
    logger.info("Scraping RemoteJobs.org...")
    url = "https://remotejobs.org/api/v1/jobs"
    jobs = []

    for term in SOURCE_SEARCH_TERMS:
        try:
            response = fetch(url, params={"q": term, "limit": 50})

            for item in extract_job_list(response.json()):
                company_data = item.get("company") or {}
                title = clean_text(item.get("title"))
                company = clean_text(company_data.get("name"))
                
                if not title or not company:
                    continue

                jobs.append({
                    "title": title,
                    "company": company,
                    "source": "RemoteJobs.org",
                    "location": clean_text(item.get("location")) or "Remote",
                    "description": html_to_text(item.get("description")),
                    "posted_date": item.get("posted_at", ""),
                    "url": item.get("apply_url") or item.get("url") or "",
                })
        except requests.RequestException as e:
            logger.warning("RemoteJobs.org search term '%s' failed: %s", term, e)

    unique_jobs = dedupe_jobs(jobs)
    logger.info("RemoteJobs.org: collected %d unique jobs", len(unique_jobs))
    return unique_jobs