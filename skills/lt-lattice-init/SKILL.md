---
name: lt-lattice-init
description: "Experiência guiada de configuração e de verificação de upgrade do Lattice num Client: varre o repositório (codePath), detecta configuração existente e convenções desatualizadas, sugere refiners e upgrades em ordem de prioridade e cria ou reconcilia a config em clients/<id>/squad/knowledge/lattice/. Use no primeiro contato com o Lattice num Client com codePath, ou quando o Lattice for atualizado e for preciso adotar as convenções novas."
trigger: "lattice init, configurar o lattice, inicializar o lattice, começar com o lattice, configurar o lattice para este projeto, verificar upgrades do lattice, atualizar convenções do lattice"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Lattice Init

## Skills necessárias

Leia e aplique as skills nesta ordem:

1. `framework:knowledge-priming` -- Carregar o contexto do projeto para entender o que o projeto é e o que já existe

## Fluxo

### Passo 1: Varrer o projeto

Detecte sinais sobre o projeto para entender o seu formato e o estado atual do Lattice.

**Detecção de linguagem/framework** -- verifique os arquivos na raiz do repositório:
- `package.json` → Node.js / TypeScript
- `tsconfig.json` → TypeScript (confirma em vez de JavaScript)
- `go.mod` → Go
- `pom.xml` ou `build.gradle` ou `build.gradle.kts` → Java ou Kotlin
- `Cargo.toml` → Rust
- `requirements.txt` ou `pyproject.toml` ou `setup.py` → Python
- `Gemfile` → Ruby
- `*.csproj` ou `*.sln` → C# / .NET
- `Package.swift` → Swift

<!-- sincronizado com language-idioms-refiner "Detect the language" -- edite os dois -->

Se vários marcadores de linguagem forem encontrados na raiz do repositório, anote todos e pergunte ao usuário qual é a stack principal antes de continuar.

**Estrutura de diretórios** -- liste os diretórios de topo. Identifique padrões comuns:
- `src/`, `lib/`, `app/` → código-fonte
- `test/`, `tests/`, `spec/` → suítes de teste
- `docs/` → documentação
- `cmd/`, `internal/`, `pkg/` → estrutura de projeto Go
- `domain/`, `infrastructure/`, `application/` → arquitetura em camadas

**Estado existente de `clients/<id>/squad/knowledge/lattice/`** -- verifique quais artefatos do Lattice já existem:
- `clients/<id>/squad/knowledge/lattice/config.yaml` → config central (verifique a chave `language`)
- `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md` → saída do refiner de idiomas da linguagem
- `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md` → saída do knowledge priming
- `clients/<id>/squad/knowledge/lattice/standards/architecture.md` → saída do refiner de arquitetura (clean architecture, hexagonal, monólito modular ou estilo próprio)
- `clients/<id>/squad/knowledge/lattice/standards/clean-code.md` → saída do refiner de clean code
- `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md` → saída do refiner de DDD
- `clients/<id>/squad/knowledge/lattice/standards/review-standards.md` → saída do refiner de review
- Base de contexto → documentos de contexto de feature (conte quantos). Resolva conforme a Config Resolution de `lt-context-anchoring`: `paths.context_base`, senão `clients/<id>/squad/knowledge/lattice/context/`.
- Aprendizados operacionais → aprendizados operacionais acumulados. Resolva conforme a Config Resolution de `lt-learning-harvest`: `paths.operational_learnings`, senão `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md`.
- Log de review → o caminho que uma linha `additional_instructions.review` indicar, senão `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`.
- `clients/<id>/squad/knowledge/lattice/requirements/index.md` → verifique o formato: se as seções de épico e as tabelas de feature estão escritas diretamente dentro dele (sem diretório `epics/` ao lado) e `requirements_layout` está ausente da config, sinalize como **layout legado, upgrade disponível**
- `clients/<id>/squad/knowledge/lattice/verification.yaml` → config de estágios de verificação consumida pelo runner de verificação
- `clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh` → runner de verificação copiado para o projeto

### Passo 2: Apresentar os achados

Apresente:

