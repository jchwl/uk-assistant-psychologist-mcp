"""MCP server exposing the resource list in resources.json."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

RESOURCES = json.loads(
    Path(__file__).with_name("resources.json").read_text(encoding="utf-8")
)

mcp = FastMCP(
    "UK Assistant Psychologist Resources",
    instructions=(
        "Finds resources about UK assistant psychologist roles. Always give the "
        "source link, and tell the user when review_status is needs_review. "
        "Do not use for clinical advice or enter patient information."
    ),
)


@mcp.tool()
def search_resources(query: str = "", nation: str = "") -> dict:
    """Search resources. All words in query must match; nation is a UK nation."""
    words = query.lower().split()
    results = []
    for item in RESOURCES:
        text = f"{item['title']} {item['publisher']} {item['summary']}".lower()
        nations = [n.lower() for n in item["nations"]]
        if all(word in text for word in words) and (
            not nation or nation.strip().lower() in nations
        ):
            results.append(item)
    return {"count": len(results), "results": results}


@mcp.tool()
def get_resource(resource_id: str) -> dict:
    """Get one resource by its ID."""
    for item in RESOURCES:
        if item["id"] == resource_id:
            return item
    raise ValueError(f"No resource with ID '{resource_id}'")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
