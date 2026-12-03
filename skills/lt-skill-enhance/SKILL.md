---
name: lt-skill-enhance
description: "Pipeline completo de melhoria de uma skill existente do Lattice: reescreve uma molecule ou atom para o nível de um modelo capaz moderno (restaura gramática degradada, deduplica, endurece portões e ramificações para uma ação inequívoca), verifica perda zero de comportamento contra um diff de pré-captura, roda o portão de QA combinado (lt-skill-review, lt-skill-tighten, lt-skill-validate) e um verificador independente de contexto limpo, corrigindo tudo que achar. Use quando uma skill da oficina precisar de revisão geral de ponta a ponta, com o weaver coordenando; para só achar lacunas use lt-skill-review e para só conferir convenções use lt-skill-validate."
trigger: "melhore esta skill, faça upgrade desta molecule, modernize esta skill, otimize esta skill, deixe esta skill em nível de produção, melhoria completa, deixe esta molecule polida como a design-blueprint"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Skill Enhance

## Na Alia

- **Passo:** é uma Task própria inteira (passos 1 a 5 do protocolo de `engine/orchestration.md`) cujo objeto é uma skill da oficina `clients/alia-flow-lab/skills/`. Quem usa: o Specialist `alia-flow-lab-weaver`; a Alia registra a Task, delega, cobra o artifact e fecha no Quality Gate (`engine/quality-gate.md`). Os "agentes em segundo plano" dos Passos 2 e 5 são sub-agentes delegados conforme o `delegation_mode` do host (spawn ou context-load).
- **Onde grava:** edita a própria skill no lugar. O diff de pré-captura vai para um arquivo temporário (scratchpad), nunca para o versionado. Documentos vivos que a skill melhorada produz seguem em `clients/<id>/squad/knowledge/lattice/{subpasta}/`.
- **Regra da casa:** a oficina não é repositório git; onde esta skill fala em "git diff", capture o baseline copiando os arquivos para o scratchpad (ou use o backup datado em `_backups/`). Nunca rode `git init` ali.

---

**Responsabilidade central:** Levar uma skill existente do Lattice do estado atual ao nível de um modelo capaz moderno por um pipeline fixo: linha de base → mapa de dependências (agente em segundo plano) → reescrita de precisão com preservação de comportamento garantida → QA combinado de três skills → verificação independente. A skill melhorada deve terminar com redundância menor ou igual, totalmente gramatical, completa em convenções e comprovadamente sem regressão. Objetivo organizador: **execução determinística**: toda frase tem exatamente uma leitura, todo estado alcançável tem exatamente uma ação, toda referência entre arquivos é literalmente verdadeira. Teste de aceitação: dois modelos capazes diferentes, lendo qualquer frase, agiriam de forma idêntica.

**Entrada:** Um caminho ou nome de skill (qualquer tier). Molecules são o caso principal.

**Saída:** Arquivos editados + relatório de encerramento.

**STOP: NUNCA faça commit, push, stash, checkout, reset nem rode `build-codex-plugin.sh`. Somente a árvore de trabalho: exiba os comandos de instalação/espelho para o usuário em vez de rodá-los.**

**Como verificar que esta skill cumpriu o papel:**
- Existe um diff de pré-captura; todo comportamento preservado nele está confirmado como presente depois da reescrita
- A reexecução do trio de QA retorna nenhuma lacuna crítica, resultados CLEAN ou apenas enxugados, e PASS
- O verificador independente reporta zero defeitos reais
- A varredura de cenários não deixa nenhum ramo com duas leituras possíveis

## Passo 1: Escopo e linha de base

1. Leia o docs/lattice/PROJECT.md (fonte única das convenções) e o SKILL.md alvo por inteiro. Para cada linha `<!-- include: {name} -->`, leia também `source/shared/{name}.md`: o `tools/install.sh` o coloca naquele ponto. O texto dentro de um include pertence a `source/shared/{name}.md`: edite lá, nunca o coloque inline numa skill só; a mudança chega a todas as skills que fazem o include.
2. Classifique: tier (atom / molecule / refiner); se for molecule, o tipo segundo o docs/lattice/PROJECT.md: **generativa** (`lt-code-forge`, `lt-refactor-safely`, `lt-bug-fix`) ou **planejamento/interativa** (`lt-design-blueprint`, `lt-architecture-compass`). Isto governa toda regra posterior: nunca transplante portões de confirmação para molecules generativas, nunca os retire das de planejamento.
3. **STOP: capture o git diff completo do alvo + arquivos provavelmente tocados ANTES de qualquer edição**, gravado num arquivo temporário cujo caminho você entregará ao verificador do Passo 5. Esta linha de base é o oráculo de preservação para os Passos 3 a 5. Sem ela, "deixamos algo cair?" não tem resposta.

