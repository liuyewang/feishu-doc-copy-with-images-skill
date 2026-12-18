# Privacy

- No telemetry, analytics, tracking pixels or background uploads are included in this repository.
- The skill runs `lark-cli` locally; it talks only to the Feishu/Lark tenant you are already logged in to, with the user identity you authorized.
- It reads only the source document you name, creates one new private document, and verifies image display sizes by reading the new document back.
- It does not copy permissions, comments or history, does not share the new document publicly, and never overwrites or deletes existing documents automatically.
- Temporary files (fetched XML/JSON, generated XML) stay in a private temporary directory created by `mktemp -d` and are cleaned up after the run.
