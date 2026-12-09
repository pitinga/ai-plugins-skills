# 5 MB qualification — 2026-12-09

Status: VERIFIED_HYBRID_PUBLIC; direct-only native round trip remains BLOCKED_TRANSPORT. No release approval, production cutoff change or private repository qualification.

## Historical evidence

| Transport | Proven result |
|---|---|
| v0.1.0 private Page/Base64 | Four original PNG uploads, aggregate 7,110,305 B |
| Private Library/Base64 | Six original formats, aggregate 979,256 B |
| Actions artifact handoff | Six real local downloads, aggregate 979,256 B |
| Literal Chat Base64 | Full round trips up to 8,192 B |
| Chunked literal Chat | 8,193 B high entropy; 16,384 B compressible |
| Ranged fetch_file | 49,255 B connector reconstruction |
| Connector-only | 2,243,185 B existing reassembly/reupload; 3,000,000 B new immutable readback; 3,100,000 B creation |
| Local MCP and chunk simulations | 50 MB, not host qualification |

## New evidence and reproducible method

1. Create a local high-entropy 100,000-byte fixture and independently compute hashes. Base64 encode locally. A private ChatGPT Page is available in this session. write_page_reference rejected the Library file ID but accepted the actual mounted local path. read_page_reference returned exact source UTF-8 and digest. create_blob matched independently computed Git SHA, and immutable fetch_file Base64 matched the Page text. Candidate ffb30b00fa09f4e1a79d641c41dafbb3b98ab670, blob 040756897a8dcd7bf6ad90ae1893b6fd812de27b.
2. Generate an independent high-entropy 5,000,000-byte source locally. Encode six 750,000-byte parts and one 500,000-byte part separately (transport envelopes, not a change to the approved 8 KiB logical-block ADR). Each nonfinal part is divisible by three. Use private Page attachments from the actual mounted paths; verify exact 1,000,000-character Base64 source for each first six and 666,668 for last, and source SHA-256. All seven attachments read and matched. Concatenated 6,666,668 chars. First 3 MB create_blob passed, whole 5 MB create_blob failed HTTP/2 body read. No blind retry. Remaining 2 MB created separately and both Git SHA values matched local computations.
3. An isolated synthetic-only public branch feature/github-binary-transfer-5mb-qualification contains a one-shot workflow, gated by exact before SHA and ref. Workflow at a3794d83cbd892bf8dcdb8fef20ebd8dd1a31fda uses ephemeral job token, reads both real Git blobs, strict Base64 decodes, verifies size/SHA-256/Git SHA, concatenates, creates one original 5 MB blob, creates an unreferenced immutable commit and reads the blob back. No ref publication from runner. Run 48318278387 assemble job succeeded. The one-day artifact contains exact binary and receipt only. Artifact 16291953988 transferred by authenticated connector into local runtime.
4. Independently verify archive size/digest, exact member set, CRC, binary byte equality with original, SHA-256/Git SHA, and exclusive local write/readback. All passed. Verify final immutable Git tree has one 5,000,000-byte binary. No actual user data sent to public repository.
5. Direct ranged connector download: fetch_file encoding=base64, seven contiguous line intervals (six of 16,000 lines and final 15,112 lines, 60 chars per line); compare each normalized Base64 SHA-256 against Python-computed original, verify complete 6,666,668 chars and SHA-256. All seven plus whole digest passed. This is connector-level read, not local file delivery. Direct raw URL web open and local DNS failed; no gh installed.
6. Temporary private Page trash confirmed and redundant Library test file moved to trash. No private staging IDs or signed URLs published. Synthetic unreferenced objects and the isolated test branch remain; Git GC is not guaranteed. Artifact retention one day. No production branch/ref modified by runner.

## Integrity receipt

Original 5,000,000 bytes, SHA-256 a911fa9a2de1a712ac903e494f7e3ec0dbdddea1abe6a5850b298082382a7b34; Git blob 357bdcb885915dfda5791433d428d7a2b9e4fa76. Immutable commit e0a29542d5b9d279371f08c898cf7eaa24c10dc9. ZIP 5,002,034 bytes, SHA-256 607c08a6f0b38131ede0e8373fda692483e9e55a562491f6f8da7a285f7cd1bf. Zero differing bytes after local readback. Full normalized Base64 SHA-256 9281a51e779a13565cc0cd28f27a89d73a88e08f828deb548f643784c97eceb9.

## Remaining design and gates

Recovered Page route solves local-to-connector data transport at 5 MB in this session. Preserve Library fallback. GitHub REST direct runner succeeded at 5 MB, unlike connector create_blob, isolating final connector request boundary; exact cap unknown. Direct connector ranged download succeeded at 5 MB; supported local output bridge still required. Do not claim direct-only qualification or infer a universal limit. Keep existing 0.2.0 and ADR. Hybrid assembly is a proven experimental fallback, not a production workflow installation. Future generalization must use explicitly authorized repository-local execution, one-time or guarded idempotent dispatch, ephemeral credentials, no public/private cross-staging, strict manifests, no ref mutation on integrity/ambiguous errors, and bounded retries. Requalify private repository and valid PNG/PDF/ZIP, routing edges, failure/cleanup, policy, independent security review and CI before release. Private runner minutes/storage are subject to plan; no paid services approved. Public standard runners free per GitHub documentation: https://docs.github.com/en/actions/reference/runners/github-hosted-runners . Git blob documentation: https://docs.github.com/en/rest/git/blobs .

Prior candidate 33f67e3 CI 48305037178 succeeded 6 applicable jobs; 5 conditional jobs skipped. This document-only update has not yet been CI-verified. Consulted installed Superpowers systematic debugging/brainstorming/verification, GitHub, engineering governance, PowerShell, Bash, Python, TypeScript, security-quality and binary-transfer adapters. Trail of Bits skill not exposed in this session; no claim of independent Trail of Bits audit. Pinned upstream adapters not fully reread in this cycle; no runtime language/dependency changes.
