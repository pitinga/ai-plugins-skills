# Hardware e armadilhas — Atari 2600

Guia de trabalho para leitura de fontes e desmontagens; confirmar símbolos e
mapper com o material da variante real. Endereços em hexadecimal.

## CPU, memória e bancos

- MOS 6507: núcleo NMOS 6502, espaço de endereços lógico de 16 bits e 13 linhas
  físicas (8 KiB). A CPU emite endereços como $FFFC/$FFFD; no barramento físico
  correspondem a $1FFC/$1FFD. A janela de cartucho é $1000–$1FFF no barramento;
  espelhamento e mapper determinam o byte ROM efetivo. Não tratar endereços
  lógicos altos e físicos como ROMs distintas. Reset usa o vetor lógico
  $FFFC/$FFFD em little-endian; resolver no banco inicial real.
- RIOT 6532 oferece 128 bytes de RAM interna, canonicamente $80–$FF e espelhos.
  Stack page lógica é $0100–$01FF, compartilhando RAM física em $0180–$01FF;
  após inicialização típica SP=$FF, pushes acessam $01FF para baixo. A faixa
  inferior da página 1 não é RAM livre da pilha. Verificar aliases, inicialização
  de SP, profundidade e eventual acesso indevido à região TIA. A partição entre
  variáveis e stack é dinâmica; cartuchos podem incluir RAM adicional.
- Mapear F8 (8 KiB, $1FF8/$1FF9), F6 (16 KiB, $1FF6–$1FF9), F4 (32 KiB,
  $1FF4–$1FFB) como exemplos, não inventário exaustivo. Registrar mapper real,
  banco inicial, hotspots de leitura/escrita, granularidade, aliases, RAM extra,
  possíveis coprocessadores e como cada endereço se resolve. Tamanho sozinho
  não identifica o esquema. Em Ghidra, modelar bancos/overlays e xrefs sem
  misturar endereços de bancos distintos.

## TIA (endereços canônicos)

Leitura e escrita têm significados diferentes no mesmo endereço. Considerar
espelhamento, bits implementados e efeitos colaterais; não interpretar leituras
como se retornassem os registradores de escrita.

| Escrita | Endereço | Função |
|---|---|---|
| VSYNC / VBLANK / WSYNC / RSYNC | $00 / $01 / $02 / $03 | Controle vertical, blank/input, espera de linha e sincronização horizontal |
| NUSIZ0 / NUSIZ1 | $04 / $05 | Cópias, espaçamento e tamanho de players/mísseis |
| COLUP0 / COLUP1 / COLUPF / COLUBK | $06–$09 | Cores de objetos, playfield e fundo |
| CTRLPF | $0A | Reflexão (bit 0), score (bit 1), prioridade (bit 2), largura bola (bits 4–5) |
| REFP0 / REFP1 | $0B / $0C | Reflexão horizontal (bit 3) |
| PF0 / PF1 / PF2 | $0D–$0F | Playfield 20 bits por metade, cada bit ocupa 4 color clocks |
| RESP0 / RESP1 / RESM0 / RESM1 / RESBL | $10–$14 | Strobes de posicionamento horizontal |
| AUDC0 / AUDC1 | $15–$16 | Controle/distorção do áudio |
| AUDF0 / AUDF1 | $17–$18 | Divisor de frequência do áudio |
| AUDV0 / AUDV1 | $19–$1A | Volume |
| GRP0 / GRP1 | $1B–$1C | Gráficos de players |
| ENAM0 / ENAM1 / ENABL | $1D–$1F | Habilitação de mísseis/bola |
| HMP0 / HMP1 / HMM0 / HMM1 / HMBL | $20–$24 | Movimento horizontal fino |
| VDELP0 / VDELP1 / VDELBL | $25–$27 | Seleção de gráficos atrasados; latches dependem de escritas, não atraso genérico de um frame |
| RESMP0 / RESMP1 | $28–$29 | Controle de posicionamento relativo dos mísseis |
| HMOVE / HMCLR / CXCLR | $2A / $2B / $2C | Aplicar/limpar movimento, limpar colisões acumuladas |

### Colisões de leitura (latches)

| Endereço | Registro | Bit 7 | Bit 6 |
|---|---|---|---|
| $00 | CXM0P | M0/P1 | M0/P0 |
| $01 | CXM1P | M1/P0 | M1/P1 |
| $02 | CXP0FB | P0/PF | P0/BL |
| $03 | CXP1FB | P1/PF | P1/BL |
| $04 | CXM0FB | M0/PF | M0/BL |
| $05 | CXM1FB | M1/PF | M1/BL |
| $06 | CXBLPF | BL/PF | não utilizado |
| $07 | CXPPMM | P0/P1 | M0/M1 |

