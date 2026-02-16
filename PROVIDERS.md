# YNAB Providers

## Available Types

### `ynab` — YNAB API (default)

Connects to YNAB via the official API using a personal access token.

#### Required Fields

| Field | Description |
|-------|-------------|
| `TOKEN` | YNAB personal access token |

#### Optional Fields

| Field | Default | Description |
|-------|---------|-------------|
| `TYPE` | `ynab` | Provider type |
| `BUDGET_ID` | `last-used` | Budget ID or "last-used" |
| `BASE_URL` | `https://api.ynab.com/v1` | API base URL |

## Configuration

### Multi-provider (recommended)

```env
YNAB_PROVIDER__MAIN__TYPE=ynab
YNAB_PROVIDER__MAIN__TOKEN=your-token-here
YNAB_PROVIDER__MAIN__BUDGET_ID=last-used

YNAB_PROVIDER__JOINT__TYPE=ynab
YNAB_PROVIDER__JOINT__TOKEN=other-token
YNAB_PROVIDER__JOINT__BUDGET_ID=abc123-def456
```

### Legacy (backward compatible)

```env
YNAB_API_KEY=your-token-here
MCP_YNAB_BUDGET_ID=last-used
```

If no `YNAB_PROVIDER__*` vars are set, falls back to `YNAB_API_KEY` or `MCP_YNAB_API_KEY`.

### Docker Compose Example

```yaml
services:
  mcp-ynab:
    image: mcp-ynab
    environment:
      YNAB_PROVIDER__MAIN__TOKEN: ${YNAB_TOKEN}
      YNAB_PROVIDER__MAIN__BUDGET_ID: last-used
```
