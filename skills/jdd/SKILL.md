---
name: jdd
description: "JDD, Journey-Driven Design: audita e desenha o produto pela jornada do usuário, tela a tela. Lê o código (React, HTML com JS puro) e só ACUSA o que o código prova (botão sem ação, função vazia, escolha repetida, tela órfã, voltar que perde o que a pessoa tinha, clique só de mouse, erro engolido na tela); o resto vai para A CONFERIR, e cada achado vira teste de jornada que falha no app. Use antes de desenhar fluxo ou tela, antes de mexer numa tela que existe, e sempre que alguém duvidar se o produto faz sentido para quem usa, mesmo sem dizer \"jornada\": \"JDD\", \"botão que não faz nada\", \"isso faz sentido pro usuário?\", \"falta coesão\", \"beco sem saída\", \"tela órfã\", \"fluxo do usuário\", \"journey map\", \"onboarding confuso\". Não serve para estética da página (paleta, fonte, hero)."
trigger: "JDD, journey-driven, jornada do usuário, journey map, fluxo do usuário, coesão entre telas, beco sem saída, tela órfã, botão que não faz nada, mexer numa tela, onboarding"
provenance: "Fonte única da skill JDD, 2026-12-07 (6.0; ex jornada-primeiro). Método: JTBD (Ulwick), OOUX (Prater), UI stack (Hurff), service blueprint (NN/g), pico-fim (Kahneman). Medida: evals com gabarito (Anthropic); zero acusação falsa (axe-core)."
---

# JDD, Journey-Driven Design (design guiado pela jornada)

> A tela é consequência da jornada. Mexer numa tela sem saber de onde a pessoa vem e para onde vai entrega uma tela bonita num produto sem sentido.

Troca opinião por evidência: cada achado sai do código por script e é provado por teste que falha no app. Acusação falsa custa mais que defeito perdido.

## Escolha o modo

| Pedido | Modo | Leia antes |
|---|---|---|
| Produto, fluxo ou tela NOVA | DESENHAR | `referencias/metodo.md` |
| Mexer numa tela que existe | MEXER | só esta página |
| "Audita", "faz sentido?", "falta coesão" | AUDITAR | `referencias/regras.md` |

Decida o modo pela tabela; na dúvida, AUDITAR.
DESENHAR, MEXER e AUDITAR entregam MELHORIAS (`referencias/melhorias.md`) e revisam a TEIA (vãos, `metodo.md`).

## Duas entregas

- **CONSULTIVO (padrão).** Indica a mudança, gera o blueprint (`modelos/JORNADA.md`) e o plano
  (achados com correção em uma frase, ordenados). Não muda o código.
- **COORDENAR (só se pedido: "coordena", "aplica").** Faz o CONSULTIVO, delega
  cada mudança ao Specialist do Client, roda o teste de jornada antes e depois, passa no portão e
  entrega o REPORT (`modelos/report.md`): arquivo, mudança, prova.

## Sessão principal (tem Bash)

1. **Auditoria.** `python scripts/auditar.py <src>`
   ACUSA (com arquivo:linha): SEM AÇÃO, VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE.
   A CONFERIR (inclui o caminho infeliz, R18; use `--json`): o que o código não decide. Não é acusação.
   Exit 3 (nada lido: app nativo, canvas): inventário à mão (`modelos/relatorio.md`).
2. **Mapa** (app React, fluxo grande). `python scripts/mapa_telas.py <src> --foco <palavras do fluxo>`
   Exit 4 (MAPA SUSPEITO): use como índice de telas.
   Cadeia de um controle até o efeito: `python scripts/controles.py <src> --tracar "<id ou texto>"`.
3. **Delegue** com `modelos/brief-especialista.md`, colando as saídas. Teto: 8 chamadas.
   Especialista sem Bash nunca roda script.
4. **Teste de jornada** para cada achado: `provas/<tela>-<caso>.js`, devolve `FALHOU: <o que a
   pessoa vê>` enquanto o defeito existe (receita em `referencias/escada-e-contrato.md`).
   Item de A CONFERIR vira achado só se o teste falhar.
5. **Portão.** `python scripts/checar_jornada.py <relatorio.md> --codigo <src>`
   Confere o formato e RODA cada teste no app: tem que falhar. Reprovou: corrija uma vez.
6. **Entregue** até 5 achados priorizados, cada um com correção em uma frase.
   - CONSULTIVO: termina aqui, com o relatório e o blueprint.
   - COORDENAR: delegue cada correção (brief com arquivo e teste), rode os testes (agora
     PASSOU) e o `auditar.py` (nenhuma acusação nova) e entregue o REPORT. O que não passou é pendente.

Sem especialista: faça os passos 3 a 5 você.

## Especialista (pode não ter Bash nem navegador)

Você INTERPRETA o pacote; não varre o código.

1. Leia a auditoria e o mapa do brief. Sem eles: peça à sessão principal e pare.
2. Leia `referencias/regras.md` e só os arquivos que as acusações citam.
3. Rode cada tela do fluxo contra as 18 regras e as 3 perguntas: onde estou, o que faço aqui,
   como sigo. Em toda etapa, audite o caminho infeliz (R18). Defeito de controle: pergunte primeiro se ele devia existir, depois se devia agir.
4. Escreva o relatório no formato `modelos/relatorio.md` e o texto de cada teste de jornada.
5. Na 5ª das 8 chamadas, pare de ler e escreva.

## Modo MEXER (antes de mudar uma tela)

1. Rode o mapa com `--foco <nome da tela>`: quem leva até ela e para onde ela leva.
2. A mudança quebra uma entrada ou saída? Muda um objeto que aparece em outra tela (R05)? Remove
   um estado? Repete uma escolha que outra tela já faz (R16)?
3. Mude. Rode o `auditar.py` de novo e compare: nenhuma acusação nova.

## Modo DESENHAR (antes de existir tela)

Preencha `modelos/JORNADA.md` (exemplo: `modelos/JORNADA.exemplo.md`) na ordem de `referencias/metodo.md`. Portão: `python scripts/checar_blueprint.py JORNADA.md` (exit 0) antes de qualquer design ou código.

## Nota e prioridade

`python scripts/medir.py` mede a bateria (meta 90%, máx. 1 falso por app); mudou script, rode também
`python testes/test_skill.py` e um app real com gabarito conferido à mão (`medir.py --extra <gabarito>`): a bateria de casa sozinha não prova. Prioridade, nota e o guia de melhorias: `referencias/melhorias.md`.

## Pronto quando

- `checar_jornada.py` aprova o relatório (exit 0): cada teste roda e falha no app; Melhorias preenchida.
- Achados com correção em uma frase, ordenados; o incerto em A conferir.
- COORDENAR: REPORT com cada mudança provada (teste PASSOU), e o pendente.

## Arquivos

- `scripts/` auditar, controles, mapa_telas, rodar_no_navegador, checar_jornada, medir, checar_skill
- `referencias/` regras (18), escada-e-contrato, metodo
- `modelos/` relatório, report, brief, JORNADA.md
- `testes/` bateria com gabarito e mutantes
