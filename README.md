# enauczanie-mcp

[![Release](https://img.shields.io/github/v/release/Zambrzyckii/Enauczanie-mcp)](https://github.com/Zambrzyckii/Enauczanie-mcp/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

![Python](https://img.shields.io/badge/Python_3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?style=for-the-badge&logo=claude&logoColor=white)

Local MCP server that lets Claude Code use your account on eNauczanie PG, the Moodle
platform of Gdańsk University of Technology. It works with your own web service token,
which gives the same access as the Moodle mobile app. By default it only reads and changes
nothing in Moodle.

## Run it

You need Python 3.10 or newer, Claude Code and an eNauczanie account. The steps are for
Linux. For macOS, Windows, WSL and Docker see [docs/setup.md](docs/setup.md).

1. Install it.

   ```bash
   git clone https://github.com/Zambrzyckii/enauczanie-mcp.git
   cd enauczanie-mcp
   python3 -m venv .venv && .venv/bin/pip install -e .
   ```

2. Get a token. Register the link handler once, then run the script. Open the URL it
   prints, log in and accept the prompt to open the link with "Moodle Token Handler".

   ```bash
   python3 get_token.py --install-handler
   python3 get_token.py
   ```

3. Register the server, then start a new Claude Code session and ask what is due in the
   next two weeks.

   ```bash
   claude mcp add enauczanie -s user -- "$(pwd)/.venv/bin/python" -m enauczanie_mcp
   ```

## What it can do

It reads your courses, deadlines, grades, forums, quizzes, calendar and messages, and an
opt-in write mode adds tools that work like Moodle's own buttons.

## Documentation

- [Setup](docs/setup.md) covers other systems, Docker and a new academic year.
- [Tools](docs/tools.md) lists every read tool.
- [Write mode](docs/write-mode.md) explains the tools that change Moodle.
- [Operator sandbox](docs/operator-sandbox.md) describes the optional second Claude in Docker.
- [How it works](docs/architecture.md) has the diagram and the source layout.
- [Security](docs/security.md) covers the token and the limits.

MIT, see [LICENSE](LICENSE).
