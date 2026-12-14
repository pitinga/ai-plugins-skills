---
name: network-diagnostics
description: "Use when diagnosing authorized DNS, network, TLS or GitHub authentication prerequisites."
---

# Network Diagnostics

Start with local route and resolver presence, then use `--dns` and `--auth` only when relevant to the request. The helper checks DNS for github.com, api.github.com and deb.debian.org; it does not test TCP or TLS. If needed and permitted, test a specifically requested public service via its normal hostname using a bounded HTTPS request with certificate validation. Record DNS, TCP, TLS, HTTP and auth as distinct stages, never infer the precise root cause from a failure. Do not scan networks, collect secret values, alter network policy, bypass restrictions or export connector credentials. A configured token variable is not proof of authentication; connector access is not local CLI access.
