# Fontes e limites

Base: SKILL-QEMU.md fornecido pelo usuário (seções 0–11). Revisão técnica em
14/12/2026 com referências públicas oficiais; links são documentação online
mutável, não dependências. Para operação real, consulte a versão instalada.

- [QEMU Guest Agent Protocol Reference](https://www.qemu.org/docs/master/interop/qemu-ga-ref.html): framing, sync, capture-output, status, count, EOF.
- [QEMU Guest Agent](https://www.qemu.org/docs/master/interop/qemu-ga.html): transports, configuração, freeze hooks e filtros de RPC.
- [libvirt QEMU Guest Agent](https://wiki.libvirt.org/Qemu_guest_agent.html): canal, preferir APIs nativas, limites da interface de baixo nível.
- [virsh manual](https://www.libvirt.org/manpages/virsh.html): operações, timeouts e flags; confira versão instalada.
- [GitHub-hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners): virtualização aninhada não oficialmente suportada.
- [CVE-2019-12929 — NVD](https://nvd.nist.gov/vuln/detail/CVE-2019-12929) e [Debian security tracker](https://security-tracker.debian.org/tracker/CVE-2019-12929): descrição histórica e contestação.
- [VirtIO Windows drivers](https://github.com/virtio-win/kvm-guest-drivers-windows): referência do projeto; verifique distribuição assinada e versão.

As primeiras seis referências (incluindo tracker Debian e NVD) fundamentaram
esta revisão. O link VirtIO é indicado para consulta posterior, não uma
auditoria de instalador. Não foram verificados todos os pacotes/versões,
serviços, RHEL bugzillas ou compatibilidade de mappers/runners. Sem execução
real de QEMU/libvirt, sem instalação de CLI, hooks, MCP ou scripts no host.
