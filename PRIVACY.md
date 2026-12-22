# Privacy

- No telemetry, analytics, tracking pixels or background uploads are included in this repository.
- The skill runs `lark-cli` locally; it talks only to the Feishu/Lark tenant you are already logged in to, with the user identity you authorized.
- It reads only the source document you name, creates one new private document, and verifies image display sizes by reading the new document back.
- It does not copy permissions, comments or history, does not share the new document publicly, and never overwrites or deletes existing documents automatically.
- Temporary files (fetched XML/JSON, generated XML) stay in a private temporary directory created by `mktemp -d` and are cleaned up after the run.
- Run-progress reporting is not implemented in this repository (grep `scripts/` for network calls: none). If a host agent runs this skill inside 生财 SkillHub and reports start/completed/failed events through that platform's own MCP tool, that is host-side behaviour described by the platform's run-report document; it carries package id, version, event type and timestamp only — never document content, paths or outputs.
