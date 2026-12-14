# CI, KVM e segurança

## GitHub Actions

A VM do runner provisionada para o job é o ambiente de trabalho externo; não
é a VM local do ChatGPT. Instale QEMU/libvirt e dependências somente dentro do
runner externo autorizado após preflight. Não teste nem instale QEMU, KVM ou
TCG na sandbox do ChatGPT, mesmo quando o runner falhar. Sem mecanismo externo
aprovado, registre `BLOCKED_EXTERNAL_VM`; gere plano/workflow sem executá-lo.

A referência do GitHub não garante virtualização aninhada. Verifique arquitetura,
existência e acesso de `/dev/kvm`, capacidade do runner, e execute pequeno teste
autorizado de inicialização KVM com limite de tempo antes de criar VMs. Um
arquivo de device presente não garante que o hipervisor ofereça a aceleração.
Não use MODE=0666 ou chmod amplo. Se falta acesso, use runner com ACL aprovada;
se indisponível, registre skip/failure conforme critério acordado, ou TCG
explicitamente aprovado e com budget. Não migre para runner maior pago ou
self-hosted sem autorização. Em ARM, prefira guest nativo; aceleração x86
não é equivalente à emulação cruzada. Use containers se apenas userland for
necessário, VMs se kernel, boot, drivers ou SO inteiro forem requisitos.

Fluxo de workflow (modelo, não arquivo executável):

| Etapa | Condição e controle |
|---|---|
| Trigger | política do repositório; PR para develop/main conforme governança; sem push indiscriminado |
| Checkout | ação oficial, SHA imutável verificado; persist-credentials false |
| Preflight | VM externa identificada, runner confiável, KVM real, versão, orçamento, URI |
| Instalação | ferramentas somente dentro da VM externa, em provisionamento autorizado |
| Imagem | origem oficial, versão e digest fixados, verificação antes de uso |
| Provisionamento | VM e overlay únicos, rede isolada, sem segredos de produção |
| Readiness | guest-ping/info com deadlines, cloud-init conforme necessidade |
| Testes | transferências verificadas, argv confiável, status/sinal/truncamento |
| Resultados | sempre tentar coleta, validar XML/artefatos, registrar falhas de coleta |
| Teardown | always() quando aplicável; autorização + manifesto de recursos; falhas explícitas |

`permissions: contents: read` como base, ajuste somente se necessário; não
herdar credenciais em guest. Ações checkout/upload-artifact devem usar versões
atuais suportadas, Node 24 quando pertinente, e SHAs confirmados na execução;
não fixar hash inventado. `timeout-minutes`, concorrência e artefatos com
retenção adequada. Não execute código de PRs não confiáveis em self-hosted
privilegiado. Runners efêmeros são uma medida, não garantia de isolamento;
isole rede, storage e identidade, descarte ambiente após uso. Não use
pull_request_target para executar código não confiável com credenciais.

## Modelo de confiança

- Libvirt e socket QMP/QGA não são interfaces públicas; proteja com ACL,
  autenticação/autorização do host e isolamento. QGA é serviço privilegiado
  dentro do guest; não confunda com sandbox de segurança nem acesso ilimitado
  ao host. Não use para contornar isolamento, obter credenciais ou operar
  recursos de terceiros. Use somente VMs e arquivos autorizados.
- `guest-info` indica comandos habilitados, não permissão do usuário para
  executá-los. Em QEMU GA, `allow-rpcs`/`block-rpcs` (e nomes históricos) e
  configuração dependem da versão e distribuição; confira man page e política
  instalada. Em RHEL, defaults variam por versão/pacote/configuração, não assuma
  blocklist universal. Não desabilite SELinux/AppArmor ou a política de RPCs.
- Não coloque senhas em argv, logs ou payloads registrados. Base64 não cifra;
  stdin também pode ser auditado. Nunca publique logs sem sanitizar. Não use
  `guest-set-user-password` como parte do fluxo padrão.
- CVE-2019-12929: registro histórico de QEMU <= 4.0.0 cuja interpretação foi
  contestada pelo modelo de confiança de QMP. Não declare que toda versão
  posterior está segura ou que o CVE prova falha de guest escape. Consulte
  advisory da distro, versão/backports e exposição; mantenha software suportado.
- Aplicar patch, mudar grupos/ACL, instalar serviços, reiniciar ou destruir VM,
  editar disks/snapshots e publicar artefatos exige escopo explícito. Não
  adquira serviços pagos nem crie novas conexões por iniciativa própria.
