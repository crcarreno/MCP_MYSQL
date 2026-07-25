# Changelog

## [1.0.0] - 2026-07-24

### Initial release
- MCP server with FastMCP for MySQL/MariaDB.
- `config.json` — Dynamic connection configuration (host, port, user, password).
- `ConfigManager` — Read, write, validate and build connection parameters.
- `get_config`, `set_config`, `configure_connection`, `test_connection` — Connection management tools.
- Database object exploration (tables, procedures, functions, foreign keys).
- `execute_query` (read-only SELECT/CTE).
- `execute_dml` (INSERT/UPDATE/DELETE with confirmation).
- `execute_ddl` (CREATE/ALTER with automatic versioned migrations).
- `MigrationService` — persists `Current.sql`, creates versioned migrations, logs changes to `Changes.jsonl`.
