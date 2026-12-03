# Regra de ativacao de skill de terceiro (TASK-1188, plano TASK-1187 E1)

Skill de terceiro (baixada, copiada de outro repo ou escrita fora da casa) so e ATIVADA, ou seja, so entra
em `.claude/skills/`, depois de TODOS os passos abaixo, nesta ordem:

1. **Scan mecanico verde:** `python v2/bin/skill_scan.py <pasta>` sai com exit 0 (binario, Unicode invisivel,
   allowed-tools/permissao, hash). Excecao so por `v2/lib/skill_scan_allow.json` (skill + arquivo + sha256 exato + motivo).
2. **Leitura por modelo barato (haiku)** com a pergunta fixa de `v2/lib/skill_intencao_prompt.md`, uma skill por
   vez, todos os arquivos colados. A resposta tem de ser `SEGURA - motivo`. `PERIGOSA` ou resposta fora do
   formato bloqueia.
3. **Registro no ledger** da skill, do hash agregado do scan e da resposta do modelo, antes de ativar.
4. **Outra mao confirma:** quem ativa nao e quem escreveu ou instalou a skill (decisao de 01/12/2026).

Script de skill roda com usuario restrito, sem rede e sem segredos. Mudou qualquer arquivo da skill
(hash diferente): refazer os passos 1 a 4.

O scan nao tenta adivinhar intencao: isso e do passo 2.
