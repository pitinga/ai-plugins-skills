# Evidência de fidelidade e desacoplamento

## Protocolo de equivalência

1. Fixe o SHA-256 da ROM, mapper, região, versões/configurações do emulador e
   do port, condição de reset/power-on, opções do console e periférico, seed
   conhecida ou snapshot reproduzível. Documente estado inicial indeterminado.
2. Defina o instante de amostragem do trace (por exemplo, depois da fase de
   atualização original), numere ticks, capture entradas lógicas por tick e,
   se preciso, por fase, e preserve eventos de pressionar/soltar. Registre se
   a origem é trace real ou sequência sintética. Não trate frames de vídeo
   codificados como fonte de inputs exatos.
3. Produza trace semântico: posição/movimento em unidades originais, estado,
   entidades/IDs lógicos, mundo/progressão/RNG, colisões e consequências, score,
   vidas e eventos de áudio. Mapeie bytes/endereço/banco e fases de referência.
   Não invente estados invisíveis; marque medições indisponíveis.
4. Reexecute inputs sob as mesmas condições; compare a própria referência
   antes de comparar com o port. Depois compare campos semânticos, com
   transformação de coordenadas documentada. Não compare hashes de objetos
   internos de estruturas diferentes sem normalização explícita. Defina
   tolerâncias apenas para o que for inevitavelmente aproximado, com motivo.
5. Localize o primeiro tick e campo divergente; compare fase/latch, aritmética,
   input, RNG e atualização antes de alterar renderização. Reproduza, corrija a
   causa e reteste o caso e variantes. Não modifique a referência para aprovar.
6. Faça comparação visual e sonora separadas: paleta/região, sprite, recorte,
   relação de aspecto, scroll, HUD, efeitos, duração/ordem de eventos; se
   necessário, frame a frame ou captura áudio. Registre diferenças aprovadas.
7. Teste repetição, pausa/retomada, morte/reset, extremos de movimento,
   transições de banco/mundo, hit/miss, esgotamento de recursos, carry de score
   e sessões longas conforme o jogo. Documente cobertura e limitações.

## Casos sintéticos de revisão da Skill (não resultados de jogo real)

- PF0=$10, PF1=$80, PF2=$01: cada grupo tem o primeiro bit exibido ativo;
  validar ordem 4→7 / 7→0 / 0→7 e depois repetição/reflexão.
- BIT-skip: `.byte $2C,$A9,$01` ocupa três bytes em execução linear (BIT
  absoluto $01A9); um salto para o segundo byte interpreta LDA #$01. Preservar
  efeitos de leitura/flags no caminho BIT; não executar bytes de teste no host.
- Se uma flag CX é setada em um tick e não há CXCLR, a leitura subsequente
  pode ainda estar setada sem contato atual. A regra moderna precisa expressar
  o evento acumulado e sua limpeza na fase correta.
- Para a mesma sequência de input e estado inicial, mudar resolução, escala,
  câmera, posição do HUD ou FPS de renderização não deve modificar o trace de
  simulação. Mudar a posição **lógica** de uma entidade, em contraste, pode
  legitimamente alterar colisão: distinguir de mero deslocamento visual.
- RNG fixo de exemplo: dois replays com o mesmo seed/algoritmo/ordem devem
  reproduzir estados; uma engine RNG diferente pode falhar mesmo com seed igual.

## Gates de entrega

- Análise estática: mapa de memória e sub-rotinas com rastreabilidade e lacunas.
- Reassemblagem: status e igualdade binária (se possível); não substitui teste
  dinâmico. Arquivo originalmente desmontado pode conter diferenças legítimas
  documentadas; não forçar hash ou silenciar divergências.
- Migração lógica: casos de referência e replay, ordem/timing de eventos e
  determinismo. Reportar primeiro desvio e evidência; não declarar 100% de
  fidelidade com cobertura parcial.
- Arquitetura: contratos da simulação, colisão, input, rendering/HUD e áudio;
  nenhuma dependência de renderização sobre o cálculo de regras. Testes de
  simulação headless independentes da UI, com seed/inputs fixados.
- Apresentação: diferenças visuais e sonoras explicitamente aprovadas;
  preservar alvo original enquanto fidelidade for requisito.
- Registre status de cada gate: aprovado, falhou, não executado ou não
  aplicável, com motivo. Se faltar ferramenta ou material, entregue plano
  reproduzível sem fingir execução. Respeitar limites de CI e de recursos.
