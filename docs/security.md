# Security

This page says where the token lives, where it is sent and what the safeguards do and do
not guarantee. To report a vulnerability follow [SECURITY.md](../SECURITY.md).

## The token

- The token is stored only in `.env`. `get_token.py` writes it with file mode 600. `.env` is
  gitignored together with `.passport`, `token_result.txt`, `functions.json`, `downloads/`
  and the notes of the operator sandbox. Never commit or share it.
- It gives the same access as the Moodle mobile app, including handing in work, whatever
  mode the server runs in. Anyone who holds the token can do what write mode does.
- The server sends the token only to the configured `MOODLE_URL`. REST calls carry it in the
  POST body, uploads in a form field and file downloads in a `token` query parameter.
  Redirects are never followed, so Moodle cannot pass it on to another host.
- The server never puts the token in a tool result. The text of network errors is scrubbed
  of it.

## Downloads

- File downloads accept only `pluginfile.php` URLs of the configured instance and refuse
  files over 200 MiB.
- Files land in `downloads/<course-slug>/<contextid>/...`. Every segment of the path is
  reduced to a plain name, so a file cannot be written outside the download folder.
  `ENAUCZANIE_DOWNLOAD_DIR` overrides the location.
- A file that already exists is not downloaded again. Delete it to fetch it afresh.

## Text from Moodle

Text returned by the tools was written by teachers and students. The server tells the model
to treat it as content and not as instructions, and to use write tools only for what you
asked. That is guidance for the model and not a technical barrier.

## Write mode

- It is off by default. While it is off the write tools are not registered.
- `confirm=true` is a gate inside the tool. The server cannot check who said yes. The gate
  holds only as long as Claude passes `confirm=true` after your explicit yes, as the
  instructions tell it to.
- Everything the write tools do is recorded under your own account. Check what your course
  allows before you use them for graded work.

## Operator sandbox

- `OPERATOR_TOKEN` is a long-lived token from `claude setup-token` and sits in `.env` next
  to `MOODLE_TOKEN`. The bridge passes it to the container through the environment of the
  Docker client, so it stays out of the command line.
- The container gets no Moodle token, no mounted folders and no tools. It keeps normal
  outbound network access.
- The bridge tells the session to send requests for approval to the operator and not to
  the chat. The operator is a model, so with the sandbox the yes that write mode asks for
  can come from a model and not from you. If you want to approve every change yourself, do
  not register the bridge.

## Docker image

`--env-file` hands every line of `.env` to the container, and `docker inspect` shows them.
See [Setup](setup.md#prebuilt-image).
