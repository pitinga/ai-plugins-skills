import base64
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from upload_binary import Artifact, Blocked, blob_sha, sha256, upload, decode_bounded_base64


class MockGitHub:
    def __init__(self):
        self.base = 'a'*40; self.tree='b'*40; self.new_tree='c'*40; self.commit='d'*40
        self.blobs={}; self.entries={}; self.after={}; self.refs={'main':self.base}; self.calls=[]
        self.private=True; self.truncated=False; self.corrupt=False; self.extra=False
    def add(self,artifact):
        self.entries[artifact.path]={'path':artifact.path,'type':'blob','mode':'100644','sha':artifact.sha}
        self.blobs[artifact.sha]=artifact.data
    def __call__(self,method,endpoint,body=None):
        self.calls.append((method,endpoint))
        p=endpoint.removeprefix('repos/example/repo')
        if method=='GET':
            if p=='':return {'full_name':'example/repo','private':self.private}
            if p.startswith('/git/ref/heads/'):
                return {'object':{'sha':self.refs[p.removeprefix('/git/ref/heads/')]}}
            if p.startswith('/git/commits/'):
                s=p.split('/')[-1];return {'tree':{'sha':self.tree if s==self.base else self.new_tree},'parents':[{'sha':self.base}]}
            if p.startswith('/git/trees/'):
                s=p.split('/')[-1].split('?')[0];return {'tree':list((self.entries if s==self.tree else self.after).values()),'truncated':self.truncated}
            if p.startswith('/git/blobs/'):
                s=p.split('/')[-1];b=self.blobs[s];return {'sha':s,'size':len(b),'encoding':'base64','content':base64.b64encode(b+b'x' if self.corrupt else b).decode()}
        if method=='POST':
            if p=='/git/blobs':
                b=base64.b64decode(body['content'],validate=True);s=blob_sha(b);self.blobs[s]=b;return {'sha':s}
            if p=='/git/trees':
                self.after=dict(self.entries);self.after.update({e['path']:e for e in body['tree']})
                if self.extra:self.after.pop('existing.txt',None)
                return {'sha':self.new_tree}
            if p=='/git/commits':return {'sha':self.commit}
            if p=='/git/refs':
                name=body['ref'].removeprefix('refs/heads/');self.refs[name]=body['sha'];return {'object':{'sha':body['sha']}}
            if p=='/pulls':return {'html_url':'https://github.com/example/repo/pull/1','head':{'sha':self.commit},'base':{'ref':'main'}}
        raise AssertionError((method,p))


class UploadTests(unittest.TestCase):
    def setUp(self):
        self.api=MockGitHub();self.a=Artifact('docs/asset.png', b'\x89PNG\r\n\x1a\n\x00\xff')
    def run_upload(self, artifacts=None, **kw):
        return upload(self.api,'example/repo','main',artifacts or [self.a],**kw)
    def writes(self):return [c for c in self.api.calls if c[0]=='POST']
    def test_plan_no_writes(self):
        self.assertEqual(self.run_upload()['status'],'PLAN_READY');self.assertFalse(self.writes())
    def test_batch_binary_roundtrip(self):
        assets=[self.a,Artifact('b.pdf',b'%PDF-1.7\x00\xff'),Artifact('c.zip',b'PK\x03\x04\x00\xff'),Artifact('d.wav',b'RIFF\x00\x00WAVE'),Artifact('e.bin',bytes(range(256))),Artifact('empty.bin',b'')]
        self.api.add(Artifact('existing.txt',b'keep'))
        r=self.run_upload(assets,apply=True,branch='upload-binary/test')
        self.assertEqual(r['status'],'PR_OPEN_VERIFIED');self.assertEqual(self.api.refs['main'],self.api.base)
        self.assertIn('existing.txt',self.api.after)
        for a in assets:self.assertEqual(self.api.blobs[a.sha],a.data)
        self.assertEqual(sum(p.endswith('/git/trees') for _,p in self.writes()),1)
    def test_hash_mismatch(self):
        with self.assertRaises(Blocked):Artifact('docs/asset.png',b'wrong','0'*64)
    def test_hash_match(self):self.assertEqual(Artifact('f.bin',b'\0',sha256(b'\0')).data,b'\0')
    def test_conflict(self):
        self.api.add(Artifact(self.a.path,b'other'))
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(self.writes())
    def test_existing_exact(self):
        self.api.add(self.a);self.assertEqual(self.run_upload(apply=True)['status'],'VERIFIED_ON_TARGET');self.assertFalse(self.writes())
    def test_corrupted_readback(self):
        self.api.corrupt=True
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(any('/git/refs' in p for _,p in self.writes()))
    def test_tree_truncated(self):
        self.api.truncated=True
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(self.writes())
    def test_tree_unrelated_loss(self):
        self.api.add(Artifact('existing.txt',b'keep'));self.api.extra=True
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(any('/git/refs' in p for _,p in self.writes()))
    def test_public_blocked(self):
        self.api.private=False
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(self.writes())
    def test_public_authorized(self):
        self.api.private=False;self.assertEqual(self.run_upload(allow_public=True)['status'],'PLAN_READY')
    def test_paths(self):
        for bad in ['../f','/f','a//b','a\\b','.git/x','.github/workflows/x.yml','.gitattributes']:
            with self.subTest(path=bad),self.assertRaises(Blocked):Artifact(bad,b'x')
    def test_duplicate_destination(self):
        with self.assertRaises(Blocked):self.run_upload([self.a,self.a],apply=True)
        self.assertFalse(self.writes())
    def test_parent_collision(self):
        self.api.add(Artifact('docs',b'file'))
        with self.assertRaises(Blocked):self.run_upload(apply=True)
        self.assertFalse(self.writes())
    def test_portable_upload_paths(self):
        for name in ("CON", "con.txt", "NUL", "COM1.log", "a.", "a ", "a:stream",
                     ".github/workflows", ".gitattributes/file", "LPT².txt"):
            with self.subTest(name=name), self.assertRaises(Blocked):
                Artifact(name, b"x")
        self.assertFalse(self.writes())

    def test_batch_case_aliases(self):
        for paths in (("A.png", "a.PNG"), ("Dir/one", "dir/two"), ("a", "a-", "A/child")):
            with self.subTest(paths=paths), self.assertRaises(Blocked):
                self.run_upload([Artifact(p, b"x") for p in paths], apply=True)
        self.assertFalse(self.writes())

    def test_existing_tree_case_alias(self):
        self.api.add(Artifact("Docs/old.png", b"old"))
        with self.assertRaises(Blocked):
            self.run_upload(apply=True)
        self.assertFalse(self.writes())

    def test_existing_file_case_alias(self):
        self.api.add(Artifact("docs/ASSET.PNG", b"old"))
        with self.assertRaises(Blocked):
            self.run_upload(apply=True)
        self.assertFalse(self.writes())

    def test_decode_bounds_before_normalization(self):
        class Oversized(str):
            def replace(self, *args):
                raise AssertionError("Must reject before normalization")
        with self.assertRaises(ValueError):
            decode_bounded_base64(Oversized("YQ==" + "\n" * 20), 1)
        self.assertEqual(decode_bounded_base64("YQ==\r\n", 1), b"a")
        for bad in ("YR==", "YQ= ", "YQ==AAAA"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decode_bounded_base64(bad, 1)

    def test_git_sha_known_empty(self):self.assertEqual(blob_sha(b''),'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391')

if __name__=='__main__':unittest.main()
