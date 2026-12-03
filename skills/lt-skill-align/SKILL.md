---
name: lt-skill-align
description: "Audita e corrige toda a documentação do Lattice (README, docs/, docs/lattice/PROJECT.md, templates de issue do GitHub e CLAUDE.md) para ficar alinhada ao inventário atual de skills. A deriva de documentação é a maior fonte de confusão: uma skill existe no código mas não nos docs, ou uma skill renomeada deixa referência velha. Use depois de qualquer mudança em skills/ na oficina (clients/alia-flow-lab/skills/), com o weaver coordenando."
trigger: "alinhe os docs, audite a documentação, atualize a documentação, skill align, confira se os docs estão em dia, audite o inventário de skills, garanta que os docs estão alinhados, os docs estão atualizados, o que precisa atualizar"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Lattice Sync

## Na Alia

- **Passo:** entra no fechamento (passo 5 do protocolo de `engine/orchestration.md`, antes do Quality Gate) de toda Task que criou, renomeou ou removeu skills da oficina. Quem usa: o Specialist `alia-flow-lab-weaver`; a Alia coordena e delega.
- **Quando usar a da casa em vez desta:** `alinhamento` (skill da casa) alinha a interface visual, não documentação de skills. Esta skill (`lt-skill-align`) é só para o inventário de skills `lt-*` contra os documentos que o listam. Para doc de entrega e fonte curada de Client, valem as 4 leis de `engine/governance/client-truth.md`.
- **Onde grava:** edita no lugar os documentos listados abaixo (que na oficina ficam em `clients/alia-flow-lab/`). Nunca versionar nada em git fora do que a lei da vitrine permite (`engine/governance/public-surface.md`). Subpastas de `clients/<id>/squad/knowledge/lattice/` seguem a lista de subpastas conhecidas mais abaixo.

---

**Responsabilidade central:** Manter todo documento voltado ao público em sincronia com o inventário real de skills. O diretório de skills é a fonte da verdade: todos os documentos derivam dele.

**Entrada:** Nenhuma obrigatória. Lê o estado vivo de `skills/` e de todos os documentos a cada execução. Opcionalmente: o nome de uma skill ou um tier específico para focar a auditoria.

**Saída:**
- Um relatório de achados listando cada lacuna como `[GAP]`, `[STALE]` ou `[WRONG]`, com arquivo e descrição
- Todas as lacunas encontradas corrigidas no lugar em: `README.md`, `docs/lattice/how-it-works.md`, `docs/lattice/configuration.md`, `docs/lattice/practical-guide.md`, `docs/lattice/PROJECT.md`, `CLAUDE.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`
- Uma confirmação final limpa: "No gaps found" ou a lista do que foi alterado

**Como verificar que esta skill cumpriu o papel:**
```bash
grep -rn "requirements atom\|framework:requirements\b" \
  docs/ README.md docs/lattice/PROJECT.md CLAUDE.md .github/ skills/ \
  --include="*.md" --include="*.yml"
```
Qualquer resultado deste grep significa que a sincronização está incompleta. Uma execução limpa não retorna nada.

Verifique também: toda skill em `skills/` aparece no dropdown do bug_report.yml e nas tabelas de inventário do how-it-works.md.

## Quando rodar

- Depois de criar qualquer atom, molecule ou refiner novo
- Depois de renomear ou remover uma skill
- Depois de mudar a chave de configuração, as relações consumed-by ou o caminho de saída de uma skill
- Quando um usuário suspeita que os docs estão desatualizados

## Fase 1: Montar o inventário vivo

Leia a árvore do diretório de skills. **STOP: NÃO presuma que você já conhece o inventário**: leia sempre dos arquivos.

```bash
find skills/ -name "SKILL.md" | sort
```

Para cada SKILL.md encontrado, extraia:
- campo `name:` (frontmatter)
- `tier:` inferido do caminho (`atoms/`, `molecules/`, `refiners/`)
- Chave de configuração: grep por `paths\.\w+` no arquivo
- Consome: grep por referências `framework:` (somente molecules)
- Produz: grep pelo caminho `clients/<id>/squad/knowledge/lattice/standards/` (somente refiners)
- Subpasta de saída: grep pelos caminhos `clients/<id>/squad/knowledge/lattice/\w+/` (somente molecules)

Monte um inventário estruturado:
```
atoms:    [name, config_key, has_refiner, has_defaults_md]
molecules: [name, composes[], output_subfolder]
refiners:  [name, config_key, produces_path, consumed_by_atom]
```

Leia `references/audit-checklist.md` para as regras completas de auditoria por documento antes de começar a Fase 2.

---

## Fase 2: Auditar cada documento

Percorra todos os documentos nesta ordem. Para cada um, aplique as verificações de `references/audit-checklist.md`. **STOP: um documento com zero achados não recebe entrada no relatório**: não imprima título nem linha de "sem lacunas" para ele. Registre cada achado como:

```
[GAP]    file:line: descrição do que está ausente ou errado
[STALE]  file:line: descrição do que se refere a algo que não existe mais
[WRONG]  file:line: descrição de uma relação (consumed-by, produces) que está incorreta
```

