from flask import Flask, render_template, jsonify, request
from time import time
import sys
import os

# Add the parent directory to sys.path so we can import 'scraper'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scraper.database import (
    get_jobs,
    get_scrape_runs,
    initialize_database,
)

app = Flask(__name__)

MARKUP_VERSION = "normal"
@app.route("/admin/markup/<version>")
def change_markup(version):
    global MARKUP_VERSION

    if version not in ("normal", "changed"):
        return jsonify({"error": "Invalid markup version"}), 400

    MARKUP_VERSION = version

    return jsonify({
        "markup_version": MARKUP_VERSION
    })


JOBS = [
    {
        "id": 1,
        "title": "Software Engineer",
        "company": "Acme Technologies",
        "location": "Delhi",
        "type": "Full-time",
        "description": "Build scalable backend services and APIs.",
    },
    {
        "id": 2,
        "title": "Data Analyst",
        "company": "Insight Labs",
        "location": "Bangalore",
        "type": "Full-time",
        "description": "Analyze business data and create actionable insights.",
    },
    {
        "id": 3,
        "title": "Machine Learning Engineer",
        "company": "Nova AI",
        "location": "Hyderabad",
        "type": "Full-time",
        "description": "Develop and deploy machine learning systems.",
    },
    {
        "id": 4,
        "title": "Frontend Developer",
        "company": "Pixel Works",
        "location": "Pune",
        "type": "Full-time",
        "description": "Build responsive web applications.",
    },
    {
        "id": 5,
        "title": "Python Developer",
        "company": "DataForge",
        "location": "Noida",
        "type": "Internship",
        "description": "Develop Python applications and data pipelines.",
    },
]

# Simple in-memory request tracking for the sandbox.
request_log = {}

RATE_LIMIT = 5
WINDOW = 10


def is_rate_limited(client_ip):
    now = time()

    timestamps = request_log.get(client_ip, [])

    # Keep only requests from the current time window.
    timestamps = [
        timestamp
        for timestamp in timestamps
        if now - timestamp < WINDOW
    ]

    if len(timestamps) >= RATE_LIMIT:
        request_log[client_ip] = timestamps
        return True

    timestamps.append(now)
    request_log[client_ip] = timestamps

    return False


@app.before_request
def protect_source():
    if is_rate_limited(request.remote_addr):
        response = jsonify({
            "error": "Too many requests",
            "message": "Rate limit exceeded. Try again later."
        })

        response.status_code = 429
        response.headers["Retry-After"] = "5"

        return response


@app.route("/")
def home():
    return render_template(
        "index.html",
        jobs=JOBS,
        markup_version=MARKUP_VERSION
    )


@app.route("/api/jobs")
def api_jobs():
    return jsonify(JOBS)


@app.route("/api/stored-jobs")
def stored_jobs():
    jobs = get_jobs()

    return jsonify([
        {
            "title": job[0],
            "company": job[1],
            "location": job[2],
            "description": job[3],
            "source": job[4],
            "scraped_at": job[5],
        }
        for job in jobs
    ])


@app.route("/api/runs")
def scrape_runs():
    runs = get_scrape_runs()

    return jsonify([
        {
            "id": run[0],
            "source": run[1],
            "started_at": run[2],
            "completed_at": run[3],
            "status": run[4],
            "jobs_found": run[5],
            "jobs_inserted": run[6],
            "error": run[7],
        }
        for run in runs
    ])


@app.route("/api/health")
def health():
    initialize_database()

    return jsonify({
        "status": "healthy",
        "source": "JobBoardX",
        "database": "connected",
    })


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)