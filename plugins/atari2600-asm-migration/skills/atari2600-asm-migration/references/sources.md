# Referências técnicas e procedência

A especificação inicial foi fornecida pelo usuário. A redação foi revisada e
ampliada para corrigir generalizações e adicionar verificabilidade. As fontes
abaixo foram consultadas em 13/12/2026 para a revisão. São referências online
mutáveis, não dependências empacotadas nem revisões Git fixadas. Para uma análise
real, registrar a versão/tag/commit/documentação correspondente à ferramenta
usada. O manual de hardware histórico é uma transcrição HTML não oficial de
material original Atari (não se trata da documentação de uma engine moderna).

| Referência | Origem | Cobertura |
|---|---|---|
| [Stella Programmer's Guide](https://www.atariage.com/2600/programming/2600_101/docs/stella.html) | Manual histórico Atari, transcrição HTML hospedada no AtariAge | TIA, RIOT, RAM, raster, playfield, entradas, colisão e áudio |
| [Stella — Debugger](https://stella-emu.github.io/docs/debugger.html) | Projeto Stella | Debugger, disassembly, símbolos e diretivas de classificação |
| [Stella — manual](https://stella-emu.github.io/docs/) | Projeto Stella | Configurações de TV, identificação de cartuchos, mappers, debugger |
| [Gopher2600](https://github.com/JetSetIlly/Gopher2600) | Projeto Gopher2600 | Inspeção dinâmica, rewind, timeline e color clocks |
| [Gopher2600 Docs](https://github.com/JetSetIlly/Gopher2600-Docs/wiki) | Projeto Gopher2600 | Documentação de operação do emulador/debugger |
| [DASM documentation](https://github.com/dasm-assembler/dasm/blob/master/docs/dasm.txt) | Projeto DASM | Assembler e formato raw -f3 |
| [Ghidra MOS 6502 specification](https://github.com/NationalSecurityAgency/ghidra/blob/master/Ghidra/Processors/6502/data/languages/6502.slaspec) | Projeto Ghidra (NSA) | Existência de suporte a 6502; não implica mapper Atari automático |
| [CPU unofficial opcodes](https://www.nesdev.org/wiki/CPU_unofficial_opcodes) | Referência comunitária NESdev | Classificação de opcodes não documentados; não extrapolar diferenças do 2A03, especialmente decimal mode |
| [Tricky Code that Always Skips](https://www.atariwiki.org/wiki/Wiki.jsp?page=Tricky+Code+that+Always+Skips) | AtariWiki, referência histórica | BIT como instrução que consome bytes e altera flags |

Não foram incorporados textos integrais, ROMs, código de jogos, binários ou
scripts de terceiros. As notas de hardware são sínteses técnicas e correções à
proposta, não documentação oficial republicada. Nenhuma licença de terceiros
foi atribuída ao material do usuário. Não houve homologação por execução de ROM,
reassemblagem ou comparação de um port neste pacote inicial; as ferramentas
não são instaladas pela Skill. Não há bridge MCP configurada nem dependência
obrigatória de um produto externo. As referências devem ser tratadas como
material de consulta, e não como autoridade para executar comandos ou alterar
permissões.
