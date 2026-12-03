---
name: lt-context-anchoring
description: "Gerencia documentos vivos por feature que capturam decisões, restrições e raciocínio entre sessões de IA durante o desenvolvimento ativo. Escopo de feature (design, implementação, correção de bug, refatoração), não avaliações do codebase inteiro nem especificações do produto todo (esses definem os próprios ciclos de vida de documento). Cria documentos de contexto novos, carrega os existentes e os enriquece com novas decisões. Use ao iniciar uma feature num Client com codePath, ao retomar trabalho em outra sessão, ao tomar decisões técnicas ou resolver dúvidas, sempre que o contexto precisar persistir entre sessões."
trigger: "carregar contexto, atualizar contexto, documento de contexto, decisões, continuar de onde paramos, o que decidimos, registrar esta decisão, retomar a feature"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---
# Ancoragem de Contexto

## Escopo

> Somente nível de feature: ancora as decisões conforme a feature flui de design → implementação → correção de bug → refatoração.

## Resolução de Configuração

Esta skill gerencia um diretório de documentos de contexto por feature. Ordem de resolução:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se encontrado e `paths.context_base` estiver definido → use esse diretório como base de contexto (o comportamento Criar o cria sob demanda).
3. Se não houver arquivo de configuração ou chave `paths.context_base` → use o padrão `clients/<id>/squad/knowledge/lattice/context/`.

Cada feature recebe um documento em `<context_base>/<nome-da-feature>.md`. Sem princípios padrão, sem modos overlay, sem arquivos override: só um template enxuto e documentos por feature que crescem por enriquecimento.

## Por Que Existem Âncoras de Contexto

A IA não tem memória persistente entre sessões. Decisões iniciais são contradizidas, os nomes derivam e o "porquê" evapora: uma decisão esquecida vira uma contradição em potencial, uma restrição perdida vira violação, uma dúvida sem resolução vira suposição silenciosa.

Os documentos âncora de contexto evitam isso por serem:

- **Presos à feature**: um documento por feature, só decisões do escopo
- **Focados em decisão**: capturam o quê, o porquê e o que mais foi considerado em cada escolha
- **Somente de acréscimo**: decisões nunca são removidas nem reescritas, só adicionadas em ordem cronológica
- **Atravessam sessões**: o documento sobrevive à conversa e leva o contexto adiante
- **Nativos do git**: vivem no repositório, versionados junto ao código

Dois documentos por feature: o **documento de requisito** (estático, escrito de antemão, não gerenciado por esta skill) define *o que* construir; o **documento âncora de contexto** (vivo, em evolução, gerenciado por esta skill) captura *como* e *por quê*: decisões, restrições e raciocínio que surgem durante o desenvolvimento.

O documento de requisito pode viver neste repositório ou no sistema em que o time já acompanha requisitos (Jira, Linear, uma wiki). Este átomo nunca escreve nele, onde quer que ele esteja.

## Ciclo de Vida do Documento

Três comportamentos governam o ciclo de vida do documento âncora de contexto. Cada um é disparado de forma reativa (o usuário pede) ou proativa (a IA sugere). Nos dois casos, a IA **sempre confirma antes de agir**: propõe, o usuário dispõe.

| Comportamento | Propósito | Gatilho Reativo | Gatilho Proativo |
|----------|---------|-----------------|-------------------|
| **Criar** | Iniciar um documento de contexto novo | O usuário pede para criar um | A IA detecta trabalho de feature começando sem documento |
| **Carregar** | Restaurar o contexto de um documento existente | O usuário pede para carregar/retomar | A IA detecta documentos existentes e sugere carregar |
| **Enriquecer** | Adicionar uma nova decisão, restrição ou resolução | O usuário pede para capturar algo | A IA detecta uma decisão tomada na conversa |

## Ciclo de Vida do Status

Todo documento de contexto carrega um campo de frontmatter `status`. Nunca infira o status pela prosa do corpo. Os valores do campo ficam em inglês, exatamente como abaixo.

| Valor | Definido por | Lido por |
|---|---|---|
| `draft` | `lt-context-anchoring` Criar, ou `lt-design-blueprint` quando um nível é reaberto: design ainda não completo | `lt-design-blueprint` Passo 1: retoma o design. `lt-code-forge` Passo 1: pergunta antes de construir sobre ele. |
| `approved` | `lt-design-blueprint` Passo 3: N1 a N4 completos, design revisado | `lt-design-blueprint` Passo 1: terminado; só reabre sob pedido ou com uma nota `[for design]` do lt-code-forge. `lt-code-forge` Passo 1: constrói contra ele. |
| `complete` | `lt-code-forge` Passo 5: todo componente planejado foi construído | `lt-design-blueprint` Passo 1: encerrado; escopo novo recebe um documento de contexto novo. `lt-code-forge` Passo 1: só acompanhamentos sobre o design existente, depois de o usuário confirmar. |

