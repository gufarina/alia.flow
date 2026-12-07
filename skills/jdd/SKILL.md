---
name: jdd
description: "JDD, Journey-Driven Design: faz o agente pensar e auditar o produto pela jornada do usuário, tela a tela. Lê o código (React, HTML com JS puro) e, como o axe-core, só ACUSA o que tem certeza: botão que não faz nada, função vazia, escolha pedida em dois lugares, tela órfã, voltar que apaga o que a pessoa tinha, clique só de mouse. O resto vai para A CONFERIR. Cada achado é provado por um teste de jornada que falha no app enquanto o defeito existe. Dois modos: CONSULTIVO (padrão: indica a mudança, gera o blueprint e o plano) e COORDENAR (quando pedido: coordena as mudanças e entrega o REPORT). Use antes de desenhar fluxo ou tela, antes de mexer numa tela, e para auditar coesão. Gatilhos: \"JDD\", \"journey-driven\", \"botão que não faz nada\", \"seletor repetido\", \"pensa na jornada\", \"jornada do usuário\", \"journey map\", \"isso faz sentido pro usuário?\", \"as telas não conversam\", \"falta coesão\", \"UX driven\", \"fluxo do usuário\", \"onde o usuário cai depois?\", \"auditoria de fluxo\", \"beco sem saída\", \"tela órfã\", \"onboarding\"."
trigger: "JDD, journey-driven, jornada do usuário, journey map, fluxo do usuário, coesão entre telas, UX driven, auditoria de fluxo, beco sem saída, tela órfã, mexer numa tela, onboarding"
provenance: "Alia Flow, 2026-12-07 (4.1; ex jornada-primeiro). Método: JTBD (Ulwick), OOUX (Prater), UI stack (Hurff), service blueprint (NN/g), pico-fim (Kahneman). Medida: evals com gabarito (Anthropic); zero acusação falsa (axe-core)."
---

# JDD, Journey-Driven Design (design guiado pela jornada)

> A tela é consequência da jornada. Mexer numa tela sem saber de onde a pessoa vem e para onde
> vai entrega uma tela bonita num produto sem sentido.

Troca opinião por evidência: cada achado sai do código por script e é provado por um teste que
falha no app. Acusação falsa custa mais que defeito perdido.

## Escolha o modo

| Pedido | Modo | Leia antes |
|---|---|---|
| Produto, fluxo ou tela NOVA | DESENHAR | `referencias/metodo.md` |
| Mexer numa tela que existe | MEXER | só esta página |
| "Audita", "faz sentido?", "falta coesão" | AUDITAR | `referencias/regras.md` |

Não pergunte qual modo: decida pela tabela. Na dúvida, AUDITAR só o fluxo da tela.

## Duas entregas

- **CONSULTIVO (padrão).** Indica a mudança, gera o blueprint da jornada (`modelos/JORNADA.md`) e o
  plano (achados com correção em uma frase, ordenados). Mudar o código ou não, não é trabalho dela.
- **COORDENAR (só quando pedido: "coordena", "aplica", "ponta a ponta").** Faz o CONSULTIVO e
  segue: delega cada mudança ao Specialist do Client, roda o teste de jornada antes e depois no
  app, passa no portão e entrega o REPORT (`modelos/report.md`): arquivo, mudança, prova.

Em COORDENAR a regra de só acusar o certo continua: item de A CONFERIR só vira mudança se o teste
de jornada falhar. Sem pedido de coordenar, é CONSULTIVO.

## Sessão principal (tem Bash)

1. **Auditoria.** `python scripts/auditar.py <src>`
   ACUSA: SEM AÇÃO, VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE, cada um com arquivo:linha.
   A CONFERIR: o que o código sozinho não decide (CONTEXTO PRESO...). Não é acusação.
   Exit 3 (nada lido: app nativo, canvas): inventário à mão (modelos/relatorio.md).
