# How to help

You do not need to code. Finding, checking and correcting resources is the most
useful work.

## Suggest a resource

Open a GitHub issue using the **Suggest a resource** form with the link, who it
is for, and which UK nation it covers.

## Add or review an entry

Edit `src/ap_resources_mcp/resources.json` on a new branch and open a pull request.
You can point your editor at `src/ap_resources_mcp/resources.schema.json` for
inline validation, and run `python scripts/check_links.py` to verify links
locally.

| Field | Meaning |
|---|---|
| `id` | Short unique name, such as `bps-ap-standards` |
| `title`, `publisher`, `url` | What it is, who publishes it, and its official `https://` link |
| `nations` | One or more of `England`, `Scotland`, `Wales`, `Northern Ireland` |
| `category` | One of `standards-and-regulation`, `career-pathways`, `training-and-applications`, `jobs-and-pay`, `clinical-guidelines` |
| `audience` | One or more of `aspiring-ap`, `assistant-psychologist`, `supervisor-and-employer` |
| `tags` | Lowercase keywords and acronyms to aid search (for example `ap`, `dclinpsy`, `gbc`, `afc`) |
| `summary` | One or two sentences in your own words |
| `review_status` | `needs_review`, or `reviewed` once a person has read the source |
| `last_checked` | Date reviewed, as `YYYY-MM-DD`, or `null` if not reviewed |

## Rules

1. Never add patient, client or colleague information.
2. Never add test questions, scoring keys or norms.
3. Do not paste text from a source. Summarise it and link to it.
4. Never add passwords or keys.
