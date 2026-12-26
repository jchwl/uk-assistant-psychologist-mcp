# UK Assistant Psychologist Resources (MCP)

An early skeleton of an MCP server that helps AI assistants find trustworthy
resources about assistant psychologist (AP) roles in the UK.

**Status:** early catalogue. All entries are currently marked `needs_review`
until a person checks each source directly.

## What it does now

| Tool | Purpose |
|---|---|
| `search_resources` | Search by keyword (with UK acronym support) and optional `nation`, `category` or `audience` filters |
| `list_resources` | Browse a compact catalogue of resources filtered by `nation`, `category` or `audience` |
| `get_resource` | Show one full resource entry by its ID |

It also exposes the full JSON catalogue as the MCP resource
`ap-resources://catalog`.

Every entry links to its official source and says whether a person has reviewed
it.

## What it does not do

- It does not give clinical advice, and must not be given patient information.
- It does not contain psychological test questions, scoring keys or norms.
- It does not copy NICE, BPS or university content. It links to it.

It is an independent project, not affiliated with or endorsed by the BPS, NHS,
NICE, HCPC or any university.

## Where things are

- `src/ap_resources_mcp/resources.json`: the resource list (no coding needed to edit)
- `src/ap_resources_mcp/resources.schema.json`: JSON Schema for editor validation of `resources.json`
- `src/ap_resources_mcp/server.py`: the MCP server
- `scripts/check_links.py`: stdlib-only link checker (run `python scripts/check_links.py` locally, or via the manual/weekly workflow in `.github/workflows/links.yml`)
- `tests/`: automatic checks, run by GitHub on every change
- `CONTRIBUTING.md`: how to help

## Run it on your computer

Needs Python 3.10 or newer.

### Option A: `uv` (recommended)

```bash
uv run --no-project --with-editable ".[dev]" pytest -v
uv --directory /path/to/uk-assistant-psychologist-mcp run ap-resources-mcp
```

### Option B: standard Python virtual environment

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -v
ap-resources-mcp
```

The final command starts the server over stdio, waiting silently for an AI app
to connect.

## Connect to an AI client

Replace `/path/to/uk-assistant-psychologist-mcp` with the absolute path to your
local clone.

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "uk-ap-resources": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/uk-assistant-psychologist-mcp",
        "run",
        "ap-resources-mcp"
      ]
    }
  }
}
```

### Cursor / VS Code / Antigravity (`mcpServers`)

```json
{
  "mcpServers": {
    "uk-ap-resources": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/uk-assistant-psychologist-mcp",
        "run",
        "ap-resources-mcp"
      ]
    }
  }
}
```

If you prefer not to use `uv`, set `"command"` to the path of the
`ap-resources-mcp` executable inside your `.venv` (for example
`/path/to/uk-assistant-psychologist-mcp/.venv/bin/ap-resources-mcp` or
`...\.venv\Scripts\ap-resources-mcp.exe` on Windows) and omit `"args"`.