2. **Mapa** (app React, fluxo grande). `python scripts/mapa_telas.py <src> --foco <palavras do fluxo>`
   Exit 4 (MAPA SUSPEITO): use como índice de telas.
   Cadeia de um controle até o efeito: `python scripts/controles.py <src> --tracar "<id ou texto>"`.
3. **Delegue** a análise com `modelos/brief-especialista.md`, colando as saídas. Teto: 8 chamadas.
   Especialista com Bash pode rodar os scripts ele mesmo; sem Bash, nunca peça que rode.
4. **Teste de jornada** para cada achado: `provas/<tela>-<caso>.js`, devolve `FALHOU: <o que a
   pessoa vê>` enquanto o defeito existe (receita em `referencias/escada-e-contrato.md`).
   Item de A CONFERIR vira achado só se o teste falhar.
5. **Portão.** `python scripts/checar_jornada.py <relatorio.md> --codigo <src>`
   Confere o formato e RODA cada teste no app: tem que falhar. Reprovou: corrija uma vez.
6. **Entregue** os até 5 achados priorizados, cada um com correção em uma frase.
   - CONSULTIVO: termina aqui, com o relatório e o blueprint.
   - COORDENAR: delegue cada correção (brief com arquivo e teste), rode os mesmos testes (agora
     PASSOU) e o `auditar.py` de novo (nenhuma acusação nova), e entregue o REPORT. O que não
     passou vai como pendente, nunca como feito.

Sem especialista: faça os passos 3 a 5 você mesmo, com o mesmo teto.

## Especialista (pode não ter Bash nem navegador)

Você INTERPRETA o pacote; não varre o código.

1. Leia a auditoria e o mapa que vieram no brief. Sem eles: peça à sessão principal e pare;
   não comece a ler arquivo por arquivo.
2. Leia `referencias/regras.md` e só os arquivos que as acusações citam.
3. Rode cada tela do fluxo contra as 17 regras e as 3 perguntas: onde estou, o que faço aqui,
   como sigo. Defeito de controle: pergunte primeiro se ele devia existir, depois se devia agir.
4. Escreva o relatório no formato `modelos/relatorio.md` e o texto de cada teste de jornada.
5. Ao chegar a 5 das 8 chamadas, pare de ler e escreva com o que tem.

## Modo MEXER (antes de mudar uma tela)

1. Rode o mapa com `--foco <nome da tela>`: veja quem leva até ela e para onde ela leva.
2. A mudança quebra alguma entrada ou saída? Muda o nome ou a cara de um objeto que aparece em
   outra tela (R05)? Remove um estado? Pede de novo uma escolha que outra tela já faz (R16)?
3. Mude. Rode o `auditar.py` de novo e compare: nenhuma acusação nova.

## Modo DESENHAR (antes de existir tela)

Preencha `modelos/JORNADA.md` na ordem de `referencias/metodo.md` (trabalho, objetos, papéis,
jornada, telas, bastidor) antes de qualquer design ou código.

## A nota da skill

`python scripts/medir.py` audita a bateria com gabarito (`testes/bateria/`). Meta: 90% dos
defeitos acusados e no máximo 1 falso por app. Mudou um script: rode `medir.py` e
`python testes/test_skill.py` antes de dar por pronto.

## Prioridade dos achados

Gravidade vezes tráfego (fluxo principal primeiro) vezes custo da correção. Mesma causa = 1
achado. Máximo de 5 no topo; o resto vai para Backlog.

## Pronto quando

- `checar_jornada.py` aprova o relatório (exit 0): cada teste de jornada roda e falha no app.
- Achados com correção em uma frase, ordenados; o incerto em A conferir.
- COORDENAR: REPORT com cada mudança provada (teste PASSOU) e o que ficou pendente.

## Arquivos

- `scripts/` auditar, controles, mapa_telas, rodar_no_navegador, checar_jornada, medir, checar_skill
- `referencias/` regras (17), escada-e-contrato (a prova), metodo (DESENHAR)
- `modelos/` relatório, report, brief do especialista, JORNADA.md
- `testes/` bateria com gabarito e mutantes
