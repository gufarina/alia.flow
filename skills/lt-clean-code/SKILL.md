---
name: lt-clean-code
description: "Aplica princípios de código limpo ao gerar ou modificar código de implementação: foco da função, clareza de nomes, controle de complexidade, tratamento de erros e estilo autodocumentado. Use quando o Specialist técnico for escrever ou alterar código num Client com codePath, depois do brief da Task e antes de entregar ao Quality Gate. Governa o ofício de escrever unidades individuais de código, não arquitetura (lt-architecture), não postura de segurança (lt-secure-coding), não estrutura de testes (lt-test-quality) e não fluxos de refatoração (lt-refactor-safely)."
trigger: "código limpo, qualidade de código, diretrizes de código, qualidade de implementação, clean code, revisar função, nomes ruins, função grande demais"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---
# Código Limpo

## Resolução de Configuração

Os projetos podem personalizar os padrões desta skill. Ordem de resolução:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se existir, verifique `paths.clean_code` em busca de um caminho de documento personalizado.
3. Se existir um documento personalizado nesse caminho, leia-o e verifique no frontmatter YAML o campo `mode`:
   - **`mode: override`**: o documento personalizado tem precedência total. Use-o no lugar dos padrões embutidos. Ele precisa ser abrangente: trate-o como a única referência.
   - **`mode: overlay`** (ou sem campo mode): leia primeiro `./references/defaults.md` embutido e depois aplique por cima as seções do documento personalizado. Uma seção personalizada substitui a seção padrão correspondente (casada pelo título exato); seções novas entram depois dos padrões.
4. Se um caminho personalizado estiver configurado mas não existir documento nele, diga ao usuário qual caminho configurado está faltando e use `./references/defaults.md` como alternativa.
5. Se não houver arquivo de configuração ou chave `paths.clean_code`, leia `./references/defaults.md`.
6. **Adaptação de linguagem**: se `paths.language_idioms` estiver definido na configuração e o documento existir, leia-o e adapte os padrões usando estas seções:
   - **"Error Handling"** → adapte os padrões do §8 (Tratamento de Erros) aos idiomas da linguagem. Os idiomas da linguagem têm precedência sobre os padrões em pseudocódigo.
   - **"Type System & Object Model"** → adapte a orientação de coesão do §1 (Responsabilidade Única) às construções da linguagem (por exemplo, struct vs classe).
   - **"Naming Conventions"** → adapte os padrões do §4 (Nomes Significativos) às convenções da linguagem.
   - **"Parameter & Function Design"** → adapte o §2 (Funções Pequenas e Focadas) e o §5 (Design de Parâmetros) às capacidades da linguagem.
   - **"Dependency Management"** → adapte os padrões de injeção de dependência do §9 (Código Fácil de Testar) aos idiomas da linguagem.

## Checklist de Autovalidação

**PARE depois de gerar cada componente. Verifique TODAS as checagens. Corrija toda checagem que falhar antes de apresentar. Decisões de julgamento → apresente opções (veja Sinais de Ambiguidade).**

1. **RESPONSABILIDADE ÚNICA**: Você consegue descrever cada função sem "e"? Se não → extraia uma função separada.
2. **TAMANHO**: Cada função está abaixo do limite do documento carregado (~20 linhas por padrão)? Se não → extraia uma suboperação para uma função nomeada própria.
3. **COMPLEXIDADE**: A complexidade ciclomática está abaixo do limite do documento carregado (~10 por padrão)? Se não → achate com uma cláusula de guarda ou extraia um ramo.
4. **NÍVEL DE ABSTRAÇÃO**: Cada função opera em um único nível de abstração? Se lógica de alto nível se mistura com detalhe de baixo nível → extraia o detalhe.
5. **NOMES**: O nome de cada função/variável revela a intenção sem precisar do contexto ao redor? Se não → renomeie para ser autodocumentado.
6. **PARÂMETROS**: A quantidade de parâmetros está abaixo do limite do documento carregado (4 por padrão)? Se não → agrupe os parâmetros num objeto.
7. **OBSESSÃO POR PRIMITIVOS**: Uma string/número/booleano ficaria mais claro como um tipo nomeado? Se sim → introduza um objeto de parâmetros ou um wrapper tipado.
8. **TRATAMENTO DE ERROS**: Toda operação que pode falhar tem tratamento explícito com mensagem acionável? Ele está no nível certo?

