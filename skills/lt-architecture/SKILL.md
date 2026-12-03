---
name: lt-architecture
description: "Impõe regras de arquitetura ao gerar ou modificar código e valida desenhos propostos antes da aprovação (modo design). O padrão é clean architecture; qualquer estilo de arquitetura é suportado via lt-architecture-refiner. Valida responsabilidades de camada, direção de dependência e restrições estruturais usando as regras carregadas. Use depois do brief da Task e antes do Specialist criar arquivos ou escrever código num Client com codePath, e também ao revisar código gerado quanto à conformidade estrutural."
trigger: "arquitetura, camadas, estrutura, regras de dependência, arquitetura hexagonal, ports and adapters, monolito modular, onion architecture, revisar arquitetura, criar arquivo novo, validar desenho"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Arquitetura

## Resolução de Configuração

**Passo 1: determinar o modo**

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório
2. Verifique a chave `architecture_mode`
   - Se `architecture_mode: custom` → **modo custom**
   - Se ausente, ou outro valor → **modo clean architecture** (padrão)

**Passo 2: carregar a regra de imposição**

- **Modo clean architecture** → Leia `./references/clean-architecture.md` para a instrução de imposição (Checklist de Autovalidação, Varredura de Antipadrões, Sinais de Ambiguidade, princípios estruturais)
- **Modo custom** → Leia `./references/custom-architecture.md` para a instrução de imposição

**Passo 3: carregar o conteúdo da arquitetura**

- **Modo clean architecture:**
  1. Verifique `paths.architecture` em `clients/<id>/squad/knowledge/lattice/config.yaml` em busca de um caminho de documento personalizado.
  2. Se existir um documento nesse caminho → leia-o e verifique no frontmatter YAML o campo `mode`:
     - **`mode: overlay`** (ou sem campo mode): leia primeiro `./references/clean-architecture-defaults.md` e depois aplique por cima as seções do documento personalizado. As seções casam pelo título exato: uma seção personalizada substitui a padrão correspondente; seções novas entram depois dos padrões.
     - **`mode: override`**: o documento personalizado tem precedência total. Ele precisa ser abrangente.
  3. Se o caminho estiver configurado mas não existir documento nele → diga ao usuário qual caminho configurado está faltando e depois leia `./references/clean-architecture-defaults.md`.
  4. Se não houver caminho configurado → leia `./references/clean-architecture-defaults.md`.

- **Modo custom:**
  1. Verifique `paths.architecture` em `clients/<id>/squad/knowledge/lattice/config.yaml` em busca do documento de arquitetura do time
  2. Se encontrado → leia-o. É a única referência, sem padrão.
  3. Se não encontrado → informe: "Nenhum documento de arquitetura encontrado. Acione a skill lt-architecture-refiner e escolha seu estilo de arquitetura para definir os padrões do seu time."

**Passo 4: adaptação de linguagem**

Se `paths.language_idioms` estiver definido na configuração e o documento existir, leia a seção **"Dependency Management"** dele e adapte a imposição da direção de dependência aos idiomas da linguagem (por exemplo, interface no consumidor em Go, containers de DI em Java, trait bounds em Rust). Os idiomas da linguagem têm precedência sobre os padrões em pseudocódigo.

## Imposição

**PARE depois de gerar cada componente.** Leia o **Checklist de Autovalidação** e a **Varredura de Antipadrões** da regra de imposição carregada (clean-architecture.md ou custom-architecture.md) e aplique-os.

**Checagens específicas do projeto:** se o documento de conteúdo de arquitetura (carregado no Passo 3) contiver uma seção **Validation Checklist** (§6), aplique essas checagens como validação adicional específica do projeto depois do checklist da regra de imposição.

## Modo Design

Quando acionada durante o design, sem código sendo escrito e com uma molécula de planejamento validando um artefato de design proposto, aplique a mesma regra de imposição como checagem prospectiva:

1. Tome o artefato proposto (lista de componentes, atribuição de camadas, fluxo de dados ou conjunto de contratos) como a unidade de validação.
2. Avalie-o contra o **Checklist de Autovalidação** e a **Varredura de Antipadrões** da regra de imposição carregada, mais o Validation Checklist específico do projeto, se houver, antes de o artefato ser apresentado para aprovação do usuário.
3. Relate as violações como achados concretos sobre o artefato ("O componente X alcança da camada A para a camada C, pulando B"), não como conselho genérico. Resolva-as pelo design.
4. **PARE:** não pule a avaliação do checklist alegando que ainda não existe código: a estrutura proposta é o que está sendo validado.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, quando o Specialist `{client}-{papel}` vai criar arquivos ou escrever código, e no modo design antes de o desenho ir ao Quality Gate. Os achados alimentam o Quality Gate.
- **Quem usa**: o Specialist técnico (arquiteto, dev) em Client com `codePath` em `clients/<id>/client.md`. A Alia coordenando só confere a declaração "Passa em lt-architecture".
- **Onde grava**: configuração em `clients/<id>/squad/knowledge/lattice/config.yaml` (`architecture_mode`, `paths.architecture`); documento de arquitetura do time e decisões em `clients/<id>/squad/knowledge/lattice/`.
