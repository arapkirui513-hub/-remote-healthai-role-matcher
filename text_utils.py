import re

from bs4 import BeautifulSoup


def clean_text(text):
    if not text:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip()


def html_to_text(html):
    if not html:
        return ""
    return clean_text(BeautifulSoup(str(html), "html.parser").get_text(" "))


def list_item_to_text(value):
    if isinstance(value, dict):
        return clean_text(value.get("name") or value.get("label") or value.get("title") or "")
    return clean_text(value)


def normalize_dedupe_value(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def dedupe_jobs(jobs):
    unique_jobs = []
    seen = set()

    for job in jobs:
        key = (
            normalize_dedupe_value(job.get("title", "")),
            normalize_dedupe_value(job.get("company", "")),
            normalize_dedupe_value(job.get("url", "")),
        )

        if key in seen:
            continue

        seen.add(key)
        unique_jobs.append(job)

    return unique_jobs


def extract_job_list(data):
    if isinstance(data, list):
        return data

    if not isinstance(data, dict):
        return []

    for key in ["jobs", "data", "results"]:
        value = data.get(key)
        if isinstance(value, list):
            return value

    return []
