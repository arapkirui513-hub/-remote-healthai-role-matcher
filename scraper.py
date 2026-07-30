import subprocess

from job_sources import (
    scrape_himalayas,
    scrape_jobicy,
    scrape_remotejobs_org,
    scrape_remoteok,
    scrape_remotive,
    scrape_weworkremotely,
)
from processing import process_jobs, save_outputs


def main():
    all_jobs = []

    # Collect jobs from all configured sources
    all_jobs.extend(scrape_remoteok())
    all_jobs.extend(scrape_remotive())
    all_jobs.extend(scrape_weworkremotely())
    all_jobs.extend(scrape_himalayas())
    all_jobs.extend(scrape_jobicy())
    all_jobs.extend(scrape_remotejobs_org())

    # Process, score, classify, and prioritize jobs
    scored_jobs = process_jobs(all_jobs)

    # Save all generated CSV outputs
    save_outputs(scored_jobs)

    # Export selected outputs to Google Sheets
    print("Starting Google Sheets export...")

    subprocess.run(
        ["python", "export_to_sheets.py"],
        check=True,
    )

    print("Google Sheets export complete.")
    print("Pipeline finished successfully.")


if __name__ == "__main__":
    main()