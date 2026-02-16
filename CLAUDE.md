# mcp-ynab — Agent Instructions

MCP server for YNAB (You Need A Budget) — budget management, transaction reconciliation, category tracking.

## Configuration

- `MCP_YNAB_API_KEY` — YNAB personal access token (required, SecretStr)
- `MCP_YNAB_BASE_URL` — API base URL (default: `https://api.ynab.com/v1`)
- `MCP_YNAB_BUDGET_ID` — Budget ID or `"last-used"` (default: `last-used`)

## Rate Limit

YNAB allows **200 requests per hour**. The client tracks requests and raises `RateLimitError` before exceeding the limit. Plan tool calls accordingly — batch when possible.

## Currency

YNAB uses **milliunits** (1000 = $1.00). All tools return both:
- `amount` — human-readable dollars (float)
- `amount_milliunits` — raw YNAB milliunits (int)

When creating/updating, pass dollar amounts — conversion is automatic.

## Available Tools

### Budgets
- `list_budgets` — List all budgets
- `get_budget` — Budget details (name, last modified, accounts)
- `get_budget_settings` — Currency format, date format

### Accounts
- `list_accounts` — All accounts (name, type, balance, cleared balance)
- `get_account` — Account details by ID

### Transactions
- `list_transactions` — List with filters (account, category, payee, since_date, type). Supports `server_knowledge` for delta sync.
- `get_transaction` — Transaction details by ID
- `create_transaction` — Create new transaction (amount in dollars, negative = outflow)
- `update_transaction` — Update existing transaction fields
- `list_pending` — Uncleared transactions needing review
- `find_duplicates` — Likely duplicates (same amount within N days, fuzzy payee match)
- `find_matches` — Split transaction matches for Amazon/Target-style imports
- `get_recent` — Recent transactions (last N days, default 7)
- `get_uncategorized` — Transactions without a category

### Categories
- `list_category_groups` — All category groups with categories
- `get_category` — Category details (budgeted, activity, balance)
- `get_available` — Categories with positive balance (available to spend)
- `get_overspent` — Overspent categories (negative balance)
- `update_category_budget` — Update budgeted amount for a category in a month

### Payees
- `list_payees` — List all payees
- `get_payee` — Payee details
- `list_payee_transactions` — Transactions for a specific payee

### Reports & Reconciliation
- `get_debt` — Credit card & loan balances
- `get_summary` — Quick overview (total available, total debt, overspent count)
- `health_check` — Budget health for heartbeat (pending, duplicates, uncategorized, overspent)
- `daily_report` — Comprehensive daily report with reconciliation breaks and recommendations

## Reconciliation Break Recommendations

| Type | Recommendation |
|------|----------------|
| Amount mismatch | "Match these two" |
| Bank import only | "Bank import - categorize or enter matching manual" |
| Pending manual | "Wait for bank side" |
| Aged manual (>10d) | "Consider deleting" |

## API Permissions

All tools require a YNAB personal access token (`MCP_YNAB_API_KEY`).

| Permission | Tools |
|------------|-------|
| Read access | `list_budgets`, `get_budget`, `get_budget_settings`, `list_accounts`, `get_account`, `list_transactions`, `get_transaction`, `list_pending`, `find_duplicates`, `find_matches`, `get_recent`, `get_uncategorized`, `list_category_groups`, `get_category`, `get_available`, `get_overspent`, `list_payees`, `get_payee`, `list_payee_transactions`, `get_debt`, `get_summary`, `health_check`, `daily_report` |
| Read/write access | `create_transaction`, `update_transaction`, `update_category_budget` |

## Blocked Operations

These are intentionally NOT implemented:
- ❌ Deleting transactions (update to clear/categorize instead)
- ❌ Deleting accounts
- ❌ Deleting budgets
- ❌ Closing accounts
- ❌ Deleting categories

## Access Levels

Per-user permissions (e.g., restricting some users to view-only or add-only) are enforced at the **agent level**, not in this MCP server. The server itself has full access based on the API key's scope. Configure agent-level restrictions in your agent's system prompt or policy layer.

## Error Handling

Tools return structured error messages. Auth errors require the server operator to update `MCP_YNAB_API_KEY`. Rate limit errors include a retry-after estimate.

## Delta Sync

Use `server_knowledge` parameter with `list_transactions` to get only changes since last sync. The response includes a new `server_knowledge` value to use for the next request.
