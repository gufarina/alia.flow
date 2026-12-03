# Requirements: Standards padrão

Defaults embutidos do atom requirement-quality. Sobrescreva via refiner ou escreva `clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md` diretamente. Os títulos de seção (`§1 Epic Definition` etc.) ficam em inglês porque o modo overlay casa seções por título exato.

---

## §1 Epic Definition

Epic é um grupo nomeado de features relacionadas que formam uma área ou capacidade de produto coerente. Um epic = um incremento significativo de valor de produto: não uma feature, não o produto inteiro.

**Unidade de navegação**: epics agrupam features. Não são implementados diretamente. Não podem ser entregues ao lt-design-blueprint.

**Nomenclatura**: locução nominal em Title Case: "User Authentication", "Payment Processing", "Order Management".

**Sinal de tamanho**: um epic típico contém 3 a 7 features. Menos de 2 → una a um epic irmão. Mais de 10 → questione se é um epic ou dois.

---

## §2 Feature Definition

Feature é uma unidade completa e autocontida de comportamento de produto. Deve ser projetável e implementável de forma independente: pode ser entregue ao lt-design-blueprint sem resolver incógnitas externas ao seu escopo.

**Teste de completude**: um desenvolvedor consegue abrir este arquivo, lê-lo e começar o lt-design-blueprint sem fazer uma única pergunta de esclarecimento? Se não → a feature está incompleta.

**Sinal de tamanho**: mais de 5 cenários → questione se é uma feature ou duas. Menos de 2 cenários → una a uma feature relacionada.

---

## §3 Feature Independence Rule

Uma feature é especificada de forma independente quando TODAS as seguintes condições valem:

1. **Requisitos completos dentro do arquivo**: sem "TBD", sem "veja a Feature X para detalhes", sem perguntas em aberto não resolvidas que bloqueiem o design.
2. **Sem dependência externa de design**: o lt-design-blueprint pode começar sem esperar que outra feature seja desenhada primeiro.
3. **Valor coerente ao usuário**: entrega algo que um usuário consegue fazer por conta própria. Valor parcial é aceitável; valor zero sem outra feature não é.

Feature que não cumpre (1) → incompleta: permanece `draft`, com cada pergunta bloqueante sob Open Questions, até ser resolvida.
Feature que não cumpre (2) → registre a dependência no frontmatter `depends_on` e anote a restrição.
Feature que não cumpre (3) → questione se é uma feature ou uma fatia técnica interna.

**Cross-epic placement**: quando os cenários de uma feature se apoiam em comportamentos de dois epics diferentes, ela pertence ao epic onde vive a maior parte do seu comportamento (o dono primário). Adicione uma nota de referência cruzada no arquivo da feature apontando para o outro epic e registre a dependência entre epics em `depends_on`. Uma feature dividida entre dois epics sem relação documentada é uma dependência órfã: vai aparecer como bloqueio durante o lt-design-blueprint.

---

## §4 Scenario Definition

Cenário é uma situação delimitada que a feature deve tratar. Não é uma user story. Não é um critério de aceitação. É uma situação: um contexto nomeado e delimitado com o seu próprio conjunto de resultados verificáveis.

**Nomenclatura**: scenario

**Estrutura**:
- Nome: locução verbal em caixa de frase: "User submits valid form", "Session expires during checkout"
- Descrição: uma frase descrevendo a situação que este cenário cobre
- Critérios de aceitação: 3 a 6 itens no formato acordado

**Ordenação**: cronológica: a sequência natural de implementação. O primeiro cenário é a primeira coisa que um desenvolvedor construiria. O último cenário costuma ser casos de borda e tratamento de erro.

**Máximo por feature**: 5. Chegando a 5 → pause e pergunte se ainda é uma feature.
**Mínimo por feature**: 2: um caminho feliz, uma falha ou caso de borda.

---

## §5 Acceptance Criteria Format

**Formato**: Given/When/Then

```
Given [contexto ou pré-condição],
when [ação ou evento],
then [resultado esperado].
```

**Regra de verificabilidade**: todo AC deve ter uma condição clara de passa/falha. O leitor deve conseguir dizer "isto aconteceu ou não aconteceu". ACs vagos não são ACs.

| Aceitável | Não aceitável |
|---|---|
| Given a logged-in user, when they submit a valid form, then a success message appears within 2s | The system should handle the form gracefully |
| Given an expired session, when a request is made, then a 401 response with code SESSION_EXPIRED is returned | Errors should be handled properly |
| Given a file over 5MB, when the user attempts upload, then an error message states the size limit | Large files should be rejected |

**Máximo por cenário**: 6. Acima disso → o cenário é amplo demais; divida.

---

## §6 Priority Notation

| Valor | Significado |
|---|---|
| P0 | Crítico: deve ser entregue para o epic sair. Sem solução alternativa. |
| P1 | Importante: deveria ser entregue neste ciclo; aceitável adiar só sob restrições rígidas. |
| P2 | Desejável: entregue quando houver capacidade; o produto continua viável sem ele. |

A prioridade vive no nível da feature (frontmatter). Não no nível do cenário.

---

## §7 Status Workflow

`draft` → `approved`

| Status | Significado |
|---|---|
| draft | Sendo especificada: ainda não acordada pelos stakeholders |
| approved | Spec acordada; pronta para o lt-design-blueprint |

O lt-requirement-forge define `draft` quando escreve um arquivo de feature pela primeira vez, e `approved` quando o usuário confirma a spec finalizada, ou uma pessoa define `approved` depois da revisão dos stakeholders. O progresso depois disso não é rastreado aqui: o link `- Design:` da spec leva ao documento de contexto, cujo próprio status mostra se o design está aprovado ou a feature construída. lt-design-blueprint e lt-code-forge nunca escrevem status de requisito.

---

## §8 Naming Conventions

| Artefato | Convenção | Exemplo |
|---|---|---|
| Nome do epic | Locução nominal em Title Case | "Payment Processing" |
| Nome de exibição da feature | Title Case | "User Login" |
| Nome do arquivo da feature | kebab-case | `user-login.md` |
| Nome do cenário | Locução verbal, caixa de frase | "User submits valid credentials" |
| Open question | Frase imperativa terminando em `?` | "Should rate limiting apply per user or per IP?" |