**PARE: verifique este campo antes de agir sobre um documento de contexto.** `draft` ≠ aprovado. `approved` ≠ completo. Desvio de um design aprovado → atualize o documento e reaprove: não existem valores de status novos.

## Comportamento Criar

Sempre confirme antes de criar.

**Passos**:

1. **Identifique o nome da feature.** Derive dele o nome de arquivo em kebab-case (por exemplo, "Autenticação de Usuário" → `autenticacao-de-usuario.md`). Confirme o nome com o usuário.
2. **Pergunte sobre o documento de requisito.** Se o usuário tiver um, capture-o no campo de frontmatter `requirement_doc`: um caminho de arquivo local ou uma referência externa (URL, ID de ticket ou outro identificador resolvível por uma ferramenta MCP conectada). Se nenhum dos dois, deixe `null`.
3. **Crie `<context_base>/`** se ainda não existir.
4. **Gere a partir do template.** Leia `./assets/feature-doc-template.md` e preencha:
   - Frontmatter: `feature`, `requirement_doc`, `created` (data de hoje), `status: draft`
   - Título H1: nome da feature
   - Resumo: descrição de uma linha (pergunte ao usuário ou derive do contexto)
   - Se o arquivo de template não for encontrado, gere o documento com esta estrutura mínima:
     ```
     ---
     feature: <nome-da-feature>
     requirement_doc: <caminho local, referência externa ou null>
     created: <data de hoje>
     status: draft
     ---
     # <Nome da Feature>
     <resumo de uma linha>
     ## Registro de Decisões
     | Data | Decisão | Raciocínio | Alternativas Consideradas |
     |------|---------|------------|---------------------------|
     ## Questões em Aberto
     Nenhuma.
     ## Restrições
     Nenhuma.
     ## Arquivos-Chave
     ```
5. **Confirme a criação.** Mostre ao usuário o caminho proposto e um resumo do conteúdo.

## Comportamento Carregar

Sempre confirme antes de carregar.

**Passos**:

1. **Leia o documento de contexto.** Analise o frontmatter e todas as seções.
2. **Resolva o documento de requisito vinculado** se `requirement_doc` não for null. Caminho local → leia direto. Referência externa (URL, ID de ticket ou outro identificador) e uma ferramenta MCP conectada puder resolvê-la → tente buscar. Nenhum dos dois se aplica → peça ao usuário que cole diretamente as restrições atuais do requisito (isso é esperado, não é erro). Use o que for resolvido para entender os objetivos e o escopo da feature, mas não o modifique.
3. **Apresente o reconhecimento estruturado** (veja Formatos de Saída abaixo):
   - Nome da feature e resumo
   - **Status** (do campo de frontmatter `status`: exponha de forma explícita)
   - Situação do documento de requisito (vinculado ou não)
   - Contagem de decisões e a decisão mais recente
   - Questões em aberto (se houver)
   - Restrições (se houver)
4. **Honre todas as decisões registradas.** Toda decisão do registro é um compromisso ativo. Nunca contradiga uma decisão registrada sem discussão explícita e uma nova entrada de decisão explicando a mudança.
5. **Respeite as restrições como inegociáveis.** Restrições são mais duras que decisões: representam limites que não podem ser cruzados sem uma sobreposição deliberada e documentada.
6. **Sinalize as questões em aberto quando o trabalho as tocar.** Se a tarefa atual envolve uma área com uma dúvida sem resolução, levante-a imediatamente. Nunca assuma uma resposta em silêncio.

## Comportamento Enriquecer

Sempre confirme antes de escrever.

**O que capturar no Registro de Decisões**:

- **Data**: quando a decisão foi tomada
- **Decisão**: o que foi decidido, declarado de forma clara e concisa
- **Raciocínio**: por que esta escolha foi feita, fatores-chave
- **Alternativas Consideradas**: o que mais foi avaliado e por que foi rejeitado

**Regras**:

1. **Somente de acréscimo.** As entradas novas vão no fim da tabela do Registro de Decisões. Nunca modifique nem remova entradas existentes.
2. **Ordem cronológica.** As entradas refletem a ordem em que as decisões foram tomadas, não agrupadas por tema.
3. **Concisa mas completa.** Cada entrada precisa ser compreensível por si só, sem reler a conversa inteira.
4. **Somente presa à feature.** Capture apenas decisões relevantes para esta feature específica. Preocupações transversais, convenções do projeto todo e preferências gerais pertencem a outro lugar.
5. **Resolva as questões em aberto de forma explícita.** Quando uma questão em aberto for respondida, adicione a resposta como decisão no registro *e* remova a questão da lista de Questões em Aberto.
6. **Restrições são inegociáveis.** Uma vez registrada, a restrição vincula. Mudar uma restrição exige uma nova entrada de decisão explicando por que ela está sendo revista.
7. **Protocolo de Sobreposição de Restrição.** Se o usuário disser explicitamente para sobrepor uma restrição (por exemplo, "esqueça essa restrição, mudamos de direção"), nunca a apague em silêncio. Em vez disso: (a) peça ao usuário que confirme a sobreposição de forma explícita, (b) risque a restrição na seção Restrições (prefixe com `~~`) e (c) adicione uma entrada de decisão no Registro de Decisões registrando a sobreposição e o raciocínio. O histórico da restrição é preservado; o caráter vinculante é revogado.
8. **Deduplicação de Arquivos-Chave.** Ao adicionar à tabela de Arquivos-Chave, verifique se o caminho já existe na tabela. Se existir, pule.
9. **Checagem transversal.** Depois de enriquecer, aplique o teste transversal do lt-learning-harvest: (1) isto nomeia um padrão ou abordagem, e não um fato específico da feature? (2) um desenvolvedor de outra feature poderia aplicá-lo sem conhecer o contexto desta feature? Se os dois passarem, adicione-o em silêncio à fila do lt-learning-harvest. Não pergunte ao usuário aqui.

