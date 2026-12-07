# Brief para o especialista de UX (a sessão principal preenche e envia)

Skill: JDD (Journey-Driven Design), modo AUDITAR. Você só lê; a auditoria do código já rodou.

Fluxo: <o que a pessoa quer fazer, do começo ao fim>
Código: <pasta do app>
Teto: 8 chamadas. Ao chegar em 5, pare de ler e escreva o relatório.

## Auditoria (saída do auditar.py: ACUSA e A CONFERIR)
```
<colar aqui as até 40 linhas>
```

## Mapa (saída de mapa_telas.py --foco <palavras>, se o app tem React)
```
<colar aqui as até 40 linhas>
```

## O que fazer
1. Leia `referencias/regras.md` da skill (1 chamada).
2. Leia SÓ os arquivos que as acusações e o mapa citam, para confirmar o fluxo (até 4 chamadas).
3. Escreva o relatório em <caminho> no formato `modelos/relatorio.md` (1 chamada): Inventário,
   Achados (`| # | tela | classe | gravidade | onde | teste | correção |`), A conferir.
   Melhorias (atalho, objeto, bastidor, pico, fim, passagem: `referencias/melhorias.md`) vão em `## Melhorias`, nunca em Achados.
   Achado só o que o auditar ACUSA (ou o que você quer provar com teste); o resto fica em A conferir.
   Antes de mandar ligar um controle morto, pergunte se ele devia existir. Correção em uma frase.
4. Para cada achado, escreva o teste de jornada em `provas/<tela>-<caso>.js`: o caminho da pessoa
   no app, devolvendo `FALHOU: <o que ela vê>` enquanto o defeito existe e `PASSOU` depois.
5. Revisão de arquitetura: costure a Teia (produto, negócio, software) e liste os vãos
   (promessa sem tela, tela sem serviço, dado que ninguém lê, regra sem tela, papel sem passagem).
   `python scripts/mapa_telas.py <src> --teia` traz os fios do código; vão vai para Achados ou Melhorias.
6. Devolva em até 10 linhas: os achados em uma linha cada e o que ficou em A conferir.
