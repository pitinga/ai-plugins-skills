# QEMU Guest Agent v0.1.3

Skill privada para QEMU/KVM, libvirt, Linux/Windows guests, execução sem SSH,
transferência de arquivos, cloud-init, ciclo de vida e CI. Baseada no arquivo
SKILL-QEMU.md fornecido pelo usuário; revisão e referências em REVIEW.md.

Use `@qemu-guest-agent` quando disponível e selecione o plugin no ChatGPT.
Exemplo: "Revise a automação de uma VM efêmera Linux via QGA, com timeouts,
transferências verificadas e teardown seguro". O plugin contém instruções e
exemplos Markdown, não um executor remoto. Nenhum hipervisor, servidor MCP,
hook, instalador, credencial ou script autoexecutável é empacotado. A Skill
não garante acesso ao host/guest. Testes offline não comprovam operação real.

**Ambiente obrigatório:** a VM local do ChatGPT é apenas plano de controle;
nunca instale ou execute QEMU/libvirt nela. Provisione primeiro uma VM de
trabalho externa autorizada, instale QEMU/libvirt nessa VM e crie o guest de
teste com QGA. Se não houver mecanismo externo aprovado, informe
`BLOCKED_EXTERNAL_VM`. A restrição também se aplica a fallback TCG.

DBG-03A: entrada principal compacta; guia técnico integral em `skills/qemu-guest-agent/references/workflow.md`.