Documentos a auditar:
1. `docs/lattice/how-it-works.md`
2. `docs/lattice/configuration.md`
3. `docs/lattice/practical-guide.md`
4. `README.md`
5. `docs/lattice/PROJECT.md`: Skill Conventions, a lista de Known subfolders e as contagens de Repository Structure vivem todas aqui
6. `.github/ISSUE_TEMPLATE/bug_report.yml`
7. `.github/ISSUE_TEMPLATE/skill_request.yml` *(genérico: só verifique se houver exemplos específicos de skill)*
8. `.github/ISSUE_TEMPLATE/documentation.yml` *(genérico: só verifique se nomes de skill aparecerem)*
9. `knowledge-base/requirement-forge-requirements.md` *(se existir: verifique se bate com os nomes atuais das skills)*

Apresente um relatório consolidado de achados antes de fazer qualquer mudança:

```
## Lattice Sync: Findings

### docs/lattice/how-it-works.md
[GAP] Atoms table missing: requirement-quality
[STALE] Refiners in Depth: requirement-forge-refiner consumed-by says "molecule" but should say "requirement-quality atom"

### .github/ISSUE_TEMPLATE/bug_report.yml
[GAP] Skill dropdown missing: requirement-quality (atom)

Total: N gaps, M stale references, P wrong relationships
```

Pergunte: *"Pronto para aplicar todas as correções? Ou há achados que você quer pular?"*

---

## Fase 3: Corrigir

Aplique toda correção combinada. Para cada documento, faça todas as mudanças numa única passada de edição. **STOP: não faça várias passadas sobre o mesmo arquivo.**

Depois de aplicar todas as correções, rode um grep final de verificação para confirmar que não restam referências antigas:

```bash
# Check for stale atom names or wrong consumed-by text
grep -rn "<old-name>\|consumed.*molecule\|consumed.*wrong" \
  docs/ README.md docs/lattice/PROJECT.md CLAUDE.md .github/ --include="*.md" --include="*.yml"
```

Se o grep retornar resultados, corrija-os antes de declarar concluído.

---

## Fase 4: Deploy (opcional)

Se o usuário quiser enviar as skills atualizadas para o diretório de skills da ferramenta de IA dele:

```bash
./tools/install.sh /path/to/your/skills/folder
```

Pergunte ao usuário o caminho de destino se não foi informado. Padrão para Claude Code: `~/.claude/skills/`.

Na Alia, a propagação para o produto e para esta instância segue o pipeline do motor (`scripts/update-engine.ps1`, com backup automático); não copie à mão.

---

## Relações-chave a verificar sempre

A relação mais sujeita a erro na documentação do Lattice é a cadeia refiner → atom → molecule. Os documentos frequentemente derivam para dizer que um refiner é "consumido pela molecule" quando na verdade é consumido por um atom que a molecule compõe.

Para cada refiner no inventário vivo, derive a relação correta dinamicamente:
1. Leia o SKILL.md do refiner e ache qual atom ele diz que o consome (procure "consumed by" ou "reads this document")
2. Leia a Config Resolution desse atom e confirme que ele lê o mesmo `paths.{key}`
3. Leia a molecule que compõe esse atom e confirme que a cadeia está completa
4. Se algum documento disser que o refiner é consumido diretamente pela molecule (e não pelo atom), sinalize `[WRONG]`

Exceção: o `lt-review-refiner` é consumido diretamente pela molecule `lt-review`: ele configura o fluxo da molecule, não um atom. Esta é a única consumição direta por molecule correta no framework atual.

---

## Subpastas conhecidas de `clients/<id>/squad/knowledge/lattice/`

Toda molecule que grava documentos vivos deve usar uma subpasta nomeada. Se uma molecule nova for encontrada gravando em `clients/<id>/squad/knowledge/lattice/` e sua subpasta não estiver nesta lista, sinalize para adição ao `docs/lattice/PROJECT.md`:

- `standards/`: saídas dos refiners
- `context/`: documentos-âncora de feature (atom context-anchoring)
- `learnings/`: aprendizados operacionais (atom learning-harvest)
- `reviews/`: registro de revisões
- `insights/`: saída do architecture-compass
- `requirements/`: specs de épico/feature (requirement-forge)

---

## Como é o resultado bom

A sincronização está completa quando:
- Toda skill em `skills/` aparece nas tabelas de inventário do `docs/lattice/how-it-works.md`
- Todo refiner tem uma entrada correta na tabela de paths do `docs/lattice/configuration.md`, com o atom consumidor certo
- Toda molecule aparece no dropdown de skills do `bug_report.yml`
- Todo atom aparece no dropdown de skills do `bug_report.yml`
- Todo refiner aparece no dropdown de skills do `bug_report.yml`
- A lista de subpastas conhecidas do `docs/lattice/PROJECT.md` cobre todo diretório de saída de `clients/<id>/squad/knowledge/lattice/`
- Nenhum documento contém o nome de uma skill que não existe mais em `source/`
- As descrições de pipeline no `README.md` e no `docs/lattice/how-it-works.md` usam os nomes atuais das molecules, na ordem certa
- Toda molecule que mantém fixa a sua própria lista de refiners (a tabela de mapa do `lt-refiners-update`, a lista de prioridade do Passo 3 do `lt-lattice-init`) tem uma entrada por refiner vivo em `source/refiners/`: nenhum faltando, nenhum velho

Veja `references/audit-checklist.md` para as regras exaustivas por documento.
