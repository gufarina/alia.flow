# Lattice Sync: Checklist de Auditoria por Documento

Para cada documento, aplique as verificações listadas. Todo item `[ ]` é um achado em potencial.

---

## 1. `docs/lattice/how-it-works.md`

### Tabela de atoms (§ Skill Inventory → Atoms)

Para todo atom no inventário vivo:
- [ ] Existe linha com o `name` correto e o comando `/name` (na Alia: acionar a skill `lt-<nome>`)
- [ ] A descrição de `What it enforces` é precisa e atual
- [ ] Não existem linhas para atoms que foram removidos

### Tabela de molecules (§ Skill Inventory → Molecules)

Para toda molecule no inventário vivo:
- [ ] Existe linha com o `name` correto e o comando `/name`
- [ ] A descrição de `What it does` reflete o comportamento atual (especialmente depois de mudanças de workflow)
- [ ] Não existem linhas para molecules que foram removidas

### Tabela de refiners (§ Skill Inventory → Refiners)

Para todo refiner no inventário vivo:
- [ ] Existe linha com o `name` correto e o comando `/name`
- [ ] O caminho em `Produces` está correto e bate com o que o refiner realmente grava
- [ ] Não existem linhas para refiners que foram removidos

### Atoms always vs conditional (§ Atoms in Depth)

- [ ] Todo atom condicional está listado com sua condição corretamente declarada
- [ ] Nenhum atom que foi removido está listado
- [ ] `lt-requirement-quality` listado como condicional (vale durante o requirement-forge / validação de spec)

### Molecules in Depth

Para toda molecule no inventário vivo:
- [ ] Tem uma seção dedicada `### <molecule-name>`
- [ ] A lista `Composes:` bate, com precisão, com a seção `Required Skills` da molecule
- [ ] Os passos de `How it works` refletem o workflow atual (não uma versão desatualizada)
- [ ] Não existe seção para uma molecule removida

### Tabela Refiners in Depth

Para todo refiner:
- [ ] Existe linha
- [ ] `Consumed by` nomeia corretamente o **atom** (não a molecule) nos refiners que têm um atom como alvo
- [ ] Exceção: `lt-review-refiner` → consumido diretamente pela molecule `lt-review` (correto)
- [ ] Exceção: (nenhuma no momento: todos os outros vão atom → molecule)

### Seção de estrutura da pasta `clients/<id>/squad/knowledge/lattice/`

- [ ] `standards/` lista todos os arquivos de saída atuais dos refiners
- [ ] Todas as subpastas conhecidas estão listadas (`requirements/`, `insights/`, `context/`, `learnings/`, `reviews/`, `standards/`)
- [ ] A tabela Subfolder Lifecycles tem uma linha para cada subpasta

### Seção de pipeline

- [ ] Todos os caminhos do pipeline usam os nomes atuais das molecules
- [ ] O pipeline completo inclui `lt-requirement-forge` como passo opcional a montante

---

## 2. `docs/lattice/configuration.md`

### Exemplo YAML da estrutura de arquivo

- [ ] Toda chave `paths.*` usada por qualquer atom ou refiner aparece no bloco YAML
- [ ] Nenhuma chave no bloco YAML se refere a uma skill removida

### Tabela de chaves `paths`

Para todo refiner no inventário vivo:
- [ ] Existe linha com a `Key` correta (snake_case)
- [ ] A descrição de `Purpose` é precisa
- [ ] `Produced by` nomeia o refiner correto
- [ ] `Default path` está correto (`clients/<id>/squad/knowledge/lattice/standards/<name>.md`)
- [ ] `Consumed by` nomeia corretamente o atom (não a molecule), exceto `review_standards`, que nomeia a molecule `lt-review`
- [ ] `Mode` está correto (`overlay` vs `override` vs `standalone`)

Caso especial: `requirement_standards`:
- [ ] `Consumed by`: "atom `lt-requirement-quality`" (NÃO "molecule requirement-forge")
- [ ] `Mode`: `overlay (recommended)`

---

## 3. `docs/lattice/practical-guide.md`

### Lista de conteúdo

- [ ] Todo título `## Section` do documento aparece na lista de Contents
- [ ] Nenhuma entrada de Contents aponta para uma seção que não existe

### Seção Requirements

- [ ] Cobre: quando usar requirement-forge vs design-blueprint
- [ ] Cobre: estrutura de saída (index.md + features/)
- [ ] Cobre: o que é um cenário
- [ ] Cobre: refiner opcional / defaults comunicados
- [ ] Cobre: tratamento de PRDs existentes / material não estruturado
- [ ] Cobre: sessão interrompida / comportamento de retomada
- [ ] Cobre: caminho rápido de feature única

### Seção Workflow

- [ ] O Q&A do `lt-design-blueprint` (na Alia: `lt-design-blueprint`) menciona o requirement-forge como opção a montante

### Seção Getting Started

- [ ] A descrição da pasta `clients/<id>/squad/knowledge/lattice/` menciona a subpasta `requirements/`

### Seção Troubleshooting

- [ ] Nenhuma referência a skills removidas ou a nomes antigos de skill

---

## 4. `README.md`

### Descrição do pipeline

