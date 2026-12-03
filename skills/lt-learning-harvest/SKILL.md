---
name: lt-learning-harvest
description: "Gerencia o ciclo de vida dos aprendizados operacionais: carrega aprendizados anteriores para informar o trabalho atual, colhe novos padrões que valem ser preservados e mantém o documento enxuto ao longo do tempo. Fornece um protocolo para acumular padrões acionáveis da prática que complementam standards e defaults. Use no início de uma sessão técnica de um Client com codePath (carregar) e no fim dela (colher), quando o fluxo produziu insights que merecem persistir."
trigger: "colher aprendizados, o que aprendemos, capturar este padrão, apertar os aprendizados, comprimir aprendizados, aprendizados operacionais"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Learning Harvest

> Convenção desta tradução: os títulos de categoria do documento de aprendizados (`## Design Patterns`, `## Implementation Craft`, `## Quality Signals`, `## Reliability`, `## Structural Health`) e os nomes dos comportamentos (Load, Harvest, Tighten) ficam em inglês, porque as moléculas os leem e escrevem literalmente.

## Fronteira de escopo

Aprendizados operacionais NÃO são regras. São o que você aprende enquanto aplica regras.

| Standards (saída de refiner, defaults de atom) | Aprendizados operacionais (este documento) |
|---|---|
| "A camada de domínio não deve importar da infraestrutura" | "Ao adicionar um novo aggregate, a gente continua esquecendo de definir a interface do repositório primeiro: desenhe a interface antes da implementação" |
| "Funções devem ter responsabilidade única" | "Classes de serviço que começam pequenas passam de 500 linhas em 3 features: divida por tipo de comando de forma proativa por volta de 200 linhas" |
| "Value objects devem validar no construtor" | "VOs de intervalo de datas sem documentação explícita de inclusivo/exclusivo causam bugs de fronteira toda vez: documente a semântica junto com a validação" |

**O standard é a regra. O aprendizado operacional é o que descobrimos ao aplicar a regra neste projeto.**

Se uma entrada soa como uma regra que deveria ser sempre seguida, ela pertence a um documento de standards (rode o refiner relevante). Se soa como "isto é o que a gente continua aprendendo do jeito difícil" ou "esta é uma abordagem que continua funcionando para nós", ela pertence aqui.

Padrões que se repetem com frequência podem se graduar para standards por meio de um refiner. Esse caminho de promoção faz parte do comportamento Tighten.

## Resolução de config (Config Resolution)

1. Verifique `clients/<id>/squad/knowledge/lattice/config.yaml` por `paths.operational_learnings`.
2. Se definido e o arquivo existe nesse caminho → use-o.
3. Se definido mas não existe arquivo ali → diga ao usuário qual caminho configurado está faltando e então use o default `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md`.
4. Se não definido → use o default `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md`.

**Retrocompatibilidade**: se o caminho default não for encontrado, verifique estes caminhos legados, em ordem:
- `clients/<id>/squad/knowledge/lattice/learnings.md` -- arquivo plano na raiz
- `clients/<id>/squad/knowledge/lattice/learnings/review-insights.md` -- convenção de nome anterior

Se encontrado, ofereça migração para o caminho e formato canônicos. Se o usuário recusar, leia como entrada plana. **PARE: não escreva nele.**

## Estrutura do documento

```markdown
# Operational Learnings

Padrões experienciais da prática. Complementa os standards (o que deve ser) com a experiência (o que continuamos aprendendo).

## Design Patterns
<!-- Decomposição, escolhas de arquitetura, decisões de escopo que se provaram boas ou ruins -->

## Implementation Craft
<!-- Abordagens de código, pegadinhas de biblioteca, lacunas entre design e realidade -->

## Quality Signals
<!-- Problemas de qualidade recorrentes que continuam aparecendo apesar das regras -->

## Reliability
<!-- Causas raiz de bugs, modos de falha, áreas frágeis, lacunas de condição de contorno -->

## Structural Health
<!-- Desvio arquitetural, acúmulo de dívida, problemas de acoplamento, lições de migração -->
```

**Formato da entrada**: `- AAAA-MM-DD [contexto] Padrão - lição acionável`

- `contexto`: tipo de sessão (ex.: "design", "implementation", "review", "bug fix", "refactoring"). Não é o nome de uma feature: os aprendizados são transversais.
- Cada entrada é UM bullet, no máximo 2 linhas, legível em menos de 10 segundos. **PARE: mantenha em duas linhas mesmo quando entradas existentes forem maiores: não copie o tamanho nem o formato delas.**

