---
name: qemu-guest-agent
description: >-
  Planeja, configura, opera e diagnostica QEMU/KVM, libvirt e QEMU Guest Agent
  (QGA) em VMs Linux e Windows autorizadas, incluindo execução sem SSH,
  transferência de arquivos, cloud-init, snapshots, CI e VMs efêmeras.
  Use para trabalhar com virtio-serial, virsh, guest-exec, guest-file,
  testes de sistemas operacionais e automação de virtualização.
---

# QEMU Guest Agent (QGA)

Skill derivada de SKILL-QEMU.md fornecido pelo usuário e revisada tecnicamente.
Não é um hipervisor, uma CLI ou um conector para a máquina do usuário. Não
assuma acesso ao host, ao libvirt ou ao guest. Não contorne políticas do ambiente.

## 0. Regras de ouro

1. QGA é um protocolo JSON de estilo QMP. O canal libvirt convencional é
   virtio-serial `org.qemu.guest_agent.0`; outros transports existem. Ele não
   depende de SSH nem de rede no guest, mas exige agente, canal e host acessíveis.
2. Prefira APIs nativas de libvirt para ciclo de vida, informações e snapshots.
   `virsh qemu-agent-command`/`virDomainQemuAgentCommand` são interfaces de baixo
   nível sem garantia de suporte de operações que contornam o estado do libvirt.
3. `guest-exec` retorna PID assíncrono; poll `guest-exec-status` até `exited`.
   Salve o primeiro resultado terminal, que consome o registro do processo.
   Base64 representa bytes, não criptografia. Verifique saída truncada, sinal e
   exitcode; resultado ausente ou inválido nunca equivale a sucesso.
4. Passe executável e argumentos separados; shell é escolha explícita para
   comandos de confiança. Construa JSON com biblioteca, jq ou ConvertTo-Json.
5. Deadline de RPC e de execução são distintos. Timeout não mata o processo;
   se o envio/resultado for incerto, registre estado indeterminado e não repita
   automaticamente comandos com efeitos colaterais.
6. Sincronização do transporte raw requer protocolo completo e descarte de
   respostas obsoletas. Não escreva diretamente em socket gerenciado por libvirt.
7. Transferência exige validar counts, Base64, EOF, tamanho e SHA-256; staging
   separado, sem sobrescrita implícita. `w`/`wb` truncam arquivos existentes.
8. QGA normalmente possui privilégios elevados no guest. Controle identidade,
   autorização, isolamento, acesso ao canal e RPCs habilitados. Não conceda
   permissões amplas, execute código não revisado ou registre segredos.

## 1. Diagnóstico e ferramentas

Identifique o host, distribuição/versão, arquitetura CPU, guest, URI libvirt,
UUID da VM, modo de acesso, KVM efetivo e comandos habilitados. Comece por
inspeção somente leitura; não procure credenciais nem outros guests fora do
escopo. Verifique disponibilidade de `virsh`, `qemu-system-*`, `qemu-img`,
`virt-install`, `cloud-localds`, `jq`, `libvirt_qemu`, `libguestfs`, serviço do
agente e drivers. Não instale dependências automaticamente. Prefira versões
suportadas pelo fornecedor e compatíveis com o projeto (LTS ou equivalente).

No Linux, confira canal e serviço; no Windows, driver VirtIO serial e QEMU-GA.
Consulte [infraestrutura e provisionamento](references/infrastructure.md).

## 2. Canal e readiness

Confirme canal XML e domínio esperado, `guest-ping`, `guest-info` e estado do
agente. VM running não prova readiness; cloud-init e instalação do agente
podem ainda estar em progresso. Use deadline monotônico e timeout por chamada.
Aguarde inicialização sem loop infinito. Se RPC estiver desabilitado, pare e
reporte; não altere a política para conseguir executar. Diferencie conexão
libvirt do socket QGA raw exclusivo. Veja [protocolo](references/protocol.md).

## 3. Provisionamento

Use cloud image oficial verificável e overlay qcow2 exclusivo com backing
imutável; valide tamanho, formato, arquitetura, suporte cloud-init e
compatibilidade do guest. Crie nomes únicos e manifesto de propriedade;
se já existir, inspecione e reexecute apenas etapas pendentes. Evite acesso
público, credenciais default e instalação não autorizada. Cloud-init só
instala pacotes se houver acesso aos repositórios ou mídia local apropriada.
Não declare que qualquer distribuição suporta a mesma configuração.

## 4. Operações nativas

Prefira `virsh guestinfo`, `domifaddr --source agent`, `domfsinfo`,
`shutdown --mode agent`, `reboot --mode agent`, `domtime --sync` e snapshots
compatíveis com a versão/storage. Freeze manual exige plano de thaw e
verificação, mesmo em erro. Não suponha que quiesce substitua consistência
aplicacional; não faça snapshot em produção sem autorização. Distinga
shutdown solicitado de estado efetivamente desligado.

