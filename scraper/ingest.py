from scraper.database import (
    finish_scrape_run,
    initialize_database,
    save_jobs,
    start_scrape_run,
)
from scraper.fetcher import fetch_page
from scraper.parser import parse_jobs


SOURCE_URL = "http://127.0.0.1:5000/"
SOURCE_NAME = "JobBoardX"


def run_ingestion():
    print("Starting ingestion...")

    initialize_database()

    run_id = start_scrape_run(SOURCE_NAME)

    try:
        html = fetch_page(SOURCE_URL)

        if not html:
            finish_scrape_run(
                run_id,
                status="failed",
                error="Could not fetch source",
            )
            print("Ingestion failed: source could not be fetched.")
            return

        jobs = parse_jobs(html)

        if not jobs:
            finish_scrape_run(
                run_id,
                status="failed",
                error="No jobs extracted",
            )
            print("Ingestion failed: no jobs extracted.")
            return

        inserted = save_jobs(jobs, SOURCE_NAME)

        finish_scrape_run(
            run_id,
            status="success",
            jobs_found=len(jobs),
            jobs_inserted=inserted,
        )

        print(f"Jobs extracted: {len(jobs)}")
        print(f"New jobs stored: {inserted}")
        print("Ingestion completed successfully.")

    except Exception as error:
        finish_scrape_run(
            run_id,
            status="failed",
            error=str(error),
        )

        print(f"Ingestion failed: {error}")


if __name__ == "__main__":
    run_ingestion()