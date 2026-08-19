# Engineering Decisions

## 1. Source Strategy

The project uses a self-hosted Flask job-board sandbox instead of scraping a real third-party job platform. This gives us a controlled environment where rate limits and markup changes can be reproduced without depending on or bypassing restrictions on an external service.

## 2. Fetching Strategy

The scraper uses `curl_cffi` for HTTP requests. The fetcher checks HTTP responses and handles rate limiting explicitly.

When the source returns HTTP 429, the scraper respects the `Retry-After` value when available and retries the request instead of immediately failing.

A bounded retry strategy is used so a permanently unavailable source does not cause an endless retry loop.

## 3. Parsing and Markup Changes

Job selectors are kept separately in `selectors.yaml` rather than being hardcoded throughout the parser.

The parser first attempts the primary selectors. If they return no valid jobs, it attempts a fallback selector set.

This allows the ingestion process to continue when the sandbox changes its HTML structure.

If both selector sets fail, the ingestion run is treated as unsuccessful rather than silently storing incomplete data.

## 4. Data Storage

SQLite was selected because the project is a small demonstration system and does not require a separate database server.

The database stores normalized job records and ingestion run information.

Duplicate jobs are prevented at the database layer, so running the ingestion process multiple times does not continuously create duplicate records.

For a production system with multiple workers or higher write volume, PostgreSQL would be a better choice.

## 5. Failure Handling

The ingestion process records the outcome of each run.

A successful run records the number of jobs found and newly inserted. A failed run records the failure status and error information.

This makes failures visible instead of allowing them to disappear silently.

## 6. Testing Strategy

The project uses pytest to test the main failure-prone components.

The tests cover:

- normal HTML parsing
- fallback parsing after markup changes
- duplicate prevention
- HTTP 429 retry behavior
- failed source handling

External HTTP requests are mocked in unit tests so the tests remain deterministic and do not depend on the local sandbox being available.

## 7. Deployment Trade-offs

The application is packaged as a single Python web service for the assessment demo.

SQLite keeps deployment simple, but its local filesystem is not suitable for persistent production storage on ephemeral hosting. A production version would move persistent data to PostgreSQL and run ingestion as a separate worker or scheduled job.

## 8. Alternatives Considered

A distributed queue such as Celery with Redis was considered but rejected for this version because it would add infrastructure that is unnecessary for the assessment-scale workload.

Similarly, a browser automation framework was not required for the current sandbox because the source can be fetched and parsed using HTTP and HTML parsing.

The design can be extended with browser-based fetching, a persistent proxy/session layer, and a distributed queue if the workload grows.
