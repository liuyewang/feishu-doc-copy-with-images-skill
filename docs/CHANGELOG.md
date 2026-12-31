# Changelog

## 0.1.8

- Removed external policy instructions and event metadata from the public distribution.
- Require interactive consent before reading and again before creating one document. Restrict the CLI to the confirmed profile, authorized source, single creation and receipt-bound verification.
- Validate XML tags and attributes, limit media to embedded image identifiers and confine offline exports to a private temporary directory. Added regression tests and bundled the MIT license.

## 0.1.7

- Privacy wording now discloses host-side run-progress reporting explicitly (the package ships no reporting code), resolving the contradiction that Snyk flagged as E004 on skills.sh.

## 0.1.6

- Fixed install links that were swallowed by full-width parentheses: SKILL.md and both READMEs now list Python / Node.js / lark-cli URLs on their own lines.
- English README: CI and skills.sh badges, a one-line "say → get" opener, and the real-run screenshot.

## 0.1.5

- Force UTF-8 on stdout/stderr so Chinese messages are not backslash-escaped on Windows; CLI tests decode as UTF-8.

## 0.1.4

- CLI errors are now Chinese with a next step instead of a Python traceback: missing input file, non-JSON input, missing `data.document.content`, XML that cannot be parsed, an existing output file (never overwritten), and a verify mismatch (reports source/copy image counts). Three CLI tests added.

## 0.1.3

- Newcomer-focused README/SKILL polish: profile note, first-run check, temp cleanup and DEST wording; README aligned with permissions and missing-tool handling.

## 0.1.2

- Document Python/Node official sources and lark-cli version check; align trial-version wording with README and describe handling when lark-cli or permissions are unavailable (SkillHub K6).

## 0.1.1

- Document lark-cli official repository, pinned install, init/login steps, permissions and missing-tool handling (SkillHub K6).

## 0.1.0 (unreleased)

- Initial public preparation of the Feishu/Lark image-preserving document copy skill.
- Removed the optional repeat-use measurement script; the package has no telemetry or third-party upload.
