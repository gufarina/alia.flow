---
name: lt-architecture-refiner
description: "Conduz uma conversa estruturada para definir os princípios de arquitetura de um repositório. Suporta vários estilos: clean architecture (padrão), hexagonal / ports & adapters, monolito modular ou personalizado. Produz o documento formal de arquitetura que o átomo lt-architecture usa. Use na abertura de um Client com codePath, antes de o Specialist técnico escrever código, ou ao definir os padrões de arquitetura."
trigger: configurar arquitetura, definir camadas, princípios de arquitetura, me ajuda a definir minha arquitetura, arquitetura hexagonal, monolito modular, ports and adapters, definir o estilo de arquitetura
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de Arquitetura

## Passo 0: Escolha do estilo

Antes de qualquer coisa, pergunte ao usuário qual estilo de arquitetura o time usa:

"Qual estilo de arquitetura seu time usa?

1. **Clean Architecture** (padrão): camadas (Domain, Application, Interface, Infrastructure), inversão de dependência, separação comando/consulta
2. **Hexagonal / Ports & Adapters**: domínio central cercado por portas, adaptadores do lado de fora
3. **Monolito modular**: fatias verticais, cada módulo é dono das próprias camadas
4. **Personalizado / Definir do zero**: você descreve as camadas e as regras"

**Ramificação:**

- **Opção 1** → siga o fluxo de clean architecture abaixo (a entrevista existente). Template: `./assets/template-clean-arch.md`. Saída: `clients/<id>/squad/knowledge/lattice/standards/architecture.md`. Chave de configuração: `paths.architecture`. Não precisa da chave `architecture_mode` (o padrão é `clean`).
- **Opções 2 a 4** → siga o fluxo genérico de arquitetura. Template: `./assets/template-generic.md`. Saída: `clients/<id>/squad/knowledge/lattice/standards/architecture.md`. Chave de configuração: `paths.architecture`. Além disso, defina `architecture_mode: custom` em `clients/<id>/squad/knowledge/lattice/config.yaml`.

O restante deste documento descreve o **fluxo de clean architecture** (Opção 1). Para o **fluxo genérico** (Opções 2 a 4), leia `./assets/template-generic.md` e siga seus comentários `<!-- INTERVIEW GUIDANCE: -->`. A abordagem de facilitação, o estilo de conversa, a montagem da saída e as verificações de qualidade abaixo valem para os dois fluxos: troque pelo template, caminho de saída e chave de configuração apropriados.

## O que isto produz

**Para clean architecture (Opção 1):**

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/architecture.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` → `paths.architecture`)
- **Dois modos**:
  - **Overlay** (`mode: overlay`): um documento enxuto com apenas as seções que diferem dos padrões. O átomo de arquitetura lê primeiro seus padrões embutidos de clean architecture e depois aplica por cima as seções deste documento. Este é o caso comum esperado.
  - **Override** (`mode: override`): um documento autônomo abrangente que substitui por completo os padrões embutidos do átomo. Para times que querem definir a clean architecture do zero.
- **Modo padrão**: Overlay. Produz apenas o que o usuário quer mudar
- **Chave de configuração**: `paths.architecture` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Template**: Leia `./assets/template-clean-arch.md` para a estrutura completa do documento, o conteúdo padrão e os comentários de orientação da entrevista

**Para os outros estilos (Opções 2 a 4):**

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/architecture.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` → `paths.architecture`)
- **Modo**: Sempre `override`. Não há padrões embutidos para sobrepor nos estilos diferentes de clean architecture
- **Chave de configuração**: `paths.architecture` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Configuração adicional**: define `architecture_mode: custom` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Template**: Leia `./assets/template-generic.md` para a estrutura do documento e os comentários de orientação da entrevista

## Antes de começar

### Verifique se há documentos existentes

