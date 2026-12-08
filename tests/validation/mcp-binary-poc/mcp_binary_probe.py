"""Synthetic MCP stdio binary resource probe. No network or credentials.

Run with --server for a minimal synthetic MCP server; otherwise run a local
client against an independent server process and verify actual file read-back.
This is not a ChatGPT-host materialization test or a production MCP server.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

CAP = 50_000_000  # Test ceiling, not a discovered protocol limit.
SIZES = (100_000, 500_000, 1_000_000, 2_000_000, 5_000_000,
         8_000_000, 10_000_000, 16_000_000, 20_000_000, 25_000_000,
         32_000_000, 40_000_000, CAP)
VERSION = "2025-11-25"
MIME = "application/octet-stream"
MAX_FRAME = 4 * ((CAP + 2) // 3) + 8192


def payload(size):
    # Deterministic high-entropy synthetic bytes, no external data.
    if type(size) is not int or not 1 <= size <= CAP:
        raise ValueError("size outside test range")
    return hashlib.shake_256(b"gbt-mcp-poc-v1:" + str(size).encode()).digest(size)


def uri_for(size):
    return f"gbt-probe://synthetic/{size}/sample-{size}.bin"


def dispatch(method, params):
    if method == "initialize":
        return {"protocolVersion": VERSION, "capabilities": {"resources": {}, "tools": {}},
                "serverInfo": {"name": "gbt-binary-probe", "version": "0.1.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": "export_synthetic", "description": "Return a link to synthetic bytes only",
                           "inputSchema": {"type": "object", "properties": {"size": {"type": "integer", "minimum": 1, "maximum": CAP}},
                                           "required": ["size"], "additionalProperties": False}}]}
    if method == "resources/list":
        return {"resources": []}
    if method == "tools/call" and params.get("name") == "export_synthetic":
        size = params.get("arguments", {}).get("size")
        data = payload(size)
        return {"content": [{"type": "resource_link", "uri": uri_for(size),
                             "name": f"sample-{size}.bin", "mimeType": MIME, "size": size}],
                "structuredContent": {"sha256": hashlib.sha256(data).hexdigest(), "bytes": size}}
    if method == "resources/read":
        uri = params.get("uri", "")
        match = re.fullmatch(r"gbt-probe://synthetic/([1-9][0-9]{0,7})/sample-\1\.bin", uri)
        if not match:
            raise ValueError("invalid synthetic resource URI")
        data = payload(int(match.group(1)))
        return {"contents": [{"uri": uri, "mimeType": MIME,
                              "blob": base64.b64encode(data).decode("ascii")}]}
    raise LookupError("method not found")


def server():
    for line in sys.stdin.buffer:
        request = json.loads(line)
        if "id" not in request:
            continue
        response = {"jsonrpc": "2.0", "id": request["id"]}
        try:
            response["result"] = dispatch(request["method"], request.get("params", {}))
        except (ValueError, TypeError, KeyError, AttributeError, LookupError):
            response["error"] = {"code": -32602, "message": "Unsupported method or invalid parameters"}
        sys.stdout.write(json.dumps(response, separators=(",", ":")) + "\n")
        sys.stdout.flush()


def benchmark(report_path):
    proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--server"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    seq = 0
    rows = []

    def rpc(method, params=None, notification=False):
        nonlocal seq
        seq += 1
        request = {"jsonrpc": "2.0", "method": method, "params": params or {}}
        if not notification:
            request["id"] = seq
        proc.stdin.write((json.dumps(request) + "\n").encode())
        proc.stdin.flush()
        if notification:
            return None, 0
        frame = proc.stdout.readline(MAX_FRAME + 1)
        if not frame.endswith(b"\n") or len(frame) > MAX_FRAME:
            raise ValueError("response exceeds configured frame cap or is incomplete")
        reply = json.loads(frame)
        if reply.get("id") != seq or reply.get("jsonrpc") != "2.0":
            raise ValueError("invalid response envelope")
        return reply, len(frame)

    def ok(method, params=None):
        r, n = rpc(method, params)
        if "error" in r:
            raise ValueError(f"RPC rejected: {method}")
        return r["result"], n

    try:
        init, _ = ok("initialize", {"protocolVersion": VERSION, "capabilities": {},
                                   "clientInfo": {"name": "gbt-local-probe", "version": "0.1.0"}})
        assert init["protocolVersion"] == VERSION and "resources" in init["capabilities"]
        rpc("notifications/initialized", notification=True)
        assert ok("tools/list")[0]["tools"][0]["name"] == "export_synthetic"
        assert "error" in rpc("tools/call", {"name": "export_synthetic", "arguments": {"size": CAP + 1}})[0]
        assert "error" in rpc("resources/read", {"uri": "file:///etc/passwd"})[0]
        with tempfile.TemporaryDirectory(prefix="gbt-mcp-probe-") as temp:
            for size in SIZES:
                start = time.monotonic()
                # Independently derive expected hashes, not solely trust server metadata.
                expected = payload(size)
                digest = hashlib.sha256(expected).hexdigest()
                git_hash = hashlib.sha1(f"blob {size}\0".encode() + expected).hexdigest()
                link_result, _ = ok("tools/call", {"name": "export_synthetic", "arguments": {"size": size}})
                link = link_result["content"][0]
                assert link == {"type": "resource_link", "uri": uri_for(size), "name": f"sample-{size}.bin", "mimeType": MIME, "size": size}
                assert link_result["structuredContent"] == {"sha256": digest, "bytes": size}
                result, frame_bytes = ok("resources/read", {"uri": link["uri"]})
                assert len(result["contents"]) == 1
                resource = result["contents"][0]
                assert resource["uri"] == link["uri"] and resource["mimeType"] == MIME
                blob = resource["blob"]
                assert len(blob) == 4 * ((size + 2) // 3)
                received = base64.b64decode(blob, validate=True)
                assert received == expected and base64.b64encode(received).decode() == blob
                path = Path(temp) / link["name"]
                with path.open("xb") as f:
                    f.write(received)
                restored = path.read_bytes()
                assert restored == expected and path.stat().st_size == size
                assert hashlib.sha256(restored).hexdigest() == digest
                assert hashlib.sha1(f"blob {size}\0".encode() + restored).hexdigest() == git_hash
                path.unlink()
                rows.append({"bytes": size, "wire_bytes": frame_bytes, "sha256": digest,
                             "git_blob_sha": git_hash, "seconds": round(time.monotonic() - start, 3),
                             "status": "VERIFIED_LOCAL_TEST_CLIENT"})
                print(json.dumps(rows[-1]), flush=True)
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        proc.stdout.close()
    report = {"protocol": VERSION, "transport": "MCP JSON-RPC stdio / separate subprocess",
              "test_ceiling_bytes": CAP, "max_verified_bytes": max(r["bytes"] for r in rows),
              "tested": rows, "synthetic_bytes_total": sum(r["bytes"] for r in rows),
              "invalid_size_and_uri_rejected": True, "actions_runs": 0, "artifacts": 0,
              "chatgpt_host_qualified": False, "github_download_qualified": False,
              "limit_discovered": False, "python": sys.version.split()[0]}
    with Path(report_path).open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print("PROBE COMPLETE", len(rows), report["max_verified_bytes"], report["synthetic_bytes_total"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", action="store_true")
    parser.add_argument("--report", default="mcp_binary_probe_results.json")
    args = parser.parse_args()
    if args.server:
        server()
    else:
        benchmark(args.report)
