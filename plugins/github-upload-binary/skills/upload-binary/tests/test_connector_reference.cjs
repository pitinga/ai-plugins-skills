"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const crypto = require("node:crypto");
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, "../references/connector-template.js"), "utf8") +
  "\nthis.api={sha256,decodeBase64,createVerifiedBlob,verifyCommittedPath};", ctx);
const {sha256,decodeBase64,createVerifiedBlob,verifyCommittedPath}=ctx.api;
const digest=x=>crypto.createHash("sha256").update(x).digest("hex");
function fixture(bytes){
  const data=Buffer.from(Array.from({length:bytes},(_,i)=>i%256)),encoded=data.toString("base64");
  const chunks=[],parts=[];
  for(let i=0;i<encoded.length;i+=800000){
    const segment=encoded.slice(i,i+800000),lines=segment.match(/.{1,256}/g);
    chunks.push({index:chunks.length+1,base64_chars:segment.length,lines:lines.length,text_bytes:segment.length+lines.length,base64_sha256:digest(segment)});
    parts.push(lines);
  }
  const manifest={schema:1,bytes:data.length,line_chars:256,base64_chars:encoded.length,chunks,sha256:digest(data),
    git_blob_sha:crypto.createHash("sha1").update("blob "+data.length+"\0").update(data).digest("hex")};
  return {data,encoded,manifest,ids:parts.map((_,i)=>"fixture-"+i),parts};
}
test("SHA-256 and large canonical Base64",()=>{
  const f=fixture(635000);
  assert.equal(sha256(f.data),f.manifest.sha256);
  assert.deepEqual(Buffer.from(decodeBase64(f.encoded)),f.data);
  assert.equal(decodeBase64("").length,0);
  for(const s of ["AAAA\n","A===","AB==","AAB=","AA=A","AA==AAAA","a b="])assert.throws(()=>decodeBase64(s));
});
test("two chunks, exact ranges, full checksum before Git write",async()=>{
  const f=fixture(635000);let writes=0;
  const read=async({read})=>({results:read.map(r=>({content:[f.parts[Number(r.ref_id.split("-")[1])].slice(r.start_line-1,r.start_line-1+r.max_lines).join("\n")]}))});
  const createBlob=async r=>{writes++;assert.equal(r.content,f.encoded);return {result:{sha:f.manifest.git_blob_sha}}};
  const x=await createVerifiedBlob({read,createBlob,repo:"example/test",manifest:f.manifest,ids:f.ids});
  assert.equal(x.status,"BLOB_VERIFIED");assert.equal(writes,1);
  const broken=async q=>{const r=await read(q);r.results[0].content[0]="!"+r.results[0].content[0].slice(1);return r};
  await assert.rejects(createVerifiedBlob({read:broken,createBlob,repo:"example/test",manifest:f.manifest,ids:f.ids}));
  assert.equal(writes,1);
  const changed=structuredClone(f.manifest);changed.chunks[0].base64_sha256="0".repeat(64);
  await assert.rejects(createVerifiedBlob({read,createBlob,repo:"example/test",manifest:changed,ids:f.ids}));
  assert.equal(writes,1);
  await assert.rejects(createVerifiedBlob({read,createBlob,repo:"example/test",manifest:f.manifest,ids:[f.ids[0],f.ids[0]]}));
  assert.equal(writes,1);
});
test("immutable read-back detects corrupt bytes and missing ref",async()=>{
  const f=fixture(4096),commit="a".repeat(40);
  const fetchFile=async r=>{assert.equal(r.ref,commit);return {result:{encoding:"base64",sha:f.manifest.git_blob_sha,content:f.encoded}}};
  const r=await verifyCommittedPath({fetchFile,repo:"example/test",path:"test.bin",commit,manifest:f.manifest});
  assert.equal(r.status,"PATH_VERIFIED");
  await assert.rejects(verifyCommittedPath({fetchFile,repo:"example/test",path:"test.bin",commit:"main",manifest:f.manifest}));
  await assert.rejects(verifyCommittedPath({fetchFile:async()=>({result:{encoding:"base64",sha:f.manifest.git_blob_sha,content:"AAAA"}}),repo:"example/test",path:"test.bin",commit,manifest:f.manifest}));
});
