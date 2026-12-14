#!/usr/bin/env python3
"""Read-only, redacted inventory of the accessible local Linux execution environment.
No installs, credentials, environment values, private paths, network scans or config changes.
DNS checks, authentication status and local smoke tests are opt-in. Python 3.10+; standard library only.
"""
import argparse
import datetime
import importlib.metadata as metadata
import importlib.util
import json
import os
import pathlib
import platform
import shutil
import socket
import subprocess
import tempfile
import hashlib
import zipfile

TOOLS = '''bash sh python python3 pip pip3 node npm npx deno bun tsc git gh git-lfs curl wget openssl ssh rsync tar gzip zip unzip zstd xz jq yq make cmake gcc g++ clang rustc cargo go java javac gradle mvn dotnet pwsh docker podman kubectl helm az aws gcloud apt apt-get dpkg sudo ffmpeg imagemagick convert magick pdftotext pandoc libreoffice soffice playwright pytest ruff uv ip ping dig nslookup getent chromium chromium-browser google-chrome firefox tesseract dot qemu-system-x86_64 godot ninja file xxd base64 sha256sum bzip2 unshare systemctl skopeo trivy grype syft shellcheck'''.split()
VERSION_ARGS = {x:['--version'] for x in 'bash python node npm tsc git gh curl wget rsync tar gzip zstd xz jq make cmake gcc g++ clang rustc cargo javac gradle mvn dotnet pwsh docker podman helm az aws gcloud apt dpkg sudo magick pandoc libreoffice pytest uv chromium tesseract dot ninja file trivy grype syft shellcheck'.split()}
VERSION_ARGS.update({'go':['version'],'java':['-version'],'openssl':['version'],'ffmpeg':['-version'],'pdftotext':['-v'],'git-lfs':['version'],'zip':['-v'],'unzip':['-v'],'kubectl':['version','--client']})
# Only local version commands, not CLI commands that can contact external services.
for x in ('az','aws','gcloud','docker','podman','kubectl','helm','gradle','mvn','pwsh','sudo'):
    VERSION_ARGS.pop(x,None)
MODULES = 'artifact_tool docx pptx reportlab fitz openpyxl playwright torch transformers pyarrow duckdb flask fastapi numpy pandas scipy matplotlib PIL sklearn cv2 sympy requests httpx cryptography lxml bs4'.split()