```
## Resultado da varredura do projeto

**Projeto**: [linguagem/framework detectado] em [raiz do repositório]
**Estrutura**: [diretórios principais encontrados]

### Estado da configuração do Lattice

Modo de execução: **[customizado -- documentos de standards ativos abaixo / defaults embutidos -- funcionalidade completa]**

- `clients/<id>/squad/knowledge/lattice/config.yaml`: [existe / ainda não criado]
- Linguagem: [linguagem detectada / chave language da config / não detectada]
- Idiomas da linguagem: [clients/<id>/squad/knowledge/lattice/standards/language-idioms.md / default embutido]
- Base de conhecimento: [clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md / default embutido]
- Standards de arquitetura: [clients/<id>/squad/knowledge/lattice/standards/architecture.md / default embutido]
- Standards de clean code: [clients/<id>/squad/knowledge/lattice/standards/clean-code.md / default embutido]
- Standards de DDD: [clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md / default embutido]
- Standards de review: [clients/<id>/squad/knowledge/lattice/standards/review-standards.md / default embutido]
- Documentos de contexto: [N encontrados em <base de contexto resolvida> / nenhum]
- Aprendizados de review: [encontrados em <caminho de aprendizados resolvido> / nenhum]
- Log de review: [encontrado em <caminho de log de review resolvido> / nenhum]
- Layout de requisitos: [fragmentado (sharded) / legado, upgrade disponível / não encontrado]
- Suíte de verificação: [clients/<id>/squad/knowledge/lattice/verification.yaml configurado / não configurada] (omita esta linha quando o passo 8 for pulado)
```

**PARE (instalação nova): se não existe nenhum estado em `clients/<id>/squad/knowledge/lattice/` E nenhum layout legado de requisitos foi detectado**, crie o `clients/<id>/squad/knowledge/lattice/config.yaml` mínimo mostrado no Passo 3 e diga ao usuário: "O Lattice está pronto. Ele roda com defaults embutidos e funcionalidade completa. As entrevistas de refiner que fixam as convenções do seu time são opcionais: peça quando quiser." Pule para o Passo 4. Não apresente o menu de customização sem que peçam.

**PARE: se `clients/<id>/squad/knowledge/lattice/config.yaml` e todos os documentos de standards principais existem E nenhum layout legado de requisitos foi detectado:** diga ao usuário "Lattice totalmente configurado." Pule para o Passo 4.

**PARE:** se um layout legado de requisitos foi detectado, não pule só por causa do resto estar pronto: apresente-o como uma lacuna no Passo 3 mesmo com tudo mais totalmente configurado.

### Passo 3: Configuração guiada

Só se chega aqui quando algo precisa de atenção (uma lacuna acima) ou o usuário pediu para customizar. Apresente cada item abaixo como refinamento opcional: o Lattice é totalmente funcional sem nenhum deles.

**Ordem de prioridade**:

