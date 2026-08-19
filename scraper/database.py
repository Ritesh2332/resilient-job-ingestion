import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).parent.parent / "data" / "jobs.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT,
            description TEXT,
            source TEXT NOT NULL,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(title, company, location, source)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS scrape_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            status TEXT NOT NULL,
            jobs_found INTEGER DEFAULT 0,
            jobs_inserted INTEGER DEFAULT 0,
            error TEXT
        )
    """)

    connection.commit()
    connection.close()


def start_scrape_run(source):
    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO scrape_runs (source, status)
        VALUES (?, ?)
        """,
        (source, "running"),
    )

    run_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return run_id


def finish_scrape_run(
    run_id,
    status,
    jobs_found=0,
    jobs_inserted=0,
    error=None,
):
    connection = get_connection()

    connection.execute(
        """
        UPDATE scrape_runs
        SET
            completed_at = CURRENT_TIMESTAMP,
            status = ?,
            jobs_found = ?,
            jobs_inserted = ?,
            error = ?
        WHERE id = ?
        """,
        (
            status,
            jobs_found,
            jobs_inserted,
            error,
            run_id,
        ),
    )

    connection.commit()
    connection.close()


def save_jobs(jobs, source):
    connection = get_connection()

    inserted = 0

    for job in jobs:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO jobs
            (title, company, location, description, source)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                job["title"],
                job["company"],
                job["location"],
                job["description"],
                source,
            ),
        )

        if cursor.rowcount > 0:
            inserted += 1

    connection.commit()
    connection.close()

    return inserted


def get_jobs():
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            title,
            company,
            location,
            description,
            source,
            scraped_at
        FROM jobs
        ORDER BY scraped_at DESC
    """)

    jobs = cursor.fetchall()

    connection.close()

    return jobs


def get_scrape_runs():
    connection = get_connection()

    cursor = connection.execute("""
        SELECT
            id,
            source,
            started_at,
            completed_at,
            status,
            jobs_found,
            jobs_inserted,
            error
        FROM scrape_runs
        ORDER BY id DESC
    """)

    runs = cursor.fetchall()

    connection.close()

    return runs