# Protocolo QGA, execução e timeouts

## Transportes

Os comandos de diagnóstico/execução deste documento são destinados à VM de
trabalho externa autorizada que hospeda o hipervisor. Não instale nem execute
QEMU/libvirt ou acesse sockets do hipervisor na VM local do ChatGPT.

O protocolo usa objetos JSON no canal do agente, distinto do monitor QMP do
hipervisor. Use libvirt para domínios gerenciados; não abra simultaneamente seu
socket interno. Para QEMU puro, use socket Unix privado (diretório 0700 do
usuário autorizado) e um único cliente. Não exponha TCP público.

Em libvirt: `virsh -c qemu:///system qemu-agent-command "$VM" '{"execute":"guest-ping"}' --timeout 5`
(seleção de opções depende da versão; consulte `virsh help qemu-agent-command`).
`guest-info` lista versão e `supported_commands`, inclusive `enabled` e
`success-response`. Um comando pode não responder em sucesso por definição.
Inspecione JSON de erro; não suponha que toda resposta possui `return`.

Para cliente raw: ao conectar ou após timeout de leitura, use
`guest-sync-delimited` com ID aleatório de 64 bits dentro da faixa aceita pelo
parser, precedido pelo byte 0xFF. Descarte dados anteriores; ao receber o
sentinela de resposta 0xFF, reinicialize o parser e espere resposta do ID exato.
Use deadline, tamanho máximo de resposta e framing JSON; não aceite outra
resposta como sucesso. `guest-sync` é alternativa com tratamento explícito de
respostas antigas e parciais; não é um comando de cancelamento. Em libvirt,
o cliente não controla esse framing: respeite a sincronização/recuperação da
biblioteca, não envie bytes raw e não force uma segunda RPC como suposta cura.

## Execução

Exemplos de payload apenas para ambiente autorizado, sem side effects:

```json
{"execute":"guest-exec","arguments":{"path":"/bin/cat","arg":["/etc/os-release"],"capture-output":true}}
```

```json
{"execute":"guest-exec","arguments":{"path":"C:\\Windows\\System32\\cmd.exe","arg":["/d","/c","ver"],"capture-output":true}}
```

O JSON Windows usa barras invertidas escapadas. Use `ConvertTo-Json` ou
`json.dumps`; nunca concatene entrada não confiável com shell. PowerShell
pode usar caminho absoluto do executável, `-NoProfile`, `-NonInteractive`,
`-Command` apenas para script confiável. Se a intenção é listar um diretório,
prefira parâmetros estruturados, `-LiteralPath` no comando PowerShell e não
interpole entrada como código. `input-data` é Base64; `env` é lista `K=V`.
Não coloque segredos em argumentos, logs, histórico ou relatórios.

O servidor aceita flag booleana `capture-output` e, conforme versão, modos
explícitos de captura. Após receber PID, solicite `guest-exec-status` com
`arguments.pid` até `exited=true`. A saída pode não estar presente, pode ser
truncada (`out-truncated`, `err-truncated`), e o primeiro estado terminal consome
metadados. Guarde a resposta imediatamente. `exitcode` pode não existir em
terminação por sinal; ausência de ambos não é sucesso. No Windows, `signal`
pode representar código de exceção, não sinal POSIX. Decodifique estritamente
Base64 em bytes; encoding da aplicação é separado. Não use `// 0` como fallback.

Deadline monotônico total inclui envio e polling; cada RPC tem limite menor
ou igual ao restante, arredondado segundo granularidade da API. Timeout
cliente não encerra processo. Se início ou polling final se perdeu, preserve
PID conhecido e estado indeterminado; não repita `guest-exec` nem o último
status consumido esperando obter o mesmo resultado. Não mate por PID sem
reconfirmar identidade e autorização. Para comandos longos, planeje um job
identificável e arquivo de resultado limitado. Não presuma existir RPC genérica
`guest-exec-kill`. Respeite bloqueios e versionamento de RPCs.
