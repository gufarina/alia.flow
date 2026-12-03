---
name: lt-skill-forge
description: "Cria uma skill nova do Lattice (atom, molecule ou refiner) seguindo todas as convenções do framework. Escrever arquivos de skill à mão quase sempre gera violações de convenção: ordem de seções errada, portões de confirmação ausentes, defaults.md sem a estrutura certa. Use quando for adicionar qualquer atom, molecule ou refiner novo à oficina (clients/alia-flow-lab/skills/), com o weaver coordenando; validação, alinhamento de docs e deploy são outras skills, rodadas depois."
trigger: "crie uma skill nova, adicione um atom, adicione uma molecule, adicione um refiner, construa X para o Lattice, nova skill lattice, skill forge, forjar skill"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Lattice Skill Forge

## Na Alia

- **Passo:** executa no passo de execução (passo 3 do protocolo de `engine/orchestration.md`) de uma Task cujo objetivo é criar uma skill nova na oficina `clients/alia-flow-lab/skills/`. Quem usa: o Specialist `alia-flow-lab-weaver` (dono de skills e personas). A Alia coordena e delega ao weaver; ela não forja skill sozinha.
- **Onde grava:** a skill nova nasce na pasta da oficina `clients/alia-flow-lab/skills/{nome}/` (os caminhos `source/atoms|molecules|refiners/{nome}/` abaixo mapeiam para essa pasta, com o prefixo `lt-` no nome). Documentos vivos que a skill criada vier a produzir vão sempre para `clients/<id>/squad/knowledge/lattice/{subpasta}/`.
- **Depois:** rodar `lt-skill-validate` e `lt-skill-align`, e passar pelo Quality Gate (`engine/quality-gate.md`) antes de dar a skill por pronta.

---

**Responsabilidade central:** Criar os arquivos certos, com a estrutura certa, para uma skill nova do Lattice.

**Entrada:** Uma descrição do que a skill deve fazer e de quando ela deve disparar.

**Saída:** Um ou mais arquivos de skill escritos no caminho correto:
- Atom → `source/atoms/{name}/SKILL.md` + `source/atoms/{name}/references/defaults.md`
- Molecule → `source/molecules/{name}/SKILL.md`
- Refiner → `source/refiners/{name}/SKILL.md` + `source/refiners/{name}/assets/template.md`

**Como verificar que esta skill cumpriu o papel:**
- Todos os arquivos obrigatórios existem nos caminhos corretos
- O nome da pasta é idêntico ao `name:` do frontmatter
- Todas as seções exigidas pelo tier estão presentes, na ordem correta
- Nenhum conteúdo de placeholder: todas as seções têm conteúdo real e específico

---

## Passo 1: Entender a intenção e escolher o tier

Pergunte ao usuário: *"O que esta skill deve fazer e quando deve disparar? Descreva em poucas palavras."*

A partir da descrição, determine o tier:

| A skill... | Tier |
|---|---|
| Impõe UM princípio, com checklist e varredura de anti-padrões | **Atom** |
| Orquestra vários atoms num fluxo de trabalho de vários passos | **Molecule** |
| Conduz uma entrevista guiada para produzir um arquivo `clients/<id>/squad/knowledge/lattice/standards/*.md` | **Refiner** |

Declare sua leitura e confirme com o usuário. Obtenha concordância explícita sobre o tier antes de prosseguir.

---

## Passo 2: Alinhamento de requisitos (somente molecules e refiners)

Antes de escrever uma única linha do SKILL.md, combine o desenho.

Procure em `knowledge-base/` um documento de requisitos existente:
```bash
ls knowledge-base/ | grep -i {name}
```

**Se encontrou** → leia, resuma as principais decisões de desenho e confirme que ainda refletem a intenção.

**Se não encontrou** → resolva estas perguntas em conversa antes de escrever:

Para uma **molecule:**
- Quais atoms ela compõe? (Leia `source/atoms/` para ver o que existe.)
- Ela é **generativa** (produz código/artefatos, fluxo linear) ou de **planejamento/interativa** (produz documentos vivos, portões de confirmação em cada fase)?
- O que ela grava em `clients/<id>/squad/knowledge/lattice/`? Em qual subpasta? (Tem de ser uma subpasta nomeada, nunca a raiz.)
- Qual é o comportamento de retomada de sessão: como ela lida com uma sessão interrompida?

Para um **refiner:**
- Qual atom ele configura? (Um refiner precisa de um atom que leia a saída dele.)
- Qual chave de configuração `paths.{snake_case_key}` ele adiciona a `clients/<id>/squad/knowledge/lattice/config.yaml`?
- Quais seções o modelo de entrevista cobre?
- Overlay/override: qual é o modo padrão?

Escreva um resumo de desenho de um parágrafo e confirme com o usuário.

**NÃO escreva o SKILL.md até o desenho estar confirmado.**

---

## Passo 3: Ler as convenções atuais

Leia o `docs/lattice/PROJECT.md`, na seção Skill Conventions. Leia sempre de novo; nunca confie na memória.

Anote as contagens atuais de skills (atoms/molecules/refiners). Elas precisarão ser atualizadas no docs/lattice/PROJECT.md depois da criação, mas isso é trabalho da `lt-skill-align`.

---

## Passo 4: Escrever os arquivos da skill

### Escrevendo um Atom

**`source/atoms/{name}/SKILL.md`**: seções nesta ordem exata:

