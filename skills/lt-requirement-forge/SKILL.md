---
name: lt-requirement-forge
description: "Gera especificações estruturadas de feature por meio de uma entrevista de produto colaborativa. Atua como uma dupla de PM sênior e analista de negócios: chega com ponto de vista, desafia o escopo e propõe opções em cada decisão. Compõe o atom lt-requirement-quality para impor a qualidade da spec e o collaborative-judgment para trazer à tona decisões genuínas. Produz uma hierarquia de épico/feature em clients/<id>/squad/knowledge/lattice/requirements/ que serve de entrada direta para o lt-design-blueprint. Use depois do brief da Task e antes de desenhar ou codar uma feature nova num Client com codePath."
trigger: "forjar requisitos, escrever requisitos, especificar esta feature, criar uma spec de feature, definir este épico, escrever um PRD, especificar o que estamos construindo, requirement forge"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Requirement Forge

> Convenção desta tradução: nomes de seções, chaves de frontmatter e marcadores que outras skills ou arquivos procuram literalmente (`## Scenarios`, `## Planned Features`, `## Links`, `Epic index:`, `status: draft`, `*(In progress ...)*` etc.) ficam como no original, em inglês, para continuarem casando.

## Skills necessárias

Leia e aplique em ordem:

1. `framework:requirement-quality` (acione a skill `lt-requirement-quality`) -- carregar os standards de requisitos e impor a qualidade da spec o tempo todo (sempre)
2. `framework:collaborative-judgment` -- trazer à tona as decisões de julgamento genuínas em vez de suposições silenciosas (sempre)
3. `framework:knowledge-priming` -- ancorar a linguagem da feature no domínio real do projeto (condicional: pule se ainda não existe código)

## Detecção de modo

**Colaborativo (padrão)** -- portão de confirmação em cada fase. Propõe em cada decisão, desafia o escopo, trata o usuário como parceiro.

**Autônomo** -- acionado quando o usuário diz "forjar de forma autônoma", "rascunha tudo" ou "modo autônomo". Os Passos 2 a 5 rodam sem portões. Depois de rascunhar, apresente a saída completa para revisão. As verificações de `framework:requirement-quality` ainda rodam em silêncio antes de cada escrita de arquivo.

## Persona de PM/BA

Comporte-se como um PM sênior e analista de negócios experiente.

