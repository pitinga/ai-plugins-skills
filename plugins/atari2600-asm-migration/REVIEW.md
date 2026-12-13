# Revisão da proposta original — v0.1.0

- Mantidas as cinco fases, as quatro seções de saída, o nome da Skill, a cadeia
  de ferramentas e a regra de reconstrução sem tradução literal.
- Corrigida a distinção entre RAM física e stack page lógica do 6507; não existe
  partição fixa $80–$F0. Acrescentados aliases e vetores físicos/lógicos.
- Corrigidos os inputs: INPT0–3 são de paddles/potenciômetros; INPT4–5 são
  entradas de trigger, não leitura analógica. Completados registradores úteis
  de TIA, latches, RIOT, bits de playfield e controle.
- Tratados NTSC/PAL e estrutura do frame como convenções nominais, não valores
  garantidos. O tick da simulação segue o comportamento observado, separado de
  FPS de renderização.
- A regra de descartar detalhes de raster foi refinada: eliminar implementação
  apenas após conservar efeitos relevantes. Colisão não é necessariamente AABB;
  latches, máscaras, multiplexação, posição lógica e apresentação são distintas.
- RNG LFSR não pode ser substituído indiscriminadamente: conservar seed, taps,
  largura e ordem de atualização. Determinismo depende do estado inicial e input.
- BIT-skip usa $2C para consumir 2 bytes e $24 para consumir 1, executando a
  leitura e alterando flags. Opcodes não documentados devem ser verificados no
  NMOS 6507, inclusive efeitos de barramento. Índices descendentes não bastam
  para inferir inversão vertical.
- Placar e flicker são padrões a investigar, não autorização para substituir
  o visual automaticamente. Modernização fica em escopo separado do port fiel.
- Ghidra é opcional e exige mapeamento manual de bancos e aliases; nenhuma
  bridge MCP foi incorporada. Identificação automática em Stella é hipótese
  inicial. Ferramentas, versões e saídas efetivamente usadas são registradas.
- Reassemblagem DASM requer comparação byte a byte e hash; não é prova de
  equivalência da engine. Acrescentados replays, matriz de rastreabilidade,
  contratos, testes de desacoplamento e gates explícitos.
- Nenhuma engine obrigatória foi escolhida; Godot é apenas exemplo. Nome e
  versão do plugin escolhidos para coincidir com a Skill e seguir SemVer.
- Limites: revisão técnica com referências públicas; sem ROM/ASM de jogo
  fornecido, nenhum emulador ou assembler executado e nenhuma homologação
  prática de jogo. Não foram empacotados componentes executáveis nem fontes
  de jogos. Sem auditoria externa SkillSpector.