1. **Upgrade do layout de requisitos** (se layout legado detectado no Passo 1) -- "Seu índice de requisitos usa um layout antigo que edita à mão um arquivo compartilhado por feature, o que causa conflitos de merge quando várias pessoas trabalham em paralelo. O layout atual fragmenta o índice por épico e gera os rollups a partir dos arquivos de feature, em vez de editar à mão. É uma migração única; não toca no conteúdo de nenhum arquivo de feature além do reapontamento de um link (uma exceção rara é mostrada e confirmada, nunca silenciosa). Esse upgrade só importa se o seu time guarda requisitos neste repositório: times que acompanham requisitos num sistema externo (Jira, Linear etc.) podem pular."
2. **Knowledge-priming-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md` não existe) -- "Captura a identidade do projeto: stack técnica, arquitetura, layout de diretórios, convenções. Todas as outras skills usam esse contexto para decidir melhor."
3. **Language-idioms-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md` não existe) -- "Define como a sua linguagem expressa padrões de engenharia: tratamento de erro, sistema de tipos, nomenclatura, testes, DI. Vários atoms usam isso para adaptar o pseudocódigo padrão à sua linguagem. Entrevista rápida: propõe defaults idiomáticos da linguagem, você confirma ou ajusta."
4. **Architecture-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/architecture.md` não existe E o projeto tem diretório de código-fonte) -- "Define os standards de arquitetura do projeto: estrutura de camadas, regras de dependência, checklist de validação. Suporta vários estilos: clean architecture (padrão), hexagonal / ports & adapters, monólito modular ou estilo próprio."
5. **DDD-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md` não existe E o projeto tem pasta de domínio ou estrutura parecida) -- "Captura regras de design de aggregates, padrões de entidade e convenções de eventos de domínio para que o atom de DDD aplique o seu estilo de modelagem de domínio."
6. **Clean-code-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/clean-code.md` não existe) -- "Ajusta os standards de código: limites de tamanho de função, limiares de complexidade, convenções de nomenclatura. Os defaults funcionam bem na maioria dos projetos, então é opcional."
7. **Review-refiner** (se `clients/<id>/squad/knowledge/lattice/standards/review-standards.md` não existe) -- "Customiza como a molécula de review funciona: regras de carregamento de atoms, níveis de severidade, formato do relatório, regras de escopo. Os defaults funcionam bem na maioria dos projetos, então é opcional."
8. **Setup de verificação** (ofereça sempre que `clients/<id>/squad/knowledge/lattice/verification.yaml` ou `clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh` estiver ausente, exceto quando `clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh` está ausente **e** não existe cópia do runner em nenhum dos locais do sub-passo 3, como num build do Lattice que vem sem ele: pule este passo em silêncio, sem oferta, sem menção e sem a linha "Suíte de verificação" no resumo) -- O portão de "pronto" independente do Lattice, deliberadamente não ligado a nenhuma skill: `clients/<id>/squad/knowledge/lattice/verification.yaml` lista as verificações reais do projeto (build, unitário, integração), um runner copiado para o projeto lê essa config e roda os estágios de forma determinística, e um subagente `lt-verifier` devolve um único veredito leve: as sessões ficam quietas no verde e só ouvem falhas genuínas no vermelho. É uma capacidade adicional, não parte de nenhum fluxo: apresente o que faz, responda dúvidas e deixe o usuário decidir, pois muitos projetos não vão querer gate automatizado.

   Se o usuário aceitar:
   1. Detecte comandos candidatos a partir da stack detectada (ex.: scripts do `package.json`, `go test ./...`, `pytest`, `cargo test`, `dotnet test`). Proponha uma lista de estágios e confirme. Se não detectar nada executável, diga isso e não configure nada: uma lista de estágios vazia só pode produzir resultados de erro.
   2. Escreva `clients/<id>/squad/knowledge/lattice/verification.yaml`: `version: 1`, `runsDir` opcional e um estágio por comando confirmado (`name` + `command`). A verificação sempre para no primeiro estágio que falhar. Incorpore mudanças de diretório de trabalho ou timeouts no próprio comando quando necessário. Referência do schema: o comentário de cabeçalho em `run-verification.sh`.
   3. Copie o runner para `clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh`, a partir da distribuição do Lattice. Localize a origem relativa a como o Lattice está instalado, nunca chute um caminho: plugin do Claude Code → `$CLAUDE_PLUGIN_ROOT/scripts/run-verification.sh`; plugin do Codex → `scripts/run-verification.sh` dois níveis acima do diretório desta skill (plugins do Codex entregam scripts como irmão de `skills/`, não por variável de ambiente: não existe variável de raiz de plugin do Codex); checkout de desenvolvimento do framework (nenhum dos dois se aplica) → `scripts/run-verification.sh` na raiz do repositório. Se exatamente um dos dois artefatos já existe, complete só o que falta.
   4. Ligue o gate: explique que nada roda até que algo o invoque e então ofereça acrescentar este bloco marcado ao arquivo de instruções do projeto. Arquivo-alvo: `CLAUDE.md` se estiver rodando como Claude Code, `AGENTS.md` se estiver rodando como Codex ou outro host que siga a convenção AGENTS.md. Se os dois arquivos já existem no projeto, acrescente nos dois: qualquer host pode ler o projeto depois. Se nenhum existe ainda, crie só o que corresponde ao host atual.

      ```markdown
      <!-- lattice:verification -->
      Before declaring any work done, run this project's verification suite (clients/<id>/squad/knowledge/lattice/verification.yaml): spawn the `lt-verifier` subagent when the host supports subagents; otherwise run `clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh clients/<id>/squad/knowledge/lattice/verification.yaml` and read summary.json from the printed run directory. Green → reply in one line. Red → headline, failed stage name(s), their log paths; never open or paste a log into the session. Never mark work complete while any stage fails.
      <!-- /lattice:verification -->
      ```

      (O bloco acima é texto que vai literalmente para o arquivo de instruções do projeto e fica em inglês, como no original.) Com a confirmação, acrescente-o literalmente entre os marcadores, sem tocar em mais nada do arquivo; pule em silêncio se os marcadores já existirem. Se o usuário recusar, imprima o bloco e diga onde colar depois.

**Para cada lacuna**, apresente ao usuário:
- O que faz (uma frase, a partir das descrições acima)
- Três opções: **Rodar agora**, **Pular para depois** ou **Pular todos os restantes**

**Se o usuário disser "rodar"**:
- Para o upgrade do layout de requisitos → leia `references/requirements-migration.md` e siga esses passos diretamente nesta sessão. Confirme o plano (épicos detectados, arquivos a criar, novo conteúdo do index.md) antes de escrever qualquer coisa.
- Para qualquer refiner → diga ao usuário para invocá-lo: "Acione agora a skill do refiner [nome-do-refiner] para iniciar a entrevista guiada."

**Se o usuário disser "pular"** → Vá para o próximo item na ordem de prioridade.

**Se o usuário disser "pular todos"** → Vá direto ao Passo 4.

**Criação da config**: se `clients/<id>/squad/knowledge/lattice/config.yaml` não existe e o usuário não rodou nenhum refiner (pulou todos), crie o arquivo de config mínimo:

```yaml
# clients/<id>/squad/knowledge/lattice/config.yaml -- Lattice Framework Configuration
# All paths are relative to the repository root.
# Runs on built-in defaults until customized -- refiner interviews are optional (see docs/lattice/configuration.md).