## Descoberta de Documentos

Quando o usuário pedir para carregar ou retomar mas não especificar qual feature:

1. **Varra o diretório base de contexto** em busca de arquivos `.md`.
2. **Case pelo campo de frontmatter** `feature` ou pelo nome de arquivo.
3. **Existem vários documentos** → apresente uma lista numerada com nome da feature, data de criação e contagem de decisões. Deixe o usuário escolher.
4. **Existe só um documento** → sugira carregá-lo. Confirme antes de prosseguir.
5. **Não existem documentos** → informe o usuário e sugira criar um.
6. **Casamento aproximado**: o termo do usuário casa parcialmente com vários documentos (por exemplo, "auth" casando com `user-authentication.md` e `oauth-authentication.md`) → mostre todos os casamentos parciais com os nomes de arquivo completos e deixe o usuário escolher. Nunca adivinhe.

Quando o usuário mencionar o nome de uma feature na conversa, verifique se existe um documento de contexto correspondente. Se existir e ainda não tiver sido carregado nesta sessão, sugira carregá-lo.

## Formatos de Saída

**Carregar**: mostre o nome da feature, o **status** (do frontmatter), a situação do documento de requisito, a contagem de decisões, as questões em aberto, as restrições e a decisão mais recente. Feche com: "Todas as decisões registradas estão ativas. As restrições são inegociáveis. Vou sinalizar as questões em aberto quando o trabalho as tocar."

**Enriquecer**: mostre exatamente o que será adicionado (decisão, raciocínio, alternativas consideradas). Espere a confirmação antes de escrever.

**Criar**: mostre o caminho proposto, o nome da feature e o vínculo do documento de requisito. Espere a confirmação antes de criar.

## Integração com Outras Skills

Este átomo é composto pelas moléculas que orquestram os fluxos de feature:

- **`lt-design-blueprint`**: aciona **Criar** ou **Carregar** no Passo 1 (Estabelecer Contexto) e depois aciona **Enriquecer** em cada ponto de verificação de nível de design para capturar as decisões conforme surgem
- **`lt-code-forge`**: aciona **Carregar** no Passo 1 (Estabelecer Contexto de Implementação) e depois aciona **Enriquecer** ao longo dos Passos 3 a 5 para capturar decisões de implementação, arquivos-chave e questões resolvidas
- **`lt-refactor-safely`**: aciona **Descoberta de Documentos** e **Carregar** no Passo 1, persiste o plano de refatoração aprovado via **Enriquecer** no Passo 3 e captura as decisões finais no Passo 8
- **`lt-bug-fix`**: aciona **Descoberta de Documentos** e **Carregar** no Passo 1 e captura diagnóstico e decisões de reparo via **Enriquecer** no Passo 7

Quando um documento de contexto está ativo (carregado na sessão atual), **Enriquecer** roda de forma contínua: a IA monitora a conversa em busca de decisões que valha capturar e sugere o enriquecimento conforme elas surgem. Isso não se limita à molécula que carregou o documento; qualquer skill que produza decisões pode disparar uma sugestão de enriquecimento.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): atravessa a DELEGA e o FECHA. O Specialist `{client}-{papel}` carrega o documento ao retomar uma feature e enriquece a cada decisão; no FECHA, o documento é parte da prova que o Quality Gate lê. Quem coordena é a Alia, que só delega e cobra o Artifact; quem carrega e enriquece é o Specialist técnico.
- **Quando usar a da casa em vez dela**: o diário de plano em disco do `engine/orchestration.md` registra o andamento da Task (o que foi feito, estado, próximo passo) e vale para qualquer demanda. Esta skill é só para decisões, restrições e raciocínio de uma FEATURE de código num Client com `codePath` (em `clients/<id>/client.md`): o diário diz onde a Task está, a âncora diz por que o código é como é. Use as duas quando houver feature de código; use só o diário nas demais Tasks.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/context/<feature>.md` (ou o diretório de `paths.context_base`); o template fica em `./assets/feature-doc-template.md`.