Antes de iniciar a entrevista, verifique se já existe um documento customizado:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` e confira `paths.architecture`.
2. Se o caminho relevante existir (conforme o estilo escolhido no Passo 0), leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento de arquitetura customizado. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **acrescentar a ele** (novas seções)?"
   - Revisar: carregue o documento existente, percorra apenas as seções que o usuário quer mudar e atualize no lugar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
   - Acrescentar: pule para a parte "Novas seções" da entrevista.
3. Se não houver config nem documento existente, siga o fluxo completo de entrevista.

### Varra o repositório

Procure sinais que alimentem a conversa:

- **Estrutura de diretórios**: o `src/` (ou equivalente) já tem camadas? Como se chamam?
- **Padrões existentes**: já há controllers, services, repositories, providers? Quais convenções de nomes estão em uso?
- **Padrões de DI**: há container de DI, injeção manual ou injeção fornecida pelo framework?
- **Docs de arquitetura**: alguma documentação de arquitetura existente (ADRs, seções do README)?
- **Framework**: qual framework está em uso? (NestJS, Spring, Django etc.) Isso afeta as convenções de nomes e os padrões comuns.

Compartilhe os achados relevantes com o usuário no começo: "Percebi que seu projeto já tem [estrutura X]. Vou usar isso como contexto."

Se o projeto for novo e sem código, siga com os padrões puros como ponto de partida.

## Escolha do modo

A primeira decisão da conversa. Apresente as três opções:

"Como você gostaria de definir seus princípios de arquitetura?

1. **Customizar seções específicas** (overlay): mantém os padrões e muda só o que difere no seu projeto. Produz um documento enxuto. A maioria dos times escolhe esta.
2. **Definir tudo do zero** (override): percorre todas as seções e produz um documento autônomo abrangente.
3. **Acrescentar só seções específicas do projeto** (overlay com adições): mantém todos os padrões como estão e acrescenta novas seções para as regras específicas do seu time.

Os padrões cobrem bem a clean architecture padrão. A Opção 1 é recomendada, a menos que sua arquitetura seja fundamentalmente diferente."

Mapeie a escolha:
- Opções 1 e 3 → `mode: overlay`
- Opção 2 → `mode: override`

## Abordagem de facilitação

### Estilo de conversa

- **Uma seção por vez.** Não despeje todas as perguntas de uma vez. Percorra o template em sequência.
- **Padrões primeiro.** Em cada seção, resuma brevemente o padrão e pergunte se corresponde. Não leia o padrão inteiro literalmente: resuma os pontos-chave e pergunte.
- **Registre decisões, não a discussão.** O documento de saída se lê como uma especificação, não como ata de reunião. "Conversamos sobre X e decidimos Y" está errado. "Y" está certo.
- **Sonde, não interrogue.** Use as perguntas de aprofundamento dos comentários de orientação do template como acompanhamento quando a resposta do usuário for ambígua, não como checklist.

### Para o modo overlay

Isto deve ser rápido. Muitas seções serão "manter como está".

1. Apresente brevemente o padrão de cada seção (um resumo de 2 a 3 frases, não o conteúdo completo).
2. Pergunte: "Isto corresponde ao seu projeto, ou você gostaria de mudar?"
3. Se o usuário disser que corresponde → pule (a seção NÃO aparecerá na saída).
4. Se o usuário quiser mudanças → aprofunde nessa seção, converse sobre os detalhes, registre as mudanças.
5. No fim, pergunte: "Quer acrescentar alguma seção que não está nos padrões?" (ex.: convenções de nomes, regras específicas de framework).
6. Só as seções que o usuário mudou ou acrescentou aparecem no documento de saída.

### Para o modo override

Este é minucioso. Cada seção recebe atenção e aparece na saída.

1. Percorra cada seção em detalhe completo.
2. O usuário confirma, modifica ou substitui cada seção.
3. Todas as seções aparecem na saída: os padrões nas que não mudaram, a versão do usuário nas que mudaram.

### Cenários comuns

- **"Concordo com tudo"** → Nenhum documento customizado é necessário. Diga ao usuário: "Os padrões embutidos já estão ativos e correspondem às suas preferências. Não precisa de documento customizado: o átomo de arquitetura usará os padrões de clean architecture automaticamente."
- **"Concordo, exceto uma seção"** → Modo overlay, entreviste só essa seção.
- **"Usamos CQRS"** → Overlay §3.2 + §4 (são acopladas: o CQRS muda o padrão de serviço, o que muda os dois fluxos).
- **"Não usamos Providers"** → Overlay §3.4 + §4.2 + §4.3 + §6 (a remoção do Provider se propaga pelo fluxo de consulta e pela validação).
- **"Temos camadas extras"** → Overlay §1 + §2 + §3 (as novas camadas precisam de responsabilidades, posição de dependência e regras por camada).

## Guia de entrevista seção a seção

Leia `./assets/template-clean-arch.md` (para clean architecture) ou `./assets/template-generic.md` (para os outros estilos) e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção. Esses comentários contêm as perguntas específicas, as perguntas de aprofundamento e o que é customizável versus fixo.

### Tabela de dependência entre seções

Decisões em seções iniciais afetam as posteriores. Quando o usuário mudar uma seção inicial, sinalize as seções dependentes:

| Decisão em | Afeta | Como |
|------------|-------|------|
| §1 Nomes das camadas | Todas as seções | Os nomes precisam ser consistentes em todo lugar |
| §1 Camadas extras | §2 (diagrama), §3 (regras por camada) | As novas camadas precisam de posição de dependência e regras |
| §3.2 Padrão de serviço (unificado vs CQRS) | §4.1, §4.2 | O CQRS usa handlers separados em vez de serviço unificado |
| §3.4 Padrão Provider (sim/não) | §4.2, §4.3, §6 | Sem Provider → as leituras passam pelo Repository; a tabela comparativa e o checklist mudam |

Quando uma dependência for acionada, avise o usuário: "Como você mudou [X], devemos revisar também [Y], que é afetada por essa decisão."

### Fluxo por seção específico do overlay

Para cada uma das 6 seções padrão:

1. Resuma os pontos-chave da seção em 2 a 3 frases.
2. Pergunte: "Isto corresponde ao seu projeto?"
3. **Sim** → passe para a próxima seção. Esta seção não aparecerá na saída.
4. **Não** → aprofunde nos detalhes da seção usando a orientação do template. Produza a versão do usuário.
5. Depois das 6 seções, pergunte sobre novas seções.

### Fluxo por seção específico do override

Para cada uma das 6 seções padrão:

1. Apresente o conteúdo completo da seção.
2. Pergunte: "Isto funciona como está, ou você gostaria de modificar?"
3. **Como está** → inclua o conteúdo padrão na saída sem mudanças.
4. **Modificar** → converse sobre as mudanças, produza a versão modificada.
5. Depois das 6 seções, pergunte sobre novas seções.
6. Todas as seções vão na saída.

## Montagem da saída

### Para o modo overlay

1. Frontmatter YAML: `mode: overlay`
2. Texto de preâmbulo de overlay (do template)
3. Sumário listando apenas as seções incluídas
4. Apenas as seções que o usuário mudou ou acrescentou
5. Cada seção deve ser autônoma: é uma substituição completa daquela seção nos padrões. Não escreva diffs nem seções parciais.
6. Os títulos de seção devem coincidir exatamente com os de `clean-architecture-defaults.md` (o átomo associa as seções pelo título)
7. As novas seções (§7+) entram depois das seções padrão
8. Rodapé com nome do projeto, data e modo

### Para o modo override

1. Frontmatter YAML: `mode: override`
2. Texto de preâmbulo de override (do template)
3. Sumário completo (todas as 6+ seções)
4. Todas as seções: padrões nas que não mudaram, versão do usuário nas que mudaram, novas seções no fim
5. Rodapé com nome do projeto, data e modo

### Para os dois modos

Remova da saída todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação limpa.

**Determine o caminho de saída:**

1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.architecture`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/architecture.md`.

Vale o mesmo para todos os estilos: tanto as customizações de clean architecture quanto os outros estilos gravam em `paths.architecture`.

**Escreva o documento:**
1. Crie o diretório `clients/<id>/squad/knowledge/lattice/standards/` (e o pai `clients/<id>/squad/knowledge/lattice/`) se não existir.
2. Escreva o documento no caminho determinado.

**Atualize a configuração:**

Para clean architecture (Opção 1):
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com:
   ```yaml
   paths:
     architecture: clients/<id>/squad/knowledge/lattice/standards/architecture.md
   ```
2. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir mas não tiver `paths.architecture`, adicione a chave. Preserve todo o conteúdo existente.
3. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e já tiver a chave, não há mudança de config.

Para os outros estilos (Opções 2 a 4):
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com:
   ```yaml
   paths:
     architecture: clients/<id>/squad/knowledge/lattice/standards/architecture.md
   architecture_mode: custom
   ```
2. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir, adicione ou atualize:
   - `paths.architecture` apontando para o caminho de saída
   - `architecture_mode: custom`
   - Preserve todo o conteúdo existente.

**Confirme ao usuário:**

Para clean architecture:
"Seu documento de arquitetura foi escrito em `[CAMINHO]` no modo **[overlay|override]**. O átomo de arquitetura agora o usará [por cima dos padrões de clean architecture | no lugar dos padrões de clean architecture]."

Para os outros estilos:
"Seu documento de arquitetura foi escrito em `[CAMINHO]` com `architecture_mode: custom`. O átomo de arquitetura o usará como o único padrão de arquitetura do seu projeto."

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

### Verificações do modo overlay

- [ ] Cada seção incluída é autônoma e completa (não é um diff nem uma seção parcial)
- [ ] Os títulos das seções coincidem exatamente com os de `defaults.md` (para o átomo associar as seções)
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: overlay`
- [ ] Só as seções mudadas/acrescentadas estão incluídas: as que não mudaram foram omitidas

