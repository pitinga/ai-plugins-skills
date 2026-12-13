---
name: atari2600-asm-migration
description: >-
  Analisa ROMs Atari 2600 (.bin/.a26), código Assembly MOS 6502/6507, desmontagens
  DiStella/DASM/Ghidra e traces de Stella/Gopher2600. Use para compreender o jogo
  original, mapear memória e arquitetura, extrair especificações de mecânicas,
  ativos e áudio, validar determinismo e planejar migração fiel para Godot ou
  outras engines modernas. Também use para revisar divergências de um port em
  relação a uma referência Atari 2600. Não use como emulador nem como
  tradutor genérico de Assembly.
---

# Análise e Migração de Jogos Atari 2600 (MOS 6507 / TIA / RIOT)

## Regra de ouro

Não faça tradução literal linha por linha de Assembly para a engine. Reconstrua
contratos e comportamento observável, usando a ROM e a execução original como
referência. O TIA não oferece um framebuffer de jogo: o código alimenta a
varredura em tempo real. A temporização nominal de uma linha é 228 color clocks
(76 ciclos de CPU); o programa controla a estrutura do frame. Consulte
[hardware.md](references/hardware.md) para o mapa e as ressalvas.

Separe implementação histórica de semântica do jogo. Substitua esperas, VSYNC,
VBLANK, posicionamento por ciclos e HMOVE por abstrações modernas **somente**
depois de identificar efeitos de gameplay, geometria, latência, colisão, áudio
ou aparência. Não confunda o fato de uma rotina estar no kernel com ausência de
lógica. Preserve dependências de ordem e fases na especificação. Não invente
mudanças visuais (HUD, flicker, paleta) na etapa de port fiel: registre alternativas
como melhorias opcionais que exigem decisão do usuário.

## Escopo, entrada e evidência

1. Identifique os arquivos fornecidos (.bin, .a26, .asm, .lst, .sym, .cfg,
   includes, manual, gravações e traces), variante/edição e engine de destino,
   quando conhecida. Leia AGENTS.md e preserve regras, escopo e HANDOFF.md do
   projeto, quando aplicável. Na falta da engine, mantenha a especificação neutra.
2. Registre origem, tamanho e SHA-256 dos arquivos quando acessíveis; não
   atribua hash, região ou versão a arquivos não inspecionados. Identifique
   formato e eventuais cabeçalhos antes de comparar bytes. Use cópia de trabalho
   separada e mantenha a referência original imutável.
3. Diferencie evidência estática (endereço, banco, label e bytes), dinâmica
   (frame, scanline/ciclo, estado, entradas, versão/configuração da ferramenta),
   manual e hipótese. Marque cada inferência como confirmada, provável ou
   indeterminada. Não invente variáveis, estados, regras, assets ou traces.
4. Se não houver ROM/ASM, entregue apenas análise de materiais disponíveis e
   lacunas; não afirme que analisou um jogo. Se faltarem ferramentas, prossiga
   com análise estática possível e indique quais testes não foram executados.

## Cadeia de ferramentas (quando disponíveis e autorizadas)

- Stella/DiStella: identificação preliminar do mapper e TV, disassembly, símbolos
  TIA/RIOT (`vcs.h` ou equivalentes), configuração CODE/GFX/DATA e demais
  diretivas suportadas pela versão. Separe código executável, dados, tabelas e
  bytes ambíguos; o reconhecimento automático não é prova. Use debugger para
  breakpoints, watches, logs, registradores e inspeção de colisões; alterações
  experimentais de objetos/colisões somente em cópia/estado isolado, nunca como
  evidência do comportamento original sem controle.
- Ghidra: análise estática complementar (6502 NMOS, endereçamento físico do
  6507, aliases e bancos mapeados explicitamente, overlays quando adequados).
  Rastreie xrefs, saltos indiretos e sub-rotinas; não presuma suporte automático
  ao cartucho, opcodes não documentados, timing ou descompilação fiel. Pode
  ajudar também em ROMs pequenas; tamanho sozinho não determina a ferramenta.
- Gopher2600: análise dinâmica, timeline/rewind e inspeção por scanline/color
  clock/CPU, conforme versão. Compare comportamento emulador vs. emulador
  somente com mesma ROM, estado inicial, região e sequência de entrada.
