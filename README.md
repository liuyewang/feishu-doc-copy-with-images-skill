# Feishu Doc Copy with Images

[中文说明](README.zh-CN.md) · [Privacy](PRIVACY.md) · [MIT](LICENSE)

Version 0.1.8 helps you create one authorized Feishu/Lark document with scaled image dimensions, then checks the displayed sizes and normalized text. Use it for ordinary text and embedded images when copy and paste stretches pictures.

## Before copying

Use a trusted local installation of Python 3.9+ and the official [Lark CLI](https://github.com/larksuite/cli) with a logged-in user profile. The CLI must support XML via standard input, user identity in JSON receipts and document IDs. You need access to read and copy the source and its images, create a document and read it back. Stop if copying is restricted, permissions are unclear or the profile’s default destination is not confirmed private. The script cannot check sharing defaults or copy restrictions.

## Run it yourself

In [the skill directory](skills/feishu-doc-copy-with-images), replace PROFILE with your verified CLI profile and DOCX_ID with the source ID from the authorized document’s /docx/ path. Never paste a URL, secret or extra flags. Both arguments start with a letter or digit and use only ASCII letters, digits, underscores and hyphens (maximum 128 characters).

```sh
python3 -I scripts/images.py copy PROFILE DOCX_ID
```

1. Check the profile and ID. Type READ to fetch one source through the CLI.
2. Check the image count and destination. Type CREATE to send the converted XML once with the same profile and verify the new document. Any other input cancels. Agents must not enter confirmations.
3. Inspect the returned link, visibility and image rendering yourself. A mismatch leaves both documents untouched. If creation times out, warns or returns an unclear result, first check your document list manually. Never retry automatically.

Only ordinary formatting and token-based images are supported. Links, external pictures, local media paths, attachments and unknown markup stop the copy. Permissions, comments and version history are not transferred. Comparison covers whitespace-normalized text and ordered image dimensions, not byte identity, layout or ownership. Trial release, tested offline with synthetic examples.

## Privacy

No telemetry. The script uses the installed CLI for Feishu/Lark communication and keeps online document content in memory. Identifiers can appear in process listings and shell history. Keep the resulting link private. [Privacy details](PRIVACY.md) cover CLI trust and local files.

## Optional offline checks

For exports you own, create a private directory directly inside the system temporary directory (on POSIX use mode 0700). Within that directory, run the script by absolute path with `prepare source.json copy.xml` or `verify source.json result.json`. Inputs must be regular, unlinked JSON files up to 16 MiB containing data.document.content. Prepare exclusively creates a sibling XML file. Clean up your own exports after use. Online copy accepts no local file input.
