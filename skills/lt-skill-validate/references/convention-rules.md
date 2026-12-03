# Regras de Convenção do Lattice: Referência do Validador

Verificações detalhadas por tier para a lt-skill-validate. Leia junto com o docs/lattice/PROJECT.md.

---

## Atoms

### Seções obrigatórias (nesta ordem)
1. Frontmatter YAML
2. `## Config Resolution`
3. `## Self-Validation Checklist`
4. `## Active Anti-Pattern Scan`
5. `## Ambiguity Signals` *(somente atoms de qualidade de código; não knowledge-priming, design-first, context-anchoring, collaborative-judgment)*
6. `## Core Principle`

### Verificações de Config Resolution
- [ ] Lê `clients/<id>/squad/knowledge/lattice/config.yaml` primeiro
- [ ] Verifica `paths.{snake_case_key}` em busca de caminho de documento customizado
- [ ] Trata tanto `mode: overlay` (mescla com os defaults) quanto `mode: override` (substitui os defaults)
- [ ] Recorre a `./references/defaults.md` quando não há config
- [ ] Tem um arquivo `references/defaults.md` (atoms de qualidade de código): confirme que existe

### Verificações da Self-Validation Checklist
- [ ] Cada item é numerado
- [ ] Cada item tem um rótulo em negrito (`**LABEL**:`)
- [ ] Usa linguagem imperativa de STOP: "STOP after generating each component. Verify ALL..."
- [ ] Cada item tem uma condição clara de passa/falha, não uma orientação vaga
- [ ] A instrução de correção está presente quando a verificação falha ("If not → [action]")

### Verificações do Active Anti-Pattern Scan
- [ ] Formato de checkbox: `- [ ] **Pattern Name**: description → fix`
- [ ] Cada anti-padrão tem: nome, como aparece, o que fazer
- [ ] No mínimo 5 anti-padrões para atoms de qualidade de código
- [ ] Sem sobreposição com a Self-Validation Checklist (a varredura pega cheiros, a checklist pega violações rígidas)

### Verificações de Ambiguity Signals
- [ ] Cada sinal descreve uma situação genuinamente ambígua (duas abordagens válidas)
- [ ] Cada sinal tem orientação de resolução, não apenas "depende"
- [ ] Referencia `framework:collaborative-judgment` ou `./references/defaults.md` para a resolução

### Verificações do defaults.md
- [ ] Existe em `references/defaults.md`
- [ ] Estruturado com seções numeradas (§1, §2, ...) correspondentes ao que o refiner produz
- [ ] Contém defaults opinativos, e não placeholders ou orientação vaga
- [ ] Termina com uma linha de atribuição/referência

---

## Molecules

### Seções obrigatórias
1. Frontmatter YAML
2. `## Required Skills` (com referências `framework:{atom-name}` e rótulos always/conditional)
3. `## Workflow` (passos numerados)
4. Opcional: seções Mode Detection, Persona, Config Resolution
5. Molecules de workflow (todas exceto `lt-lattice-init`, `lt-refiners-update`): `<!-- include: additional-instructions -->` sozinho na linha, diretamente antes de `## Workflow`: nunca a seção escrita inline

### Verificações de Required Skills
- [ ] Toda referência a atom usa o formato `framework:{name}`
- [ ] Cada referência tem um qualificador always/conditional
- [ ] Todo atom referenciado existe em `source/atoms/{name}/SKILL.md`
- [ ] Nenhum conteúdo de atom está inline: apenas referências

### Verificações de molecule generativa (padrão code-forge, refactor-safely, bug-fix)
- [ ] Sem portões de confirmação entre passos
- [ ] Pausa apenas em decisões genuínas de julgamento via `framework:collaborative-judgment`
- [ ] Passos numerados lineares
- [ ] Sem verificação de retomada de sessão obrigatória (molecules generativas não mantêm documentos vivos entre sessões)

