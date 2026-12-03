---
name: lt-skill-tighten
description: "Audita o texto de qualquer SKILL.md do Lattice: remove prosa de justificativa, troca linguagem mole por imperativos, adiciona portões STOP nas regras rígidas e corta repetição redundante. Complementa a lt-skill-review (que acha lacunas de comportamento) corrigindo a redação que faz o agente pular ou subestimar instruções na execução. Use depois de escrever ou mudar bastante uma skill da oficina, com o weaver coordenando."
trigger: "enxugue esta skill, limpe a linguagem, deixe isto mais efetivo, reduza o inchaço, aperte o texto, skill tighten"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Skill Tighten

## Na Alia

- **Passo:** entra no passo de verificação (passo 4) de qualquer Task que escreveu ou mudou uma skill em `clients/alia-flow-lab/skills/`, logo depois de `lt-skill-review` e antes de `lt-skill-validate` e do Quality Gate (`engine/quality-gate.md`). Quem usa: o Specialist `alia-flow-lab-weaver`; a Alia só coordena e delega.
- **Onde grava:** edita o próprio arquivo da skill no lugar (e arquivos irmãos em `references/` e `assets/`). Não grava em `clients/<id>/squad/knowledge/lattice/`.
- **Limite:** só frasing. Não remove regra, portão, item de checklist nem lógica de ramificação.

---

**Responsabilidade central:** Corrigir a linguagem que faz agentes pularem ou subestimarem instruções. Não lacunas de comportamento (isso é trabalho da `lt-skill-review`). Apenas redação: prosa de justificativa, linguagem mole, sinais de reforço ausentes, repetição redundante.

**Entrada:** Um ou mais de:
- Um caminho de arquivo: `source/atoms/clean-code/SKILL.md`
- O nome de uma skill: `lt-clean-code` (resolve para o caminho correto automaticamente)
- Um tier: `atoms` (enxuga todas as skills daquele tier)
- Sem argumento: enxuga todas as skills de todos os tiers

**Saída:** Arquivos editados + um relatório por skill:
```
## skill-tighten: {skill-name}
Lines: {before} → {after}
Changes:
1. {o que mudou}: {motivo em uma linha}
2. ...
Result: TIGHTENED ({N} changes) | CLEAN (no changes needed)
```

**Como verificar que esta skill cumpriu o papel:**
- Toda seção cortada tinha zero comandos: apenas justificativa
- Toda frase suavizada era "consider / think about / you may want to / it is recommended"
- Todo STOP: adicionado estava numa regra rígida que antes não tinha sinal de reforço
- Nenhuma regra, portão, item de checklist ou lógica de ramificação foi removida
- Reexecutar depois das edições retorna CLEAN

---

## Passo 1: Ler a skill

Leia o SKILL.md inteiro. Leia também todos os arquivos irmãos: `references/defaults.md`, `references/methodology-detail.md`, `assets/template.md` ou qualquer arquivo referenciado por uma instrução `Read` no corpo da skill. Para cada linha `<!-- include: {name} -->`, leia também `source/shared/{name}.md`: o `tools/install.sh` o coloca naquele ponto.

Não edite ainda: complete a auditoria inteira primeiro.

---

## Passo 2: Aplicar a checklist de enxugamento

Para cada item, varra o arquivo inteiro. Marque toda ocorrência encontrada: não pare na primeira.

### T1: Seções não acionáveis

Seções que explicam por que a skill existe, descrevem o problema ou narram contexto sem emitir um único comando. Corte a seção inteira. Preserve o ponteiro para um arquivo referenciado, se houver.

Padrões que sempre se qualificam:
- Seção intitulada "Core Principle", "Purpose", "Problem", "Background", "Why This Matters", "How It Is Used", "Integration with Other Skills"
- Parágrafo de abertura antes de uma lista numerada que reafirma o que a lista vai fazer
- Parágrafo de fechamento depois de um portão que explica o que aconteceria se o portão fosse pulado

**Passa:** A seção contém pelo menos uma instrução imperativa (do, read, write, verify, check, apply, stop, flag).
**Falha:** A seção contém apenas declarações, justificativa ou comentário de escopo.