## Passo 2: Mapa de dependências (agente em segundo plano)

Dispare UM agente Explore em segundo plano: não leia em série na thread principal. Ele mapeia:

1. Toda referência `framework:{atom}`: os nomes reais de comportamento/modo que cada atom de fato expõe, mais contagens de linhas.
2. Molecules irmãs que alimentam e consomem esta: contratos exatos de passagem de bastão (campos de frontmatter, valores de status, caminhos `clients/<id>/squad/knowledge/lattice/{subfolder}`, nomes de seção que cada lado procura por grep).
3. Onde as fases/níveis do alvo são de fato definidos (no próprio corpo ou num atom referenciado).
4. Inventário de dano telegráfico: frases sem artigos/verbos ("ground decisions real project").

## Passo 3: Reescrever (thread principal, depois que o mapa retornar)

Aplique nesta ordem:

1. **Restauração gramatical**: toda frase completa. A fraseologia telegráfica é risco de ambiguidade justamente na semântica de STOP/portão.
2. **Deduplicar**: a mesma regra duas vezes com palavras diferentes → mantenha a mais afiada, uma vez. Corte a justificativa final ("this ensures…", "without this…") EXCETO consequências essenciais no ponto exato da ação: sinalize no relatório toda manutenção deliberada.
3. **Passada de precisão**: portões rígidos recebem prefixos `**STOP:**`; perguntas direcionadas substituem a linguagem genérica de aprovação; todo ramo condicional (documento ausente, caminho ilegível, referência externa, config ausente, saídas criadas por versões antigas da skill sem campos mais novos) resolve para exatamente UMA ação; caminhos esperados-e-não-erro são marcados como tal.
4. **Varredura de cenários da sua própria reescrita**: início do zero / sessão interrompida / saída parcial / entrada mínima / entrada máxima / bordas de entrada e retomada (incluindo pontos de entrada parciais e documentos legados sem os marcadores novos). Derive primeiro o espaço de estados a partir dos contratos a montante: enumere todo valor de status, nome de modo e combinação de presença de documento que o montante define, e dê a cada um um resultado definido aqui. Feche toda lacuna em que sobrevivam duas leituras.
5. **Verificação de preservação contra a linha de base do Passo 1**: nada descartado, renomeado ou enfraquecido.
6. **Alinhamento de contrato**: verifique todo nome de comportamento referenciado, título de seção, esquema de tabela, chave de configuração e valor de status contra os arquivos vivos dos atoms; corrija divergências mesmo as preexistentes. A composição deve encaixar literalmente, não aproximadamente.
7. **Restauração de convenção**: qualificadores always/conditional em Required Skills, redação de fallback collaborative-judgment em Ambiguity Signals, frases de gatilho na descrição, descrição consistente com o corpo.
8. Se a skill reaproveita um atom de geração de código em outro modo: dê a esse atom uma seção de modo nomeada e compacta. Nunca improvise inline; nunca coloque conteúdo de atom inline numa molecule.

## Passo 4: Portão de QA combinado (ordem estrita)

Rode em todo arquivo tocado:

1. **lt-skill-review**: corrija críticos e avisos; liste as observações para decisão do usuário.
2. **lt-skill-tighten**: varredura completa T1-T6, aplique.
3. **lt-skill-validate**: corrija diretamente os achados de nível erro; reporte os avisos sem aplicar.

Itere até as três retornarem clean/pass. Reexecute qualquer skill cujas entradas uma correção posterior tenha mudado.

## Passo 5: Verificação independente (agente em segundo plano)

Dispare UM verificador general-purpose novo, que rederiva a correção SEM confiar no autor do diff:

- Checklist de preservação semântica a partir da linha de base do Passo 1
- Varredura de cenários de consistência interna (cenários do Passo 3.4, de forma independente)
- Verificações de contrato contra os arquivos consumidores reais: faça grep neles, cite linhas
- Grep de hesitação/gramática degradada nos arquivos tocados
- Validade do YAML do frontmatter, correspondência nome/pasta

Corrija tudo o que ele achar. Depois: correções que afetam comportamento → reexecute as ferramentas do Passo 4 afetadas; correções de estreitamento de uma linha → autoverificação contra os padrões T1-T6/validador já carregados, em vez de reexecução completa.

## Passo 6: Relatório de encerramento

Relate: arquivos alterados com contagens de linhas antes→depois; achados por ferramenta de QA e como cada um foi fechado; manutenções deliberadas sinalizadas; avisos residuais do validador listados sem alteração; e estes comandos exibidos para o usuário (não executados):

```bash
./tools/install.sh <your-tool>/skills/   # smoke-test the skill loads
./tools/build-codex-plugin.sh            # refresh Codex mirror before committing
```
