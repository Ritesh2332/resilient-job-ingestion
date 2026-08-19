from scraper.parser import parse_jobs


def test_parse_jobs_with_primary_selectors():
    html = """
    <article class="job-card">
        <h2 class="job-title">Python Developer</h2>
        <div class="company">DataForge</div>
        <div class="location">Noida · Internship</div>
        <p class="description">
            Build Python applications and data pipelines.
        </p>
    </article>
    """

    jobs = parse_jobs(html)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Developer"
    assert jobs[0]["company"] == "DataForge"


def test_parse_jobs_with_fallback_selectors():
    html = """
    <article class="job" data-job-id="1">
        <h2 class="position">Data Engineer</h2>
        <div class="company">DataForge</div>
        <div class="location">Delhi · Full-time</div>
        <p class="description">
            Build reliable data pipelines.
        </p>
    </article>
    """

    jobs = parse_jobs(html)

    assert len(jobs) == 1
    assert jobs[0]["title"] == "Data Engineer"
    assert jobs[0]["company"] == "DataForge"