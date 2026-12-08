# Reproduce the validated ChatGPT Library binary upload

This runbook belongs to the existing GitHubBinaryTransfer skill package (stable ID github-upload-binary). It is an agent-executed workflow, not an independent server. Use only documented operations exposed in the current session. It needs an authorized local file runtime, native private Library text upload/read/delete, a programmatic tool execution context, and authenticated GitHub Git-data operations. No API key, token extraction, third-party storage or manually pasted Base64.

## Qualification to preserve

- Historical 0.1.0: private Page route, four PNGs / 7,110,305 bytes; see transport.md route D.
- 0.2.0: two exact supplied PNGs / 265,568 bytes, immutable evidence commit a0dfe1e40dd9568d4dbde4f8a0c31a8bdb7458bc.
- 0.2.0: six locally generated BIN, PNG, JPG, WAV, PDF, ZIP / 979,256 bytes, immutable evidence commit 72f6918553ed1b27e469d3d6a3eb36b251a38b78. ZIP 635,000 bytes, two chunks (800,000 and 46,668 Base64 chars); 52 windows. All original Git blob IDs and independently calculated SHA-256 matched. All nine temporary entries from these two cycles moved to trash.
- [Evidence](https://github.com/pitinga/ai-plugins-skills/tree/72f6918553ed1b27e469d3d6a3eb36b251a38b78/tests/validation) and [PR #1](https://github.com/pitinga/ai-plugins-skills/pull/1). CI 47967130566 passed. Runner REST tests and native ChatGPT bridge tests are separate evidence.

## Phase 0: preflight

Read the main SKILL.md and destination repository's governance. Determine repository, visibility, target branch/PR, immutable base tree, source file IDs/paths and exact relative destinations. Obtain authority for the destination visibility and private temporary staging, including disposal of temporary entries. Use regular files only. Do not disclose private assets. Confirm no different destination or parent path already exists. Record actual available tools and their current schemas; the names below denote the tested host operations, not universally available APIs. If unavailable, use route D or authorized local gh where possible, otherwise BLOCKED_TRANSPORT. Do not create a new account plugin as data staging.

## Phase 1: local preparation

Run the bundled helper in the runtime that holds the original file:

    python skills/upload-binary/scripts/prepare_library_transfer.py ORIGINAL NEW_PRIVATE_STAGING_DIR --expected-sha256 EXPECTED_HASH

Omit the expected hash only when no historical digest exists. Pass literal local paths; no URLs. The script creates a new directory, writes numbered ASCII Base64 chunks and manifest.json, with source length, SHA-256, Git blob SHA, exact encoded length, per-chunk length and digest, text digest and number of lines. It never changes the source, contacts GitHub or logs Base64. Its 25 MiB local preparation limit is not a qualification of the host bridge. Zero-byte files have no chunks; use an empty Base64 string and verify the empty Git blob ID. Copy only manifest metadata, not the payload, into the tool-orchestration context.

## Phase 2: private text staging and exact discovery

For each numbered chunk use a unique private native Library name. The tested upload operation was:

    files.manage_library({
      operations: [{
        operation: "upload",
        container_path: LOCAL_TEXT_PATH,
        destination_path: PRIVATE_UNIQUE_LIBRARY_PATH
      }]
    })

When the host provides an exact exported file ID, prefer the documented source_file_ref instead of a local path. Check status=succeeded and capture returned file_id and library_file_id. Never overwrite unrelated Library entries. Native Library only, not external mounts. Keep a per-session ledger of IDs, names, sizes, manifest indices and cleanup ownership.

CRITICAL: after upload, rediscover with exact returned file_id in scope, not a broad name search:

    files.search({
      scope: {surfaces: ["library"], file_refs: [{file_id: RETURNED_FILE_ID}]},
      search_query: [{q: EXACT_TEMP_BASENAME, search_title_only: true}],
      result_format: "metadata_only",
      top_k: 3
    })

Verify exact file ID/name/text_bytes. An immediate direct read may say not visible; a normal listing may omit the file. Retry scoped discovery once if necessary. No result means blocked, not authorization to guess an ID.

## Phase 3: programmatic reads and original blob creation

Use the bundled connector-template.js as reference code in an actual tool execution context with the authorized operations. It is not a CLI or a new MCP service. Read the source before use; adapt operation names only to currently exposed schemas. Supply the manifest metadata and discovered exact IDs; never paste binary or Base64 into model messages. For each chunk use 64-line windows (256 ASCII characters per line). For predictable wrapped text, group at most four nonoverlapping windows per files.read call. Check order, lengths, response warnings, expected alphabet/padding and per-chunk SHA-256. Reconstruct all chunks for one original in memory and verify decoded SHA-256 and length before create_blob. On a transient read error, use smaller windows and retry the entire affected chunk with bounded retries. No silent duplicate, omission or substitution.

Process different originals in separate tool executions when approaching the call limit. A tool-call budget failure in a previous run after three successful files was resolved by separating independent files; the large ZIP was reconstructed by grouped windows. If a single file cannot fit the current execution's documented limits, stop or use a different supported authorized route. Do not bypass limits with model-token payloads, public text commits or unapproved storage.

Pass canonical full Base64 into GitHub create_blob with encoding=base64. Returned Git object ID must match original manifest. Retain receipts (paths, hashes, lengths, blob IDs), not Base64. No success claim yet.

## Phase 4: commit and independent read-back

Use the existing skill and github-api.md to add verified blob IDs to the observed base tree. Create commit on authorized review branch, expected-head ref update with force=false, check exact ref and tree, and open/update the PR. A blob without a verified path is not a completed upload. Fetch each path at the immutable new commit via fetch_file with encoding=base64. Generic fetch and fetch_blob may reject non-UTF-8. Decode and independently compute SHA-256 and size; compare to manifest plus Git blob ID. After an authorized merge, verify actual destination again. Return exact commit links, path, size and hashes. No merge or release beyond authorization.

## Phase 5: cleanup and receipt

Delete only the temporary native Library entries owned by this run, using exact library_file_id:

    files.manage_library({
      operations: [{
        operation: "delete",
        target: {kind: "file", library_file_id: CREATED_LIBRARY_FILE_ID}
      }]
    })

Check each operation's result. "Moved to trash" is not permanent erasure. Preserve originals; never delete by a broad title query. Clean up the dedicated local staging directory if authorized; on failed or interrupted runs report whether temporary files remain. Do not log Base64, signed links or credentials. Record verification and cleanup in handoff/PR.

## Limits and regression checklist

The six-format native upload is proven up to 635,000 bytes in the new Library route; historical Page route has larger PNG evidence. The actual GitHub REST API has separate 1/5/10/25 MiB qualification in CI. No proof yet of the new Library upload path at those larger sizes or of literal inverse Library text writing. Do not call read-back verification a completed local download. A separate end-to-end inverse route has now been qualified for the same six files using Base64 REST download in an authorized runner and authenticated artifact handoff into ChatGPT: see [native download runbook](native-download-runbook.md). The existing Python download helper is used by the qualified runner route.

Re-run real native tests whenever host capabilities change: actual attachment, six synthetic types, empty and multi-chunk fixture, altered chunk digest and missing page rejection, exact destination conflict, cleanup, and reverse local write when supported. Do not regress the original Page workflow. See transport.md for conditional route selection.
