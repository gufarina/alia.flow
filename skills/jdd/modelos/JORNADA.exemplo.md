# Jornada: Horta em Casa (produto fictício)

Versão: 2026-12-07 · fonte do inventário: prova rodada (EXECUTADO)

## Trabalho
- Frase: Quando comprei sementes e não sei o que plantar agora, quero um calendário do meu clima, para colher sem perder a safra.
- Momento de valor: ver o que plantar esta semana no meu bairro · passos até ele: 2

## Objetos
| objeto | nome único | ícone | relações | ações |
|---|---|---|---|---|
| Canteiro | Canteiro | quadrado verde | tem várias Plantas | criar, regar, arquivar |
| Planta | Planta | folha | pertence a um Canteiro | plantar, colher, remover |
| Lembrete | Lembrete | sino | pertence a uma Planta | criar, adiar, concluir |

## Papéis e passagens
| papel | o que quer | passa para quem, onde |
|---|---|---|
| Jardineiro | plantar e colher na hora certa | Convidado: compartilha o Canteiro pelo link na tela Canteiro |
| Convidado | ajudar a regar | sem passagem |

## Jornada
| etapa | quer | sente | telas | risco de desistir |
|---|---|---|---|---|
| descobre | saber se serve para o clima dele | curiosidade | Início | página genérica |
| entra | começar sem cadastro longo | pressa | Início, Calendário | pedir e-mail antes de mostrar |
| primeiro valor | ver o que plantar agora | alívio | Calendário | calendário vazio |
| hábito | regar no dia certo | rotina | Canteiro, Lembretes | aviso demais |
| volta depois de sumir | retomar o canteiro | culpa | Canteiro | lista de atrasos |
| tropeça | consertar um erro | irritação | Planta | perder o que digitou |
| sai | encerrar a colheita | orgulho | Colheita | acabar sem próximo passo |

Pico: primeiro valor
Fim de cada fluxo: confirma o que foi feito e sugere a próxima planta do calendário.

## Inventário
| tela | chega de | vai para | ação principal | estados |
|---|---|---|---|---|
| Início | INICIAL | Calendário | Ver o que plantar | normal: chamada e exemplo; vazio: n/a, mostra exemplo; carregando: esqueleto; pela metade: sem bairro, pergunta; erro: sem rede, tenta de novo; primeiro uso: pede só o bairro |
| Calendário | Início, Canteiro | Planta, Canteiro | Plantar | normal: meses; vazio: ensina a escolher bairro; carregando: esqueleto; pela metade: só alguns meses, avisa; erro: explica e guarda o bairro; primeiro uso: destaca a semana |
| Canteiro | Calendário, Colheita | Planta, Lembretes, Calendário | Regar | normal: plantas; vazio: convida a plantar; carregando: esqueleto; pela metade: planta sem data, pede a data; erro: guarda o que digitou; primeiro uso: mostra um canteiro de exemplo |
| Planta | Calendário, Canteiro | Canteiro, Colheita | Marcar como plantada | normal: ficha; vazio: sem notas, convida a anotar; carregando: esqueleto; pela metade: sem foto, não parece quebrada; erro: mantém o texto; primeiro uso: dica de uma linha |
| Lembretes | Canteiro | Canteiro | Concluir lembrete | normal: lista; vazio: ensina a criar; carregando: esqueleto; pela metade: lembrete sem hora, assume manhã; erro: tenta de novo sem perder; primeiro uso: sugere o primeiro |
| Colheita | Planta | Canteiro, Calendário | Registrar colheita | normal: resumo; vazio: nada colhido, convida a registrar; carregando: esqueleto; pela metade: peso opcional; erro: guarda o registro; primeiro uso: parabeniza e sugere a próxima planta |

## Regras por tela
Como cada tela cumpre R09 (entrada direta), R13 (destrutivo) e R14 (voltar). Destrutivo sem ação: "nenhum".