- DASM: recompile desmontagens compatíveis com o assembler e includes corretos.
  Para raw binário: `dasm arquivo.asm -f3 -oout.bin` (ajuste à sintaxe/versão
  verificada). Registre comando, versão, status, tamanho, comparação byte a byte
  e SHA-256. Build bem-sucedido não implica identidade; se houver diferenças,
  identifique offsets/bancos e razões. Se não houve build, diga explicitamente.
- Não instale CLI, MCP, bridge ou dependências automaticamente. Não execute
  scripts ou código de origem desconhecida no host; use análise estática e,
  se autorizado, emulação isolada. Não envie ROM, logs ou fonte a terceiros.
  Use somente materiais cujo acesso e análise sejam autorizados; não distribua
  ROMs/assets protegidos nem presuma licença de publicação de um port.

## Fluxo obrigatório em cinco fases

Execute na ordem, com retorno a fases anteriores se novas evidências exigirem.
As cinco fases se aplicam à análise completa; para pergunta pontual, limite o
escopo e indique as fases não realizadas.

### Fase 1 — Mapa de memória e arquitetura

- Identifique CPU, layout físico/lógico, endereçamento espelhado, tamanho da
  ROM, mapper, hotspots, bancos e vetores realmente utilizados. Diferencie
  endereço CPU, endereço no barramento (13 bits) e offset de arquivo/banco.
- Catalogue todos os bytes/ranges RAM acessados e usos por fase, overlay,
  ponteiros, contadores, bits, BCD, coordenadas, temporários e pilha. Não assuma
  que $80–$F0 pertença às variáveis, ou que todo byte tem um único significado.
  Rastreie TXS, SP, JSR/RTS e push/pop; quantifique a profundidade se observável.
- Faça mapa de sub-rotinas, entradas, saídas, pré-condições, efeitos e chamadas;
  diferencie branches, fallthrough, tabelas e saltos indiretos. Identifique
  responsáveis por estado, input, mundo, movimento, spawn, colisão, score, HUD,
  áudio e renderização sem impor uma arquitetura ausente no original.

### Fase 2 — Anatomia do frame

- Localize sincronização vertical, blanking, kernel(s) visíveis e overscan
  quando presentes; registre limites observados, caminhos alternativos e
  quantidade de frames por atualização de estado. NTSC ~60 Hz/262 linhas e
  PAL ~50 Hz/312 linhas são convenções de referência, não garantias.
- Rastreie sequência efetiva de leitura de controles, atualização de física,
  estado/RNG, entidades, registradores TIA, captura/limpeza de latches e áudio.
  Identifique timers RIOT e instruções dependentes de ciclo/página. Não assuma
  que toda lógica ocorre em VBLANK/overscan nem descarte timing necessário.
- Registre posição e forma das bandas visíveis, multiplexação, mudanças de
  registradores intra-scanline e consequências observáveis. Identifique a taxa
  efetiva do jogo antes de definir o tick moderno.

### Fase 3 — Ativos e dados

- Classifique `.byte`/`.word` por consumo real (não apenas aparência dos bytes):
  sprites, playfield, paletas, níveis, tabelas RNG, jump tables, áudio, score.
- Para sprites GRP0/GRP1, produza representação ASCII `.`/`#` para os ativos
  autorizados, com banco/endereço, ordem de linhas, bit order, reflexão REFP,
  NUSIZ e VDEL. Verifique o índice e os limites; `DEY`/`BPL` sozinho não prova
  inversão vertical.
- Para playfield, decodifique PF0 bits 4→7, PF1 7→0 e PF2 0→7 na metade esquerda;
  à direita, repetição/espelhamento por CTRLPF e eventuais rewrites midline.
  Preserve geometria e máscaras de colisão, não apenas screenshot.
- Para áudio, documente eventos, canal, AUDC/AUDF/AUDV, envelopes, duração em
  ticks e prioridades. Não iguale AUDF diretamente a Hz nem suponha que todo
  AUDC seja uma onda simples. Separe valores originais de aproximação moderna.
- Documente região, paleta utilizada, recorte, coordenadas e unidade física;
  proporção de apresentação e resolução lógica são decisões distintas.

