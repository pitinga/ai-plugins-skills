# Native Library multiformat qualification

Six newly generated synthetic files, 979256 bytes total. Original data generated in the local file runtime: seeded RGB noise PNG/JPEG, a one-page ReportLab PDF with a noise image (rendered successfully), PCM 16-bit mono WAV (4-second 440 Hz tone), a ZIP_STORED archive containing deterministic bytes, and BIN containing repeated byte values 0–255. PNG/JPEG decoded format validation and ZIP CRC validation completed locally. No user artwork or personal information.

Each original was Base64 encoded, split on four-character boundaries at 800,000 characters maximum, wrapped into ASCII 256-character lines, uploaded as private Library text, rediscovered by exact returned file ID, read in validated bounded windows, assembled programmatically, and submitted directly to GitHub create_blob with encoding=base64. Git blob IDs matched the locally calculated original IDs. The ZIP exercises the multi-chunk threshold (800,000 + 46,668 Base64 characters). The initial multi-file orchestration reached the tool-call limit after three successful files; splitting independent transfers resolved it. ZIP used batches of up to four explicit 64-line windows in one read call, validated each window's length, then reconstructed both chunks in order in the same execution context. No Base64 text is committed.

| File | Bytes | SHA-256 (original) | Temporary chunks | Read windows |
|---|---:|---|---:|---:|
| [sample.bin](sample.bin) | 2048 | `10fc3c51a152e90e5b90319b601d92ccf37290ef53c35ff92507687d8a911a08` | 1 | 1 |
| [sample.png](sample.png) | 12420 | `ec0bb5e6dd7bf1e59a6e2fbbb2487ced9ebbfb649262dc9df65d6960dc93f0cb` | 1 | 2 |
| [sample.jpg](sample.jpg) | 61710 | `e6815736483cdd5ec0d95947e7ef57d04a7f941c01b6b9ffa45b62491c3e0156` | 1 | 6 |
| [sample.wav](sample.wav) | 128044 | `de518556583cafb746dd2a07b9f79afd7ff4ee4aded3438bcea70ceb96a44b36` | 1 | 11 |
| [sample.pdf](sample.pdf) | 140034 | `b82158bdead03b46d69afcb38e21cdd627c4ccdd87daed9bdbf76a16cf682d6b` | 1 | 12 |
| [sample.zip](sample.zip) | 635000 | `65c1daac50f37237f84f525af369b739156ac7c79a5c7ffd7871d7e1470168b9` | 2 | 52 |

Immutable GitHub read-back verification and exact-ID temporary cleanup are recorded separately in PR #1. This is a real ChatGPT Library-to-GitHub upload, not a GitHub Actions-only synthetic transport. It does not independently qualify reverse transfer into the local ChatGPT file runtime or the Library bridge at 1–25 MiB. Prior 0.2.0 CI run 47964769022 succeeded.