### Verificações do modo override

- [ ] Toda seção do template está presente (§1 a §6, mais as novas seções)
- [ ] Os nomes das camadas são consistentes em todas as seções
- [ ] O diagrama de dependências (§2) corresponde à tabela de camadas (§1)
- [ ] Os exemplos de código usam pseudocódigo (agnóstico de linguagem, no mesmo estilo de defaults.md)
- [ ] O checklist de validação (§6) é consistente com as regras definidas em §3 e §4
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: override`
- [ ] O documento é legível como especificação autônoma

### Verificações do fluxo genérico (Opções 2 a 4)

- [ ] O documento tem `mode: override` no frontmatter
- [ ] As seções §1 a §7 estão presentes (§8 Ambiguity Signals é opcional, mais as novas seções)
- [ ] Os nomes das camadas são consistentes em todas as seções
- [ ] O diagrama de dependências (§2) corresponde à tabela de camadas (§1)
- [ ] A §6 (Validation Checklist) contém pelo menos 3 verificações concretas e verificáveis
- [ ] A §7 (Anti-Patterns) contém pelo menos 3 antipadrões com sintoma e correção
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O documento é legível como especificação autônoma
- [ ] A config tem `architecture_mode: custom` definido

### Os dois modos (todos os fluxos)

- [ ] O frontmatter é YAML válido com o valor de modo correto
- [ ] O documento é markdown bem formatado
- [ ] O arquivo de config (`clients/<id>/squad/knowledge/lattice/config.yaml`) foi atualizado corretamente
- [ ] O caminho de saída existe e é gravável

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), antes de o Specialist técnico escrever código num Client com `codePath`, quando o Client ainda não tem `standards/architecture.md` ou quer mudar o estilo de arquitetura.
- **Quem usa**: a Alia coordenando a abertura do Client, ou o Specialist técnico (`{client}-{papel}`) de arquitetura. O `codePath` sai de `clients/<id>/client.md`.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/architecture.md`, mais `paths.architecture` (e `architecture_mode: custom` nos estilos 2 a 4) em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Conferência**: o documento é um Artifact que resolve em disco e passa pelo Quality Gate (`engine/governance/quality-gate.md`) no passo 5 (FECHA). Escolha de estilo de arquitetura que mexe em contrato do motor é decisão com risco: a Alia pergunta ao CEO uma vez, com recomendação.
