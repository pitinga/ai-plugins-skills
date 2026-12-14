# Inventory contract

Use schema_version 1 and an observation timestamp in UTC. Keep local observations separate from user-facing integration and skill discovery. Include environment scope and evidence for each capability. Preserve the raw helper output under `local` if creating a combined report. Use `connectors` and `skills` arrays only for supported discovery results; otherwise use null with a limitation.

Statuses: AVAILABLE = presence established; VERIFIED = relevant functional test passed; UNAVAILABLE = a supported presence check returned absent; BLOCKED = a known attempted operation could not complete; NOT_TESTED = no test run; UNKNOWN = no reliable observation. `null` in smoke results means skipped or unavailable, not false. Do not convert a DNS failure into a claim that all networking is blocked.

Report differences only between comparable observations and scopes. Do not treat environment snapshots as stable configuration. No credentials, account identifiers, private file contents, internal instructions or hidden tool metadata. Keep real reports private; commit code and synthetic fixtures only.