Sobreposição dos sinais gráficos habilitados pode produzir flags acumuladas
até CXCLR, independentemente da prioridade visual. Investigar blanking,
multiplexação, clipping e ordem efetiva de leitura/limpeza. Um objeto TIA
não equivale necessariamente a uma entidade. Não reduzir automaticamente a
AABB. Preservar colisões por pixels e sua latência quando determinantes.

### Entradas

- INPT0–INPT3 ($08–$0B): entradas de paddles/potenciômetros, temporização de
  carga e descarga; VBLANK bit 7 controla descarga. Outros periféricos podem
  usar essas entradas de modo diferente.
- INPT4–INPT5 ($0C–$0D): triggers do joystick (tipicamente ativo baixo no
  bit 7), com latch controlado pelo VBLANK bit 6; também usados por outros
  controladores. Não confundir com leitura analógica dos paddles.

## RIOT (endereços canônicos)

| Registrador | Endereço | Uso |
|---|---|---|
| SWCHA / SWACNT | $280 / $281 | Porta A, joystick/dados e direção |
| SWCHB / SWBCNT | $282 / $283 | Porta B, switches/dados e direção |
| INTIM / TIMINT (INSTAT em algumas fontes) | $284 / $285 | Valor do timer e status |
| TIM1T / TIM8T / TIM64T / T1024T | $294–$297 | Escrita do timer com divisores 1/8/64/1024 ciclos |

Rastrear underflow do timer e efeitos de leitura/escrita conforme documentação
RIOT e versão do emulador; não supor que `INTIM=0` é o único estado final.

## Raster, dados e armadilhas de código

- 228 color clocks/linha, 76 ciclos de CPU, 160 clocks nominais visíveis.
  Frames convencionais NTSC (262 linhas, ~60 Hz), PAL (312, ~50 Hz); 3 linhas
  VSYNC são típicas. O código controla as linhas/frames e pode divergir; a
  região, recorte e taxa real são evidências de execução. Investigar PAL60,
  variações de linhas e kernels alternativos. Não converter automaticamente
  clocks, resolução ou frequência em regras de movimento.
- PF0: bits 4→7; PF1: 7→0; PF2: 0→7 na metade esquerda; metade direita segue
  CTRLPF bit 0 (repetição ou reflexão), sujeita a atualizações intra-scanline.
  Identificar score mode e prioridade; cores de fundo, player e playfield podem
  mudar no mesmo frame/linha.
- LAX, SAX, DCP, ISC/ISB, SLO, SBX/AXS e NOP multibyte ($0C, $04 etc.):
  verifique o opcode real, modo, tamanho, A/X/Y, memória, flags e ciclos;
  variantes instáveis ou side effects de leitura/escrita pedem confirmação
  dinâmica. Não usar comportamento 65C02 ou Ricoh 2A03 como substituto do NMOS
  6507; a CPU Atari tem decimal mode. RMW pode ter efeitos de barramento.
- BIT-skip: `.byte $2C` pode consumir os dois bytes seguintes como operando
  absoluto; `$24` consome um byte como operando zero-page. BIT é realmente
  executado, lê memória e altera N/V/Z, não C; precisa analisar destino,
  flags e side effects. Disassembly linear pode omitir o caminho alternativo.
- LFSR: shift/XOR é indício, não confirmação. Rastreie taps, carry, largura,
  seed, reset e chamadas. Preservar sequência original se ligada a cenário,
  IA ou spawn. Iniciar duas vezes em condições diferentes pode mudar a seed.
- Placar 6 dígitos/48 pixels: padrão conhecido envolve NUSIZ0/1 (bits baixos
  $03, três cópias próximas), VDEL e escritas intercaladas de GRP0/GRP1. É uma
  hipótese até verificar a rotina; separar valor numérico/BCD e representação
  visual. HUD moderno é opção, não substituição visual mandatória.
- Flicker pode resultar de alternância deliberada entre entidades. Registre
  paridade, cadência, máscaras e interação com colisão; remover o flicker
  visualmente pode ser aceitável sem modificar lógica, mas só se decidido e
  testado. Alternância pode também afetar colisões observáveis.
- HMOVE blanking, gráficos atrasados, priority, timing de latch, kernels com
  mudanças intra-scanline e branch/page-cross penalties podem importar. Não
  emular CPU inteira na engine salvo se necessário, mas não eliminar efeitos
  sem evidência. Inspecionar carry, ADC/SBC decimal e binário, sinal, overflow,
  wrap, ponteiros indiretos, tabelas sobrepostas e efeitos de registradores.
