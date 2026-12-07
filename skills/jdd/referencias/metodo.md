# Método (só para o modo DESENHAR: produto ou fluxo novo)

Quem só audita um fluxo não precisa ler isto.

## A ordem
`trabalho -> objetos -> papéis -> jornada -> telas -> bastidor -> design e código`

1. **Trabalho (JTBD).** "Quando [situação], quero [motivação], para [resultado]." Diga o momento
   de valor: o instante em que a pessoa sente o valor central. Cadastro, tour e dica não contam.
   Conte os passos até ele.
2. **Objetos (OOUX).** Os substantivos do produto, como se ligam e o que dá para fazer com cada
   um. Cada objeto tem um nome, um ícone, um card e uma tela de detalhe no produto inteiro.
3. **Papéis.** Quem usa (ex.: mentor e mentorado, pai e filho). Cada papel tem sua jornada; o
   ponto em que um passa trabalho ao outro é onde mais quebra. Desenhe esse ponto de propósito.
4. **Jornada.** Etapas na linha do tempo: descobre, entra, primeiro valor, hábito, volta depois
   de sumir, tropeça e se recupera, sai. Em cada uma: o que quer, o que sente, onde pode
   desistir. Marque o pico (o melhor momento, cedo e real) e o fim de cada fluxo: a lembrança da
   experiência é feita deles (regra pico-fim, Kahneman).
5. **Telas.** Inventário: cada tela com entradas, saídas, ação principal e os estados (normal,
   vazio, carregando, pela metade, erro, primeiro uso). Responda as 3 perguntas: onde estou, o
   que faço aqui, como sigo.
6. **Bastidor.** O que o sistema faz sem a pessoa ver em cada passo (gravar, sincronizar,
   cobrar, avisar). Passo sem bastidor é promessa quebrada; bastidor sem passo é sobra.

## Saída
`modelos/JORNADA.md` preenchido (exemplo: `modelos/JORNADA.exemplo.md`) e aprovado por
`python scripts/checar_blueprint.py JORNADA.md` (exit 0) antes de qualquer tela ser desenhada.
O portão confere: frase de trabalho e momento de valor com passos; 6 situações por
tela; Pico e Fim; uma linha de bastidor por etapa; nenhuma tela solta; cada promessa de venda ligada
a uma tela; Melhorias preenchida (`referencias/melhorias.md`).

## Fontes
JTBD job map (Bettencourt e Ulwick, HBR 2008); OOUX/ORCA (Sophia Prater); UI stack de estados
(Scott Hurff); service blueprint (Nielsen Norman Group); regra pico-fim (Kahneman; NN/g);
journey-driven design (Smashing Magazine, 2017).

## Teia: revisão de arquitetura (DESENHAR, MEXER e AUDITAR)
Costure produto, negócio e software num grafo só (`## Teia` do JORNADA.md: nós e fios). Ache os vãos entre os lados: promessa sem tela, tela sem serviço ou dado, dado gravado que ninguém lê, regra de negócio que nenhuma tela mostra, papel sem passagem, nó sem fio. Vão que fica de propósito entra em Achados ou Melhorias pelo nome do nó. `mapa_telas.py <src> --teia` dá os fios que o código mostra.

## Conferência por script (5.1.0)
- Código, `auditar.py`: R07 catch vazio ACUSA (ERRO ENGOLIDO); R07 só console, R08 sucesso antes do await, R04 dois primários, R09 rotas sem `*`, R13 sem confirmar nem desfazer vão para A CONFERIR. R14 já era VOLTAR PERDE.
- Blueprint, `checar_blueprint.py`: R04 ação sem " e "/"+"; R07 erro com saída; R08 carregando sem sucesso; R09, R13, R14 na seção "Regras por tela"; pico tardio (última etapa ou depois do valor).

