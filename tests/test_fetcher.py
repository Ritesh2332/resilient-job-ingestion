from unittest.mock import MagicMock, patch

from scraper.fetcher import fetch_page


def test_fetcher_retries_after_rate_limit():
    rate_limited = MagicMock()
    rate_limited.status_code = 429
    rate_limited.headers = {"Retry-After": "1"}

    successful = MagicMock()
    successful.status_code = 200
    successful.text = "<html>jobs</html>"

    with patch(
        "scraper.fetcher.requests.get",
        side_effect=[rate_limited, successful],
    ) as mock_get, patch(
        "scraper.fetcher.sleep"
    ) as mock_sleep:

        result = fetch_page("http://example.com")

    assert result == "<html>jobs</html>"
    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(1)