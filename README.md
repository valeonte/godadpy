# godadpy

A small Python tool that keeps a GoDaddy DNS A record in sync with your machine's current public IP. Useful for home servers or workstations with a dynamic IP — run it on a schedule to get poor-man's dynamic DNS.

## How it works

1. Fetches your current public IP from [ipify](https://www.ipify.org/)
2. Fetches the IP currently registered in GoDaddy for your configured hostname
3. If they match, exits quietly — nothing to do
4. If they differ, sends a PUT to the GoDaddy API to update the record
5. Re-fetches to verify the update took effect
6. Retries any failed HTTP call up to 10 times (20 s apart) before giving up

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (dependency/environment manager)
- A GoDaddy API key and secret — generate one at the [GoDaddy Developer Portal](https://developer.godaddy.com/)

## Installation

```bash
git clone https://github.com/your-username/godadpy.git
cd godadpy
uv sync
```

## Configuration

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

```dotenv
GODADDY_HOSTNAME=home          # subdomain to update (the part before your domain)
GODADDY_DOMAIN=example.com     # your domain
GODADDY_API_KEY=your_key
GODADDY_API_SECRET=your_secret
```

All variables can also be set as regular environment variables — `.env` is optional.

### Optional overrides

| Variable | Default | Description |
|---|---|---|
| `GODADDY_RECORD_TYPE` | `A` | DNS record type |
| `GODADDY_TTL` | `3600` | TTL in seconds |
| `GODADDY_MAX_RETRIES` | `10` | Max HTTP retries |
| `GODADDY_RETRY_DELAY` | `20.0` | Seconds between retries |

## Usage

```bash
uv run godadpy
```

Or via the module directly:

```bash
uv run python -m godadpy
```

### Running on a schedule

**Windows Task Scheduler** — create a basic task with the action:

```
Program: C:\Users\<you>\.local\bin\uv.exe
Arguments: run --project C:\Repos\godadpy godadpy
```

**Linux/macOS cron** — add to crontab (`crontab -e`):

```cron
*/15 * * * * cd /path/to/godadpy && uv run godadpy
```

## Development

Install dev dependencies (included in `uv sync` by default):

```bash
uv sync --dev
```

Run tests:

```bash
uv run pytest -v
```

Lint:

```bash
uv run ruff check src/ tests/
```

## Project structure

```
src/godadpy/
  config.py      — configuration loading from environment / .env
  client.py      — GoDaddy API + ipify HTTP client with retry logic
  updater.py     — orchestration: compare IPs, update, verify
  __main__.py    — CLI entry point
tests/
  test_client.py
  test_updater.py
  test_config.py
```

## License

MIT
