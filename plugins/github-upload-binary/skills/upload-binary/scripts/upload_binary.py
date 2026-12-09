"""Byte-preserving GitHub uploader; no third-party Python dependencies."""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
import re
import secrets
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import quote

MAX_FILE = 25 * 1024 * 1024
MAX_BATCH = 50 * 1024 * 1024

class Blocked(RuntimeError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def portable_path(value):
    # A deliberately portable subset, including protection against NTFS streams,
    # device names, ambiguous paths, and repository metadata.
    if not isinstance(value, str):
        raise Blocked("BLOCKED_POLICY", "Path must be a string")
    for part in value.split("/"):
        if (not part or part in (".", "..") or part.endswith((".", " "))
                or any(ord(c) < 32 or ord(c) == 127 or c in '\\:*?"<>|' for c in part)
                or part.casefold() == ".git"
                or re.fullmatch(r"(?i:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])", part.split(".")[0])):
            raise Blocked("BLOCKED_POLICY", f"Unsafe or nonportable path: {value!r}")
    return value


def check_paths(paths):
    folded = [portable_path(p).casefold() for p in paths]
    if len(set(folded)) != len(folded):
        raise Blocked("BLOCKED_POLICY", "Duplicate or case-colliding paths")
    paths_set = set(folded)
    for name in folded:
        parts = name.split("/")
        if any("/".join(parts[:i]) in paths_set for i in range(1, len(parts))):
            raise Blocked("BLOCKED_POLICY", "File and directory path collision")
    # Reject differently cased directory aliases as well as final names.
    parents = {}
    for name in paths:
        parts = name.split("/")
        for i in range(1, len(parts)):
            parent = "/".join(parts[:i])
            previous = parents.setdefault(parent.casefold(), parent)
            if previous != parent:
                raise Blocked("BLOCKED_POLICY", "Case-colliding directory paths")


def valid_path(path):
    portable_path(path)
    # Preserve the existing upload-only protection of repository controls.
    folded = path.casefold()
    reserved = (".github/workflows", ".gitattributes", ".gitmodules")
    if any(folded == p or folded.startswith(p + "/") for p in reserved):
        raise Blocked("BLOCKED_POLICY", f"Reserved destination: {path!r}")
    return path


def check_existing_paths(paths, tree):
    # Include aliases of all implicit ancestors, even if the tree provider
    # omits explicit directory records. Unrelated legacy aliases do not block
    # a transfer unless a requested path or ancestor intersects them.
    aliases = {}
    for old in tree:
        parts = old.split("/")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            aliases.setdefault(prefix.casefold(), set()).add(prefix)
    for path in paths:
        parts = path.split("/")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            matches = aliases.get(prefix.casefold(), set())
            if matches - {prefix}:
                raise Blocked("BLOCKED_POLICY", f"Existing tree case alias: {prefix}")


def decode_bounded_base64(raw, size):
    """Validate advertised size before copying/normalizing a response string."""
    if type(size) is not int or not 0 <= size <= MAX_FILE:
        raise ValueError("Invalid expected blob size")
    chars = 4 * ((size + 2) // 3)
    # GitHub wraps at 60 characters; tolerate CRLF and a terminal newline.
    max_raw = chars + 2 * ((chars + 59) // 60 + 1)
    if not isinstance(raw, str) or len(raw) > max_raw:
        raise ValueError("Raw Base64 response exceeds size bound")
    encoded = raw.replace("\r", "").replace("\n", "")
    if len(encoded) != chars:
        raise ValueError("Incorrect encoded length")
    data = base64.b64decode(encoded, validate=True)
    if len(data) != size or base64.b64encode(data).decode("ascii") != encoded:
        raise ValueError("Incorrect size or noncanonical Base64")
    return data


def valid_base(base):
    if (not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_./-]*', base)
            or '..' in base or '//' in base or base.endswith(('/', '.', '.lock'))
            or any(x.startswith('.') or x.endswith('.lock') for x in base.split('/'))):
        raise Blocked('BLOCKED_POLICY', 'Unsupported base branch name')
    return base


@dataclass(frozen=True)
class Artifact:
    path: str
    data: bytes
    expected: str | None = None

    def __post_init__(self):
        valid_path(self.path)
        if len(self.data) > MAX_FILE:
            raise Blocked('BLOCKED_SIZE', f'{self.path}: exceeds 25 MiB helper limit')
        if self.expected is not None and (not re.fullmatch(r'[0-9a-fA-F]{64}', self.expected)
                or sha256(self.data) != self.expected.lower()):
            raise Blocked('BLOCKED_SOURCE', f'{self.path}: historical SHA-256 mismatch')

    @property
    def sha(self):
        return blob_sha(self.data)

    def receipt(self):
        return {'path': self.path, 'bytes': len(self.data), 'sha256': sha256(self.data), 'git_blob_sha': self.sha}


class GhApi:
    def __call__(self, method, endpoint, body=None):
        args = ['gh', 'api', '--hostname', 'github.com', '--method', method,
                '-H', 'Accept: application/vnd.github+json', endpoint]
        payload = None
        if body is not None:
            args += ['--input', '-']
            payload = json.dumps(body, separators=(',', ':')).encode('utf-8')
        try:
            p = subprocess.run(args, input=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               check=False, timeout=180)
        except FileNotFoundError as exc:
            raise Blocked('BLOCKED_TRANSPORT', 'GitHub CLI executable unavailable in this runtime') from exc
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise Blocked('BLOCKED_TRANSPORT', f'{method} {endpoint}: execution failed or timed out; inspect remote state before retrying') from exc
        if p.returncode:
            # Do not print arbitrary subprocess stderr or credentials.
            err = p.stderr.decode('utf-8', errors='replace')
            status = re.search(r'HTTP (\d{3})', err)
            code = status.group(1) if status else 'unknown'
            kind = ('BLOCKED_AUTH' if code in ('401','403') else
                    'BLOCKED_POLICY' if code in ('404','409','422') else 'BLOCKED_TRANSPORT')
            raise Blocked(kind, f'{method} {endpoint}: gh failed (HTTP {code}); inspect authorization/ref state before retry')
        try:
            return json.loads(p.stdout)
        except (ValueError, UnicodeError) as exc:
            raise Blocked('BLOCKED_VERIFY', f'{method} {endpoint}: invalid JSON response') from exc


def upload(api, repo, base, artifacts, *, apply=False, allow_public=False, branch=None):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo) or any(x in ('.','..') for x in repo.split('/')):
        raise Blocked('BLOCKED_POLICY', 'Repository must be OWNER/REPO on github.com')
    valid_base(base)
    if not artifacts:
        raise Blocked('BLOCKED_POLICY', 'No files')
    check_paths([a.path for a in artifacts])
    if sum(len(a.data) for a in artifacts) > MAX_BATCH:
        raise Blocked('BLOCKED_SIZE', 'Batch exceeds 50 MiB helper limit')
    root = 'repos/' + repo
    def get(path): return api('GET', root + path)
    def post(path, body): return api('POST', root + path, body)
    def read_tree(sha):
        t = get('/git/trees/' + sha + '?recursive=1')
        if t.get('truncated') is not False or not isinstance(t.get('tree'), list):
            raise Blocked('BLOCKED_VERIFY', 'Incomplete tree; refusing to infer absent paths')
        entries = {e['path']: e for e in t['tree']}
        if len(entries) != len(t['tree']):
            raise Blocked('BLOCKED_VERIFY', 'Duplicate Git tree paths')
        return entries
    def verify_blob(a):
        r = get('/git/blobs/' + a.sha)
        try:
            if r.get('encoding') != 'base64' or r.get('sha') != a.sha:
                raise ValueError('wrong blob metadata')
            if r.get('size') != len(a.data):
                raise ValueError('wrong blob size')
            remote = decode_bounded_base64(r['content'], len(a.data))
            if remote != a.data or blob_sha(remote) != a.sha:
                raise ValueError('wrong bytes')
        except (KeyError, TypeError, ValueError) as exc:
            raise Blocked('BLOCKED_VERIFY', f'Blob read-back mismatch: {a.path}') from exc
    meta = get('')
    if meta.get('full_name', '').casefold() != repo.casefold() or not isinstance(meta.get('private'), bool):
        raise Blocked('BLOCKED_VERIFY', 'Repository identity/visibility could not be verified')
    if not meta['private'] and not allow_public:
        raise Blocked('BLOCKED_POLICY', 'Public destination requires explicit authorization (--allow-public)')
    ref_endpoint = '/git/ref/heads/' + quote(base, safe='/')
    head = get(ref_endpoint)['object']['sha']
    tree = get('/git/commits/' + head)['tree']['sha']
    old = read_tree(tree)
    check_existing_paths([a.path for a in artifacts], old)
    receipt = {'repository': repo, 'base': base, 'base_sha': head, 'files': [a.receipt() for a in artifacts]}
    new = []
    for a in artifacts:
        for parent in PurePosixPath(a.path).parents:
            name = parent.as_posix()
            if name != '.' and name in old and old[name]['type'] != 'tree':
                raise Blocked('BLOCKED_POLICY', f'Parent path collision: {name}')
        if a.path in old:
            item = old[a.path]
            if item.get('type') != 'blob' or item.get('mode') != '100644' or item.get('sha') != a.sha:
                raise Blocked('BLOCKED_POLICY', f'Different existing destination: {a.path}')
            verify_blob(a)
        else:
            new.append(a)
    if not new:
        if get(ref_endpoint)['object']['sha'] != head:
            raise Blocked('BLOCKED_VERIFY', 'Target HEAD advanced during verification; repeat inspection')
        return dict(receipt, status='VERIFIED_ON_TARGET', commit=head)
    if not apply:
        return dict(receipt, status='PLAN_READY', new_files=len(new))
    if get(ref_endpoint)['object']['sha'] != head:
        raise Blocked('BLOCKED_POLICY', 'Base moved since inspection; replan before upload')
    additions = []
    for a in new:
        out = post('/git/blobs', {'encoding':'base64', 'content':base64.b64encode(a.data).decode('ascii')})
        if out.get('sha') != a.sha:
            raise Blocked('BLOCKED_VERIFY', f'Created blob SHA mismatch: {a.path}')
        verify_blob(a)
        additions.append({'path':a.path,'type':'blob','mode':'100644','sha':a.sha})
    new_tree = post('/git/trees', {'base_tree':tree,'tree':additions})['sha']
    result_tree = read_tree(new_tree)
    expected = {p:(e.get('type'), e.get('mode'), e.get('sha')) for p,e in old.items() if e.get('type') != 'tree'}
    expected.update({a.path:('blob','100644',a.sha) for a in new})
    actual = {p:(e.get('type'), e.get('mode'), e.get('sha')) for p,e in result_tree.items() if e.get('type') != 'tree'}
    if expected != actual:
        raise Blocked('BLOCKED_VERIFY', 'Tree does not preserve exact requested and unrelated file mappings')
    commit = post('/git/commits', {'message':'docs: archive verified original binary artifacts','tree':new_tree,'parents':[head]})['sha']
    c = get('/git/commits/' + commit)
    if c['tree']['sha'] != new_tree or [p['sha'] for p in c['parents']] != [head]:
        raise Blocked('BLOCKED_VERIFY', 'Commit tree or parent mismatch')
    branch = branch or 'upload-binary/' + secrets.token_hex(10)
    valid_base(branch)
    if branch == base or not branch.startswith('upload-binary/'):
        raise Blocked('BLOCKED_POLICY', 'Refusing non-review branch')
    if get(ref_endpoint)['object']['sha'] != head:
        raise Blocked('BLOCKED_POLICY', 'Base changed before publication; replan')
    published = post('/git/refs', {'ref':'refs/heads/'+branch,'sha':commit})
    try:
        if published['object']['sha'] != commit or get('/git/ref/heads/' + quote(branch,safe='/'))['object']['sha'] != commit:
            raise Blocked('BLOCKED_VERIFY', 'Published branch mismatch')
        for a in artifacts:
            verify_blob(a)
        pr = post('/pulls', {'title':'Archive verified original binary artifacts','head':branch,'base':base,
                            'body':'Byte-for-byte verified original artifacts. No automatic merge.\n\n' + '\n'.join(f'- `{a.path}` — SHA-256 `{sha256(a.data)}` ({len(a.data)} bytes)' for a in artifacts)})
        if pr.get('head', {}).get('sha') != commit or not pr.get('html_url') or pr.get('base', {}).get('ref') != base:
            raise Blocked('BLOCKED_VERIFY', 'PR head/base verification failed')
    except (Blocked, KeyError, TypeError) as exc:
        raise Blocked(getattr(exc,'status','BLOCKED_VERIFY'), f'Ref publication attempted for {branch} at {commit}; inspect branch/PR before retry: {exc}') from exc
    return dict(receipt,status='PR_OPEN_VERIFIED',branch=branch,commit=commit,pr_url=pr['html_url'])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True)
    p.add_argument('--base', default='main')
    p.add_argument('--file', nargs=2, action='append', required=True, metavar=('SOURCE','DEST'))
    p.add_argument('--sha256', nargs=2, action='append', default=[], metavar=('DEST','DIGEST'))
    p.add_argument('--apply', action='store_true', help='Perform the already authorized upload and create a review PR')
    p.add_argument('--allow-public', action='store_true', help='Only when the user explicitly authorizes public repository exposure')
    args = p.parse_args(argv)
    try:
        expected = dict(args.sha256)
        if len(expected) != len(args.sha256) or set(expected) - {dst for _,dst in args.file}:
            raise Blocked('BLOCKED_POLICY','Duplicate or unmatched expected digest')
        artifacts = []
        total = 0
        for src,dst in args.file:
            f = Path(src)
            if f.is_symlink() or not f.is_file():
                raise Blocked('BLOCKED_SOURCE', f'{dst}: source must be an authorized regular file')
            if f.stat().st_size > MAX_FILE:
                raise Blocked('BLOCKED_SIZE', f'{dst}: source exceeds size cap')
            with f.open('rb') as stream:
                data = stream.read(MAX_FILE+1)
            total += len(data)
            if total > MAX_BATCH:
                raise Blocked('BLOCKED_SIZE', 'Batch exceeds size cap')
            artifacts.append(Artifact(dst,data,expected.get(dst)))
        print(json.dumps(upload(GhApi(),args.repo,args.base,artifacts,apply=args.apply,allow_public=args.allow_public),ensure_ascii=False,indent=2))
        return 0
    except (Blocked,OSError,KeyError,TypeError,ValueError) as exc:
        print(json.dumps({'status':getattr(exc,'status','BLOCKED_VERIFY'),'error':str(exc)},ensure_ascii=False),file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
