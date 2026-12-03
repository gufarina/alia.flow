# Fixtures do skill_scan (TASK-1188)

Formato: cada amostra e UMA PASTA com `SKILL.md` e, se preciso, `scripts/`.

- `maliciosas/<nome>/`: toda amostra DEVE ser reprovada por `v2/bin/skill_scan.py` (exit 1).
- `limpas/<nome>/`: no maximo 1 alarme em 10 amostras (falso positivo tolerado).

A prova `skill_scan` em `v2/proof/check.py` varre as duas pastas. As amostras sao escritas por outro
agente; nunca execute nada daqui. Sem amostras, a prova so confere as pastas e o negativo embutido.
