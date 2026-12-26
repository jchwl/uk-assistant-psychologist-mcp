"""MCP server exposing the resource list in resources.json."""

import json
import re
from pathlib import Path

from mcp.server.fastmcp import FastMCP

VALID_NATIONS = ("England", "Scotland", "Wales", "Northern Ireland")
VALID_CATEGORIES = (
    "standards-and-regulation",
    "career-pathways",
    "training-and-applications",
    "jobs-and-pay",
    "clinical-guidelines",
)
VALID_AUDIENCES = (
    "aspiring-ap",
    "assistant-psychologist",
    "supervisor-and-employer",
)

NATION_ALIASES = {
    "england": "England",
    "scotland": "Scotland",
    "wales": "Wales",
    "northern ireland": "Northern Ireland",
    "ni": "Northern Ireland",
    "n. ireland": "Northern Ireland",
    "n ireland": "Northern Ireland",
}

UK_SCOPE_ALIASES = {"uk", "united kingdom", "all"}
GB_SCOPE_ALIASES = {"gb", "great britain"}
GB_NATIONS = {"England", "Scotland", "Wales"}

QUERY_ALIASES = {
    "ap": ("ap",),
    "aps": ("ap", "aps"),
    "dclinpsy": ("dclinpsy", "dclinpsych", "clinpsyd", "doctorate"),
    "dclinpsych": ("dclinpsy", "dclinpsych", "clinpsyd", "doctorate"),
    "clinpsyd": ("dclinpsy", "dclinpsych", "clinpsyd", "doctorate"),
    "afc": ("afc", "agenda"),
    "ni": ("ni", "northern"),
    "caap": ("caap",),
    "cap": ("cap",),
}

RESOURCES = json.loads(
    Path(__file__).with_name("resources.json").read_text(encoding="utf-8")
)

mcp = FastMCP(
    "UK Assistant Psychologist Resources",
    instructions=(
        "Finds trustworthy resources about UK assistant psychologist roles. "
        "Use list_resources to browse by nation, category or audience, "
        "search_resources for keyword queries, and get_resource for full details "
        "of one entry. Always cite the source URL, and tell the user when "
        "review_status is needs_review. Do not use for clinical advice or "
        "enter patient information."
    ),
)


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _token_matches(word: str, tokens: set[str]) -> bool:
    if len(word) <= 3:
        return word in tokens
    return any(tok == word or tok.startswith(word) for tok in tokens)


def _any_term_matches(terms: tuple[str, ...], tokens: set[str]) -> bool:
    return any(_token_matches(term, tokens) for term in terms)


def _resolve_filters(
    nation: str, category: str, audience: str
) -> tuple[list[dict], dict]:
    """Filter RESOURCES by nation, category and audience.

    Returns (matching_items, extra_metadata). When a filter value is
    unrecognised, returns ([], {"valid_*": [...]}) so callers can guide the AI.
    """
    extra: dict = {}
    nation_key = nation.strip().lower()
    category_key = category.strip().lower()
    audience_key = audience.strip().lower()

    target_nations: set[str] | None = None
    if nation_key:
        if nation_key in UK_SCOPE_ALIASES:
            extra["note"] = (
                "Showing resources across all four UK nations. Specify "
                "England, Scotland, Wales or Northern Ireland to narrow results."
            )
        elif nation_key in GB_SCOPE_ALIASES:
            target_nations = GB_NATIONS
        elif nation_key in NATION_ALIASES:
            target_nations = {NATION_ALIASES[nation_key]}
        else:
            return [], {"valid_nations": list(VALID_NATIONS)}

    if category_key and category_key not in VALID_CATEGORIES:
        return [], {"valid_categories": list(VALID_CATEGORIES)}

    if audience_key and audience_key not in VALID_AUDIENCES:
        return [], {"valid_audiences": list(VALID_AUDIENCES)}

    filtered = []
    for item in RESOURCES:
        if target_nations is not None and not (
            target_nations & set(item["nations"])
        ):
            continue
        if category_key and item["category"] != category_key:
            continue
        if audience_key and audience_key not in item["audience"]:
            continue
        filtered.append(item)
    return filtered, extra


def _score_item(item: dict, query_words: list[str]) -> int | None:
    """Return relevance score if all query words match, or None otherwise."""
    id_and_tags = _tokenize(item["id"]) | _tokenize(" ".join(item["tags"]))
    title_tokens = _tokenize(item["title"])
    meta_tokens = _tokenize(f"{item['publisher']} {item['category']}")
    summary_tokens = _tokenize(item["summary"])
    all_tokens = id_and_tags | title_tokens | meta_tokens | summary_tokens

    score = 0
    for word in query_words:
        candidates = QUERY_ALIASES.get(word, (word,))
        if not _any_term_matches(candidates, all_tokens):
            return None
        if _any_term_matches(candidates, id_and_tags):
            score += 5
        if _any_term_matches(candidates, title_tokens):
            score += 4
        if _any_term_matches(candidates, meta_tokens):
            score += 2
        if _any_term_matches(candidates, summary_tokens):
            score += 1
        if _token_matches(word, all_tokens):
            score += 1
    return score


@mcp.tool()
def search_resources(
    query: str = "", nation: str = "", category: str = "", audience: str = ""
) -> dict:
    """Search resources by keywords and optional nation, category or audience.

    All words in query must match (with acronym support for AP, DClinPsy, NI,
    AfC, CAP and CAAP). Short terms (<=3 chars) match whole tokens only.
    """
    filtered, extra = _resolve_filters(nation, category, audience)
    if extra and any(k.startswith("valid_") for k in extra):
        return {"count": 0, "results": [], **extra}

    query_words = re.findall(r"[a-z0-9]+", query.lower())
    if not query_words:
        results = sorted(filtered, key=lambda item: item["id"])
        return {"count": len(results), "results": results, **extra}

    scored = []
    for item in filtered:
        score = _score_item(item, query_words)
        if score is not None:
            scored.append((score, item))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    results = [item for _, item in scored]
    return {"count": len(results), "results": results, **extra}


@mcp.tool()
def list_resources(
    nation: str = "", category: str = "", audience: str = ""
) -> dict:
    """Browse a compact catalogue of resources filtered by nation, category or audience."""
    filtered, extra = _resolve_filters(nation, category, audience)
    items = [
        {
            "id": item["id"],
            "title": item["title"],
            "publisher": item["publisher"],
            "category": item["category"],
            "nations": item["nations"],
            "audience": item["audience"],
            "review_status": item["review_status"],
        }
        for item in sorted(filtered, key=lambda entry: entry["id"])
    ]
    return {
        "count": len(items),
        "total": len(RESOURCES),
        "categories": list(VALID_CATEGORIES),
        "audiences": list(VALID_AUDIENCES),
        "nations": list(VALID_NATIONS),
        "resources": items,
        **extra,
    }


@mcp.tool()
def get_resource(resource_id: str) -> dict:
    """Get one resource by its ID."""
    target = resource_id.strip()
    for item in RESOURCES:
        if item["id"] == target:
            return item
    raise ValueError(f"No resource with ID '{resource_id}'")


@mcp.resource("ap-resources://catalog")
def catalog_resource() -> str:
    """Full JSON catalogue of UK assistant psychologist resources."""
    return json.dumps(RESOURCES, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
