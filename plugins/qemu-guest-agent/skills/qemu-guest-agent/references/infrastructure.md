# Host, guest, canal e provisionamento

## Fronteira de execução obrigatória

A VM local do ChatGPT não é o host de virtualização. Não instalar nem executar
QEMU/libvirt ou ferramentas associadas nela; não investigar novamente a ausência
de suporte nem tentar TCG local. Primeiro criar/provisionar a VM de trabalho
externa autorizada por mecanismo independente do QEMU local (por exemplo, um
runner hospedado provisionado pelo GitHub ou uma VM de infraestrutura aprovada).
Confirmar acesso, identidade e capacidade dentro dessa VM; instalar ferramentas
somente ali. Todos os comandos de host e provisionamento abaixo referem-se
exclusivamente à VM de trabalho externa, e os comandos de guest ao guest que
ela cria. Sem acesso externo aprovado: `BLOCKED_EXTERNAL_VM`. Não confundir
instalação de QEMU no host externo com instalação do agente QGA no guest.

## Ferramentas

| Contexto | Ferramentas | Condição |
|---|---|---|
| Host Linux | qemu-system-x86/arm, qemu-utils, libvirt-clients, daemon libvirt | pacote/serviço depende da distro; monolítico libvirtd ou modular virtqemud |
| Provisionamento | virtinst/virt-install, cloud-image-utils/cloud-localds | imagem cloud e datasource compatíveis |
| Automação | Bash, jq, coreutils, Python 3, bindings libvirt/libvirt_qemu | use versões suportadas; instalação apenas no ambiente externo autorizado |
| Disco offline | libguestfs-tools (virt-copy-in/out, virt-customize, virt-cat) | sem escritor concorrente; VM desligada para alteração |
| Raw exclusivo | socat para diagnóstico, cliente com framing para produção | socket privado do próprio domínio, nunca socket gerenciado por libvirt |

Confira `virsh -c qemu:///system list --all` apenas se o inventário do host
estiver autorizado; `qemu:///session` é alternativa conforme configuração.
Não trate associação aos grupos libvirt/kvm como simples privilégio sem impacto;
acesso ao daemon pode equivaler a administração do host. Não altere grupos,
ACLs, serviços ou regras do host sem autorização específica.

Guest Debian/Ubuntu, Fedora/RHEL/Alma/Rocky e openSUSE: procure pacote
`qemu-guest-agent` no repositório suportado. Verifique `systemctl status
qemu-guest-agent` e configuração de ativação por device; algumas unidades são
static, portanto `enable` não é requisito universal. Alpine usa OpenRC:
verifique nome do serviço, `rc-update` e `rc-service`; não aplique systemctl.
Windows: driver virtio-serial e instalador GA de distribuição VirtIO confiável,
valide versão/assinatura; `Get-Service QEMU-GA` quando esse for o nome real.
Se o canal não for hotplugado/ativado, altere configuração persistente e realize
stop/start autorizado; reboot do guest não aplica mudanças offline do host.

XML libvirt (verifique configuração efetiva e persistente):

```xml
<channel type='unix'>
  <source mode='bind'/>
  <target type='virtio' name='org.qemu.guest_agent.0'/>
</channel>
```

`virt-install --channel unix,target.type=virtio,target.name=org.qemu.guest_agent.0`
quando suportado. No Linux, confira existência do device com `test -e
/dev/virtio-ports/org.qemu.guest_agent.0`, não leia ou escreva bytes nele enquanto
QGA é dono do canal. No QEMU puro, a opção `-chardev socket,path=...,server=on,wait=off,id=qga0`,
`-device virtio-serial` e `-device virtserialport,chardev=qga0,name=org.qemu.guest_agent.0`
é fragmento de configuração, não comando completo. Use diretório privado e
valide modelo de máquina; protocolo em protocol.md.

## VM efêmera com cloud-init

