"""Synthetic MCP linked/embedded probe. No network, credentials or arbitrary file export."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from mcp_binary_probe import CAP, MIME, VERSION, dispatch, payload, uri_for

REQUEST_CAP = 16384


def handle(method, params):
    if method == "initialize":
        result = dispatch(method, params)
        if params.get("protocolVersion") in ("2025-06-18", VERSION):
            result["protocolVersion"] = params["protocolVersion"]
        return result
    if method == "tools/list":
        tool = dispatch(method, params)["tools"][0]
        tool["annotations"] = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        return {"tools": [tool, dict(tool, name="export_embedded", description="Return embedded synthetic binary MCP resource for testing only")]}
    if method == "tools/call":
        args = params.get("arguments", {})
        if not isinstance(args, dict) or set(args) != {"size"}:
            raise ValueError("size required")
        if params.get("name") == "export_embedded":
            size = args["size"]
            data = payload(size)
            return {"content": [{"type": "resource", "resource": {"uri": uri_for(size), "mimeType": MIME, "blob": base64.b64encode(data).decode("ascii")}}], "structuredContent": {"bytes": size, "name": f"sample-{size}.bin", "sha256": hashlib.sha256(data).hexdigest()}}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    return dispatch(method, params)


def server():
    while True:
        line = sys.stdin.buffer.readline(REQUEST_CAP + 1)
        if not line:
            return
        if len(line) > REQUEST_CAP or not line.endswith(b"\n"):
            raise ValueError("Invalid request frame")
        try:
            req = json.loads(line)
            if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
                raise ValueError("Bad envelope")
            method, params = req["method"], req.get("params", {})
            if not isinstance(method, str) or not isinstance(params, dict):
                raise ValueError("Bad method or params")
        except (ValueError, KeyError, TypeError):
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}), flush=True)
            continue
        if "id" not in req:
            continue
        response = {"jsonrpc": "2.0", "id": req["id"]}
        try:
            response["result"] = handle(method, params)
        except LookupError:
            response["error"] = {"code": -32601, "message": "Method not found"}
        except (ValueError, KeyError, TypeError, AttributeError):
            response["error"] = {"code": -32602, "message": "Invalid test parameters"}
        print(json.dumps(response, separators=(",", ":")), flush=True)


def verify(path, size):
    expected = payload(size)
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("Not a regular file")
    with path.open("rb") as f:
        if os.fstat(f.fileno()).st_size != size:
            raise ValueError("Size mismatch")
        actual = f.read(size + 1)
    if actual != expected:
        raise ValueError("Byte mismatch")
    return {"status": "VERIFIED_FILE_BYTES", "bytes": size, "sha256": hashlib.sha256(actual).hexdigest(), "git_blob_sha": hashlib.sha1(f"blob {size}\0".encode() + actual).hexdigest(), "host_provenance": "must be established independently"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--size", type=int)
    args = parser.parse_args()
    if args.verify is None:
        if args.size is not None:
            parser.error("--size requires --verify")
        server()
    else:
        if args.size is None:
            parser.error("--verify requires --size")
        print(json.dumps(verify(args.verify, args.size)))
