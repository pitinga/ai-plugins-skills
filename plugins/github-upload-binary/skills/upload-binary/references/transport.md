# Transport is a separate capability from GitHub writes

## Route selection

A. Connector + byte source in the same execution context. Retrieve source via authorized attachment/file handler or materialization tool, confirm that tool actually returns original bytes/Base64 accessible to the GitHub call. A reference string, visual model image, preview, hash or file path is not byte content. If both capabilities exist, pass the bytes programmatically, without routing through model tokens. Confirm permissions and payload limits. This is the desired chat-native workflow.

B. Local agent execution with file access and authenticated `gh` (e.g., authorized Codex/Work desktop or another supported runtime). Inspect tools first, check source bytes and local auth, execute bundled helper using Python 3.10+. No credential extraction or printing. The helper does not install dependencies, acquire auth, access remote ChatGPT storage, or run on the phone by itself. Do not ask the user to perform the work when agent execution is available.

C. Supported cloud MCP bridge. If an actual authorized file-reference mechanism is available, a future server can receive a file reference, fetch the original bytes using the short-lived host-authorized reference, check size and SHA-256, and upload through its own authorized GitHub OAuth integration with minimum scopes. The server must validate allowed destinations, enforce time/size limits, prevent SSRF (validate trusted file-reference issuer and redirect destinations; do not accept arbitrary URLs), avoid logging signed links or bytes, and keep audit records without secrets. Do not assume arbitrary sandbox paths are HTTP-accessible. Do not send a file to an unrelated service or create public staging. Do not assume a GitHub connector OAuth session can be exported to another server. This route needs a real deployed and tested server; the current skill-only package does not implement or host it.

## Preflight result

Record source accessible (yes/no, actual byte length), expected hash matches, tool runtime with bytes, authenticated GitHub access, max accepted payload, destination visibility, and path/branch policy. Only a supported route is eligible for write. A GitHub write permission alone does not establish byte transport. GitHub Actions cannot read the chat sandbox; Git LFS cannot create a missing transport; OpenAI Platform API keys do not provide access to ChatGPT Library or the user's GitHub connector. Plugin Creator transfers its own plugin archives; do not create disposable plugins as arbitrary data staging or embed private project assets in a reusable skill.

If a route fails before ref publication, report the exact failure, preserve source bytes, and avoid redundant writes. If a route fails after publication, inspect branch and PR and report the verified partial state. An actual hash mismatch must stop the operation. Never transform or regenerate the approved images to work around transport. Never claim an asset is present on a branch solely because an object ID exists or a manifest describes it.

## Status vocabulary

`BLOCKED_SOURCE`, `BLOCKED_TRANSPORT`, `BLOCKED_AUTH`, `BLOCKED_POLICY`, `BLOCKED_SIZE`, `BLOCKED_VERIFY`, `PLAN_READY`, `PR_OPEN_VERIFIED`, `VERIFIED_ON_TARGET`. Local mock success means only the algorithm has passed offline tests; it is not a live GitHub upload or an installed chat-native bridge.

## Large files and privacy

Do not bypass host limits by splitting payloads into model messages or committing encoded segments as if they were original files. Supported programmatic chunking is only legitimate if a receiving service reconstructs the exact bytes in an authorized environment and verifies the original digest before publication. Use releases or LFS only with the user's/project's agreed storage policy. Review project visibility, classification, PII, secrets, copyright and licensing before uploads. Do not copy credentials, API keys, signing keys, certificates with private keys or proprietary content to unapproved destinations.
