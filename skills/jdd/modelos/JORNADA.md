# Jornada: <produto>

Versão: AAAA-MM-DD · fonte do inventário: mapa_telas.py e controles.py (TRAÇADO) e/ou prova rodada (EXECUTADO)
Portão: `python scripts/checar_blueprint.py JORNADA.md` (exit 0 antes de desenhar tela).
Exemplo aprovado: `modelos/JORNADA.exemplo.md`.

## Trabalho
- Frase: Quando <situação>, quero <motivação>, para <resultado>.
- Momento de valor: <o instante em que a pessoa sente o valor> · passos até ele: N

## Objetos
| objeto | nome único | ícone | relações | ações |
|---|---|---|---|---|

## Papéis e passagens
| papel | o que quer | passa para quem, onde |
|---|---|---|

## Jornada
| etapa | quer | sente | telas | risco de desistir |
|---|---|---|---|---|

Pico: <a etapa do melhor momento>
Fim de cada fluxo: <confirmação e próximo passo>

## Inventário
Toda tela com as 6 situações no campo estados (normal, vazio, carregando, pela metade, erro, primeiro uso).

| tela | chega de | vai para | ação principal | estados |
|---|---|---|---|---|

## Regras por tela
Uma linha por tela do inventário. R09: "abre direto" ou "avisa e leva a <tela>" se o item não existe. R13: "confirmar" ou "desfazer" na ação destrutiva, ou "nenhum". R14: o que o voltar devolve (filtro, rolagem, aba) ou "nada a devolver".

| tela | entrada direta (R09) | destrutivo (R13) | voltar (R14) |
|---|---|---|---|

## Bastidor
Uma linha para cada etapa da jornada, com o mesmo nome.

| etapa | a pessoa vê | o sistema faz |
|---|---|---|

## Teia
Produto, negócio e software num grafo só. Nós: tipo (tela, objeto, papel, promessa, regra de negócio, serviço, dado), lado (produto, negócio, software). Fios: leva a, usa, grava, lê, cobra, avisa. Fios de código: `python scripts/mapa_telas.py <src> --teia`. Vão (promessa sem tela, tela sem serviço, dado que ninguém lê, regra sem tela, papel sem passagem, nó sem fio) só passa com o nome do nó em Achados ou Melhorias.

| nó | tipo | lado |
|---|---|---|

| de | fio | para |
|---|---|---|

## Promessas de venda
O que a página de venda promete e a tela que entrega (ou "nenhuma: <motivo>").

| promessa | tela que entrega |
|---|---|

## Melhorias
Não são defeitos. Guia: `referencias/melhorias.md`. Tipos: atalho, objeto, bastidor, pico, fim, passagem.
Sem melhoria, escreva "nenhuma: <motivo de 20+ letras>".

| # | tipo | ganho | custo | onde mexe |
|---|---|---|---|---|

## Achados
| # | tela | regra | gravidade | degrau | evidência | correção |
|---|---|---|---|---|---|---|
(ou: nenhum)

## Não confirmado
- nenhum
