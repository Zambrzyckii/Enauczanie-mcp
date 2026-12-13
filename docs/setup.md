# Setup

This page holds everything the README leaves out. The README has the short path for Linux.

## Requirements

- Python 3.10 or newer.
- Claude Code with MCP support.
- An eNauczanie account. Login is CAS-only (Moja PG), so the token comes from Moodle's
  mobile-app launch flow instead of a password.
- On Linux, `xdg-mime` for the automatic token capture. Other systems use the manual step
  below.

## Install

```bash
git clone https://github.com/Zambrzyckii/enauczanie-mcp.git
cd enauczanie-mcp
python3 -m venv .venv && .venv/bin/pip install -e .
```

On Windows the venv keeps its programs in `.venv\Scripts` instead of `.venv/bin`, so use
`.venv\Scripts\pip` here. When registering the server, replace `"$(pwd)/.venv/bin/python"`
with the full path to `.venv\Scripts\python.exe`.

## Token

`get_token.py` gets a web service token through the launch flow of the Moodle mobile app.
You log in with CAS in your browser and Moodle hands the token back through a
`moodlemobile://` link.

Register the handler for those links once. It writes a `.desktop` entry that points at this
checkout, runs `update-desktop-database` and makes the entry the default handler with
`xdg-mime`.

```bash
python3 get_token.py --install-handler
```

Then run the script whenever the token expires or the academic year changes.

```bash
python3 get_token.py
```

It prints a launch URL and keeps a random passport in `.passport`. Open the URL in your
browser, log in and accept the prompt to open the link with "Moodle Token Handler". The
handler checks the passport and writes the token to `.env` (`MOODLE_URL` and `MOODLE_TOKEN`,
file mode 600, other lines kept). It also saves the names of the web service functions that
the token may call in `functions.json` and the outcome in `token_result.txt`.

### Without xdg

On macOS, Windows and WSL open the printed URL, log in, copy the `moodlemobile://token=...`
address that the browser tries to open and pass it to the script. Read `token_result.txt` to
see whether it worked.

```bash
python3 get_token.py 'moodlemobile://token=...'
```

### New academic year

The instance is per academic year. `get_token.py` reads `MOODLE_URL` from its environment and
falls back to `https://enauczanie.pg.edu.pl/2025`. For a new year set it, for example to
`https://enauczanie.pg.edu.pl/2026`, in the environment before running the script.

## Register in Claude Code

```bash
claude mcp add enauczanie -s user -- "$(pwd)/.venv/bin/python" -m enauczanie_mcp
```

Start a new Claude Code session and ask, for example, what is due in the next two weeks,
for the grades of a course, for the latest announcements or for a review of a finished
quiz.

## Settings

The server reads these from the environment and from `.env`. A value in the environment wins.

| Setting | Meaning |
|---|---|
| `MOODLE_URL` | The Moodle instance. Required. |
| `MOODLE_TOKEN` | The web service token. Required. |
| `ENAUCZANIE_DOWNLOAD_DIR` | Where `download_file` saves files. `downloads/` in the checkout by default. |
| `ENAUCZANIE_ALLOW_WRITE` | `1` or `true` turns on [write mode](write-mode.md). |

## Prebuilt image

Each release publishes an image to GHCR and attaches a wheel and an sdist. Both hold only
the server, so the token still comes from `get_token.py` in a clone. Mount the download
folder at the same path as on the host, so the paths that `download_file` returns open
outside the container.

```bash
mkdir -p ~/enauczanie-downloads
claude mcp add enauczanie -s user -- docker run -i --rm --env-file "$(pwd)/.env" \
  --user "$(id -u):$(id -g)" \
  -e ENAUCZANIE_DOWNLOAD_DIR="$HOME/enauczanie-downloads" \
  -v "$HOME/enauczanie-downloads:$HOME/enauczanie-downloads" \
  ghcr.io/zambrzyckii/enauczanie-mcp:0.1.0
```

- The token also sits in the container's environment, where `docker inspect` shows it.
  `--env-file` passes every line of `.env`, so any other secret in that file, such as
  `OPERATOR_TOKEN`, goes in as well. Use a separate env file with only `MOODLE_URL` and
  `MOODLE_TOKEN` in that case.
- Images are built when a `v*` tag is pushed, so they follow releases and not `main`.
  Release 0.1.0 has only the 14 original read tools, so write mode and every tool added
  since need a build from a clone. Run `docker build -t enauczanie-mcp .` and use that name
  in the command above.