### Fase 4 — Regras e mecânicas

- Descreva estados realmente presentes e transições/guards (reset/select,
  gameplay, morte, reinício etc.). Não invente tela título/pausa/game over.
- Reconstrua movimento com unidade, sinal, wrap de 8/16 bits, carry/borrow,
  subpixel, limites, aceleração/desaceleração, arredondamento e ordem de updates.
- Diferencie objetos de hardware e entidades lógicas: vários inimigos podem
  compartilhar P0/P1, M0/M1 ou BL em tempos diferentes. Rastreie cada leitura CX*
  até entidades e consequências. Modele flags acumuladas até CXCLR e tempo de
  leitura; hitbox retangular só se for demonstrada equivalente. Use máscaras de
  pixels ou geometria equivalente quando necessário.
- Identifique score/BCD, bônus, vidas, dificuldade e gatilhos de progressão;
  preserve valores-limite, carry e saturação/wrap realmente observados.
- Identifique se LSR/ASL/EOR é de fato LFSR (pode ser outra lógica). Preserve
  algoritmo, seed, largura, ordem e frequência de atualização se afetam a
  sequência de níveis/inimigos. Não substitua por RNG genérico em port fiel.
  Classifique determinismo somente após fixar ROM/mapper, memória/estado inicial,
  parâmetros de emulação, controles e sequência de ticks. Não presuma seed fixa.
- Detecte armadilhas de opcodes, BIT-skip, flags, BCD, banco, flicker, placar de
  seis dígitos e raster descritas em [hardware.md](references/hardware.md).
- Escreva pseudocódigo neutro, com ordem observada, exemplos e evidências;
  mantenha hipóteses em seção separada.

### Fase 5 — Plano de migração e equivalência

- Proponha módulos coesos e desacoplados: estado/simulação determinística, entrada
  (ações lógicas), mundo/entidades, colisão (dados e regras), renderização/HUD e
  áudio. Renderer consome snapshot; não deve alterar estado de jogo. Não mova
  algoritmo de colisão por conta de mudanças na posição visual, controles ou
  animação. Distinga coordenada lógica, transformação de câmera e apresentação.
- Aplique tick fixo **na taxa observada do original**, nominalmente 60/50 Hz se
  confirmado, independente do FPS de renderização; use acumulador/ticks
  inteiros quando necessário. Preserve cadência de atualização, sampling de
  entrada e ordem entre sistemas. Se várias fases originais forem relevantes,
  represente-as explicitamente dentro do tick.
- Defina contratos e interfaces, estruturas de dados equivalentes, tabela de
  correspondência RAM/sub-rotina → comportamento/módulo/teste, critérios de
  aceite e riscos de fidelidade. Diferencie port fiel de modernização opcional
  (flicker, pixel art, filtros CRT, proporção, controles touch, HUD, sons).
- Valide por testes de regressão e replay de inputs da mesma variante. Compare
  estado lógico por tick, eventos, colisões, score, geração de mundo, transições,
  timing, áudio e frames quando relevante. Procure primeiro frame divergente;
  use casos de borda e sessões longas quando viáveis. Não confunda hash do ROM
  remontado com fidelidade do port. Consulte [validation.md](references/validation.md).

## Entregáveis

Use o formato em [output-template.md](references/output-template.md). As quatro
seções pedidas são obrigatórias em análise completa: tabela RAM, mapa de
sub-rotinas, especificação das mecânicas e ativos extraídos. Acrescente dados de
entrada, anatomia do frame, plano de migração, matriz de evidências, validações
executadas e lacunas/riscos. Não preencha tabelas com fatos inventados para
cumprir formato. Declare decisões adotadas sem instrução explícita. Se modificar
repositório, siga a governança aplicável e não crie commits, branches, releases
ou publique ativos fora do escopo autorizado. Para implementação em Godot,
combine com Skills pertinentes de Godot, testes e governança, quando disponíveis;
esta Skill permanece independente da engine.

## Referências e procedência

Base: especificação fornecida pelo usuário, revisada tecnicamente; material
novo de orientação, sem ROMs, código de jogos ou ferramentas empacotadas.
Consulte [sources.md](references/sources.md) para referências e limites.
