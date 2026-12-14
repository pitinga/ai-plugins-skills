# Execução, push, pull e ciclo de vida

Esta referência substitui os scripts qga-exec.sh/qga.py da entrada por contratos
seguros e um exemplo de núcleo testável. Não é uma CLI instalada. O adaptador
real deve usar `libvirt.open(uri)`/`lookupByUUIDString`, fechar conexão e chamar
`libvirt_qemu.qemuAgentCommand(dom, json.dumps(request), timeout, 0)`;
valide resultado, exceções, configuração e escopo. Não execute sem autorização.

## Local de execução

O adaptador real, virsh e toda operação QGA executam na VM de trabalho externa
autorizada, nunca na VM local do ChatGPT. O controle ChatGPT pode preparar
scripts e testar este núcleo Python com RPCs simuladas offline; mocks não
exigem instalação de QEMU/libvirt nem demonstram operação real. A transferência
"local" dos exemplos significa o lado cliente dentro da VM externa autorizada,
não acesso direto ao sandbox ChatGPT. Coleta para ChatGPT exige mecanismo de
transferência autorizado e verificação separada.

## Bash/PowerShell

Monte JSON com `jq -cn --arg path "$EXECUTABLE" --argjson args "$ARGS_JSON"`
e expressão `{execute:"guest-exec",arguments:{path:$path,arg:$args,"capture-output":true}}`.
Valide previamente que ARGS_JSON é array de strings; use parâmetros separados
para entradas. No PowerShell 7, hashtable + `ConvertTo-Json -Depth 6 -Compress`
com strings normais; não monte JSON com concatenação. Para qualquer shell,
verifique código de saída de virsh e objeto JSON, preserve resposta final e
flags. Não use `jq ... // 0` para exitcode. Se houver timeout, não reexecute
automaticamente; capture PID conhecido e evidência. Para scripts de confiança,
`/bin/sh -c` ou PowerShell explicitamente escolhido, não default para argv.

## Núcleo Python ilustrativo

O código abaixo recebe uma função de transporte `rpc(name, args, timeout)` que
retorna o valor de `return` somente após validar resposta/erro JSON e identidade.
Sem dependência direta de libvirt para permitir teste offline. Timeout de
RPC perdido deve propagar erro; não há retry automático de RPC de escrita.

```python
import base64
import math
import time


def b64(value):
    if not isinstance(value, str):
        raise ValueError("invalid base64 field")
    return base64.b64decode(value, validate=True)


def remaining(deadline):
    left = deadline - time.monotonic()
    if left < 1:
        raise TimeoutError("deadline exceeded; state may be unknown")
    return min(30, math.floor(left))


def run_exec(rpc, path, args=(), timeout=300):
    if timeout <= 0 or not isinstance(path, str) or not path:
        raise ValueError("invalid execution parameters")
    args = list(args)
    if not all(isinstance(a, str) for a in args):
        raise ValueError("argv must contain strings")
    deadline = time.monotonic() + timeout
    pid = rpc("guest-exec", {"path": path, "arg": args,
              "capture-output": True}, remaining(deadline))["pid"]
    if type(pid) is not int or pid <= 0:
        raise ValueError("invalid PID; execution state unknown")
    while True:
        try:
            status = rpc("guest-exec-status", {"pid": pid}, remaining(deadline))
        except Exception as exc:
            raise RuntimeError(f"PID {pid}: terminal state unknown") from exc
        if type(status.get("exited")) is not bool:
            raise ValueError("invalid process state")
        if status["exited"]:
            # Retain original terminal metadata before any decoding/reporting.
            return pid, status
        time.sleep(min(0.3, max(0, deadline - time.monotonic())))


def decode_terminal(status):
    if status.get("exited") is not True:
        raise ValueError("not terminal")
    code, signal = status.get("exitcode"), status.get("signal")
    if ((type(code) is int) == (type(signal) is int)):
        raise ValueError("ambiguous/missing termination status")
    out = b64(status.get("out-data", ""))
    err = b64(status.get("err-data", ""))
    truncated = bool(status.get("out-truncated") or status.get("err-truncated"))
    return code, signal, out, err, truncated


def write_chunk(rpc, handle, data, deadline):
    offset = 0
    while offset < len(data):
        part = data[offset:]
        res = rpc("guest-file-write", {"handle": handle,
                  "buf-b64": base64.b64encode(part).decode("ascii")},
                  remaining(deadline))
        count = res.get("count")
        if type(count) is not int or not 0 < count <= len(part):
            raise IOError("invalid/no write progress; staging incomplete")
        offset += count
    return offset


def read_chunk(rpc, handle, count, deadline):
    res = rpc("guest-file-read", {"handle": handle, "count": count},
              remaining(deadline))
    data = b64(res.get("buf-b64", ""))
    actual = res.get("count")
    eof = res.get("eof")
    if (type(actual) is not int or actual != len(data) or actual > count
            or type(eof) is not bool or (not data and not eof)):
        raise IOError("inconsistent/no-progress read")
    return data, eof
```