## Comportamento Load

Invocado no início da sessão. O fluxo que o compõe passa uma **dica de foco** (categorias relevantes).

1. Resolva o caminho do arquivo conforme a Config Resolution.
2. Se o arquivo não for encontrado: "Ainda não há aprendizados operacionais." Continue. Não bloqueia.
3. Se encontrado: exiba as entradas relevantes (as 3 a 5 mais recentes das categorias correspondentes) como contexto breve. Trate como orientação leve, não restrições rígidas.

**Monitoramento ativo**: uma vez carregado, mantenha uma **fila de colheita silenciosa** durante toda a sessão. Quando uma decisão ou trade-off passar no teste transversal abaixo, adicione-a à fila. **PARE: não pergunte imediatamente.**

**Teste transversal**: um candidato deve passar nos DOIS antes de entrar na fila:
1. Ele nomeia um padrão ou abordagem, não um fato específico de uma feature.
2. Um desenvolvedor numa feature completamente diferente poderia aplicá-lo sem conhecer o contexto desta feature.

**PARE: se qualquer um falhar, pule por completo: não enfileire.**

Antes de enfileirar, confira contra as entradas carregadas no início da sessão. Se o mesmo padrão já existe: pule.

**Quando exibir:** exiba a fila como um único lote quando UMA das condições for verdadeira, não a cada nível ou camada:
- A fila chega a 3 candidatos, OU
- Uma fase importante termina (todos os níveis de design concluídos, uma camada completa de implementação concluída)

**PARE: não exiba a cada aprovação individual de nível ou conclusão de componente**: isso é perguntar demais. Depois de exibida, limpe a fila. O que sobrar no fim da sessão vai para o Harvest.

> "Anotei [N] candidatos potenciais à colheita: vale uma revisão rápida?"

**Interrupção no meio da sessão** (exceção rara): exiba um único padrão imediatamente, fora da fila, apenas quando seria impossível reconstruí-lo até o fim da sessão: um debate ao vivo que se resolveu de forma inesperada, uma pegadinha de biblioteca descoberta no meio da implementação. Na dúvida, enfileire.

O Harvest no fim da sessão é o mecanismo principal.

## Comportamento Harvest

Invocado no fim da sessão. O fluxo que o compõe passa um **contexto de sessão** (que tipo de trabalho aconteceu).

**Princípio governante: PARE: o atom nunca escreve de forma autônoma.** O Harvest no fim da sessão é o principal evento de captura: perguntar no meio da sessão é a exceção.

**Passos**:

1. **Esvazie a fila.** Colete todos os candidatos da fila de monitoramento ativo mais quaisquer novos que surjam ao revisar as decisões e resultados da sessão. Cada candidato deve ter passado no teste transversal (monitoramento ativo) ou passar nele agora.

2. **Proponha em lote.** Apresente os candidatos enfileirados juntos, não um por mensagem:

   > Candidatos à colheita desta sessão:
   > 1. [Categoria] -- [padrão em uma linha]
   > 2. [Categoria] -- [padrão em uma linha]
   >
   > Aceite, edite, adicione os seus ou pule por completo.

   Fila vazia e nada novo encontrado? Diga isso em uma linha. **PARE: não force saída.**

3. **Filtre: aplique antes de escrever as entradas confirmadas.** Para cada entrada que o usuário aceita:

   | Filtro | Falha se... |
   |--------|------------|
   | **Evidence** | Nenhum evento concreto da sessão: só conhecimento prévio |
   | **Cross-cutting** | Específico do domínio desta feature, não vai se repetir |
   | **Actionable** | Exige o contexto desta conversa para ser entendido |
   | **Recurrence** | Nenhum motivo estrutural para acontecer de novo |

   O filtro falha numa entrada confirmada? Diga ao usuário qual filtro: ofereça reescrever. **PARE: não descarte em silêncio.**

4. **O usuário decide.** Aceita, edita, rejeita, adiciona as suas ou pula tudo. **PARE: NÃO argumente a favor de entradas rejeitadas.**

5. **Escreva somente entradas confirmadas.** Desduplique contra as entradas existentes (se o mesmo padrão existe, acrescente `(recurred AAAA-MM-DD)` a essa entrada). **PARE: acrescente apenas a data: se a lição mudou, reescreva a entrada em duas linhas.** Crie o arquivo e o diretório se necessário.

