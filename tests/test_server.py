import asyncio
from datetime import date

import pytest

from ap_resources_mcp.server import RESOURCES, get_resource, mcp, search_resources

NATIONS = {"England", "Scotland", "Wales", "Northern Ireland"}
FIELDS = {
    "id", "title", "publisher", "url", "nations", "summary",
    "review_status", "last_checked",
}


def test_entries_are_valid():
    ids = [item["id"] for item in RESOURCES]
    assert len(ids) == len(set(ids)), "IDs must be unique"
    for item in RESOURCES:
        assert set(item) == FIELDS, item["id"]
        assert item["url"].startswith("https://"), item["id"]
        assert item["nations"] and set(item["nations"]) <= NATIONS, item["id"]
        assert item["review_status"] in {"needs_review", "reviewed"}, item["id"]
        if item["review_status"] == "reviewed":
            assert date.fromisoformat(item["last_checked"]) <= date.today()
        else:
            assert item["last_checked"] is None, item["id"]


def test_search_by_keyword_and_nation():
    assert search_resources("assistant recruitment")["results"][0]["id"] == "bps-ap-standards"
    scottish = search_resources(nation="scotland")["results"]
    assert scottish and all("Scotland" in item["nations"] for item in scottish)
    assert search_resources("zzzz")["count"] == 0


def test_get_resource():
    assert get_resource("bps-ap-standards")["publisher"] == "British Psychological Society"
    with pytest.raises(ValueError):
        get_resource("missing")


def test_tools_are_available_over_mcp():
    names = {tool.name for tool in asyncio.run(mcp.list_tools())}
    assert names == {"search_resources", "get_resource"}