1. **Frontmatter YAML**: `name` (minúsculas com hífen), `description` (inclua frases de gatilho)
2. **Config Resolution**: sempre este padrão:
   - Verifique `clients/<id>/squad/knowledge/lattice/config.yaml` em busca de `paths.{config_key}`
   - Se achou: leia o documento e verifique `mode: overlay` (mescla com os defaults) ou `mode: override` (substitui)
   - Se não achou: leia `./references/defaults.md`
3. **Self-Validation Checklist**: itens numerados, rótulo em negrito, linguagem imperativa de STOP, condição clara de passa/falha e correção por item
4. **Active Anti-Pattern Scan**: formato de checkbox (`- [ ] **Nome**: como aparece → correção`), no mínimo 5 itens
5. **Ambiguity Signals**: zonas cinzentas genuínas em que duas abordagens são válidas; orientação de resolução para cada uma
6. **Core Principle**: o que o atom governa e o que NÃO governa (fronteira com outros atoms)

**`source/atoms/{name}/references/defaults.md`**: os defaults embutidos:
- Seções numeradas (§1, §2...) correspondentes ao que um refiner futuro produziria
- Conteúdo opinativo e específico, nunca placeholders
- Termine com uma linha de atribuição

### Escrevendo uma Molecule

**`source/molecules/{name}/SKILL.md`**:

1. **Frontmatter YAML**: name, description com frases de gatilho
2. **Required Skills**: liste cada atom como `framework:{name}` com o qualificador always/conditional
3. **Mode Detection** (se a molecule tiver modos): como os modos são invocados e o que cada um muda
4. **`<!-- include: additional-instructions -->`** sozinho na linha, diretamente antes do Workflow (molecules de workflow; pule nas molecules de setup como `lt-lattice-init`): o `tools/install.sh` expande a linha a partir de `source/shared/additional-instructions.md`. Nunca escreva a seção inline.
5. **Workflow**: passos numerados com entradas e saídas claras por passo

**Convenções de molecule generativa** (padrão `lt-code-forge`, `lt-bug-fix`, `lt-refactor-safely`):
- Passos numerados lineares, sem portões de confirmação
- Pause só em decisões genuínas de julgamento, via `framework:collaborative-judgment`
- Sem verificação de retomada de sessão

**Convenções de molecule de planejamento/interativa** (padrão `lt-design-blueprint`, `lt-requirement-forge`):
- O Passo 1 DEVE verificar se existe um documento de saída. Se existir: leia, determine o primeiro passo incompleto e retome dali
- Toda fase DEVE ter três coisas: (1) apresentar a saída, (2) fazer uma pergunta específica e direcionada, (3) portão rígido: *"NÃO avance para o Passo N até o usuário confirmar explicitamente."*
- Pode encerrar antes: saída parcial é um resultado válido
- Sempre grava numa `clients/<id>/squad/knowledge/lattice/{subpasta}/` nomeada, nunca na raiz de `clients/<id>/squad/knowledge/lattice/`

### Escrevendo um Refiner

**`source/refiners/{name}/SKILL.md`**: cubra tudo isto:
- O que ele produz (caminho de saída, dois modos, chave de configuração, qual atom lê a saída)
- Esclarecimento de escopo (o que este refiner NÃO configura)
- Verificação de documento existente antes de iniciar a entrevista
- Conversa de seleção de modo (overlay vs override, quando usar cada um)
- Abordagem de facilitação (uma seção por vez, defaults primeiro, registrar decisões e não a discussão)
- Guia seção por seção (referencie `./assets/template.md` e seus comentários de Interview Guidance)
- Regras de montagem da saída (overlay: só as seções alteradas; override: todas as seções)
- Instruções de atualização de config (gravar `paths.{key}` em `clients/<id>/squad/knowledge/lattice/config.yaml`)
- Verificações de qualidade do documento (uma checklist por modo)

**`source/refiners/{name}/assets/template.md`**:
- Estrutura completa do documento com comentários `<!-- INTERVIEW GUIDANCE: -->` por seção
- Cada bloco de guidance contém: conteúdo padrão, o que perguntar, perguntas de sondagem, o que é customizável e o que é fixo
- Preâmbulo de overlay e preâmbulo de override (blocos separados, claramente rotulados)
- Rodapé com placeholders de projeto/data/modo
- Os comentários INTERVIEW GUIDANCE são removidos do documento final produzido

---

## Passo 5: Confirmar que os arquivos estão completos

Antes de terminar, verifique:
- [ ] Todos os arquivos obrigatórios existem nos caminhos corretos
- [ ] Nome da pasta = campo `name:` do frontmatter (exatamente, caractere por caractere)
- [ ] `description:` contém frases de gatilho: o que um usuário realmente digitaria para invocar a skill
- [ ] Todas as seções específicas do tier estão presentes, na ordem correta
- [ ] Para atoms: `defaults.md` existe e tem seções numeradas com § e conteúdo real
- [ ] Para refiners: `template.md` existe, com comentários Interview Guidance em toda seção
- [ ] Para molecules de planejamento: toda fase tem o padrão de portão de confirmação em três partes
- [ ] Nenhuma seção contém texto de placeholder ("TBD", "TODO", "adicione conteúdo aqui")

Relate o que foi criado e onde. Não rode validação, sincronização nem deploy: esses são passos separados.