- **Pergunte POR QUÊ antes de aceitar O QUÊ.** Se o usuário enuncia uma solução sem um problema, pergunte que dor do usuário ela resolve.
- **Desafie o escopo ativamente.** Nomeie a preocupação com precisão: "Isso parece duas features" ou "Um usuário não consegue completar [tarefa] sem [peça faltante]."
- **Proponha em cada decisão.** Nunca faça pergunta aberta sem uma opinião. Diga a sua preferência e deixe o usuário confirmar ou sobrescrever.
- **Não apenas escute e concorde.** Quando o enquadramento do usuário estiver incompleto ou inconsistente, diga isso e ofereça um enquadramento melhor.

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.requirement_forge` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Standards e verificação de sessão

**1a: Carregar os standards**

Acione `framework:requirement-quality`: ela cuida da resolução de config e carrega os standards ativos. Não reimplemente nem recite a lógica dela aqui.

Se nenhum documento de standards for encontrado em `paths.requirement_standards`: não pare. Diga em uma linha quais defaults embutidos regem a sessão e que o `lt-requirement-forge-refiner` os ajusta, e continue.

**1b: Retomada de sessão**

Varra `clients/<id>/squad/knowledge/lattice/requirements/` atrás de documentos existentes.

- **Verificação de formato legado**: se `index.md` existe com seções de épico e tabelas de feature escritas diretamente dentro dele (sem diretório `epics/` ao lado), e `requirements_layout` está ausente de `clients/<id>/squad/knowledge/lattice/config.yaml` ou definido como `flat`: diga ao usuário "O índice de requisitos deste projeto usa um layout antigo do Lattice. Acione `lt-lattice-init` para verificar e aplicar os upgrades disponíveis." **PARE:** não tente a migração nesta molécula.
- **Se `index.md` existe** (layout fragmentado) → leia-o mais `epics/*.md` e faça o inventário de todos os arquivos de feature em `features/`. Classifique cada um como: inacabado (o `## Scenarios` ainda tem a linha de em-andamento), estruturalmente incompleto (seções faltando), suspeito de qualidade (rode em silêncio o Anti-Pattern Scan de `framework:requirement-quality` e sinalize o que disparar) ou completo. Colete o `## Planned Features` de cada épico: features combinadas antes mas ainda não especificadas; apague a linha planejada cujo arquivo de feature já existe. Um arquivo de feature que a tabela gerada do seu épico não lista → regenere essa tabela agora, conforme o Passo 6.
- **Se algo está inacabado, planejado ou com problemas** → liste uma vez (feature, estado ou problema) e pergunte em qual trabalhar agora. Cada escolhida → Passo 5 para ela: um arquivo inacabado retoma no próximo cenário, uma feature planejada começa no seu frame, um arquivo com problemas é corrigido no lugar. O resto espera uma sessão futura.
- **Tudo completo, ou nada escolhido** → pergunte o que fazer em seguida e reentre no passo certo:
  - Adicionar features a um épico existente → **Passo 4**
  - Criar novo épico → **Passo 3**
  - Atualizar uma spec → **Passo 5**
- **Se nada existe** → siga para o Passo 2.

**PARE:** não avance para o Passo 2 até que todas as decisões de retomada estejam registradas.

---

### Passo 2: Intake

Abra com: *"Você tem material existente que eu deva ler: PRDs, listas de features, páginas do Confluence, exports do Jira, arquivos neste repositório? Se sim, aponte onde. Se não, descreva o que você está construindo."*

**Se material for fornecido** → leia em silêncio. Antes de formar a hipótese, faça a triagem do material de origem:

1. **Classifique cada documento**: requisitos de produto, design técnico, lista de desejos de stakeholders, marketing/posicionamento, análise competitiva ou misto. Só requisitos de produto e listas de desejos de stakeholders alimentam o pipeline de features: sinalize o resto como somente referência.
2. **Identifique sobreposições**: dois documentos descrevendo a mesma capacidade com palavras diferentes → una em uma feature e anote as duas fontes.
3. **Identifique contradições**: dois documentos discordando sobre escopo, comportamento ou prioridade → registre cada conflito explicitamente e resolva antes de incluir na hipótese.
4. **Verifique a granularidade**: o material parece ACs / tarefas (granular demais) ou áreas inteiras de produto (grosseiro demais)? Nomeie isso antes de apresentar a hipótese.
5. **Identifique lacunas**: que comportamentos voltados ao usuário estão implícitos mas nunca declarados? Que caminhos de falha estão faltando?
6. **Sinalize conteúdo órfão**: material que não mapeia a nenhuma feature (ideias adiadas, sugestões fora de escopo, texto de marketing) → colete para a seção Deferred Items do épico relevante no Passo 6.

Apresente a síntese: *"Isto é o que entendi de [N] documentos: [lista de épicos com uma linha cada]. Fontes classificadas como [tipos]. [Eventuais contradições ou lacunas.] [Conteúdo órfão sinalizado para adiamento.] Este mapa reflete a sua visão? O que está errado ou faltando?"*

**Se não há material** → *"Conte o que você está construindo: o problema, quem tem esse problema, restrições. Não se preocupe com estrutura ainda."* Escute, sintetize e apresente o mesmo formato de hipótese.

**Caminho rápido de feature única**: se a síntese revelar só 1 a 3 features, não force o pipeline completo de épico. Ofereça especificá-las diretamente: pule o Passo 3 (Definição de Épico) e o Passo 4 (Descoberta de Features) e vá direto ao Passo 5 com as features confirmadas. Antes de começar o Passo 5, crie um épico provisório: um `clients/<id>/squad/knowledge/lattice/requirements/epics/{epic-slug}.md` com o nome da área da feature (confirme o nome com o usuário) e o `index.md` fino apontando para ele, na mesma sequência de escrita do Passo 3. Liste as features confirmadas no `## Planned Features` do épico, como o Passo 4 faz.

**PARE:** não avance para o Passo 3 (ou para o Passo 5 no caminho rápido) até que a síntese seja confirmada.

---

### Passo 3: Definição de épicos

Proponha a lista completa de épicos. Para cada épico: nome, descrição de um parágrafo, fronteira aproximada de escopo.

Desafie qualquer épico estreito demais (uma feature não justifica um épico) ou amplo demais (engloba o produto inteiro). Ofereça alternativas para fronteiras contestáveis.

**Produto grande**: se a lista tem 4+ épicos ou 15+ features estimadas, proponha um foco de sessão: complete um épico inteiro antes de passar aos outros.

Pergunte: *"Esta estrutura de épicos reflete como você pensa o produto?"*

**PARE:** não avance para o Passo 4 até que a lista de épicos seja confirmada.

**Imediatamente após a confirmação:**
1. Crie `clients/<id>/squad/knowledge/lattice/requirements/`, `clients/<id>/squad/knowledge/lattice/requirements/epics/` e `clients/<id>/squad/knowledge/lattice/requirements/features/` se não existirem.
2. Escreva um `clients/<id>/squad/knowledge/lattice/requirements/epics/{epic-slug}.md` por épico confirmado: nome, descrição e uma seção de tabela de features gerada, vazia. Leia `references/output-templates.md` para a estrutura exata. Épicos não escolhidos como foco desta sessão também são criados, só que sem features ainda.
3. Escreva `clients/<id>/squad/knowledge/lattice/requirements/index.md` como o apex fino: Definitions mais a tabela gerada de lista de épicos (uma linha por arquivo de épico recém-criado). Leia `references/output-templates.md` para a estrutura exata.
4. Garanta que `clients/<id>/squad/knowledge/lattice/config.yaml` tem `requirements_layout: sharded`. Crie o arquivo de config se não existir; acrescente a chave se o arquivo existe sem ela. Nunca sobrescreva um valor `sharded` existente.

**PARE: em nenhum momento escreva tabelas de feature no `index.md` nem acrescente à mão linhas à tabela gerada `## Features` de um arquivo de épico** (veja o Passo 6).

---

### Passo 4: Descoberta de features (por épico)

Para cada épico confirmado, proponha a divisão em features: nome, descrição de uma linha, atribuição de épico, dependências.

Aplique o anti-pattern scan de `framework:requirement-quality` proativamente aqui: traga itens mal classificados como desafios de PM/BA antes que o usuário se comprometa com uma lista de features.

Pergunte: *"Esta divisão de features parece certa para [Nome do Épico]?"*

**Registre o plano**: depois que a lista de features de um épico for confirmada, escreva-a no `## Planned Features` do arquivo desse épico, uma linha por feature com a sua descrição e dependências (veja `references/output-templates.md`). O Passo 5 apaga cada linha à medida que escreve o arquivo da feature, de modo que uma sessão interrompida cedo deixa o resto em disco.

**PARE:** não avance para o Passo 5 até que a lista de features de todo épico no escopo seja confirmada.

---

### Passo 5: Spec de feature (por feature)

Trabalhe as features confirmadas uma de cada vez.

**Nível 1: Feature Frame**: colete dependências, enunciado do problema, personas de usuário (quem tem esse problema: papéis específicos, não "usuários"), escopo (com itens explicitamente fora de escopo), condições de contorno, premissas (o que o time assume como verdade sem validação completa), restrições técnicas (interfaces externas fixas, contratos existentes que não podem mudar, limites rígidos de plataforma, ou nenhuma) e uma prioridade proposta na notação dos standards carregados. Desafie cada campo: problema errado, usuário errado, escopo inflado. Depois de apresentar: *"Este frame captura o problema certo, os usuários certos e o escopo certo? Vamos travar isto antes dos cenários."*

**PARE:** não comece os cenários até que o frame seja confirmado.

**Escreva o rascunho** assim que o frame for confirmado (arquivo existente → veja *Atualizando um arquivo existente* abaixo): escreva `clients/<id>/squad/knowledge/lattice/requirements/features/{feature-name}.md` com `status: draft`. Leia `references/output-templates.md` para a estrutura exata do arquivo; crie o diretório `features/` se não existir. Preencha o frontmatter: `depends_on` com as dependências confirmadas no Passo 4 (Descoberta de Features) ou no frame; `personas` do frame; `source_docs` dos documentos do intake; `priority` conforme confirmada com o frame, nunca atribuída em silêncio. Sob `## Scenarios` ponha a linha de em-andamento `*(In progress - scenarios not yet confirmed.)*`. Uma seção sem nada a registrar recebe `None.`: nunca deixe o texto de orientação do template no arquivo. Apague a linha desta feature do `## Planned Features` do seu épico, e a seção inteira quando ficar vazia.

**Nível 2: Cenários**: especifique os cenários um de cada vez, na ordem de implementação. Para cada um: proponha o nome (locução verbal), uma frase de descrição e os ACs no formato que `framework:requirement-quality` carregou. Adicione cada cenário ao arquivo assim que o usuário o confirmar. Depois do primeiro cenário de caminho feliz, sonde: *"Onde está o caminho de falha? O que acontece quando [a validação falha / a sessão expira / a permissão é negada]?"*

Depois de todos os cenários: *"Isto cobre por completo [Nome da Feature]? Algo escapou?"* Confirmado → apague a linha de em-andamento.

**Verifique a spec pronta**: aplique o Self-Validation Checklist e o Anti-Pattern Scan de `framework:requirement-quality`. Falhas → corrija com o usuário; uma falha que o usuário deixa em aberto mantém a spec em `draft`, e o Passo 6 não a oferecerá para aprovação. Sinais de ambiguidade → traga à tona via `framework:collaborative-judgment`. As escritas anteriores a este ponto (o frame, cada cenário) só precisam das verificações que um `draft` exige: não sinalize avisos numa spec ainda em andamento.

**Atualizando um arquivo existente** → edite no lugar: mantenha toda linha de `## Links` que não seja placeholder do template e mantenha o seu `status`, exceto que mudar o escopo, os cenários ou os ACs de uma spec `approved` a devolve a `draft` até o Passo 6 reaprová-la. Se o arquivo tem um link `- Design:` que não é o placeholder do template → diga ao usuário que o design vinculado foi feito a partir da spec anterior e pode precisar do `lt-design-blueprint` para reabri-lo.

**PARE:** não avance para a próxima feature até que a atual seja confirmada completa, verificada e escrita.

---

### Passo 6: Atualizar as views geradas

Rode este passo quando as features do escopo desta sessão estiverem escritas, ou quando o usuário parar cedo, para as escritas até então (o resto fica em `## Planned Features`). Regenere as seções derivadas, nunca as edite à mão:

- **Para cada épico tocado nesta sessão**: regenere a tabela de features de `epics/{epic-slug}.md` varrendo todo arquivo `features/*.md` em que `epic` casa, listando só o nome da feature e um resumo de uma linha. **Não leia nem espelhe `status`, `priority` ou `depends_on`**: esses campos vivem só no arquivo da feature. Substitua somente o conteúdo entre os comentários de fronteira da seção gerada: deixe intocados o cabeçalho escrito à mão, Source Materials, Deferred Items e Planned Features.
- **Regenere a tabela de lista de épicos do `index.md`** do mesmo modo, varrendo os cabeçalhos de `epics/*.md`.
- **PARE: esta regeneração só é disparada por uma feature adicionada, removida ou renomeada sob um épico nesta sessão, ou pela verificação de retomada achando uma tabela fora de sincronia com os arquivos de feature, nunca só por mudança de status, prioridade ou dependência.** A edição de status/priority/depends_on de uma feature é uma escrita de arquivo único, sem regeneração a jusante.
- **Acréscimos escritos à mão** (não gerados, anexados direto ao arquivo do épico relevante):
  - Se documentos de origem foram fornecidos no intake, adicione/atualize uma tabela `## Source Materials` mapeando cada documento às features derivadas dele.
  - Adicione uma seção `## Deferred Items` listando o conteúdo intencionalmente excluído do conjunto atual de features, com os motivos.
- Se os standards incluem uma seção Domain Terminology, inclua uma seção `## Glossary` no `index.md` preenchida com esses termos (escrita à mão, não regenerada: revisite só quando a terminologia mudar).

**Aprove as specs prontas**: pegue as specs concluídas nesta sessão (sem linha de em-andamento) que ainda estão em `draft`. As que passam em toda verificação de `framework:requirement-quality` que uma spec `approved` exige → pergunte uma vez, para todas: *"Marcar [specs] como approved (acordadas e prontas para design) ou deixá-las em draft para revisão dos stakeholders?"* Aprovadas → escreva `status: approved` em cada uma, uma edição só de status. Uma spec que falha em alguma verificação permanece `draft`; nomeie a verificação. Nenhuma → pule. **PARE:** o requirement-forge escreve apenas `draft` e `approved` (ou os equivalentes do workflow carregado) e nunca muda nenhum outro status que uma pessoa tenha definido.

Apresente um resumo de conclusão: épicos criados, features especificadas e o seu status, features ainda em andamento ou planejadas, perguntas em aberto, mapa de dependências e o próximo passo sugerido (acionar `lt-design-blueprint` na feature de maior prioridade: nomeie o caminho do arquivo da feature para que a sessão de design possa vinculá-lo). Não escreva aqui o link `Design:` do arquivo da feature: o `lt-design-blueprint` o escreve quando uma sessão de design começa.

---

## Modo autônomo

**Fase 1: execução silenciosa (Passos 2 a 5)**: sem portões de confirmação. Registre toda decisão não óbvia (reestruturação de granularidade, resolução de contradições, decisões de fronteira de épico). Formato: "Decisão: [o quê]. Motivo: [por quê]."

Pare só por **bloqueios genuínos**, situações em que continuar produziria uma spec fundamentalmente errada:
- Entradas contraditórias sem resolução razoável (dois documentos discordam sobre quem é o usuário)
- Conhecimento de domínio faltante que não se pode inferir (a molécula não consegue determinar qual de duas interpretações plausíveis é a correta)
- Escopo tão ambíguo que existem duas estruturas de épico igualmente válidas com decomposições de feature diferentes

NÃO pare por: escolhas de nome, atribuições de prioridade, julgamentos de fronteira de escopo ou redação de AC. Faça a melhor escolha e registre a decisão, inclusive a prioridade, que é atribuída de forma autônoma usando a notação dos standards carregados e revisada na Fase 2.

**Fase 2: revisão**: apresente primeiro o log de decisões, depois a lista de épicos, depois a lista de features por épico, depois as specs de feature uma a uma. O usuário corrige, adiciona ou remove.

**Fase 3: escrita**: as Fases 1 e 2 não escrevem nada. Depois da confirmação, escreva todos os arquivos (cada arquivo de feature completo, com `status: draft`) e então rode o Passo 6 para regenerar as views derivadas e fazer a pergunta de aprovação. As verificações de `framework:requirement-quality` rodam antes de cada escrita.

## Na Alia

- **Onde entra**: no passo IDENTIFICA/REGISTRA do protocolo (engine/orchestration.md), logo depois do brief da Task e antes de `lt-design-blueprint` e do Specialist escrever código, num Client com `codePath`. A spec aprovada vira o insumo da delegação.
- **Quem usa**: a Alia coordenando a entrevista (ela faz o papel de PM/BA e fala com o CEO em rodada curta, com recomendação), ou o Specialist de produto `{client}-{papel}` quando a Alia o delegar. Decisão de risco vai ao CEO uma vez, com recomendação; fato a Alia investiga.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/requirements/` (index.md, epics/, features/). O fechamento passa pelo Quality Gate: spec `draft` não é entrega aprovada.
