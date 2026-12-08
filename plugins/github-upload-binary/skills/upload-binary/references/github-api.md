# GitHub API and connector procedure

The official [Git blobs API](https://docs.github.com/en/rest/git/blobs) accepts `content` as UTF-8 or Base64. Use Base64 for **all** exact byte transfers, including PNG, JPEG, WebP, GIF, SVG, PDF, ZIP, APK, MP3, WAV, MP4, TIFF, ICO, binary models, etc. MIME does not alter the Git object. Use the normal repository file size policy; GitHub documents a 100 MB Git object limit for blob retrieval and a normal Git file limit of 100 MiB. Local helper conservatively caps a file at 25 MiB and a batch at 50 MiB, not a universal GitHub/API/connector guarantee. Connector payload limits can be much smaller. For larger objects, assess Git LFS or Release assets separately; neither is interchangeable with a verified file in the Git tree.

## Authenticated connector (preferred when bytes are accessible)

Use the currently exposed GitHub tools; inspect exact names and argument schemas first. Observed interface on 2026-12-07:

- `fetch({url:"https://api.github.com/repos/OWNER/REPO"})` to establish destination and visibility, then `/git/ref/heads/BASE`, `/git/commits/HEAD`, `/git/trees/TREE?recursive=1`. Decode JSON `result.content`; check truncation. If ref endpoint unavailable use documented branch or commit lookup. Validate base and path collisions before writes.
- `create_blob({repository_full_name:"OWNER/REPO",content:base64OfActualFileBytes,encoding:"base64"})` returns `result.sha`. Pass data programmatically in same execution context. Do not paste megabytes through a model response; do not pass file path, data URI header, hex, signed URL, or file ID as content. No UTF-8 conversion of arbitrary bytes.
- `fetch({url:"https://api.github.com/repos/OWNER/REPO/git/blobs/BLOB_SHA"})` returns REST JSON when the response fits. Decode returned `content` (may have line breaks) and compare size, Git blob SHA and SHA-256. The generic `fetch` rejects raw binary/oversized content; use the JSON Base64 endpoint. A `fetch_blob` string response has ambiguous encoding; do not guess. Prefer explicit `fetch_file` Base64 at commit path after publishing. If connector cannot return complete bytes, verification is blocked.
- `create_tree({repository_full_name:"OWNER/REPO",base_tree_sha:BASE_TREE,tree_elements:[{path:"docs/example.png",mode:"100644",type:"blob",sha:BLOB_SHA}]})` returns `result.sha`. Use only blob SHAs; no inline `content` field. Include all new artifacts in one tree.
- `create_commit({repository_full_name:"OWNER/REPO",parent_sha:BASE_HEAD,tree_sha:NEW_TREE,message:"docs: archive original artifacts"})` returns `result.sha`.
- `create_branch({repository_full_name:"OWNER/REPO",branch_name:NEW_BRANCH,sha:BASE_HEAD})` then `update_ref({repository_full_name:"OWNER/REPO",branch_name:NEW_BRANCH,sha:NEW_COMMIT,expected_sha:BASE_HEAD,force:false})`. Read actual branch HEAD afterwards. Use unique branch name, inspect prior partial execution before retries; never move unrelated branch.
- `fetch_file({repository_full_name:"OWNER/REPO",path:"docs/example.png",ref:NEW_COMMIT,encoding:"base64"})` returns content, encoding and sha. Reject LFS pointer, truncated/partial content, missing encoding, and nonmatching hash. Repeat for all files and later at the merge target HEAD.
- `create_pull_request({repository_full_name:"OWNER/REPO",title:"Archive original artifacts",head:NEW_BRANCH,base:BASE,body:VERIFICATION_SUMMARY})`. Verify head SHA and URL. Follow repo merge policy, do not merge merely to close a task.

Compute cryptographic digests in a runtime supporting real bytes and vetted hashing, not by asking a language model to calculate a long Base64 string or guessing. If one tool context only sees file refs and another sees bytes, use an explicitly supported byte bridge or the local route. Do not use unrelated connectors as a tunnel.

## Direct REST (authenticated runtime)

Use existing GitHub auth, with minimum Contents: read/write and Pull requests: write for PR creation. Workflow files can require separate permissions; this helper rejects such destinations. Use API JSON and `gh api --input -` (stdin, avoids Windows argv size limits) or supported authenticated HTTP client. No secrets in tool output, commands, plugin archive or repository. Request `Accept: application/vnd.github+json`. Endpoints:

| Method | Relative endpoint under `/repos/{owner}/{repo}` | Purpose |
|---|---|---|
| GET | `/git/ref/heads/{branch}` | Base commit |
| GET | `/git/commits/{sha}` | Base tree |
| GET | `/git/trees/{sha}?recursive=1` | Exact path collision check |
| POST | `/git/blobs` | `{encoding:"base64",content:BASE64}` |
| GET | `/git/blobs/{sha}` | Full decoded-byte verification |
| POST | `/git/trees` | `{base_tree:BASE_TREE,tree:[...]}` |
| POST | `/git/commits` | `{message,tree,parents:[BASE_HEAD]}` |
| POST | `/git/refs` | `{ref:"refs/heads/NEW_BRANCH",sha:NEW_COMMIT}` |
| GET | `/git/ref/heads/{new_branch}` | Verify published HEAD |
| POST | `/pulls` | `{title,head,base,body}` |

Before publishing ref, verify new tree mappings; after publishing, verify branch ref, committed tree, and full blob bytes. Git objects created before a failed ref publication are not committed files reachable from the requested branch. Never report them as such. No branch force update or silent overwrite. On uncertain mutation, query the ref/PR before retrying. For ordinary repository files, the Contents API also accepts Base64 and supports single-file commits; use Git Data for an atomic batch of images plus checksum manifest.

Sources: [Git database workflow](https://docs.github.com/en/rest/guides/using-the-rest-api-to-interact-with-your-git-database), [trees](https://docs.github.com/en/rest/git/trees), [refs](https://docs.github.com/en/rest/git/refs), [contents](https://docs.github.com/en/rest/repos/contents), [large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github), [gh api](https://cli.github.com/manual/gh_api).