6. **Avalie a saúde.** Conte as entradas por categoria e no total (já lidas para a desduplicação no Passo 5). Qualquer categoria passa de ~10 entradas, ou o total passa de ~35 → anote em uma linha: "Os aprendizados operacionais estão ficando densos: diga 'apertar os aprendizados' para rodar o Tighten isoladamente." Uma entrada com 4+ datas `recurred` → anote-a como candidata à promoção do mesmo jeito. **PARE: não rode o Tighten nesta sessão**: só sinalize, nunca aja.

## Comportamento Tighten

Invocado apenas isoladamente: o Harvest pode sinalizar que um aperto é devido, mas nunca o dispara.

1. Leia o documento inteiro.
2. Identifique: oportunidades de consolidação (mesmo padrão, palavras diferentes), ruído (pontual, nunca se repetiu), candidatos à promoção (repetiram 4+ vezes: sugira refiner), entradas obsoletas (o projeto mudou).
3. Apresente cada candidato individualmente: consolidação, ruído, promoção e obsolescência são julgamentos diferentes. Aceitar / editar / rejeitar por candidato, não em lote.
4. Aplique somente o que o usuário confirmar.

## Self-Validation Checklist

Antes de escrever qualquer entrada, verifique TODAS. **PARE: se qualquer uma falhar, não escreva.**

1. **User confirmed** -- PARE: aprovação explícita do usuário para cada entrada. Sem exceções.
2. **Evidence grounded** -- PARE: produzida por um evento específico da sessão, não por conhecimento prévio.
3. **Experiential, not prescriptive** -- PARE: soa como "o que aprendemos", não "o que a regra deveria ser". Se é uma regra, pertence aos standards via refiner.
4. **Cross-cutting** -- PARE: vale além desta feature. Decisões específicas da feature pertencem ao documento âncora de contexto.
5. **Actionable standalone** -- PARE: um desenvolvedor numa feature diferente consegue agir sobre isto sem o contexto desta conversa. O nível de confiança não é um portão: o usuário decide se vale capturar.
6. **Not redundant** -- PARE: ainda não está em standards, defaults de atom ou aprendizados existentes. No máximo, acrescente uma data de recorrência.
7. **Concise** -- PARE: legível em 10 segundos. No máximo duas linhas.

Todas as verificações passam numa entrada → escreva-a.

## Invocação isolada

Quando invocado diretamente, não composto por uma molécula, case a frase do usuário com exatamente um comportamento. **PARE: se ambíguo, pergunte: nunca adivinhe.**

| O usuário diz | Rode |
|---|---|
| "apertar os aprendizados", "comprimir aprendizados", "limpar os aprendizados", "tighten learnings" | Comportamento Tighten |
| "colher aprendizados", "capturar este padrão", "registrar este aprendizado", "harvest learnings" | Comportamento Harvest |
| "o que aprendemos", "carregar aprendizados", "aprendizados operacionais" sem verbo | Comportamento Load |

**PARE: se a frase não mapeia com clareza a uma linha, pergunte:** "Carrego as entradas recentes, colho algo novo ou aperto o documento?" antes de rodar qualquer coisa.

## Na Alia

- **Onde entra**: no início (Load) e no fim (Harvest) de cada sessão técnica num Client com `codePath`, dentro do passo DELEGA/FECHA do protocolo (engine/orchestration.md). É o atom que as moléculas `lt-design-blueprint`, `lt-code-forge`, `lt-refactor-safely`, `lt-bug-fix` e `lt-review` compõem.
- **Quem usa**: o Specialist técnico `{client}-{papel}` ao rodar essas moléculas; a Alia coordenando, quando conduz a sessão. O atom nunca escreve sem confirmação do usuário.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md` (ou o caminho de `paths.operational_learnings`).
- **Quando usar a da casa em vez desta**: `lt-learning-harvest` guarda padrões TÉCNICOS de engenharia (como codar, desenhar, revisar) de um Client. Para a reflexão da própria sessão e do jeito de trabalhar da Alia, use `session-reflection`; para atrito do processo que deve virar melhoria do motor, use `rsi-friction`. Em dúvida: lição de código/arquitetura do Client → `lt-learning-harvest`; lição de processo da Alia → `session-reflection` ou `rsi-friction`.