1. Escolha cloud image oficial, arquitetura e versão suportadas, verifique
   assinatura/checksum conforme fornecedor. Fixe versão e digest, não `latest`
   mutável como fonte reproduzível. Registre origem e mantenha base imutável.
2. Resolva diretório de trabalho exclusivo e capacidade. Não reutilize nome ou
   arquivo sem validar ownership. Com QEMU desligado, `qemu-img info --backing-chain`
   permite verificar cadeia. Use formato real da base em `-F` e caminho absoluto.
   Crie overlay exclusivo: `qemu-img create -f qcow2 -F qcow2 -b "$BASE" "$OVERLAY"`
   somente após confirmar inexistência e autorização; tamanho opcional deve
   respeitar virtual size da base. Não altere imagem compartilhada.
3. Gere cloud-init NoCloud com instance-id único e configuração de guest
   apropriada; `cloud-localds` em path exclusivo. Instale QGA na imagem ou via
   cloud-init com conectividade/repositório permitido. Exemplo de conteúdo
   para distro systemd compatível: `packages: [qemu-guest-agent]`; configure
   serviço segundo a unidade instalada. Não declare pronto sem ping e status.
4. `virt-install --name ... --import --disk ... --channel ...` com RAM/CPU,
   modelo, arquitetura, firmware, rede e variante validados. Desabilite rede ou
   escolha rede isolada conforme tarefa; não exponha console/rede por padrão.
5. Registre UUID retornado, URI, paths de overlay/seed e recursos criados.
   Verifique domstate, canal e ping com limite por chamada e total.
6. Em reexecução, identifique recursos deste ciclo, reutilize apenas os íntegros
   e aprovados. Recriar overlay exige guest parado, nenhuma referência ativa
   e autorização para descartar estado. Não sobrescreva backing image.

## Operações nativas

Exemplos para domínio explícito, após preflight (não execute todos em sequência):
`virsh guestinfo "$VM"`, `virsh domifaddr "$VM" --source agent`,
`virsh domfsinfo "$VM"`, `virsh shutdown "$VM" --mode agent`,
`virsh reboot "$VM" --mode agent`, `virsh domtime "$VM" --sync`.
Para snapshot, verifique tipo/storage/backing/versão, nome e arquivos de destino;
`--disk-only --atomic --quiesce` depende de suporte. Quiesce não garante
consistência de aplicação sem integração adequada; falha deve impedir aprovação.
Freeze manual: plano de recuperação, limite e thaw em finally; confirme estado
após falha ou timeout. Hooks QGA de freeze são opcionais e dependem do pacote
(default upstream quando habilitado: /etc/qemu/fsfreeze-hook); diretórios de
scripts variam por distribuição. Nunca instale/execute hooks por padrão.

## Diagnóstico

| Sintoma | Verificação segura |
|---|---|
| agent not connected | domstate, dumpxml do domínio, serviço e driver, ping limitado |
| device ausente | canal persistente vs live; driver virtio serial |
| timeout/JSON estranho | transporte, reconexão/sincronização suportada; não repetir side effects |
| command disabled | guest-info, configuração e política do distribuidor; respeitar bloqueio |
| permission denied | ACL do host, logs de serviço e AVC/SELinux/AppArmor; não desabilitar controles |
| quiesce falha | suporte de storage, reachability, estado freeze, logs e thaw seguro |
| Windows sem resposta | serviço GA, driver, event logs e configuração ativa |
| processo não termina | stdin/TTY, job noninteractive, deadline e estado indeterminado |
| saída truncada | flags, arquivo de resultado limitado e hash |
| sem KVM | acesso e teste real de aceleração; não prometer performance ou mudar ACL amplamente |

Logs Linux: `journalctl -u qemu-guest-agent -b` quando aplicável; host libvirt
pode usar journal e /var/log/libvirt/qemu/<vm>.log conforme configuração.
Não inicie segunda instância de qemu-ga no canal ativo para debug. Remova
segredos antes de compartilhar evidência.
