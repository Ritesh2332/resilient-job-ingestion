from unittest.mock import patch

from scraper.ingest import run_ingestion

def test_failed_fetch_is_recorded():
    with patch(
        "scraper.ingest.fetch_page",
        return_value=None,
    ), patch(
        "scraper.ingest.initialize_database"
    ), patch(
        "scraper.ingest.start_scrape_run",
        return_value=1,
    ), patch(
        "scraper.ingest.finish_scrape_run"
    ) as finish_run:

        run_ingestion()

    finish_run.assert_called_once_with(
        1,
        status="failed",
        error="Could not fetch source",
    )
