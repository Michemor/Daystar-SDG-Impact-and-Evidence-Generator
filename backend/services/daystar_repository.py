from datetime import date
import re
from urllib.parse import quote

import requests


REPOSITORY = "https://repository.daystar.ac.ke"
SEARCH_URL = f"{REPOSITORY}/server/api/discover/search/objects"
PUBLICATION_TYPES = {
    "article": "journal",
    "journal article": "journal",
    "thesis": "thesis",
    "dissertation": "thesis",
    "book": "book",
    "book chapter": "book",
    "conference paper": "conference",
    "conference proceedings": "conference",
}


def search_page(page, size, collection=None):
    params = {"page": page, "size": size, "sort": "dc.date.issued,DESC"}
    if collection:
        params["scope"] = str(collection)
    else:
        params["query"] = "dc.type:Article"
    response = requests.get(SEARCH_URL, params=params, timeout=30)
    response.raise_for_status()
    result = response.json()["_embedded"]["searchResult"]
    return result.get("_embedded", {}).get("objects", []), result["page"]["totalPages"]


def publication_metadata(hit):
    item = hit["_embedded"]["indexableObject"]
    metadata = item.get("metadata", {})

    def values(key):
        return [value["value"].strip() for value in metadata.get(key, []) if value.get("value", "").strip()]

    def first(key):
        return next(iter(values(key)), "")

    kind = next((PUBLICATION_TYPES[value.casefold()] for value in values("dc.type")
                 if value.casefold() in PUBLICATION_TYPES), None)
    title = first("dc.title") or item.get("name", "")
    handle = item.get("handle", "")
    if not kind or not title or not re.fullmatch(r"[A-Za-z0-9.]+/\d+", handle):
        return None

    issued = first("dc.date.issued")
    try:
        publication_date = date.fromisoformat(issued) if len(issued) == 10 else None
    except ValueError:
        publication_date = None
    year = int(issued[:4]) if re.fullmatch(r"[1-9]\d{3}", issued[:4]) else None
    doi = None
    for identifier in values("dc.identifier.doi") + values("dc.identifier.uri"):
        match = re.fullmatch(r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*)?(10\.\d{4,9}/\S+)", identifier, re.I)
        if match and len(match[1]) <= 100:
            doi = match[1].casefold()
            break

    return {
        "source_identifier": f"daystar:{handle}",
        "title": title[:500],
        "abstract": first("dc.description.abstract"),
        "url": f"{REPOSITORY}/handle/{quote(handle, safe='/')}",
        "date": publication_date,
        "year": year,
        "doi": doi,
        "type": kind,
        "journal_name": first("dc.relation.ispartof")[:255],
        "raw_metadata": {
            "authors": values("dc.contributor.author") or values("dc.creator"),
            "issued": issued,
            "source_types": values("dc.type"),
        },
    }
