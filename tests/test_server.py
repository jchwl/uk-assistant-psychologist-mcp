import asyncio
from datetime import date
import json
from pathlib import Path

import pytest

from ap_resources_mcp.server import (
    RESOURCES,
    VALID_AUDIENCES,
    VALID_CATEGORIES,
    VALID_NATIONS,
    get_resource,
    list_resources,
    mcp,
    search_resources,
)

FIELDS = {
    "id",
    "title",
    "publisher",
    "url",
    "nations",
    "category",
    "audience",
    "tags",
    "summary",
    "review_status",
    "last_checked",
}


def test_entries_are_valid():
    ids = [item["id"] for item in RESOURCES]
    urls = [item["url"] for item in RESOURCES]
    assert len(ids) == len(set(ids)), "IDs must be unique"
    assert len(urls) == len(set(urls)), "URLs must be unique"

    valid_nations = set(VALID_NATIONS)
    valid_categories = set(VALID_CATEGORIES)
    valid_audiences = set(VALID_AUDIENCES)

    for item in RESOURCES:
        assert set(item) == FIELDS, item["id"]
        assert item["url"].startswith("https://"), item["id"]
        assert item["nations"] and set(item["nations"]) <= valid_nations, item["id"]
        assert item["category"] in valid_categories, item["id"]
        assert item["audience"] and set(item["audience"]) <= valid_audiences, item["id"]
        assert item["tags"] and all(
            isinstance(tag, str) and tag and tag == tag.lower()
            for tag in item["tags"]
        ), item["id"]
        assert item["review_status"] in {"needs_review", "reviewed"}, item["id"]
        if item["review_status"] == "reviewed":
            assert date.fromisoformat(item["last_checked"]) <= date.today()
        else:
            assert item["last_checked"] is None, item["id"]

    # Every UK nation must have at least one nation-specific resource.
    for nation in VALID_NATIONS:
        specific = [
            item
            for item in RESOURCES
            if nation in item["nations"] and len(item["nations"]) < len(VALID_NATIONS)
        ]
        assert specific, f"Missing nation-specific resources for {nation}"


def test_search_by_keyword_and_nation():
    assert search_resources("assistant recruitment")["results"][0]["id"] == "bps-ap-standards"

    scottish = search_resources(nation="scotland")["results"]
    assert scottish and all("Scotland" in item["nations"] for item in scottish)
    assert search_resources("zzzz")["count"] == 0

    # Short terms match whole tokens only (no 'AP' inside 'apprenticeship').
    ap_ids = {item["id"] for item in search_resources("AP")["results"]}
    assert "bps-ap-standards" in ap_ids
    assert "cap-apprenticeship-standard" not in ap_ids

    # Acronym expansion finds doctorate resources across naming variants.
    dclinpsy_ids = {item["id"] for item in search_resources("DClinPsy")["results"]}
    assert {
        "oxford-dclinpsy-faqs",
        "clearing-house-dclinpsy",
        "qub-dclinpsych-ni",
    } <= dclinpsy_ids

    # Nation aliases and invalid filters.
    ni_ids = {item["id"] for item in search_resources(nation="NI")["results"]}
    assert "qub-dclinpsych-ni" in ni_ids

    uk_res = search_resources(nation="UK")
    assert uk_res["count"] == len(RESOURCES)
    assert "note" in uk_res

    bad_nation = search_resources(nation="Atlantis")
    assert bad_nation["count"] == 0
    assert bad_nation["valid_nations"] == list(VALID_NATIONS)

    # Category and audience filters.
    jobs = search_resources(category="jobs-and-pay")["results"]
    assert jobs and all(item["category"] == "jobs-and-pay" for item in jobs)
    supervisors = search_resources(audience="supervisor-and-employer")["results"]
    assert supervisors and all(
        "supervisor-and-employer" in item["audience"] for item in supervisors
    )


def test_list_resources():
    all_res = list_resources()
    assert all_res["count"] == len(RESOURCES)
    assert all_res["total"] == len(RESOURCES)
    assert all_res["categories"] == list(VALID_CATEGORIES)
    assert all_res["audiences"] == list(VALID_AUDIENCES)
    assert all_res["nations"] == list(VALID_NATIONS)
    assert set(all_res["resources"][0]) == {
        "id",
        "title",
        "publisher",
        "category",
        "nations",
        "audience",
        "review_status",
    }

    wales = list_resources(nation="Wales")
    assert wales["resources"] and all(
        "Wales" in item["nations"] for item in wales["resources"]
    )

    training = list_resources(category="training-and-applications")
    assert training["resources"] and all(
        item["category"] == "training-and-applications" for item in training["resources"]
    )


def test_get_resource():
    assert get_resource("bps-ap-standards")["publisher"] == "British Psychological Society"
    assert get_resource(" bps-ap-standards ")["id"] == "bps-ap-standards"
    with pytest.raises(ValueError):
        get_resource("missing")


def test_tools_and_resources_are_available_over_mcp():
    tool_names = {tool.name for tool in asyncio.run(mcp.list_tools())}
    assert tool_names == {"search_resources", "list_resources", "get_resource"}

    resource_uris = {str(res.uri) for res in asyncio.run(mcp.list_resources())}
    assert "ap-resources://catalog" in resource_uris


def test_json_schema_matches_server_constants():
    schema_path = (
        Path(__file__).resolve().parent.parent
        / "src"
        / "ap_resources_mcp"
        / "resources.schema.json"
    )
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    item_schema = schema["items"]
    props = item_schema["properties"]

    assert set(item_schema["required"]) == FIELDS
    assert tuple(props["nations"]["items"]["enum"]) == VALID_NATIONS
    assert tuple(props["category"]["enum"]) == VALID_CATEGORIES
    assert tuple(props["audience"]["items"]["enum"]) == VALID_AUDIENCES
