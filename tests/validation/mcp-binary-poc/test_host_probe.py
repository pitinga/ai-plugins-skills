"""Test both resource shapes against a separate stdio process, not ChatGPT."""
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from mcp_binary_probe import CAP, SIZES, MAX_FRAME, VERSION
from host_probe import verify

ROOT = Path(__file__).resolve().parent
TUNNEL_LIMIT = 10 * 1024 * 1024


def main():
    rows = []
    p = subprocess.Popen([sys.executable, str(ROOT / 'host_probe.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    seq = 0
    def rpc(method, params=None, notify=False):
        nonlocal seq
        seq += 1
        req = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
        if not notify:
            req['id'] = seq
        p.stdin.write((json.dumps(req) + '\n').encode())
        p.stdin.flush()
        if notify:
            return None, 0
        raw = p.stdout.readline(MAX_FRAME + 1)
        assert raw.endswith(b'\n') and len(raw) <= MAX_FRAME
        reply = json.loads(raw)
        assert reply['jsonrpc'] == '2.0' and reply['id'] == seq
        return reply, len(raw)
    try:
        init, _ = rpc('initialize', {'protocolVersion': VERSION, 'clientInfo': {'name': 'probe', 'version': '1'}, 'capabilities': {}})
        assert init['result']['protocolVersion'] == VERSION
        rpc('notifications/initialized', notify=True)
        assert {x['name'] for x in rpc('tools/list')[0]['result']['tools']} == {'export_synthetic', 'export_embedded'}
        for bad in (0, CAP+1, True, '5000000'):
            for name in ('export_synthetic', 'export_embedded'):
                assert 'error' in rpc('tools/call', {'name': name, 'arguments': {'size': bad}})[0]
        assert 'error' in rpc('resources/read', {'uri': 'file:///etc/passwd'})[0]
        with tempfile.TemporaryDirectory(prefix='gbt-host-probe-') as temp:
            for size in SIZES:
                for name in ('export_synthetic', 'export_embedded'):
                    reply, wire = rpc('tools/call', {'name': name, 'arguments': {'size': size}})
                    result = reply['result']
                    content = result['content'][0]
                    if name == 'export_synthetic':
                        assert content['type'] == 'resource_link' and content['size'] == size
                        resource_reply, wire = rpc('resources/read', {'uri': content['uri']})
                        resource = resource_reply['result']['contents'][0]
                        assert resource['uri'] == content['uri']
                    else:
                        assert content['type'] == 'resource'
                        resource = content['resource']
                    blob = resource['blob']
                    assert len(blob) == 4*((size+2)//3)
                    data = base64.b64decode(blob, validate=True)
                    assert base64.b64encode(data).decode('ascii') == blob
                    path = Path(temp) / 'probe.bin'
                    with path.open('xb') as f:
                        f.write(data)
                    receipt = verify(path, size)
                    assert receipt['sha256'] == result['structuredContent']['sha256']
                    path.unlink()
                    rows.append({'route': name, 'bytes': size, 'mcp_json_bytes': wire, 'below_tunnel_limit_before_envelope': wire <= TUNNEL_LIMIT, 'sha256': receipt['sha256'], 'git_blob_sha': receipt['git_blob_sha']})
                    print(name, size, wire, 'PASS', flush=True)
            bad = Path(temp) / 'bad.bin'
            bad.write_bytes(b'x')
            try:
                verify(bad, 1)
            except ValueError:
                pass
            else:
                raise AssertionError('Accepted wrong bytes')
    finally:
        p.stdin.close()
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        p.stdout.close()
    assert p.returncode == 0
    report = {'status': 'VERIFIED_LOCAL_TEST_CLIENT', 'host_qualified': False, 'tunnel_used': False, 'actions_runs': 0, 'count': len(rows), 'total_bytes': sum(x['bytes'] for x in rows), 'rows': rows}
    with (ROOT / 'host_probe_results.json').open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print('DONE', report['count'], report['total_bytes'])

if __name__ == '__main__':
    main()
