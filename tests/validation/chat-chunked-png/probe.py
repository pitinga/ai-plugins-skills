"""PNG fixture and 8192-byte transfer qualification; local loopback is not Chat qualification."""
import base64
import hashlib
import json
import struct
import tempfile
import zlib
from pathlib import Path

BLOCK = 8192
CAP = 50_000_000
SIZES = (4096, 8191, 8192, 8193, 16384, 32768, 65536, 131072, 262144, 524288, 1_000_000, 2_000_000, 5_000_000, 10_000_000, 25_000_000, CAP)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_sha(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def png(size):
    """Exact-size valid PNG, high entropy in pixels and private ancillary chunk."""
    if type(size) is not int or not 4096 <= size <= CAP:
        raise ValueError('fixture size')
    width = 32 if size < 65536 else 512
    stride = width * 3
    height = max(1, (size - (16384 if size >= 65536 else 512)) // (stride + 1))
    pixels = hashlib.shake_256(f'gbt-pixels:{size}'.encode()).digest(stride * height)
    raw = b''.join(b'\0' + pixels[i:i+stride] for i in range(0, len(pixels), stride))
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    header = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    body = chunk(b'IDAT', zlib.compress(raw, level=0))
    end = chunk(b'IEND', b'')
    remaining = size - len(header) - len(body) - len(end) - 12
    if remaining < 0:
        raise ValueError('fixture does not fit')
    data = header + body + chunk(b'raNd', hashlib.shake_256(f'gbt-pad:{size}'.encode()).digest(remaining)) + end
    assert len(data) == size
    return data


def manifest(data):
    if not 0 < len(data) <= CAP:
        raise ValueError('size outside probe')
    return {'bytes': len(data), 'sha256': sha(data), 'git_blob_sha': git_sha(data), 'block_bytes': BLOCK,
            'blocks': [{'index': i // BLOCK, 'offset': i, 'bytes': len(data[i:i+BLOCK]), 'sha256': sha(data[i:i+BLOCK])} for i in range(0, len(data), BLOCK)]}


def encode(data):
    for i in range(0, len(data), BLOCK):
        block = data[i:i+BLOCK]
        yield {'index': i // BLOCK, 'base64': base64.b64encode(block).decode('ascii')}


def restore(m, records):
    size = m['bytes']
    if type(size) is not int or not 0 < size <= CAP or m['block_bytes'] != BLOCK:
        raise ValueError('invalid manifest')
    expected_count = (size + BLOCK - 1) // BLOCK
    if len(m['blocks']) != expected_count:
        raise ValueError('block count')
    result = bytearray()
    count = 0
    for record in records:
        if count >= expected_count or type(record['index']) is not int or record['index'] != count:
            raise ValueError('duplicate, missing, extra or out-of-order block')
        entry = m['blocks'][count]
        n = min(BLOCK, size - count * BLOCK)
        if (entry['index'], entry['offset'], entry['bytes']) != (count, count * BLOCK, n):
            raise ValueError('invalid block metadata')
        s = record['base64']
        if not isinstance(s, str) or len(s) != 4 * ((n + 2) // 3):
            raise ValueError('invalid Base64 length')
        b = base64.b64decode(s, validate=True)
        if len(b) != n or base64.b64encode(b).decode('ascii') != s or sha(b) != entry['sha256']:
            raise ValueError('invalid block bytes')
        result.extend(b)
        count += 1
    if count != expected_count or len(result) != size or sha(result) != m['sha256'] or git_sha(result) != m['git_blob_sha']:
        raise ValueError('whole file mismatch')
    return bytes(result)


def main():
    from PIL import Image
    rows = []
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        for n in SIZES:
            original = png(n)
            m = manifest(original)
            # Simulate both independent relay directions using JSON records.
            remote = restore(m, (json.loads(json.dumps(r)) for r in encode(original)))
            recovered = restore(m, (json.loads(json.dumps(r)) for r in encode(remote)))
            path = root / f'{n}.png'
            with path.open('xb') as f:
                f.write(recovered)
            with Image.open(path) as image:
                dimensions = image.size
                image.verify()
            with Image.open(path) as image:
                image.load()
            assert path.read_bytes() == original
            path.unlink()
            row = {'bytes': n, 'blocks': len(m['blocks']), 'last_block': m['blocks'][-1]['bytes'], 'sha256': m['sha256'], 'git_blob_sha': m['git_blob_sha'], 'dimensions': dimensions, 'status': 'VERIFIED_LOCAL_LOOPBACK_ONLY'}
            rows.append(row)
            print(n, row['blocks'], 'PASS', flush=True)
        data = png(16384)
        m = manifest(data)
        records = list(encode(data))
        cases = [records[:-1], records[::-1], [records[0], records[0]], records + [records[-1]], [dict(records[0], base64=records[0]['base64'][:-1]), records[1]], [dict(records[0], base64=('A' if records[0]['base64'][0] != 'A' else 'B') + records[0]['base64'][1:]), records[1]]]
        for case in cases:
            try:
                restore(m, case)
            except ValueError:
                pass
            else:
                raise AssertionError('accepted corrupt relay')
    report = {'block_bytes': BLOCK, 'test_ceiling_bytes': CAP, 'rows': rows, 'negative_tests_passed': len(cases), 'chat_connector_qualified': False, 'actions_transport_used': False}
    (Path(__file__).parent / 'local-results.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
