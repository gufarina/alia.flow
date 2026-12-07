# REPORT JDD: <produto> / <fluxo>

Data: AAAA-MM-DD · modo: COORDENAR · versão do app: x.y.z
Código: <pasta do app>
Relatório de origem: <caminho do relatório que passou no checar_jornada.py>

## Feito
Uma linha por mudança. Só entra aqui o que o teste de jornada provou (FALHOU antes, PASSOU depois).

| # | arquivo | mudança | prova |
|---|---|---|---|
| 1 | src/lista-view.tsx:42 | botão Arquivar passou a chamar arquivar() | provas/lista-arquivar.js: FALHOU antes, PASSOU depois |

## Melhorias entregues e propostas
Mesmo formato do relatório (`| # | tipo | ganho | custo | onde mexe |`), com a coluna final "feito ou proposta".

## Pendente
O que não passou, não foi mudado ou ficou em A conferir (com o motivo). Nunca vai para Feito.
- <item>: <motivo>


## Conferência final
- `auditar.py` depois das mudanças: <nenhuma acusação nova | lista>
- `checar_jornada.py`: <exit e data>
- Quem mudou: <Specialist que aplicou cada mudança>