### T2: Linguagem mole

Palavras e frases que os agentes tratam como opcionais:

| Padrão | Substituir por |
|---|---|
| `consider X` | `X` (imperativo) ou remover |
| `think about X` | remover |
| `you may want to X` | remover |
| `it is recommended to X` | `X` |
| `should` (como sugestão branda) | `must` ou remover |
| `try to X` | `X` |
| `where possible, X` | `X` ou remover |

**Passa:** A instrução é um verbo imperativo sem qualificador de hesitação.
**Falha:** A instrução contém qualquer um dos padrões acima.

### T3: Portões STOP ausentes

Regras rígidas que não podem ser puladas (portões para avançar ao próximo passo, preâmbulos de checklist, restrições inegociáveis) declaradas como prosa em negrito sem o prefixo `**STOP:**`.

**Passa:** O portão rígido começa com `**STOP:**` como primeiro token da linha ou frase.
**Falha:** O portão rígido é redigido como "Do NOT...", "Never...", "Always verify...", "Must not..." sem o prefixo STOP:.

Adicione o prefixo `**STOP:**`. Não reescreva a instrução em si.

### T4: Repetição redundante

O mesmo ponto dito duas vezes com palavras diferentes. Mantenha a versão mais afiada; corte a outra.

Padrões:
- Título de seção repetido na frase de abertura da seção
- Instrução seguida por uma frase que explica o que a instrução significa
- Frase de justificativa depois de um portão claro ("Without this, X would happen")
- A mesma regra em dois bullets adjacentes

**Passa:** Cada afirmação aparece uma vez, na forma mais afiada.
**Falha:** Duas frases transmitem a mesma instrução ou a mesma restrição.

### T5: Inchaço de coluna em tabela

Colunas cujo conteúdo explica por que um gatilho existe, em vez de ser o gatilho.

Ofensores comuns: colunas intituladas "Why", "Reason", "Rationale", "Because", "Notes" numa tabela cujas outras colunas já codificam a informação acionável.

**Passa:** Toda coluna da tabela é acionável: o agente faz algo com ela.
**Falha:** Uma coluna contém apenas prosa explicativa que o agente lê mas não consegue acionar.

Remova a coluna. Não remova a linha.

### T6: Frases finais de justificativa

Frases anexadas a uma instrução clara que explicam por que a instrução existe. A instrução já é suficiente: a explicação adiciona tokens sem adicionar aderência.

Padrões:
- "Without this, agents will X"
- "This ensures that X"
- "This is because X"
- "X is important because Y"
- Qualquer frase iniciada por "This" que siga um imperativo completo

**Passa:** A instrução termina na ação. Sem explicação ao final.
**Falha:** A instrução é seguida por uma frase que começa com "This", "Without", "Because" ou que reafirma a consequência de não seguir a instrução.

---

## Passo 3: Fazer as edições

Aplique todos os achados. Edições na ordem dos itens da checklist (T1 primeiro, T6 por último): cortes estruturais antes de ajustes de redação.

Regras:
- Corte seções inteiras quando T1 se aplica: não as reformule
- Adicione `**STOP:**` como prefixo: não reescreva a instrução ao redor
- Não remova itens de checklist, lógica de ramificação, portões nem especificações de formato de saída
- Não reestruture seções: apenas cortes e adições pontuais
- Se uma seção T1 contiver um imperativo enterrado, extraia essa linha e descarte o invólucro da seção
- O texto dentro de um include pertence a `source/shared/{name}.md`: edite lá, nunca o coloque inline numa skill só; a mudança chega a todas as skills que fazem o include.

---

## Passo 4: Relatório

Depois de todas as edições:

```
## skill-tighten: {skill-name}
Lines: {before} → {after} ({delta})
Files changed: SKILL.md [, defaults.md, ...]

Changes:
1. [T1] Cut "{section name}": no commands, pure rationale
2. [T3] Added STOP: to "{rule}": was bold prose, now enforced gate
3. [T5] Dropped "Reason" column from {table name}: rationale, not instruction
...

Result: TIGHTENED ({N} changes)
```

Se nenhuma mudança for necessária:
```
Result: CLEAN: no language compliance issues found
```
