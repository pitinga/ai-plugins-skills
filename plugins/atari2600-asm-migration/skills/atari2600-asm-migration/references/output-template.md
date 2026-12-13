# Formato de saída para análise completa

## 0. Identificação e evidências

| Artefato | Origem/versão | SHA-256/tamanho (se medido) | Status |
|---|---|---|---|

ROM, ASM, includes, manual, região, mapper, ferramentas e engine de destino;
limites do escopo. Convenções: banco:endereço CPU, offset da ROM, unidade,
instante do frame/tick. IDs de evidência E001 etc. com arquivo/linha ou
frame/scanline/clock e configuração. Separar estático, dinâmico, manual,
hipótese; marcar confirmado/provável/indeterminado.

## 1. Tabela de Variáveis RAM

| Endereço | Nome sugerido | Tipo | Função | Fase / vida útil | Evidência / confiança |
|---|---|---|---|---|---|

Incluir bytes/ranges acessados, overlays e pilha; valores, unidades, aliases,
leitores/escritores e significado contextual. Identificar RAM não mapeada.

## 2. Mapa de Sub-rotinas

| Label/endereço | Banco | Fase do frame | Responsabilidade | Entradas/saídas/efeitos | Evidência |
|---|---|---|---|---|---|

### Anatomia do frame

| Fase/caminho | Limites observados | Ticks/linhas/ciclos | Eventos e dependências |
|---|---|---|---|

Mapper, vetor de reset, chamadas e saltos, fluxo normal e caminhos alternativos.

## 3. Especificação das Mecânicas

Estados e transições, controles, ordem efetiva de updates, física/movimento,
IA/geração de cenário, RNG, colisões (latch/máscara/entidade), score/BCD,
dificuldade, vidas e áudio. Fornecer pseudocódigo agnóstico de engine, distinguindo
regra confirmada de hipótese. Cada mecânica liga evidência e testes; não impor
estado ou ordem não demonstrados.

## 4. Ativos Extraídos

| ID | Banco/endereço/offset | Tipo | Dimensões/ordem | Uso e evidência |
|---|---|---|---|---|

Representação ASCII . e # para sprites autorizados; playfield e paleta por
região, reflexão, multiplexação, alterações de cores intra-scanline.

| Evento de som | Canal | AUDC | AUDF | AUDV | Duração/ordem | Evidência |
|---|---|---|---|---|---|---|

Se não há autorização ou dados, descreva metadados/comportamento sem reproduzir
assets protegidos; marque indisponível. Não forneça ROM completa no relatório.

## 5. Plano de Migração

| Mecânica / rotina original | Contrato semântico | Módulo moderno | Teste de equivalência | Risco |
|---|---|---|---|---|

Estruturas de dados, arquitetura e limites, frequência fixa observada, ordem de
tick, separação input/simulação/colisão/render/áudio, replay e critérios de aceite.
Separar modernização opcional e port fiel. Indicar decisões sem aprovação.

## 6. Validação e lacunas

| Verificação | Referência e procedimento | Resultado | Evidência / limitação |
|---|---|---|---|

Status explícito: aprovado / falhou / não executado / não aplicável. Informar
hashes/comparação byte a byte se remontado; traces se efetivamente capturados;
primeiro desvio e cobertura de casos; riscos e próximos testes. Não inventar
resultados. Atualizar HANDOFF.md se houver alteração de projeto e for exigido.
