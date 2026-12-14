# Revisão técnica — 0.1.0

Preservadas as seções 0–11 e o objetivo do material: QGA, host/guest, canal,
provisionamento, operações nativas, exec, push/pull, CI, segurança e diagnóstico.

| Achado no original | Correção |
|---|---|
| Timeout de polling sem limite por RPC, retry/sync genérico | Deadline monotônico e timeout por chamada; resultado desconhecido, sem replay de efeitos colaterais; framing raw separado do libvirt. |
| Exitcode ausente convertido em 0; sinal e truncamento incompletos | Preservar status terminal, saída/sinal/código e flags; validar retorno. |
| JSON Windows com backslashes sem escape | Exemplo JSON válido e serializadores. |
| Push ignora count; pull ignora count e progresso | Tratar escrita parcial, Base64 estrito, EOF, tamanho, limite e digest. |
| Escrita direta em arquivo final | Staging, no-overwrite, verificação e close/flush; não usar `w` em arquivo existente. |
| Retry após resposta perdida | Não repetir automaticamente RPC mutante; estado indeterminado. |
| Destruição e `undefine --remove-all-storage` indiscriminados | Limpeza por UUID e inventário dos recursos próprios, shutdown confirmado, fallback autorizado. |
| KVM supostamente garantido, chmod/udev MODE=0666 | Preflight real; nested virtualization sem garantia; ACL mínima, sem runner pago automático. |
| Workflow em push e PR, actions v4 e imagem latest | Triggers conforme projeto, Node 24 quando aplicável, action SHA e imagem digest verificados. |
| Cloud-init e systemctl universais | Distro, serviço, datasource, rede, imagem e formato validados; Alpine OpenRC; unidade static possível. |
| Blocklist RHEL e CVE tratados como universais | Verificar versão/backports/política e registrar contestação do CVE. |
| Afirmação ambígua sobre acesso à memória/disco do host | Distinguir privilégios guest, daemon libvirt e fronteira host/guest. |

Decisões: nome qemu-guest-agent, versão inicial 0.1.0, uma Skill com cinco
referências, exemplos Python/Bash mantidos em Markdown e não scripts instaláveis.
Substituí scripts e YAML completos não homologados por núcleo testável e contratos;
nenhuma alegação de cliente/CI pronto para produção. Sem live test, SkillSpector,
Trivy/Grype ou Copilot. Homologação real exige host e VM autorizados.

Validação offline local: 12/12 casos sintéticos do núcleo Python passaram (RPC
mock, sem conexão QGA). Frontmatter, manifests, links e payloads JSON validados.

## Ajuste 0.1.1

Por determinação do usuário, a instalação local de QEMU é proibida: a
inviabilidade da sandbox já foi constatada. O fluxo agora exige VM de
trabalho externa previamente provisionada, instalação nela e guest separado
com QGA. A ausência de acesso externo é bloqueio explícito, não motivo para
tentar instalação local, KVM ou TCG. Alteração documental; nenhuma VM criada.
