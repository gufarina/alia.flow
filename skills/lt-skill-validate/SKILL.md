---
name: lt-skill-validate
description: "Valida qualquer SKILL.md do Lattice contra todas as convenções de tier (atoms, molecules e refiners). Pega erros estruturais, referências cruzadas quebradas e violações de convenção antes de chegarem ao repositório. Use logo depois de escrever ou modificar uma skill da oficina (clients/alia-flow-lab/skills/), com o weaver coordenando, e antes do Quality Gate."
trigger: "valide esta skill, confira esta skill, isto segue as convenções, revise este arquivo de skill, confira meu SKILL.md, skill validate"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Skill Validator

## Na Alia

- **Passo:** entra na verificação (passo 4 do protocolo de `engine/orchestration.md`), como último filtro estrutural antes do Quality Gate (`engine/quality-gate.md`) de uma Task que mexeu em skills da oficina. Quem usa: o Specialist `alia-flow-lab-weaver`; a Alia só coordena e delega.
- **Quando usar a da casa em vez desta:** `validate-artifact` confere artefato de entrega (existe em disco, resolve, tem a forma contratada). Esta skill (`lt-skill-validate`) confere só convenções estruturais de SKILL.md `lt-*`. Para achar lacunas de comportamento use `lt-skill-review`.
- **Onde grava:** o relatório vai na resposta ao coordenador; no modo de correção, edita direto o arquivo da skill. Não grava em `clients/<id>/squad/knowledge/lattice/`.

---

**Responsabilidade central:** Verificar que um SKILL.md está estruturalmente correto, segue todas as convenções de tier do Lattice e compõe corretamente com o restante do framework.

**Entrada:** Um ou mais de:
- Um caminho de arquivo: `source/atoms/clean-code/SKILL.md`
- O nome de uma skill: `lt-clean-code` (resolve para o caminho correto automaticamente)
- Um tier: `atoms` (valida todas as skills daquele tier)
- Sem argumento: valida todas as skills dos três tiers (a contagem é derivada de `source/` em tempo de execução, nunca fixa)

**Saída:** Um relatório de achados por skill:
```
## Skill Validator: {skill-name}
Tier: {atom | molecule | refiner}

### Structural          PASS / FAIL: achados específicos
### Tier conventions    PASS / FAIL: achados específicos
### Cross-references    PASS / FAIL: achados específicos
### Three-angle review  PASS / WARN / FAIL por lente

Result: PASS | FAIL (N errors, M warnings)
```

**Como verificar que esta skill cumpriu o papel:**
- Todo achado referencia um arquivo e uma seção específicos (nada de "conteúdo ausente" vago: diz exatamente o que falta e onde)
- Achados FAIL têm uma correção acionável, não só a descrição do problema
- O relatório distingue erros (devem ser corrigidos) de avisos (julgamento)
- Depois de aplicado o "modo de correção", reexecutar o validador retorna PASS

## Passo 1: Carregar as convenções

Leia o `docs/lattice/PROJECT.md`, na seção Skill Conventions. Esta é a fonte da verdade. **STOP: não confie na memória.**

Leia `references/convention-rules.md` para a checklist detalhada por tier.

## Passo 2: Rodar as verificações estruturais (todos os tiers)

Para todo SKILL.md sendo validado:

```
[ ] Frontmatter: campo name presente, minúsculas com hífen
[ ] Frontmatter: campo description presente e não vazio
[ ] Frontmatter: description contém frases de gatilho (o que o usuário digitaria)
[ ] O nome da pasta bate exatamente com o campo name
[ ] Sem conteúdo de atom inline em molecules (sem duplicar o que framework:{atom} já fornece)
```

## Passo 3: Rodar as verificações específicas do tier

Leia `references/convention-rules.md` para a checklist completa por tier. Aplique a seção relevante conforme o tier (determinado pelo caminho do arquivo: atoms/, molecules/, refiners/).

## Passo 4: Rodar as verificações de referência cruzada

Para toda referência `framework:{atom-name}` numa molecule:
```bash
ls source/atoms/{atom-name}/SKILL.md 2>/dev/null || echo "BROKEN REF: framework:{atom-name}"
```

Para toda chave de configuração `paths.{key}` referenciada num refiner ou atom:
- Verifique se ela aparece na tabela de paths do `docs/lattice/configuration.md`

Para toda linha `<!-- include: {name} -->`:
```bash
ls source/shared/{name}.md 2>/dev/null || echo "BROKEN INCLUDE: {name}"
```

Para todo caminho `clients/<id>/squad/knowledge/lattice/{subfolder}/` referenciado numa molecule:
- Verifique se essa subpasta está na lista de subpastas conhecidas do `docs/lattice/PROJECT.md`

## Passo 5: Revisão estrutural em três ângulos

Estas três lentes são fixas: correspondem aos três tipos de interessados que dependem do bom funcionamento das skills do Lattice. Esta é uma revisão estrutural (a skill segue as convenções?), não uma revisão comportamental (funciona na prática?): para esta última use a `lt-skill-review`.

Cada lente faz uma pergunta diferente:

**Lente do Product Owner:** "Isto vai produzir a saída certa para seus usuários?"
- Se for uma molecule: a estrutura do documento de saída (do modelo no SKILL.md) dá a um PO um quadro claro do que foi produzido?
- Se for um atom: as verificações de qualidade estão ancoradas numa necessidade real do usuário, e não só na forma técnica?
- Se for um refiner: o documento de padrões produzido resolve o problema de configuração que o usuário tem?

**Lente do Analista de Negócios / Praticante:** "As regras estão completas e são verificáveis?"
- As checklists são específicas o bastante para ter passa/falha claro em cada item?
- Os anti-padrões são nomeados com uma correção, e não só com um sintoma?
- Os sinais de ambiguidade são genuinamente ambíguos, ou são apenas lacunas nas regras?
- Para molecules: todos os cenários práticos estão tratados (início do zero, material existente, sessão interrompida, pedido de item único)?

**Lente do Tech Lead:** "Isto compõe corretamente com o restante do framework?"
- As referências de atom (`framework:{name}`) resolvem para skills reais?
- As chaves de configuração seguem snake_case e batem com o que está no configuration.md?
- A molecule grava numa subpasta nomeada de `clients/<id>/squad/knowledge/lattice/` (nunca na raiz)?
- Para molecules de planejamento: a verificação de retomada de sessão está presente no Passo 1?
- Para molecules generativas: não há portões de confirmação?

## Passo 6: Relatório

**STOP: uma categoria que passa recebe apenas a palavra `PASS`**: sem comentário repetido; texto de achados só em FAIL/WARN. Formate os achados assim:

```
## Skill Validator: {skill-name}
Tier: {atom | molecule | refiner}

### Structural
PASS

### Tier conventions
FAIL: [Atom] Self-Validation Checklist missing STOP language on check 3
FAIL: [Molecule] Planning molecule Step 2 has no confirmation gate

### Cross-references
PASS

### Three-angle review
[PO]   PASS
[BA]   WARN: no guidance for interrupted session (resume behavior)
[Tech] FAIL: clients/<id>/squad/knowledge/lattice/myoutput/ not in known subfolders list

---
Result: FAIL (2 errors, 1 warning)
```

Distinga erros (devem ser corrigidos) de avisos (considerar).

## Passo 7: Modo de correção (opcional)

Se o usuário disser "corrija" ou "aplique as correções": aplique todos os achados de nível erro diretamente nos arquivos. Reexecute a validação depois das correções. **STOP: não corrija avisos sem perguntar quais aplicar.**
