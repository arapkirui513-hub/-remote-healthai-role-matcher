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


SOURCES = [
    ("Remote OK", scrape_remoteok),
    ("Remotive", scrape_remotive),
    ("We Work Remotely", scrape_weworkremotely),
    ("Himalayas", scrape_himalayas),
    ("Jobicy", scrape_jobicy),
    ("RemoteJobs.org", scrape_remotejobs_org),
]


def main():
    all_jobs = []

    successful_sources = []
    failed_sources = []

    print("=" * 60)
    print("Starting Remote HealthAI Role Matcher")
    print("=" * 60)

    # Collect jobs from all configured sources
    for source_name, scraper in SOURCES:
        print(f"\nScraping {source_name}...")

        try:
            jobs = scraper()
            all_jobs.extend(jobs)

            successful_sources.append((source_name, len(jobs)))

            print(f"✓ {source_name}: {len(jobs)} jobs collected")

        except Exception as e:
            failed_sources.append((source_name, str(e)))

            print(f"✗ {source_name} failed")
            print(f"  Reason: {e}")

            # Continue with remaining sources
            continue

    if not all_jobs:
        print("\nNo jobs were collected from any source.")
        return

    print("\nProcessing jobs...")
    scored_jobs = process_jobs(all_jobs)

    print("Saving CSV outputs...")
    save_outputs(scored_jobs)

    print("\nStarting Google Sheets export...")

    try:
        subprocess.run(
            ["python", "export_to_sheets.py"],
            check=True,
        )
        print("✓ Google Sheets export complete.")

    except subprocess.CalledProcessError as e:
        print(f"✗ Google Sheets export failed: {e}")

    print("\n" + "=" * 60)
    print("Pipeline Summary")
    print("=" * 60)

    print(f"Successful sources: {len(successful_sources)}")
    print(f"Failed sources: {len(failed_sources)}")
    print(f"Total jobs collected: {len(all_jobs)}")

    if successful_sources:
        print("\nSuccessful:")
        for source, count in successful_sources:
            print(f"  ✓ {source}: {count}")

    if failed_sources:
        print("\nFailed:")
        for source, error in failed_sources:
            print(f"  ✗ {source}")
            print(f"    {error}")

    print("\nPipeline finished successfully.")


if __name__ == "__main__":
    main()