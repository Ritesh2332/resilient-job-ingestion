from time import sleep
from curl_cffi import requests
import random
import random


def fetch_page(url, max_retries=3):
    """Fetch a page and retry when the server rate-limits us."""

    for attempt in range(max_retries):
        response = requests.get(
            url,
            impersonate="chrome",
            timeout=10
        )

        if response.status_code == 200:
            print(f"Request successful: {url}")
            return response.text

        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")

            if retry_after:
                wait_time = float(retry_after)
            else:
                base_wait = 2 ** attempt
                jitter = random.uniform(0, 0.5)
                wait_time = base_wait + jitter

            print(
                f"Rate limited (429). "
                f"Retrying in {wait_time:.1f} seconds..."
            )

            sleep(wait_time)
            continue
        print(
            f"Request failed with status "
            f"{response.status_code}"
        )
        break

    print("Could not fetch the page.")
    return None