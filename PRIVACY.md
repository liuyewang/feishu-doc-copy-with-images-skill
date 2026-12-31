# Privacy · 0.1.8

No telemetry, analytics, background jobs or third-party upload destinations are part of this package. The skill grants no automatic tool access. Its instructions and metadata describe the boundary. Host permission controls vary.

## Online copy

The operator runs the bundled Python script in a trusted terminal. The profile name and document ID can appear in command history and process listings. After the operator confirms read and copy rights, the script invokes the installed official Lark CLI as that user. The response may contain metadata such as comments. Only supported document XML is transformed. The script passes the new XML, including source image identifiers, to the same profile by standard input after a separate creation confirmation. It reads back only the new document identified in the receipt. No remote update, deletion, permission change or sharing command is used.

The script does not persist document files in this mode. The terminal displays identifiers, the new URL, counts and sizes. Keep those private. The CLI handles authentication, network connections and media copying. The script does not inspect credentials, enforce a network firewall, verify media ownership, or audit tenant visibility. Use a trusted CLI, official endpoints and a confirmed private default destination. Host, CLI and provider retention policies apply independently.

## Offline utilities

Only operator-selected ordinary JSON exports in a private directory directly below the system temporary directory are supported. On POSIX the directory must be owned by the current user with no group or other access. On Windows the operator must verify the temporary directory ACL. Prepare creates a new sibling XML file without replacing existing paths. Verify reads two exports in that directory. These commands do not invoke the CLI. Keep exports private and remove your own temporary files when done.