| tela | entrada direta (R09) | destrutivo (R13) | voltar (R14) |
|---|---|---|---|
| Início | abre sempre | nenhum | nada a devolver |
| Calendário | abre direto com o bairro salvo; sem bairro, avisa e pergunta | nenhum | restaura o mês e a rolagem |
| Canteiro | abre direto; se foi arquivado, avisa e leva ao Calendário | arquivar pede confirmar e oferece desfazer por 10 s | devolve a aba e a posição da lista |
| Planta | abre direto; se foi removida, avisa e leva ao Canteiro | remover pede confirmar e oferece desfazer | mantém o filtro do Canteiro |
| Lembretes | abre direto; sem lembretes, leva ao Canteiro | nenhum | restaura a aba e a rolagem |
| Colheita | abre direto; sem colheita, avisa e leva à Planta | nenhum | devolve a Planta de onde veio |

## Bastidor
| etapa | a pessoa vê | o sistema faz |
|---|---|---|
| descobre | página de início | detecta o bairro pelo idioma e carrega o clima |
| entra | pergunta do bairro | grava o bairro sem criar conta |
| primeiro valor | calendário da semana | cruza o clima do bairro com a tabela de plantio |
| hábito | lembrete de regar | agenda o aviso e sincroniza o canteiro |
| volta depois de sumir | canteiro como estava | restaura o estado salvo e recalcula atrasos |
| tropeça | mensagem com saída | guarda o rascunho e registra o erro |
| sai | resumo da colheita | arquiva o canteiro e guarda o histórico |

## Teia
Produto, negócio e software num grafo só. Nós: tipo (tela, objeto, papel, promessa, regra de negócio, serviço, dado) e lado (produto, negócio, software). Fios: leva a, usa, grava, lê, cobra, avisa. Fios de código: `python scripts/mapa_telas.py <src> --teia`. Vão aceito só com o nome do nó em Achados ou Melhorias.

| nó | tipo | lado |
|---|---|---|
| Início | tela | produto |
| Calendário | tela | produto |
| Canteiro | tela | produto |
| Planta | tela | produto |
| Lembretes | tela | produto |
| Colheita | tela | produto |
| Saiba o que plantar | promessa | negócio |
| Lembretes na hora certa | promessa | negócio |
| Compartilhe com quem ajuda | promessa | negócio |
| Jardineiro | papel | produto |
| Convidado | papel | produto |
| Plantio só na janela do clima | regra de negócio | negócio |
| Serviço de clima | serviço | software |
| Serviço de lembretes | serviço | software |
| Tabela de plantio | dado | software |
| Bairro salvo | dado | software |
| Registro de colheita | dado | software |

| de | fio | para |
|---|---|---|
| Início | leva a | Calendário |
| Início | grava | Bairro salvo |
| Calendário | leva a | Canteiro |
| Calendário | usa | Serviço de clima |
| Calendário | lê | Registro de colheita |
| Calendário | avisa | Plantio só na janela do clima |
| Canteiro | leva a | Planta |
| Canteiro | leva a | Lembretes |
| Canteiro | usa | Serviço de lembretes |
| Planta | leva a | Colheita |
| Planta | usa | Serviço de lembretes |
| Lembretes | usa | Serviço de lembretes |
| Colheita | grava | Registro de colheita |
| Serviço de clima | lê | Tabela de plantio |
| Serviço de clima | lê | Bairro salvo |
| Serviço de lembretes | avisa | Jardineiro |
| Saiba o que plantar | leva a | Calendário |
| Lembretes na hora certa | leva a | Lembretes |
| Compartilhe com quem ajuda | leva a | Canteiro |
| Jardineiro | leva a | Convidado |
| Convidado | lê | Canteiro |

## Promessas de venda
| promessa | tela que entrega |
|---|---|
| "Saiba o que plantar esta semana" | Calendário |
| "Lembretes na hora certa" | Lembretes |
| "Compartilhe com quem ajuda a regar" | Canteiro |

## Melhorias
| # | tipo | ganho | custo | onde mexe |
|---|---|---|---|---|
| 1 | atalho | o calendário abre direto com o bairro detectado: 2 passos viram 1 | baixo (meio dia) | tela Início e bastidor "descobre" |
| 2 | fim | a Colheita sugere a próxima planta em vez de só encerrar | baixo | tela Colheita e tabela de plantio |
| 3 | bastidor | guardar o rascunho da Planta ao falhar a rede | médio (2 dias) | camada de gravação local |

## Achados
nenhum

## Não confirmado
- nenhum