version: 1
language: {detected-language}
paths: {}
```

Se o usuário rodar pelo menos um refiner, o próprio refiner cria ou atualiza o arquivo de config: não é preciso criar aqui. De qualquer forma, preencha a chave `language` com a linguagem detectada quando o arquivo for criado.

### Passo 4: Próximos passos

```
## Tudo pronto

O Lattice está configurado. Este é o fluxo:

1. **Desenhar uma feature**: acione `lt-design-blueprint` -- percorre 5 níveis progressivos de design
2. **Implementar**: acione `lt-code-forge` -- gera código a partir do blueprint com verificações de qualidade embutidas
3. **Refatorar com segurança**: acione `lt-refactor-safely` -- combina primeiro a estrutura-alvo, adiciona proteção de caracterização e melhora o código sem mudar o comportamento
4. **Corrigir um bug**: acione `lt-bug-fix` -- reproduz a falha, adiciona um teste de regressão e aplica o reparo seguro mínimo
5. **Revisar**: acione `lt-review` -- audita o código gerado contra os standards dos atoms

Os atoms (arquitetura, clean-code, DDD, secure-coding etc.) ativam automaticamente durante esses fluxos.
Você também pode usar os atoms isoladamente: eles aplicam verificações conforme o que você está fazendo.
```

Se algum refiner foi pulado no Passo 3, acrescente este lembrete:

```
### Refiners pulados
Você pode rodar estes a qualquer momento para customizar ainda mais o Lattice para o seu projeto:
- [liste os refiners pulados com as skills que os acionam]
```

## Na Alia

- **Onde entra**: no passo de preparação do protocolo (engine/orchestration.md), antes de qualquer delegação técnica num Client com `codePath`. Rodar uma vez por Client, e de novo quando o Lattice for atualizado.
- **Quem usa**: a Alia coordenando, ou o Specialist técnico `{client}-{papel}` quando a Alia o delegar. A Alia lê o `codePath` em `clients/<id>/client.md` e o usa como raiz da varredura do Passo 1.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/` (config.yaml, standards/, verification.yaml, scripts/). O `<id>` é sempre o do Client em atendimento.
- **Quando usar a da casa em vez desta**: para preparar o ambiente da Alia em si (motor, grafo, ferramentas), use `setup-alia`. Para trazer um projeto existente para dentro do studio como Client, use `importar-projeto`. Esta skill só configura a camada Lattice de um Client que já existe.
- **Quality Gate**: a config criada aqui não é entrega; o gate vale para o que for produzido depois, com os standards daqui.