def run(argv, timeout=5):
    try:
        p=subprocess.run(argv, capture_output=True, text=True, errors='replace', timeout=timeout, check=False)
        return p.returncode,(p.stdout+'\n'+p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return None,''

def read(path):
    try: return pathlib.Path(path).read_text(encoding='utf-8',errors='replace').strip()
    except OSError: return None

def limit(name):
    x=read('/sys/fs/cgroup/'+name)
    if x is None: return None
    if x.isdecimal(): return int(x)
    return x

def memory():
    out={}
    for line in (read('/proc/meminfo') or '').splitlines():
        key,_,value=line.partition(':')
        if key in ('MemTotal','MemAvailable','SwapTotal'):
            out[key+'_bytes']=int(value.split()[0])*1024
    return out

def smoke_tests():
    results={}
    with tempfile.TemporaryDirectory(prefix='env-inventory-') as d:
        p=pathlib.Path(d); sample=os.urandom(5_000_000)
        with zipfile.ZipFile(p/'test.zip','w',compression=zipfile.ZIP_DEFLATED) as z: z.writestr('fixture.bin',sample)
        with zipfile.ZipFile(p/'test.zip') as z: results['zip_5MB_sha256_roundtrip']=hashlib.sha256(z.read('fixture.bin')).digest()==hashlib.sha256(sample).digest()
        for name,cmd in {'node':['node','-e','if(2+2!==4)process.exit(1)'],'git_init':['git','init','--quiet',str(p/'repo')],'java':['java','-version']}.items():
            results[name]=run(cmd)[0]==0 if shutil.which(cmd[0]) else None
        if shutil.which('gcc'):
            src=p/'test.c'; src.write_text('int main(void){return 0;}\n')
            results['c_compile_and_execute']=run(['gcc',str(src),'-o',str(p/'test')],10)[0]==0 and run([str(p/'test')])[0]==0
        else: results['c_compile_and_execute']=None
        try:
            with socket.socket() as s: s.bind(('127.0.0.1',0)); s.listen(1)
            results['loopback_listen']=True
        except OSError: results['loopback_listen']=False
    return results

def collect(dns=False, smoke=False, auth=False):
    osinfo={}
    for line in (read('/etc/os-release') or '').splitlines():
        k,_,v=line.partition('=')
        if k in ('ID','PRETTY_NAME','VERSION_ID','DEBIAN_VERSION_FULL'): osinfo[k]=v.strip('"')
    packages=[]
    if shutil.which('dpkg-query'):
        rc,out=run(['dpkg-query','-W','-f=${db:Status-Abbrev}\t${binary:Package}\t${Version}\n'],15)
        if rc==0:
            for line in out.splitlines():
                cols=line.split('\t')
                if len(cols)==3 and cols[0].startswith('ii'): packages.append({'name':cols[1],'version':cols[2]})
    py=sorted([{'name':d.metadata.get('Name','unknown'),'version':d.version} for d in metadata.distributions()],key=lambda x:x['name'].lower())
    tools={}
    for x in TOOLS:
        available=shutil.which(x) is not None; item={'on_path':available}
        if available and x in VERSION_ARGS:
            rc,out=run([x]+VERSION_ARGS[x]); item['version_probe_exit']=rc
            if out: item['version_output_first_line']=out.splitlines()[0][:300]
        tools[x]=item
    disk=shutil.disk_usage('/mnt/data' if pathlib.Path('/mnt/data').is_dir() else tempfile.gettempdir())
    dns_status={}
    if dns and shutil.which('getent'):
        for host in ('github.com','api.github.com','deb.debian.org'):
            rc,_=run(['getent','ahostsv4',host],3); dns_status[host]={'resolved':rc==0,'exit_code':rc}
    return {'schema_version':1,'observed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'local accessible runtime only; not physical host, hypervisor or control plane','os':osinfo,'kernel':platform.release(),'architecture':platform.machine(),'root':os.geteuid()==0 if hasattr(os,'geteuid') else None,'visible_cpu_count':os.cpu_count(),'affinity_cpu_count':len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,'memory':memory(),'cgroup_v2':{'cpu.max':limit('cpu.max'),'memory.max':limit('memory.max'),'pids.max':limit('pids.max')},'disk':{'total_bytes':disk.total,'free_bytes':disk.free},'gpu_nvidia_device_detected':pathlib.Path('/dev/nvidia0').exists(),'writable':{p:os.access(p,os.W_OK) for p in ('/mnt/data','/tmp')},'tools':tools,'debian_packages':packages,'python_distributions':py,'python_modules_discoverable':{x:importlib.util.find_spec(x) is not None for x in MODULES},'network':{'dns_nameserver_configured':any(l.startswith('nameserver ') for l in (read('/etc/resolv.conf') or '').splitlines()),'default_ipv4_route_present':any(l.startswith('default ') for l in run(['ip','-4','route','show','default'])[1].splitlines()) if shutil.which('ip') else None,'dns_checks':dns_status,'credential_variables_present':{x:bool(os.environ.get(x)) for x in ('GH_TOKEN','GITHUB_TOKEN')},'proxy_variables_present':{x:bool(os.environ.get(x)) for x in ('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY')},'gh_auth_status_exit':run(['gh','auth','status'],5)[0] if auth and shutil.which('gh') else None,'gh_auth_check_requested':auth,'tcp_tls_not_tested_by_this_script':True},'smoke_tests':smoke_tests() if smoke else {},'limitations':['Presence is not proof of functionality. Version probes may be unsupported.','No secret values, private configuration, account identity, host metadata or external network scans collected.','Connector and installed plugin discovery must be collected separately by the ChatGPT host.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dns',action='store_true');p.add_argument('--smoke',action='store_true');p.add_argument('--auth',action='store_true',help='Check GitHub CLI auth status without exposing output; may contact GitHub');a=p.parse_args(); print(json.dumps(collect(a.dns,a.smoke,a.auth),indent=2,ensure_ascii=False))
if __name__=='__main__': main()
