# Auditoria de jornada: <produto> / <fluxo>

Data: AAAA-MM-DD · versão do app: x.y.z
Código: <pasta do app, a mesma do --codigo>

## Inventário
| tela | chega de | vai para | ação principal |
|---|---|---|---|
| NomeDaTela | INICIAL ou tela de origem | tela de destino ou ←voltar | o verbo principal |

Telas com o nome do mapa (ou do `auditar.py`). App sem tela web (nativo, canvas): o nome como está no
código, com `arquivo:linha` entre parênteses.

## Achados
No máximo 5, do mais grave ao mais leve. Mesma causa em várias telas = 1 achado. Só entra aqui o que
o `auditar.py` ACUSA ou o que um teste de jornada provou; o resto fica em A conferir.

| # | tela | classe | gravidade | onde | teste | correção |
|---|---|---|---|---|---|---|
| 1 | NomeDaTela | REPETIDA | atrapalha | js/motion.js:4 | provas/escolha-repetida.js | uma frase do que mudar |

- classe: a do `auditar.py` (SEM AÇÃO, VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE, CONTEXTO PRESO...)
  ou uma regra de `referencias/regras.md` (R01 a R17).
- onde: o `arquivo:linha` do defeito, relativo ao `--codigo`.
- teste: o teste de jornada (.js, caminho relativo a este relatório) que faz o caminho da pessoa e
  devolve `FALHOU: <o que ela vê>` enquanto o defeito existe e `PASSOU` depois do conserto.
  Receita em `referencias/escada-e-contrato.md`.

## Melhorias
Não são defeitos (guia: `referencias/melhorias.md`). Tipos: atalho, objeto, bastidor, pico, fim, passagem.
Sem melhoria: `nenhuma: <motivo de 20+ letras>`.

| # | tipo | ganho | custo | onde mexe |
|---|---|---|---|---|

## A conferir
- <suspeita>: o que observar para decidir (ou: nenhum)

## Backlog
Achados além dos 5, mesmo formato (opcional).
