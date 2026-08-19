from scraper.database import (
    get_connection,
    initialize_database,
    save_jobs,
)


def test_duplicate_jobs_are_not_inserted(tmp_path, monkeypatch):
    database_path = tmp_path / "test.db"

    import scraper.database as database

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        database_path,
    )

    initialize_database()

    jobs = [
        {
            "title": "Python Developer",
            "company": "DataForge",
            "location": "Noida",
            "description": "Build Python applications.",
        }
    ]

    first_insert = save_jobs(jobs, "JobBoardX")
    second_insert = save_jobs(jobs, "JobBoardX")

    assert first_insert == 1
    assert second_insert == 0

    connection = get_connection()

    count = connection.execute(
        "SELECT COUNT(*) FROM jobs"
    ).fetchone()[0]

    connection.close()

    assert count == 1