### Verificações de molecule de planejamento/interativa (padrão design-blueprint, architecture-compass, requirement-forge)
- [ ] O Passo 1 verifica se existe documento de saída: se existir, lê e retoma do primeiro passo incompleto
- [ ] Toda fase tem: (1) apresentar a saída, (2) pergunta específica e direcionada, (3) linguagem de portão rígido "Do NOT advance to Step N until the user explicitly confirms"
- [ ] Pode encerrar antes com saída parcial como resultado válido
- [ ] Grava numa `clients/<id>/squad/knowledge/lattice/{subfolder}/` nomeada: nunca na raiz de `clients/<id>/squad/knowledge/lattice/`
- [ ] A subpasta está na lista de subpastas conhecidas do docs/lattice/PROJECT.md

### Verificações do modelo de documento de saída (molecules de planejamento)
- [ ] Um modelo ou estrutura para o documento de saída está definido no SKILL.md
- [ ] O modelo inclui campos de frontmatter (quando aplicável)
- [ ] O modelo é completo o bastante para que uma sessão nova consiga ler a saída e retomar o trabalho

---

## Refiners

### Seções obrigatórias
1. Frontmatter YAML
2. `## What This Produces` (caminho de saída, dois modos, chave de configuração, referência ao modelo)
3. `## Scope Clarification`
4. `## Before You Begin` (verificar documento existente, varrer o repositório em busca de sinais)
5. `## Choosing the Mode` (overlay vs override)
6. `## Facilitation Approach` (estilo de conversa, fluxo overlay, fluxo override)
7. `## Section-by-Section Interview Guide` (referência ao modelo)
8. `## Output Assembly`
9. `## Document Quality Checks`

### Verificações de What This Produces
- [ ] O caminho de saída é `clients/<id>/squad/knowledge/lattice/standards/{name}.md`
- [ ] Ambos os modos, overlay e override, estão descritos
- [ ] A chave de configuração está documentada (`paths.{snake_case_key}`)
- [ ] Referencia `./assets/template.md`
- [ ] Declara qual atom (ou molecule) consome o documento produzido

### Verificações da abordagem de facilitação
- [ ] Modo overlay: apresentar o default brevemente, perguntar se bate, registrar só as mudanças
- [ ] Modo override: percorrer toda seção, todas as seções aparecem na saída
- [ ] Cenários comuns listados (por exemplo, "concordo com tudo" → nenhum documento customizado necessário)

### Verificações do modelo (assets/template.md)
- [ ] Comentários `<!-- INTERVIEW GUIDANCE: -->` presentes em cada seção
- [ ] Cada bloco de guidance inclui: resumo do conteúdo padrão, o que perguntar, perguntas de sondagem, o que é customizável e o que é fixo
- [ ] O conteúdo padrão está presente (não apenas comentários de guidance)
- [ ] Frontmatter com placeholder `mode:`
- [ ] Rodapé com placeholders de projeto/data/modo

### Verificações de Output Assembly
- [ ] Instruções para a saída do modo overlay (somente as seções alteradas)
- [ ] Instruções para a saída do modo override (todas as seções)
- [ ] Instruções de atualização de config (como gravar/atualizar `clients/<id>/squad/knowledge/lattice/config.yaml`)
- [ ] Remover todos os comentários `<!-- INTERVIEW GUIDANCE: -->` da saída final

### Verificações da seção Quality Checks
- [ ] Verificações do modo overlay listadas como checkboxes
- [ ] Verificações do modo override listadas como checkboxes
- [ ] Ambos os modos compartilham: frontmatter YAML válido, markdown bem formatado, config atualizada

---

## Todos os tiers: nomenclatura e frontmatter

- [ ] `name:` é minúsculas com hífen (por exemplo, `lt-requirement-quality`, não `RequirementQuality`); na oficina da Alia, com o prefixo `lt-`
- [ ] Nome da pasta = campo `name:` exatamente
- [ ] `description:` inclui o que a skill faz E frases de gatilho (o que o usuário diria)
- [ ] A descrição é específica o bastante para disparar corretamente, sem ser tão estreita que perca casos de uso válidos
- [ ] Sem erros de sintaxe YAML no frontmatter
