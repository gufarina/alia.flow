# Requirement Forge: Templates de saída

Leia este arquivo ao escrever documentos em `clients/<id>/squad/knowledge/lattice/requirements/`. Use estes templates exatamente. Os nomes de seção, chaves de frontmatter e marcadores ficam em inglês de propósito, porque outras skills os procuram literalmente; só o texto de orientação foi traduzido.

---

## Arquivo apex: `clients/<id>/squad/knowledge/lattice/requirements/index.md`

Fino e raramente editado à mão. Tudo abaixo do comentário de fronteira é gerado no Passo 6 varrendo os cabeçalhos de `epics/*.md`: nunca acrescente uma linha aqui à mão.

```markdown
---
project: [Nome do Projeto]
last_updated: [Data]
---

# Requirements Index - [Nome do Projeto]

## Definitions

**Epic:** [dos standards carregados ou do default embutido]
**Feature:** [dos standards carregados ou do default embutido]

<!-- Se os standards carregados incluem uma seção Domain Terminology, acrescente: -->
## Glossary

| Term | Definition |
|---|---|
| [Termo] | [Definição específica do projeto, da seção Domain Terminology dos standards] |

---

## Epics

<!-- GENERATED - regenerated from epics/*.md headers, do not hand-edit below -->

| Epic | Summary |
|---|---|
| [Epic Name](epics/epic-slug.md) | descrição de um parágrafo, condensada em uma linha |

<!-- END GENERATED -->
```

---

## Arquivo de épico: `clients/<id>/squad/knowledge/lattice/requirements/epics/{epic-slug}.md`

O cabeçalho é escrito à mão (uma vez no Passo 3, raramente revisitado). `## Planned Features` é escrito no Passo 4 e encolhe à medida que o Passo 5 escreve cada arquivo de feature. A tabela de features é gerada no Passo 6: nunca acrescente uma linha à mão.

```markdown
---
epic: [Nome do Épico]
---

# [Nome do Épico]

[Descrição de um parágrafo.]

<!-- Se documentos de origem foram fornecidos no intake, adicione/atualize no Passo 6: -->
## Source Materials

| Document | Type | Features Derived |
|---|---|---|
| [nome ou caminho do documento] | [PRD / notas de stakeholders / export do Jira / etc.] | [Feature A, Feature B] |

<!-- Adicione/atualize no Passo 6 quando aplicável: -->
## Deferred Items
Conteúdo dos materiais de origem intencionalmente não mapeado a nenhuma feature neste ciclo.

- [Item] - motivo do adiamento

<!-- Escrito no Passo 4 (ou no caminho rápido de feature única); o Passo 5 apaga cada linha ao escrever o arquivo daquela feature; apague a seção quando vazia: -->
## Planned Features

- [Nome da Feature] - descrição de uma linha. Depends on: [nomes de features, ou none]

## Features

<!-- GENERATED - regenerated from features/*.md filenames/titles where epic matches, do not hand-edit below. Status, priority, and dependencies live only in each feature file - never mirrored here. -->

| Feature | Summary |
|---|---|
| [Feature A](../features/feature-a.md) | resumo de uma linha |
| [Feature B](../features/feature-b.md) | resumo de uma linha |

<!-- END GENERATED -->
```

---

## Arquivo de feature: `clients/<id>/squad/knowledge/lattice/requirements/features/{feature-name}.md`

```markdown
---
feature: [Nome da Feature]
epic: [Nome do Épico]
status: draft
priority: [dos standards carregados]
depends_on: []
personas: []
source_docs: []
---

# [Nome da Feature]

## Problem Statement

## User / Personas
Quem vive este problema? Nomeie tipos de usuário ou papéis específicos: não "usuários".

## Scope
**In scope:**
**Out of scope:**

## Boundary Conditions

## Assumptions
Afirmações que o time assume como verdadeiras. Se alguma premissa se provar errada, revise os cenários afetados.

## Scenarios

### Scenario 1: [Locução verbal]
[Uma frase descrevendo a situação.]

**Acceptance Criteria:**
- Given [contexto], when [ação], then [resultado]

### Scenario 2: [Locução verbal]
...

*(Cenários ordenados cronologicamente: a sequência natural de implementação.)*

## Technical Constraints
Entradas inegociáveis para o design. Preencha com:
- Interfaces externas fixas (SDKs, APIs de plataforma, contratos existentes que não podem mudar)
- Interfaces internas pré-existentes que não podem ser modificadas
- Limites rígidos de plataforma/runtime (ex.: "deve rodar em .NET 6", "sem novas dependências NuGet")

**PARE: nenhuma decisão de implementação aqui: nada de nomes de classe, formatos de método, design de DTO.** Isso pertence ao documento de contexto do design. Restrição = o que o design não pode mudar, não como o design deve funcionar.

## Open Questions
- [ ] ...

## Links
- Design: *(link adicionado pelo lt-design-blueprint quando o documento de contexto é criado)*
- Design override: *(adicionado pelo lt-design-blueprint: um item por campo, tipo ou comportamento alterado em relação a esta spec durante o design, com o motivo; nenhum significa que os contratos L4 são totalmente consistentes com esta spec)*
- Design alignment: *(adicionado pelo lt-design-blueprint quando os contratos L4 são confirmados consistentes com esta spec e não existe nenhum override)*
- Epic index: [epic-slug.md](../epics/epic-slug.md)
```