- [ ] O texto do pipeline nomeia `lt-requirement-forge` como passo a montante
- [ ] O pipeline usa os nomes atuais das molecules na ordem correta

### Passos de Getting Started

- [ ] Passo para `lt-requirement-forge` presente (marcado como opcional mas recomendado)
- [ ] Os números dos passos são sequenciais e corretos depois de qualquer adição

### Tabela The Three Tiers

- [ ] Nenhum nome de skill velho aparece nas descrições dos tiers
- [ ] A descrição da linha de Atoms é precisa dado o inventário atual de atoms

---

## 5. `docs/lattice/PROJECT.md`

### Lista de subpastas conhecidas (seção Key Patterns)

- [ ] `requirements/` listada com a descrição "epic/feature specs produced by requirement-forge"
- [ ] `insights/` listada
- [ ] Todas as outras subpastas conhecidas presentes

### Seção Skill Conventions

- [ ] Se uma convenção de tier nova foi estabelecida, ela está documentada
- [ ] Nenhuma referência a skills que não existem mais

### Seção Repository Structure

- [ ] A contagem de molecules é precisa
- [ ] A contagem de refiners é precisa
- [ ] A contagem de atoms é precisa

---

## 6. `.github/ISSUE_TEMPLATE/bug_report.yml`

### Opções do dropdown de skills

O dropdown deve conter toda skill do inventário vivo, agrupada por tier, neste formato:
- `<name> (atom)` para atoms
- `<name> (molecule)` para molecules
- `<name> (refiner)` para refiners

Verificações: derive as entradas esperadas do inventário vivo montado na Fase 1, não de uma lista fixa:
- [ ] Para todo nome de atom no inventário vivo: existe a entrada `<name> (atom)` no dropdown
- [ ] Para todo nome de molecule no inventário vivo: existe a entrada `<name> (molecule)` no dropdown
- [ ] Para todo nome de refiner no inventário vivo: existe a entrada `<name> (refiner)` no dropdown
- [ ] Não existem entradas no dropdown para skills ausentes do inventário vivo (entradas velhas)
- [ ] A opção `Other / unsure` está presente como primeira opção

NÃO compare com uma lista fixa. Compare com o inventário que você montou na Fase 1 lendo `skills/`. Esse inventário está sempre atual.

---

## 7. `.github/ISSUE_TEMPLATE/skill_request.yml`

Este é um formulário genérico. Só verifique se aparecerem nomes específicos de skill:
- [ ] Se algum nome específico de skill for citado como exemplo, confirme que ele ainda existe

---

## 8. `.github/ISSUE_TEMPLATE/documentation.yml`

Este é um formulário genérico. Só verifique:
- [ ] Se nomes específicos de arquivos de doc estiverem listados em dropdowns, confirme que esses arquivos ainda existem

---

## 9. Arquivos em `knowledge-base/`

Para qualquer documento de requisitos em `knowledge-base/`:
- [ ] Os nomes de skill referenciados batem com os nomes do inventário atual (por exemplo, `lt-requirement-quality` e não `requirements`)
- [ ] Os campos de status estão atuais

---

## Verificações transversais (rode depois de todas as verificações individuais)

### Consistência de nomes

Para toda skill:
- [ ] Nome da pasta == campo `name:` do frontmatter (por exemplo, pasta `requirement-quality/` → `name: requirement-quality`; na oficina da Alia, pasta e `name:` levam o prefixo `lt-`)
- [ ] Todos os documentos usam o mesmo nome canônico (sem mistura de `lt-requirement-quality` e `requirements`)

### Consistência de chaves de configuração

Para todo refiner:
- [ ] A chave de configuração usada no SKILL.md do refiner bate com a chave no `docs/lattice/configuration.md`
- [ ] A chave segue a convenção snake_case

### Consistência de Required Skills (molecules)

Para cada entrada de `Required Skills` numa molecule:
- [ ] O atom referenciado (`framework:<name>`) existe em `source/atoms/<name>/`
- [ ] O atom é descrito com precisão (always/conditional)

### Consistência de lista fixa de refiners (molecules)

Algumas molecules mantêm a própria lista ou tabela de refiners em vez de derivá-la dinamicamente. No momento: a tabela "Refiner → standards document map" do `lt-refiners-update` e a lista de prioridade do Passo 3 do `lt-lattice-init`. Para cada lista assim:
- [ ] Todo refiner do inventário vivo (da Fase 1) tem uma linha/entrada correspondente
- [ ] Não existe entrada para um refiner que não existe mais em `source/refiners/`
- [ ] Qualquer chave de configuração referenciada na entrada bate com a chave `paths.*` real daquele refiner

Isto é distinto de "Consistência de Required Skills" acima: Required Skills lista os atoms que uma molecule compõe sempre/condicionalmente; esta verificação confere a tabela de roteamento fixa da própria molecule contra o diretório vivo de refiners.

### Varredura de referências velhas

```bash
# Run this to surface any remaining stale references after fixes
grep -rn "requirements atom\|framework:requirements\b\|consumed.*requirement-forge molecule" \
  docs/ README.md docs/lattice/PROJECT.md CLAUDE.md .github/ skills/ \
  --include="*.md" --include="*.yml" 2>/dev/null
```

Qualquer resultado deste grep é um achado `[STALE]`.
