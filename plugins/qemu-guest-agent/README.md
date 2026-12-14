# QEMU Guest Agent Skills v0.1.0

Skill privada para QEMU/KVM, libvirt, Linux/Windows guests, execução sem SSH,
transferência de arquivos, cloud-init, ciclo de vida e CI. Baseada no arquivo
SKILL-QEMU.md fornecido pelo usuário; revisão e referências em REVIEW.md.

Use `@qemu-guest-agent` quando disponível e selecione o plugin no ChatGPT.
Exemplo: "Revise a automação de uma VM efêmera Linux via QGA, com timeouts,
transferências verificadas e teardown seguro". O plugin contém instruções e
exemplos Markdown, não um executor remoto. Nenhum hipervisor, servidor MCP,
hook, instalador, credencial ou script autoexecutável é empacotado. A Skill
não garante acesso ao host/guest. Testes offline não comprovam operação real.
