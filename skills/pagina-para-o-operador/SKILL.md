---
name: pagina-para-o-operador
description: Transforma em página HTML de alto nível, animada e sem linguagem técnica, tudo o que o operador precisa ler, entender, aprovar ou fazer (plano, proposta, diagnóstico, cinco porquês, revisão, relatório, comparação de opções, decisão). Usa o padrão de qualidade da base genérica com infográficos em movimento e veste o sistema visual do Client. Use sempre que a saída for para o operador ler e decidir, quando ele pedir "cria um html", "infográfico", "me explica visualmente", "plano", "proposta", "revisão", "quero entender", ou ao fim de um plano em etapas ou revisão que peça aprovação dele.
trigger: saída que pede leitura, entendimento ou aprovação do operador; pedido de página, infográfico ou explicação visual
provenance: nucleo
---

# Página para o operador

O operador é o humano no loop. O gargalo não é o trabalho, é ele entender rápido o que precisa
entender, aprovar ou fazer. Texto corrido no chat esconde a decisão. Esta skill é a etapa de
relato do loop (o fim do FECHA, em `engine/orchestration.md`): toda saída que pede leitura,
entendimento ou aprovação dele vira uma página HTML.

Convive com `skills/decision-canvas`: o canvas serve a decisão de uma tela; esta skill serve o
que pede mais corpo (plano, revisão, relatório, diagnóstico, comparação com números e etapas).
Decisão trivial (sim ou não, baixo risco) não pede página: uma frase basta.

Referência de qualidade: `base/referencia-generica.html`. Abra antes de construir. Ela é a régua
de ESTRUTURA, acabamento e motion, não a paleta obrigatória. Todo o conteúdo dela é exemplo
neutro: troque tudo pelo assunto real.

## 1. Escolher a roupa (antes de escrever)

1. O Client tem `DESIGN.md` aprovado: a página veste o dele.
2. Sem o do Client, mas com sistema visual do studio: veste o do studio.
3. Sem nenhum dos dois: use a base da referência (escuro que não é preto puro, branco gelo, um
   acento principal e um secundário raro, cantos arredondados, Geist, Geist Mono e Instrument
   Serif itálico para a palavra de emoção).
- Nunca a marca de um Client em peça de outro. Dither e ASCII só se o sistema pedir.

## 2. Estrutura (adaptar, não copiar)

1. **Hero:** frase-tese grande que já diz o problema ou a decisão, peso leve com 1 ou 2 palavras
   em negrito e 1 em serifa itálica. Embaixo, pílulas com os números-âncora medidos.
2. **Em três frases:** problema, proposta, ganho. Quem só ler isso já decide.
3. **Infográfico principal interativo:** o mecanismo em desenho (loop, fluxo, antes e depois),
   com clique, toque ou teclado que mostra "hoje" e "destino" de cada parte.
4. **Achados ou motivos:** cards com gravidade e uma linha de evidência conferível.
5. **Como fica:** diagrama da solução.
6. **Etapas:** cada uma com "pronto quando" em linguagem de resultado.
7. **Quanto melhora:** números com cores diferentes para GARANTIDO (medido ou por construção) e
   META (ainda sem base). Nunca prometer número sem base; dizer de onde vem cada um.
8. **Riscos e como evitamos.**
9. **Rodapé:** o que depende do operador, em uma linha.

Peça curta usa só 1, 2, 3 e 9. Não encher página para parecer completa.

## 3. Motion com propósito

- Todo infográfico se move para explicar: fluxo andando na direção do trabalho, passo acendendo
  em sequência, número contando até o valor, barra crescendo ao entrar na tela.
- Revelação suave ao rolar (IntersectionObserver), curva `cubic-bezier(.2,.7,.2,1)`, sem quicar.
- `prefers-reduced-motion`: tudo parado e legível. Teste também com a animação do sistema
  desligada, que é comum na máquina do operador.
- Arquivo único, sem framework. Biblioteca só se o efeito exigir.

## 4. Linguagem

- Português do Brasil, com acento. Zero travessão (em ou en dash): reescreva a frase.
- Explique pelo efeito prático, nunca pelo nome técnico. Termo técnico só em etiqueta pequena
  de evidência.
- Cada bloco responde: o que é, por que importa, o que muda, o que o operador precisa fazer.
- Toda afirmação vem do que foi medido ou lido na fonte. Estimativa diz que é estimativa.
- Números: GARANTIDO e META nunca se misturam, nem se somam.

## 5. Portão antes de entregar

1. Abrir no navegador e tirar print do hero, do infográfico e dos números.
2. Conferir largura sem estouro (`scrollWidth <= innerWidth`) em cerca de 1440, 970 e 390.
3. Conferir as contagens do texto contra o conteúdo ("seis achados" com seis cards).
4. Só então entregar o arquivo e dizer em uma linha o que o operador decide.

## Onde salvar

Na pasta de decisões ou entregas do studio do operador, nunca dentro do motor nem em repositório
público. A base `base/referencia-generica.html` é só modelo: não é peça de ninguém.
