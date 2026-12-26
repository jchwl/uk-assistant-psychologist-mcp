# UK Assistant Psychologist Resources (MCP)

An early skeleton of an MCP server that helps AI assistants find trustworthy
resources about assistant psychologist (AP) roles in the UK.

**Status:** skeleton. The starter entries have not been fully reviewed yet.

## What it does now

| Tool | Purpose |
|---|---|
| `search_resources` | Search the resource list by keyword and nation |
| `get_resource` | Show one resource by its ID |

Every entry links to its source and says whether a person has reviewed it.

## What it does not do

- It does not give clinical advice, and must not be given patient information.
- It does not contain psychological test questions, scoring keys or norms.
- It does not copy NICE, BPS or university content. It links to it.

It is an independent project, not affiliated with or endorsed by the BPS, NHS,
NICE, HCPC or any university.

## Where things are

- `src/ap_resources_mcp/resources.json`: the resource list (no coding needed to edit)
- `src/ap_resources_mcp/server.py`: the MCP server
- `tests/`: automatic checks, run by GitHub on every change
- `CONTRIBUTING.md`: how to help

## Run it on your computer

Needs Python 3.10 or newer. From this folder:

```
python -m pip install -e ".[dev]"
python -m pytest
ap-resources-mcp
```

The last command starts the server, which waits silently for an AI app to connect.