`run_exec` returns raw terminal status (persist it before decode). If launch
RPC failed, PID may be unknown and command may still have executed; report it.
`decode_terminal` preserves code/signal and truncation separately; success
requires exitcode zero and no signal; completeness requires no truncation.
Output can be empty legitimately. Do not assume Windows signal is POSIX.
`remaining` uses whole-second libvirt timeout; conservatively declines last
fraction of second. For production, enforce cancellation and process ownership
outside this core. No live QGA tests are implied by unit tests of these functions.

## Full transfer contract

Push: choose trusted guest staging directory, unique file name and exclusive
creation using a trusted guest-side helper where needed; `guest-file-open`
`wb` truncates, so don't use on a preexisting path or a path in an untrusted
shared directory. If exclusive ownership cannot be ensured, stop. Open,
stream bounded chunks, call write_chunk, update byte count and hash; flush then
close. Verify guest size and SHA-256 using authorized known tools (Linux
sha256sum, Windows Get-FileHash -LiteralPath); compare to local computed values.
Only then rename through reviewed platform-specific no-overwrite primitive,
checking identity/atomicity/filesystem limitations. No `mv` overwrite, no
shell concatenation of paths. On uncertain RPC, leave stage quarantined and
report rather than retry possibly repeated writes. Guest file access is often
privileged; check permissions/destination policy, no automatic chown/chmod.

Pull: open remote source `rb` (regular file in scope), establish stable snapshot
or verify before/after digest and size, reject changing source. Read bounded
chunks until EOF, using read_chunk; enforce total byte/deadline cap and validate
counts. Empty without EOF is a failure, empty with EOF is valid. Create local
exclusive temporary file in destination directory, hash while writing, close
and validate remote digest. Commit without replacing existing destination
(e.g. exclusive hard link from staging when supported); if not available stop
or use explicitly approved safe platform-specific equivalent. Remove only
owned temp after success. Do not consider flush alone a durability guarantee.
Finally close QGA handle with bounded cleanup; if close fails, log separately
without masking original failure. Never treat a malformed/missing reply as OK.

For large data, prefer a dedicated volume, ISO, authorized virtiofs, network or
libguestfs offline, depending on isolation. Confirm both source and destination
ownership and no concurrent writer; do not use offline image editing on a live VM.

## CI VM lifecycle

Preflight → create unique resources + record manifest → readiness → stage
verified inputs → run reviewed tests → collect results/logs even on failure →
request graceful shutdown → poll terminal state → cleanup only recorded owned
resources if authorized. Preserve test exit code separately from teardown
failures; missing results or failed cleanup cannot be silently counted green.
No blanket `destroy`, no `undefine --remove-all-storage --nvram`; explicit
fallback only on verified disposable UUID, explicit disk paths and no shared
backing. If guest remains running, retain artifacts and report blocker.
