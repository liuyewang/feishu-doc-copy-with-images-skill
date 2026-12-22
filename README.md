# Feishu Doc Copy with Images

[![CI](https://github.com/liuyewang/feishu-doc-copy-with-images-skill/actions/workflows/test.yml/badge.svg)](https://github.com/liuyewang/feishu-doc-copy-with-images-skill/actions/workflows/test.yml)
[![skills.sh](https://skills.sh/b/liuyewang/feishu-doc-copy-with-images-skill)](https://skills.sh/liuyewang/feishu-doc-copy-with-images-skill/feishu-doc-copy-with-images)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)

**Hand over a Feishu/Lark document you are allowed to copy and say "copy it to a new private doc without stretching the images" → you get ① a new private document ② a verification report.**

![Feishu Doc Copy with Images: terminal output and verification report from a real run](https://search01.shengcaiyoushu.com/skillhub/readme/u225977/skl_feishu-doc-copy-with-images/0edee0bb236c42c79cb7442978cc641d.png)

Copy an authorized Feishu or Lark document into a **new private document** and verify that images keep their display sizes. Built for the case where a normal copy/paste or markdown round-trip stretches or shrinks images.

> How it runs: local `lark-cli` only; no telemetry; one new private document only — never overwrites, deletes or auto-shares.

[中文说明](README.zh-CN.md)

## Who it is for

- People who have a Feishu/Lark document they are allowed to copy and want a faithful local copy with correctly sized images.
- Agents that need a repeatable, verifiable document-copy procedure instead of ad-hoc markdown pasting.

Not for: bypassing document copy restrictions, copying comments/permissions/history, bulk migration, or cross-tenant embedded content.

## What you get

- One new private Feishu/Lark document created from the source document's XML.
- A verification report: new document URL, image count, display sizes compared with the source, and text checks.
- A clear "not passed" report if image sizes or text differ; the source and the copy are kept untouched.

## Before you start

Requirements:

- Python 3.9+: <https://www.python.org/downloads/>
- Node.js ≥16: <https://nodejs.org/>
- Feishu's open-source `lark-cli`: <https://github.com/larksuite/cli>, logged in with a user identity that can read the source document and create a new one.

The self-built app needs cloud-document read/write permission and must be able to read the source doc and create documents. If `lark-cli` is missing, not initialized, not logged in, or lacks permission, stop and ask the user to finish installation/authorization; do not use another write path or fabricate results.

1. Install the pinned CLI version: `npm install -g @larksuite/cli@1.0.101`, then confirm `lark-cli --version` works.
2. Initialize your app config: `lark-cli config init --app-id <YOUR_APP_ID> --app-secret-stdin --brand feishu`; paste the app secret from stdin and never write it to a file or chat.
3. Log in with a user identity (use `<PROFILE>` of your own): `lark-cli auth login --profile <PROFILE> --domain docs`, then confirm with `lark-cli auth status --profile <PROFILE>` that the user identity is valid and can read the source doc and create documents.
4. Pass the same profile (or your default profile) when running the commands in `SKILL.md`; if not the default, add `--profile <PROFILE>` to each `lark-cli` command.

First-run check:
1. `lark-cli --version` prints a version.
2. `lark-cli auth status --profile <PROFILE>` shows a usable user identity.
3. Run a read-only `docs +fetch` on a document you definitely can read and confirm you get XML before copying anything.

## How to use it

Ask your agent:

- "Copy this Feishu doc to a new private doc and keep the images from stretching: <link>"
- "Duplicate this Lark document with images and verify the image sizes: <link>"

The skill fetches the source as XML, converts it to the create payload, creates the new document, fetches the copy back, and verifies image display sizes before reporting. Confirm the target account and that the user asked for a copy before creating one; if the result is unclear, check the document list instead of retrying creation automatically.

## Known limits

- Only ordinary text-and-image documents; complex embeds, cross-tenant images and references are not guaranteed to migrate.
- Permissions, comments and version history are not copied.
- The new document is created private by default and is never shared automatically.
- Marked as a trial version: verified on the author's own tenant, not yet across many tenants.

## Privacy

No telemetry, analytics or third-party uploads. The skill only runs local `lark-cli` commands against the Feishu/Lark tenant you are logged in to; temporary XML/JSON files stay in a private `mktemp -d` directory and are cleaned up. The package contains no reporting code; if your host agent runs it inside 生财 SkillHub, that host may report start/completed/failed events (package id, version, event type, timestamp only) through the platform's own MCP tool — see [PRIVACY.md](PRIVACY.md).

## License

MIT
