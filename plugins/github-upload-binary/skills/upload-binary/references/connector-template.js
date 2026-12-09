// Reference orchestration for the documented host tool execution context.
// Not a standalone Node program, not a new tool. No network/filesystem imports.
// Supply exact tool operations matching the current host's advertised schemas.
// The caller handles authorized upload/discovery, commit/ref, and cleanup.
const BASE64_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function sha256(data) {
  const len=Math.ceil((data.length+9)/64)*64, msg=new Uint8Array(len);
  msg.set(data); msg[data.length]=128;
  const v=new DataView(msg.buffer);
  v.setUint32(len-8,Math.floor(data.length/536870912)); v.setUint32(len-4,(data.length*8)>>>0);
  const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],w=new Uint32Array(64),ro=(a,b)=>(a>>>b)|(a<<(32-b));
  for(let j=0;j<len;j+=64){
    for(let i=0;i<16;i++)w[i]=v.getUint32(j+i*4);
    for(let i=16;i<64;i++){let x=w[i-15],y=w[i-2];w[i]=w[i-16]+(ro(x,7)^ro(x,18)^(x>>>3))+w[i-7]+(ro(y,17)^ro(y,19)^(y>>>10));}
    let [a,b,c,d,e,f,g,h]=H;
    for(let i=0;i<64;i++){let t1=(h+(ro(e,6)^ro(e,11)^ro(e,25))+((e&f)^((~e)&g))+K[i]+w[i])>>>0,t2=((ro(a,2)^ro(a,13)^ro(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
    [a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)>>>0);
  }
  return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
function decodeBase64(s) {
  // Avoid a repeated-group regex over megabyte payloads (stack exhaustion).
  if (typeof s!=="string" || s.length%4 || s.length>4*Math.ceil(25*1024*1024/3) || /[^A-Za-z0-9+/=]/.test(s)) throw Error("Invalid Base64");
  const firstPad=s.indexOf("=");
  if(firstPad!==-1 && !((firstPad===s.length-1)||(firstPad===s.length-2&&s.endsWith("==")))) throw Error("Invalid padding");
  const pad=s.endsWith("==")?2:s.endsWith("=")?1:0;
  if (pad===2 && (BASE64_ALPHABET.indexOf(s[s.length-3])&15) || pad===1 && (BASE64_ALPHABET.indexOf(s[s.length-2])&3)) throw Error("Noncanonical padding");
  const out=new Uint8Array(s.length/4*3-pad);let p=0;
  for(let i=0;i<s.length;i+=4){const z=(BASE64_ALPHABET.indexOf(s[i])<<18)|(BASE64_ALPHABET.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:BASE64_ALPHABET.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:BASE64_ALPHABET.indexOf(s[i+3]));if(p<out.length)out[p++]=(z>>>16)&255;if(p<out.length)out[p++]=(z>>>8)&255;if(p<out.length)out[p++]=z&255;}
  return out;
}
function selfTest(){
  if(sha256(new Uint8Array([97,98,99]))!=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"||sha256(new Uint8Array(0))!=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")throw Error("SHA-256 self-test failed");
}
function checkManifest(m, ids){
  if(m.schema!==1||m.line_chars!==256||!Number.isSafeInteger(m.bytes)||m.bytes<0||m.bytes>25*1024*1024||m.base64_chars!==4*Math.ceil(m.bytes/3)||!Array.isArray(m.chunks)||!Array.isArray(ids)||ids.length!==m.chunks.length||new Set(ids).size!==ids.length||!/^[a-f0-9]{64}$/.test(m.sha256)||!/^[a-f0-9]{40}$/.test(m.git_blob_sha))throw Error("Invalid manifest");
  let sum=0;
  for(const [i,c] of m.chunks.entries()){if(c.index!==i+1||!Number.isSafeInteger(c.base64_chars)||c.base64_chars<4||c.base64_chars>800000||c.base64_chars%4||c.lines!==Math.ceil(c.base64_chars/256)||c.text_bytes!==c.base64_chars+c.lines||!/^[a-f0-9]{64}$/.test(c.base64_sha256)||typeof ids[i]!=="string"||!ids[i])throw Error("Invalid chunk metadata");sum+=c.base64_chars;}
  if(sum!==m.base64_chars)throw Error("Encoded length mismatch");
}
async function createVerifiedBlob({read,createBlob,repo,manifest,ids}){
  selfTest();checkManifest(manifest,ids);
  const segments=[];
  for(let i=0;i<manifest.chunks.length;i++){
    const c=manifest.chunks[i],jobs=[],pieces=[];
    for(let start=1;start<=c.lines;start+=64)jobs.push({start,n:Math.min(64,c.lines-start+1),expected:Math.min(64*256,c.base64_chars-(start-1)*256)});
    for(let j=0;j<jobs.length;j+=4){
      const batch=jobs.slice(j,j+4);
      const r=await read({read:batch.map(x=>({ref_id:ids[i],mode:"full",start_line:x.start,max_lines:x.n,include_images:false}))});
      if(r.warnings?.length||!Array.isArray(r.results)||r.results.length!==batch.length)throw Error("Read batch failed");
      for(let k=0;k<batch.length;k++){
        const a=r.results[k],x=batch[k];
        if(!a||a.warnings?.length||!Array.isArray(a.content)||a.content.some(p=>typeof p!=="string"))throw Error("Invalid text response");
        const part=a.content.join("\n").replace(/[\r\n\t ]/g,"");
        if(part.length!==x.expected||!/^[A-Za-z0-9+/=]+$/.test(part))throw Error("Read window mismatch");
        pieces.push(part);
      }
    }
    const segment=pieces.join("");
    if(segment.length!==c.base64_chars||sha256(Uint8Array.from(segment,s=>s.charCodeAt(0)))!==c.base64_sha256)throw Error("Chunk checksum mismatch");
    if(i<manifest.chunks.length-1&&segment.includes("="))throw Error("Padding before final chunk");
    segments.push(segment);
  }
  const content=segments.join(""),data=decodeBase64(content);
  if(data.length!==manifest.bytes||sha256(data)!==manifest.sha256)throw Error("Original checksum mismatch");
  const r=await createBlob({repository_full_name:repo,encoding:"base64",content});
  if(r.result?.sha!==manifest.git_blob_sha)throw Error("Git blob ID mismatch");
  return {status:"BLOB_VERIFIED",bytes:manifest.bytes,sha256:manifest.sha256,git_blob_sha:r.result.sha};
}
async function verifyCommittedPath({fetchFile,repo,path,commit,manifest}){
  selfTest();
  if(!/^[a-f0-9]{40}$/.test(commit))throw Error("Immutable commit required");
  const {result:r}=await fetchFile({repository_full_name:repo,path,ref:commit,encoding:"base64"});
  if(r.encoding!=="base64"||r.sha!==manifest.git_blob_sha||r.git_lfs_pointer)throw Error("Blob metadata mismatch");
  if(!Number.isSafeInteger(manifest.bytes)||manifest.bytes<0||manifest.bytes>25*1024*1024)throw Error("Invalid expected size");
  const chars=4*Math.ceil(manifest.bytes/3),maxRaw=chars+2*(Math.ceil(chars/60)+1);
  if(typeof r.content!=="string"||r.content.length>maxRaw)throw Error("Raw Base64 response exceeds size bound");
  const encoded=r.content.replace(/[\r\n]/g,"");
  if(encoded.length!==chars)throw Error("Encoded length mismatch");
  const bytes=decodeBase64(encoded),hash=sha256(bytes);
  if(bytes.length!==manifest.bytes||hash!==manifest.sha256)throw Error("Read-back checksum mismatch");
  return {status:"PATH_VERIFIED",path,commit,bytes:bytes.length,sha256:hash,git_blob_sha:r.sha};
}
// Example (adapt to available host schemas):
// await createVerifiedBlob({read: tools.files__read, createBlob: tools.mcp__GitHub__create_blob, repo, manifest, ids});
// await verifyCommittedPath({fetchFile: tools.mcp__GitHub__fetch_file, repo, path, commit, manifest});
// Emit only receipts; never emit content or decoded bytes.
