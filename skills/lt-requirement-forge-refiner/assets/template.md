---
mode: overlay
project: "[Project Name]"
date: "[Date]"
---

<!-- INTERVIEW GUIDANCE:
Convenção: os títulos de seção (§1 a §9) e os campos/valores de frontmatter (feature, epic, status, priority, requirement_doc, created, draft, approved, complete) ficam em inglês, exatamente como estão, porque o átomo e a molécula os associam na leitura.

PREÂMBULO OVERLAY: inclua este texto literalmente na saída em modo overlay, substituindo o nome do projeto e a data.
PREÂMBULO OVERRIDE: troque pelo preâmbulo override abaixo.
-->

Este documento customiza os padrões de requisitos embutidos de **[Project Name]**. As seções presentes aqui sobrepõem os padrões correspondentes no átomo `lt-requirement-quality`. As seções ausentes aqui usam os padrões embutidos do átomo, sem mudança.

<!-- PREÂMBULO OVERRIDE (use no lugar do preâmbulo overlay quando mode: override):
Este documento define os padrões de requisitos de **[Project Name]**. O átomo `lt-requirement-quality` usa este documento como única fonte de decisões estruturais: nenhum padrão embutido se aplica.
-->

---

## §1 Epic Definition

<!-- INTERVIEW GUIDANCE:
Padrão: um épico é um grupo nomeado de features relacionadas que formam uma área de produto ou capacidade coerente. Um épico representa um incremento significativo e entregável de valor de produto: não uma feature individual, nem o produto inteiro. Nomes: locução nominal em Title Case (ex.: "User Authentication", "Payment Processing").

Pergunte: "Esta definição de épico corresponde a como seu time pensa em épicos? Há uma restrição de tamanho ou escopo que você gostaria de definir?"

Perguntas de aprofundamento:
- "Quantas features você esperaria que um épico típico contivesse: 3 a 5? 10 ou mais?"
- "'Épico' é um termo que seu time já usa, ou vocês usam outro termo?"
- "Os épicos devem mapear para propriedade de time, áreas de produto ou marcos de entrega?"

O que é customizável: convenção de nomes, descrição de escopo, expectativa de tamanho.
O que é fixo: os épicos são de navegação: eles agrupam features, não são implementados diretamente.
-->

An epic is a named group of related features forming a coherent product area or capability. One epic represents a meaningful increment of product value, not an individual feature, not the entire product.

**Naming:** Title Case noun phrase (e.g., "User Authentication", "Payment Processing").

---

## §2 Feature Definition

<!-- INTERVIEW GUIDANCE:
Padrão: uma feature é uma unidade completa e autocontida de comportamento de produto. Ela pode ser desenhada e implementada de forma independente: pode ser entregue ao lt-design-blueprint sem resolver incógnitas externas ao seu escopo. Uma feature que não pode ser totalmente especificada sem saber a resposta de algo fora da sua fronteira ainda não é independente o bastante.

Sinal de tamanho: mais de 5 cenários sugere que a feature deve ser dividida. Uma feature com 1 cenário pode ser pequena demais e deve ser unida a uma feature relacionada.

Pergunte: "Esta definição de feature corresponde ao que você quer dizer com 'feature'? O sinal de tamanho está certo para o seu contexto?"

Perguntas de aprofundamento:
- "Quão grandes suas features costumam ficar antes de parecerem grandes demais?"
- "As features devem mapear para sessões individuais do lt-design-blueprint, ou um escopo maior é aceitável?"
- "Há casos no seu domínio em que uma feature legitimamente tem muitos cenários?"

O que é customizável: sinal de tamanho (máximo de cenários), descrição de independência.
O que é fixo: as features devem poder ser desenhadas e implementadas de forma independente.
-->

A feature is a complete, self-contained unit of product behavior. It is independently designable and implementable: it can be handed to lt-design-blueprint and then lt-code-forge without resolving unknowns that sit outside its scope.

**Size signal:** more than 5 scenarios suggests the feature should be split. Fewer than 2 scenarios suggests it should be merged with a related feature.

---

## §3 Feature Independence Rule

<!-- INTERVIEW GUIDANCE:
Padrão: uma feature é considerada independente se: (a) todos os requisitos e critérios de aceite estão totalmente especificados dentro do arquivo da feature, (b) nenhuma decisão ou desenho externo é necessário antes de o lt-design-blueprint poder começar, (c) ela entrega valor coerente ao usuário por si só: um usuário consegue completar uma ação significativa usando apenas esta feature.

Pergunte: "Esta regra de independência corresponde ao que você espera? Há exceções no seu domínio: features que dependem deliberadamente de outra em andamento?"