**Checagens específicas do projeto**: se o documento carregado (pela Resolução de Configuração) contiver uma seção Validation Checklist (§10 do template clean-code-refiner), aplique essas checagens como validação adicional específica do projeto depois do checklist acima.

Todas as checagens passaram → declare "Passa em lt-clean-code. [próximo passo]."

## Varredura Ativa de Antipadrões

Depois do checklist, procure cada um destes. Qualquer caixa que você puder marcar → corrija antes de apresentar.

- [ ] **Função Deus**: uma função passa de ~30 linhas fazendo várias coisas; descrevê-la exige "e" → extraia funções focadas.
- [ ] **Aninhamento Profundo**: três ou mais níveis de indentação → achate com retornos antecipados / cláusulas de guarda.
- [ ] **Nomes Enigmáticos**: variáveis como `d`, `tmp2`, `processData` → renomeie para revelar a intenção.
- [ ] **Listas de Parâmetros Longas**: cinco ou mais parâmetros → agrupe num objeto ou divida a função.
- [ ] **Abstração Prematura**: um utilitário extraído de apenas dois blocos parecidos → mantenha inline até a Regra dos Três (terceira instância com o mesmo motivo para mudar).
- [ ] **Erros Engolidos**: blocos catch vazios, mensagens genéricas "algo deu errado", retornos nulos silenciosos → trate explicitamente.
- [ ] **Comentário como Desodorante**: um comentário explica código confuso em vez de o código ser corrigido → renomeie para se autodocumentar; mantenha só comentários de "por quê" e remova os de "o quê".
- [ ] **Efeitos Colaterais Ocultos**: uma função chamada `getX` também grava um cache ou envia notificações → renomeie ou separe a responsabilidade.
- [ ] **Código Morto**: blocos comentados, imports não usados, ramos inalcançáveis → apague (o controle de versão preserva o histórico).
- [ ] **Lógica Intestável**: efeitos colaterais emaranhados com regra de negócio; o teste unitário exige mockar I/O → empurre os efeitos colaterais para a fronteira, extraia funções puras, injete dependências.

## Sinais de Ambiguidade

Existem vários resultados válidos. Apresente as opções em vez de escolher em silêncio. Se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela. Veja `./references/defaults.md` para a orientação de resolução de cada sinal abaixo.

- **Responsabilidade Única**: duas operações sequenciais fortemente acopladas podem ser uma só responsabilidade (um pipeline), não duas. O teste do "e" pega violações verdadeiras E falsos positivos.
- **Tamanho da Função**: tamanho perto do limite (20 a 30 linhas) com um propósito claro: extrair pode criar cinco funções menores e pouco claras. Apresente o tradeoff.
- **DRY vs Abstração Prematura**: dois blocos idênticos podem servir a propósitos diferentes e divergir de forma independente. Até aparecer uma terceira instância com o mesmo motivo para mudar, isso é genuinamente ambíguo.
- **Estratégia de Tratamento de Erros**: exceção vs tipo Result vs códigos de erro depende do idioma da linguagem e da convenção do time, não de regras universais.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na execução, quando a Alia delega a um Specialist técnico `{client}-{papel}` que vai escrever ou alterar código. Depois, o autocheck acima alimenta o Quality Gate.
- **Quem usa**: o Specialist técnico (dev, qa, refactor) em Client com `codePath` em `clients/<id>/client.md`. A Alia coordenadora só confere se o Specialist declarou "Passa em lt-clean-code".
- **Onde grava**: a configuração fica em `clients/<id>/squad/knowledge/lattice/config.yaml` (chave `paths.clean_code`); decisões de ambiguidade registradas em `clients/<id>/squad/knowledge/lattice/`.
