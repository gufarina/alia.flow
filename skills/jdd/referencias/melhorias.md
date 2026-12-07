# Melhorias: o que a JDD traz além de defeitos

Achado é defeito (o app falha a uma regra, com teste que prova). Melhoria é ganho de arquitetura:
nada está quebrado, mas a jornada pode ficar mais curta, mais clara ou mais firme. As duas listas
ficam em seções separadas (`## Achados` e `## Melhorias`) em relatório, JORNADA.md e REPORT.
DESENHAR, MEXER e AUDITAR entregam as duas.

## Os seis tipos

| tipo | pergunta que o gera | onde mexe, em geral |
|---|---|---|
| atalho | dá para chegar ao momento de valor em menos passos? | fluxo de entrada, valores padrão, telas puladas |
| objeto | a mesma coisa vive em duas telas ou dois nomes e devia ser um só (OOUX)? | modelo de dados, componente de card, rotas |
| bastidor | falta o que o sistema precisa ter (gravar, sincronizar, avisar) ou sobra o que ninguém vê? | serviços, filas, armazenamento |
| pico | o melhor momento vem tarde, atrás de cadastro, tour ou configuração? | ordem das etapas, onboarding |
| fim | um fluxo termina sem confirmação e sem próximo passo (R12)? | tela final, rota de saída |
| passagem | o ponto em que um papel passa trabalho a outro depende de e-mail, aviso ou memória? | notificação, estado compartilhado, permissão |

## Formato

Tabela `| # | tipo | ganho | custo | onde mexe |`:
- ganho: o que muda para a pessoa, medido em passos, tempo ou erro evitado (um número quando houver);
- custo: estimativa em tamanho (baixo, médio, alto) e tempo;
- onde mexe: a parte da arquitetura que muda (tela, serviço, modelo, rota), em palavras do produto.

Sem melhoria, escreva `nenhuma: <motivo de 20+ letras>`; seção vazia reprova no portão.

## Como achar

1. Conte os passos até o momento de valor (Trabalho). Mais de 3? Procure atalho.
2. Liste os substantivos da tela; o mesmo nome em lugares diferentes é objeto.
3. Para cada etapa, pergunte o que o sistema faz por trás; sem resposta, é bastidor.
4. O pico está nas duas primeiras etapas depois de entrar? Se não, é pico tardio.
5. Leia a última tela de cada fluxo: confirma e diz o que fazer depois?
6. Em cada passagem entre papéis: o outro papel fica sabendo sozinho?

## Exemplo

| # | tipo | ganho | custo | onde mexe |
|---|---|---|---|---|
| 1 | atalho | o calendário abre direto com o bairro detectado: 2 passos viram 1 | baixo (meio dia) | tela Início e bastidor "descobre" |
| 2 | fim | a Colheita sugere a próxima planta em vez de só encerrar | baixo | tela Colheita e tabela de plantio |

Exemplo completo e aprovado: `modelos/JORNADA.exemplo.md`.

## Prioridade dos achados e a nota da skill

Gravidade vezes tráfego vezes custo. Mesma causa é 1 achado. Até 5 no topo; o resto vai para Backlog.
Melhorias seguem o mesmo critério (ganho sobre custo), em lista própria.

`python scripts/medir.py` audita a bateria com gabarito (`testes/bateria/`): 90% dos defeitos
acusados, no máximo 1 falso por app. Mudou um script: rode `medir.py` e `python testes/test_skill.py`.