Perguntas de aprofundamento:
- "Há casos em que duas features precisam ser desenhadas juntas?"
- "'Valor coerente por si só' é o teste certo, ou valor parcial é aceitável?"

O que é customizável: os critérios específicos (a, b, c) podem ser ajustados.
O que é fixo: a independência é necessária para o pipeline (forge → design → code) funcionar sem reexplicar o briefing o tempo todo.
-->

A feature is considered independently specced when:
- All requirements and acceptance criteria are fully stated within the feature file.
- No external decisions are needed before lt-design-blueprint can begin.
- It delivers coherent user value on its own: a user can complete a meaningful action using this feature alone.

---

## §4 Scenario Definition

<!-- INTERVIEW GUIDANCE:
Padrão: um cenário é uma situação delimitada que a feature deve tratar. Os cenários têm nomes, são ordenados cronologicamente (sequência natural de implementação) e contêm de 3 a 6 critérios de aceite. A nomenclatura padrão é "scenario".

Máximo por feature: ~5. Se uma feature acumular mais, questione se ela deve ser dividida.
Mínimo por feature: 2, ao menos um caminho feliz e um caso de falha ou de borda. Uma feature de um só cenário pode ser pequena demais para existir sozinha.
Máximo de ACs por cenário: ~6. Se um cenário acumular mais, questione se o cenário é amplo demais.

Pergunte: "'Scenario' parece a palavra certa para o seu time? Alguns times usam 'caso de uso', 'história', 'caso' ou 'fluxo'. E a faixa de 3 a 6 ACs por cenário está certa para o seu contexto?"

Perguntas de aprofundamento:
- "Seu time já tem um nome para esse conceito?"
- "6 ACs por cenário é apertado demais ou está bom para a complexidade típica das suas features?"

O que é customizável: nomenclatura, contagem máxima de cenários, contagem máxima de ACs.
O que é fixo: os cenários são ordenados cronologicamente (sequência natural de implementação). Isso é inegociável, porque torna os arquivos de feature diretamente utilizáveis como entrada do lt-design-blueprint e do lt-code-forge. Não ofereça ordenações alternativas.
-->

A scenario is a bounded situation the feature must handle. Scenarios are:
- Named with a verb phrase describing the situation (e.g., "User submits valid form").
- Ordered chronologically: the natural implementation sequence.
- Bounded: 3 to 6 acceptance criteria per scenario. If more are needed, the scenario is too broad.

**Nomenclature:** scenario
**Ordering:** chronological, the natural implementation sequence. Not negotiable.
**Max per feature:** 5. More than 5 signals the feature should be split.
**Min per feature:** 2. At least one happy path and one failure or edge case.
**Max ACs per scenario:** 6. More than 6 signals the scenario is too broad.

---

## §5 Acceptance Criteria Format

<!-- INTERVIEW GUIDANCE:
Padrão: Given/When/Then. Cada critério: "Given [contexto], when [ação], then [resultado]."

Pergunte: "Seu time escreve ACs no formato Given/When/Then, ou prefere outro estilo?"

Opções a apresentar se o usuário estiver em dúvida:
1. Given/When/Then: estruturado, mapeia para casos de teste, o mais comum em especificações de feature
2. Afirmações em marcadores: "O sistema deve [fazer X] quando [condição Y]." Mais rápido de escrever, menos estruturado.
3. Numerado: igual aos marcadores, mas numerado para rastreabilidade.
4. Híbrido: Given/When/Then para ACs de comportamento, marcadores para ACs não funcionais ou de restrição.

Perguntas de aprofundamento:
- "Seus ACs precisam mapear diretamente para casos de teste?"
- "Vocês precisam de IDs de rastreabilidade nos ACs por conformidade?"

O que é customizável: o formato inteiro.
O que é fixo: os ACs devem ser verificáveis: cada um tem uma condição clara de passa/falha.
-->

**Format:** Given/When/Then

Each acceptance criterion:
```
Given [context or precondition],
when [action or event],
then [expected outcome].
```

ACs must be verifiable: each one has a clear pass/fail condition. Vague ACs ("the system should handle errors gracefully") are not acceptable.

---

## §6 Priority Notation

<!-- INTERVIEW GUIDANCE:
Padrão: P0 / P1 / P2. P0 = crítico / indispensável. P1 = importante / desejável. P2 = bom ter.

Pergunte: "Como seu time expressa a prioridade das features? P0/P1/P2, MoSCoW, Alta/Média/Baixa, ou outra coisa?"

