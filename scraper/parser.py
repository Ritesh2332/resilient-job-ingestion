from pathlib import Path

import yaml
from bs4 import BeautifulSoup


SELECTORS_FILE = Path(__file__).parent / "selectors.yaml"


def load_selectors():
    with open(SELECTORS_FILE, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def extract_jobs(soup, selectors):
    jobs = []

    for card in soup.select(selectors["job_card"]):
        title_element = card.select_one(selectors["title"])
        company_element = card.select_one(selectors["company"])
        location_element = card.select_one(selectors["location"])
        description_element = card.select_one(selectors["description"])

        if not title_element or not company_element:
            continue

        jobs.append({
            "title": title_element.get_text(strip=True),
            "company": company_element.get_text(strip=True),
            "location": (
                location_element.get_text(strip=True)
                if location_element
                else ""
            ),
            "description": (
                description_element.get_text(strip=True)
                if description_element
                else ""
            ),
        })

    return jobs


def parse_jobs(html):
    soup = BeautifulSoup(html, "html.parser")
    selectors = load_selectors()

    jobs = extract_jobs(soup, selectors["primary"])

    if jobs:
        return jobs

    print("Primary selectors returned no jobs. Trying fallback selectors.")

    jobs = extract_jobs(soup, selectors["fallback"])

    if jobs:
        print("Fallback selectors successfully extracted jobs.")
        return jobs

    print("Could not extract any jobs.")
    return []