## 5. Execução dentro do guest

Use `guest-exec` e polling limitado descritos em [protocolo](references/protocol.md).
Em Linux, prefira caminho absoluto e argv; `/bin/sh -c` apenas para texto
confiável explicitamente solicitado. Em Windows, serialize caminhos e argumentos
com JSON válido; não suponha uma code page. Preserve bytes, interprete encoding
quando conhecido, respeite limites de captura e trate sinais conforme SO.
Para saída extensa, use arquivo temporário autorizado e transferência verificada.
Não injete segredos em argv, logs ou texto de shell; stdin tampouco é canal
secreto se houver tracing/logging do transporte.

## 6. Transferência de arquivos

Siga [execução e transferência](references/automation.md). Negocie RPCs
habilitados; mantenha um único cliente por operação. Use arquivos regulares,
paths autorizados, chunks limitados (por exemplo, 256 KiB), counts em bytes
reais, validação estrita Base64 e limite total. Handle sempre fechado; falha
de close/flush torna o resultado inconclusivo. Escrita parcial deve avançar
somente bytes confirmados; resposta perdida não deve causar retry cego.
Use staging único em diretório controlado, verifique SHA-256/tamanho e confirme
commit final sem sobrescrever por padrão. Para pull use temporário local e
publicação exclusiva; preserve arquivo existente. Registre bytes, hash e
limpeza. Use ISO/disco/virtiofs/rede autorizada quando QGA não for adequado.

## 7. Ciclo de vida de VM efêmera

Registre UUID, nome, URI, discos/overlays criados, NVRAM e propriedade.
Preserve exitcode dos testes, extraia resultados inclusive em falha e indique
relatórios ausentes. Shutdown via agente, aguarde estado terminal, colete
logs. Destroy é desligamento abrupto; só como fallback explicitamente
aprovado para VM comprovadamente efêmera. Undefine e remoção de arquivos
separados, por lista exata de recursos comprovadamente criados por este ciclo;
nunca `--remove-all-storage` indiscriminado. Nunca apague backing image ou
recurso compartilhado. Retenha diagnóstico se limpeza não for segura.

## 8. GitHub Actions

Consulte [CI e segurança](references/ci-security.md). Prefira runners
hospedados públicos quando apropriado e permitido, dentro do orçamento;
verifique `/dev/kvm` e execução de teste KVM real antes do trabalho pesado.
Virtualização aninhada não é garantia de serviço; não torne o device world
writable. Self-hosted não garante KVM; use runner descartável dedicado e
somente código confiável. TCG só se aprovado e adequado ao limite de tempo.
Não acione CI em pushes feature/hotfix se governança exige PR; preserve o
fluxo do repositório, Node 24 quando aplicável e actions fixadas por SHA.
Não envie código, artefatos ou dados sensíveis para serviços não autorizados.

## 9. Segurança

Trate canal QGA e acesso libvirt como fronteira de confiança administrativa.
Configure RPCs permitidos/bloqueados conforme documentação da versão instalada;
não desabilite SELinux/AppArmor nem mude allowlist para contornar bloqueio.
Respeite a separação host/guest: QGA não concede acesso genérico à memória/disco
do host, mas um guest privilegiado ou canal exposto aumenta o risco. Não use
QGA para atravessar isolamento ou operar VMs sem autorização. Revise CVEs pelo
fornecedor, edição, backports e contexto; CVE-2019-12929 tem contestação de
aplicabilidade ao modelo de confiança QMP (ver referência). Não trate Base64
como proteção de senhas. Veja [CI e segurança](references/ci-security.md).

## 10. Troubleshooting

Use a matriz em [infraestrutura](references/infrastructure.md). Diagnostique
antes de alterar: canal, driver, serviço, URI, permissões, RPC, timeout,
freeze, arquivos, arquitetura e KVM. Colete logs com segredos removidos.

## 11. Checklist e evidência

Antes de qualquer ação, leia AGENTS.md e aplique Skills pertinentes de Bash,
PowerShell, Python, GitHub, segurança e governança, se disponíveis. Identifique
escopo, recurso e operação autorizada; não execute exemplos automaticamente.
Registre versões, UUID, comandos (sem segredos), limites, respostas, estado
terminal, bytes/hash, erros e ações de limpeza. Separe análise estática,
simulação e execução real. Informe bloqueios, hipóteses e pendências.
Atualize HANDOFF.md ao modificar um projeto que exija continuidade.

Referências oficiais e decisões de revisão: [sources.md](references/sources.md).