Opções a apresentar:
1. P0/P1/P2: compacto, amigável a engenharia
2. MoSCoW: Must/Should/Could/Won't, amigável a produto, comum na prática de análise de negócio
3. High/Medium/Low: simples, amplamente entendido
4. Numerado (1, 2, 3): ordinal simples
5. Customizado: o time define os próprios valores

Perguntas de aprofundamento:
- "A prioridade deve morar só no nível da feature, ou também no nível do cenário dentro de uma feature?"
- "Quem define a prioridade: produto, engenharia ou em conjunto?"

O que é customizável: a notação e os rótulos.
O que é fixo: a prioridade deve aparecer no frontmatter do arquivo de feature para que a molécula possa usá-la.
-->

**Notation:** P0 / P1 / P2

| Value | Meaning |
|---|---|
| P0 | Critical: must be delivered for the epic to ship |
| P1 | Important: should be delivered; acceptable to defer only under constraints |
| P2 | Nice-to-have: deliver if capacity allows |

Priority lives at the feature level (frontmatter field).

---

## §7 Status Workflow

<!-- INTERVIEW GUIDANCE:
Padrão: draft → approved

Pergunte: "Este fluxo de status corresponde a como as features avançam no processo do seu time? Vocês precisam de status adicionais?"

Perguntas de aprofundamento:
- "Existe um status 'pronto para desenho' separado de 'approved'?"
- "Vocês acompanham quando uma feature está 'em desenvolvimento' vs 'desenhada'?"
- "Vocês marcam features como depreciadas ou canceladas?"

Adições comuns:
- ready-for-design (depois da aprovação, antes de o desenho começar)
- in-development (depois de o desenho ser aprovado, com código em andamento)
- deprecated / cancelled
- in-design / implemented (definidos por uma pessoa: o status do documento de contexto vinculado já mostra o progresso de desenho e de construção)

O que é customizável: o fluxo inteiro e os rótulos de status.
O que é fixo: um campo de status deve existir no frontmatter do arquivo de feature; o lt-requirement-forge grava apenas o primeiro status e o status acordado: os status posteriores são definidos por uma pessoa.
-->

Feature status progresses in this order:

`draft` → `approved`

| Status | Meaning |
|---|---|
| draft | Being specced, not yet agreed |
| approved | Spec agreed; ready for lt-design-blueprint |

lt-requirement-forge sets `draft` when it first writes a feature file, and `approved` when the user confirms the finished spec, or a person sets `approved` after stakeholder review. Progress after that is not tracked here: the spec's `- Design:` link leads to the context doc, whose own status shows whether the design is approved or the feature built. lt-design-blueprint and lt-code-forge never write requirement status.

---

## §8 Naming Conventions

<!-- INTERVIEW GUIDANCE:
Padrão:
- Nomes de épico: locução nominal em Title Case
- Nomes de arquivo de feature: kebab-case (ex.: user-login.md)
- Nomes de exibição de feature: Title Case
- Nomes de cenário: locução verbal em sentence case (ex.: "User submits valid form")

Pergunte: "Há convenções de nomes que seu time já segue e que devem ser mantidas aqui?"

Perguntas de aprofundamento:
- "Os nomes de arquivo de feature devem incluir o nome do épico como prefixo?"
- "Vocês têm uma convenção para nomear coisas que atravessam vários épicos?"
- "Os nomes de cenário devem incluir um ID para rastreabilidade (ex.: SC-001)?"

O que é customizável: todas as convenções de nomes.
O que é fixo: os nomes de arquivo devem ser seguros para o sistema de arquivos (sem espaços, de preferência minúsculos).
-->

| Artifact | Convention | Example |
|---|---|---|
| Epic name | Title Case noun phrase | "Payment Processing" |
| Feature file name | kebab-case | `user-login.md` |
| Feature display name | Title Case | "User Login" |
| Scenario name | Verb phrase, sentence case | "User submits valid credentials" |

---

<!-- INTERVIEW GUIDANCE: §9+ são adições, não padrões. Só inclua se o usuário definir terminologia específica do domínio ou outros padrões específicos do projeto não cobertos pelas §1 a §8.

Pergunte no fim: "Há alguma terminologia específica do domínio ou convenções específicas do projeto que devamos registrar aqui para que a molécula use a linguagem certa?"

Adições comuns:
- Terminologia de domínio (glossário de termos que a molécula deve usar de forma consistente)
- Campos de frontmatter customizados (além de feature, epic, status, priority)
- Notação de dependência entre épicos
- Campos de stakeholder ou de propriedade
-->

---

*Gerado por lt-requirement-forge-refiner | Projeto: [Project Name] | Data: [Date] | Modo: overlay*
