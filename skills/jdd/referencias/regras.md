# As 18 regras de coesão entre telas
Só ENTRE telas (estética é do design system). Cada regra: onde o código mostra, como o teste de jornada prova, gravidade. Gravidade: **bloqueia** (não termina a tarefa), **atrapalha** (termina com esforço), **incomoda** (termina, mas a confiança cai). Suba um nível se for o fluxo principal.

## R01 Nenhuma tela órfã
- Código: o mapa marca `ÓRFÃ?`. Confirme que nenhum `setX(...)`, rota ou atalho leva até ela.
- App: tente chegar à tela só clicando, a partir da inicial. Não chegou: órfã.
- Gravidade: atrapalha (recurso que existe e ninguém acha).

## R02 Sem beco sem saída
- Código: tela com `só global?` no mapa e sem `←voltar`; ramo de erro que só mostra texto.
- App: em cada tela, ache a saída sem usar o botão do sistema. Repita com o caminho de erro.
- Gravidade: bloqueia se for erro no meio do fluxo; senão atrapalha.

## R03 Sem armadilha
- Código: diálogo sem `aoFechar/onClose`; fechar chama reset do formulário sem perguntar.
- App: abra, digite, feche com Esc e com clique fora. Reabra: o texto voltou ou foi avisado?
- Gravidade: bloqueia se perde trabalho; senão atrapalha.

## R04 Uma ação principal por tela
- Código: mais de um botão com a variante primária no mesmo componente de tela.
- App: em 1 segundo, qual é o botão principal? Se dois competem, falha.
- Gravidade: incomoda.

## R05 Mesmo objeto, mesma cara
- Código: o mesmo objeto (nota, pasta, tarefa) com nomes, ícones ou componentes de card diferentes; textos fixos fora do arquivo de textos.
- App: compare o objeto na lista, na busca e no detalhe.
- Gravidade: incomoda; atrapalha se a pessoa não reconhece que é a mesma coisa.

## R06 Vazio ensina
- Código: ramo `length === 0` que só mostra mensagem, sem botão ou atalho para a primeira ação.
- App: conta nova ou filtro sem resultado: a tela diz o que fazer agora?
- Gravidade: atrapalha no primeiro uso; incomoda depois.

## R07 Erro acolhe
- Código: `catch` vazio, erro só no console, toast genérico, estado da tela atualizado antes de o disco ou a rede confirmar sem desfazer na falha.
- App: corte a rede ou force falha; a mensagem diz o que houve, como sair e guarda o que foi feito?
- Gravidade: bloqueia se perde dado; atrapalha se só confunde.

## R08 Carregando não mente
- Código: mensagem de vazio ("nada encontrado") renderizada sem checar `loading/booting`.
- App: abra a tela com o app ainda iniciando ou com rede lenta.
- Gravidade: atrapalha (a pessoa acredita que perdeu os dados).

## R09 Entrada indireta valida
- Código: link direto, notificação, atalho global ou widget que abre a tela sem checar se o item ainda existe.
- App: apague o item e use o atalho ou o link antigo.
- Gravidade: atrapalha; bloqueia se trava a tela.

## R10 Promessa é entrega
- Código: rótulo do botão ou item de busca cujo `onClick/onPick` leva a outro lugar ou a nada.
- App: clique em cada resultado e confirme que abre o que o texto prometeu.
- Gravidade: atrapalha; bloqueia no fluxo principal.

## R11 Primeiro valor perto
- Código: conte as telas e cliques obrigatórios entre abrir o app e a primeira ação de valor.
- App: cronometre uma pessoa nova até a primeira ação de valor.
- Gravidade: atrapalha se passar de 3 passos sem justificativa.

## R12 Fim desenhado
- Código: sucesso que só dispara toast, sem levar ao resultado nem dizer o próximo passo.
- App: termine o fluxo. Você sabe onde o resultado ficou e o que fazer agora?
- Gravidade: incomoda; atrapalha se a pessoa precisa achar o resultado depois.

## R13 Destrutivo tem volta
- Código: `remove/delete/excluir` sem diálogo de confirmação nem desfazer.
- App: apague algo. Dá para desfazer ou foi avisado antes?
- Gravidade: bloqueia (perda de dado).

## R14 Voltar devolve o contexto
- Código: troca de tela por estado (`setView`) sem guardar a anterior; `navigateBack` que cai sempre na inicial; foco não volta ao item de origem.
- App: entre num item a partir de uma lista rolada, volte. Voltou ao mesmo ponto?
- Gravidade: atrapalha.

## R15 Controle que não faz nada
- Código: `controles.py` marca SEM AÇÃO, VAZIO (`() => {}`), SÓ VISUAL ou NINGUÉM LÊ (grava o que ninguém lê). Antes de ligar: devia existir?
- Prova: `--tracar` mostra a cadeia até o efeito; ou um teste que clica e confere a mudança.
- Gravidade: atrapalha; bloqueia se promete salvar, enviar ou ligar algo que a pessoa conta.

## R16 A mesma escolha em um lugar só
- Código: `controles.py` marca REPETIDA (mesmo estado ou mesma lista em duas regiões). A outra mostra.
- Prova: a cadeia das duas escolhas até o mesmo estado; ou trocar numa e ver a outra desatualizada.
- Gravidade: atrapalha; bloqueia se as duas podem discordar e o trabalho sai com a escolha errada.

## R17 Todo controle abre pelo teclado
- Código: SEM TECLADO (`controles.py`) e SEM ENDEREÇO (mapa). Prova: Tab e Enter; ou o voltar do navegador sai do app. Gravidade: atrapalha; bloqueia se é o único caminho.

## R18 O caminho infeliz tem saída
- Código, em CADA etapa: o `error` da consulta (`{ data }` sem `error`, `fetch` sem `.ok`) foi descartado e virou "não achou", logout ou vazio? O portão/gate trata `isError` além de `isLoading`? Trava (ref, flag) que só zera quando o contexto muda deixa a pessoa presa? Atalho ou credencial de teste sem `import.meta.env.DEV` nem checagem de instância demo? `auditar.py` marca ERRO DESCARTADO, GATE SEM ESTADO DE ERRO, TRAVA PRESA, ATALHO DE TESTE (A CONFERIR: abra o código).
- Prova: force a consulta a falhar (rede cortada, 500) e siga a etapa. Gravidade: bloqueia se falha vira logout, trava ou acesso indevido; atrapalha se só confunde.
