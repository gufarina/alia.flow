# Migração do layout de requisitos

Leia este arquivo somente quando o Passo 3 de `lt-lattice-init` tiver confirmado que o usuário quer migrar um `clients/<id>/squad/knowledge/lattice/requirements/index.md` legado para o layout fragmentado (sharded). Siga estes passos em ordem. É uma transformação única e mecânica: sem entrevista e sem julgamento de conteúdo além do caso de divisão ambígua no Passo 3 abaixo.

## 1. Detectar o plano

Leia `clients/<id>/squad/knowledge/lattice/requirements/index.md`. Para cada seção `### [Nome do Épico]` encontrada, registre: nome do épico, descrição (o parágrafo antes da tabela de features) e cada linha de feature da tabela.

Para cada linha de feature encontrada, abra também o arquivo daquela feature e leia o seu próprio frontmatter `epic:`. Registre qualquer divergência entre esse valor e a seção de épico sob a qual a linha estava no índice antigo: não resolva aqui, só registre para o Passo 2.

## 2. Apresentar o plano

Mostre ao usuário:
- Os épicos detectados e o novo arquivo em que cada um vai se tornar (`clients/<id>/squad/knowledge/lattice/requirements/epics/{epic-slug}.md`)
- Que o `index.md` será reescrito na forma fina de apex
- Que a linha `Epic index:` em `## Links` de cada arquivo de feature será reapontada de `../index.md` para `../epics/{epic-slug}.md`
- Que `clients/<id>/squad/knowledge/lattice/config.yaml` ganhará `requirements_layout: sharded`
- **Qualquer divergência de posicionamento de épico encontrada no Passo 1**: para cada uma, nomeie a feature, o valor do seu próprio frontmatter `epic:` e a seção de épico sob a qual ela estava no índice antigo. **PARE: peça ao usuário para resolver cada uma explicitamente**: manter o valor `epic:` do arquivo da feature (arquivá-la sob esse épico), ou atualizar o `epic:` do arquivo da feature para casar com o posicionamento antigo. Não adivinhe nem prefira um dos lados em silêncio.

**PARE: não escreva nada até o usuário confirmar este plano, incluindo cada divergência de posicionamento de épico.**

## 3. Criar os arquivos de épico

Para cada épico detectado, escreva `clients/<id>/squad/knowledge/lattice/requirements/epics/{epic-slug}.md` usando o template de arquivo de épico em `references/output-templates.md` de `lt-requirement-forge`: cabeçalho (nome, descrição, sem campo `status:`) mais a tabela de features preenchida com as linhas recém-extraídas, usando a atribuição de épico *resolvida* de cada feature no Passo 2. Mantenha na tabela só o nome da feature e o resumo de uma linha: descarte quaisquer valores de Status/Prioridade/Depende De das linhas antigas; esses campos vivem apenas no frontmatter do próprio arquivo de cada feature, intocado por esta migração. Envolva a tabela nos comentários de fronteira de seção gerada.

Se o `index.md` antigo tinha uma seção `## Source Materials` ou `## Deferred Items` cujo conteúdo pertence a um único épico, mova-a para o arquivo desse épico. **PARE: se o conteúdo abrange vários épicos ou a divisão é ambígua, pergunte ao usuário em vez de adivinhar.**

## 4. Reescrever o índice apex

Reescreva `clients/<id>/squad/knowledge/lattice/requirements/index.md` na forma fina de apex (veja `references/output-templates.md` de `lt-requirement-forge`): Definições, Glossário se existir, e uma tabela gerada com a lista de épicos apontando para os novos arquivos de épico.

## 5. Corrigir os back-links

Para cada arquivo em `clients/<id>/squad/knowledge/lattice/requirements/features/`, atualize `## Links` → `Epic index:` para apontar para `../epics/{epic-slug}.md` em vez de `../index.md`. Para qualquer feature em que a resolução de divergência do Passo 2 escolheu atualizar o próprio frontmatter `epic:` da feature, aplique essa mudança agora: é a única edição de conteúdo além da linha de link, e só acontece onde o usuário confirmou explicitamente.

## 6. Gravar o marcador na config

Adicione `requirements_layout: sharded` a `clients/<id>/squad/knowledge/lattice/config.yaml`. Crie o arquivo se não existir; preserve todas as chaves existentes se existir.

## 7. Confirmar

Resuma o que mudou: épicos criados, `index.md` reescrito, arquivos de feature reapontados, config atualizada. O conteúdo próprio de nenhum arquivo de feature foi modificado além da linha de link `Epic index:`, exceto onde o Passo 2 trouxe uma divergência de posicionamento de épico e o usuário escolheu atualizar o frontmatter `epic:` de uma feature: liste esses arquivos explicitamente aqui.
