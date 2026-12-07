# Prova e contrato de quem roda o quê

## O modelo (igual ao axe-core)

| Saída do `auditar.py` | O que é | O que fazer |
|---|---|---|
| **ACUSA** | o código sozinho decide: botão que ninguém escuta, função vazia, escolha pedida em dois lugares, tela órfã, voltar que apaga o que a pessoa tinha, clique só de mouse | vira achado com teste de jornada |
| **A CONFERIR** | pode ser defeito, mas o código não decide (campo que ninguém lê, estado que ninguém lê, componente nunca montado, trabalho aberto que a troca de contexto não descarta) | não é acusação; vira achado só se um teste de jornada falhar |

Acusação falsa custa mais que defeito perdido: a pessoa para de confiar no relatório. Na dúvida,
A CONFERIR. A nota da skill sai de `scripts/medir.py` na bateria com gabarito (`testes/bateria/`),
nunca de opinião sobre o relatório.

## A prova: teste de jornada executável

Cada achado tem um `.js` ao lado do relatório (`provas/<tela>-<caso>.js`): uma expressão (pode ser
async) que faz o caminho da pessoa no app real e devolve um texto.

- `FALHOU: <o que a pessoa vê>` enquanto o defeito existe;
- `PASSOU` depois do conserto (o mesmo teste vira guarda contra a volta do defeito).

Receita: use o JS real do app; troque só a função que fala com o servidor por respostas fixas;
dispare os eventos reais (`click`, `change`); leia o DOM e o que seria enviado. Rodar à mão:
`APP_RAIZ=<pasta do app> python scripts/rodar_no_navegador.py provas/<caso>.js`.

O portão (`checar_jornada.py relatorio.md --codigo <app>`) confere só o formato, que o `onde`
existe e que cada teste RODA e FALHA no app. Teste que passa ou quebra reprova o achado.

## Quem roda o quê

| Quem | Ferramentas | Faz |
|---|---|---|
| Sessão principal | Bash | roda `auditar.py`, `mapa_telas.py`, os testes de jornada e o portão |
| Especialista com Bash | Read, Grep, Bash | pode rodar tudo ele mesmo |
| Especialista só leitura | Read, Grep, Glob | recebe a saída no brief, escreve o relatório e o texto de cada teste |

Fluxo (uma ida, sem volta):
1. Sessão principal roda `auditar.py <src>` e `mapa_telas.py <src> --foco <fluxo>`; cola as saídas no brief.
2. Especialista lê só os arquivos que decidem, escreve o relatório (`modelos/relatorio.md`) e os testes.
3. Sessão principal roda o portão. Reprovou: devolve a lista ao especialista uma vez.

## Mapa suspeito (exit 4)

`mapa_telas.py` sai 4 quando mais da metade das telas não tem entrada lida; o `auditar.py` então
manda as órfãs para A CONFERIR. `controles.py` sai 4 (LEITURA SUSPEITA) quando o JS dos cliques
não foi lido: não use as acusações; confira a pasta.

## Orçamento (medível)

| Item | Teto |
|---|---|
| Saída de cada script no contexto | 40 linhas |
| Auditoria de 1 fluxo (até 5 telas) pelo especialista | 8 chamadas |
| Achados no topo do relatório | 5 (mesma causa vira 1; o resto vai para Backlog) |
| Testes de jornada por fluxo | 8 |
| Rodadas de correção após o portão | 1 |
