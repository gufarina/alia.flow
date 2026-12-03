---
name: lt-secure-coding
description: "Aplica pensamento orientado a segurança ao gerar ou modificar código: consciência de fronteira de confiança, validação de entrada, prevenção de injeção, gestão de segredos e autorização em profundidade. Use depois do brief da Task e antes do Specialist escrever código que trate entrada de usuário, autenticação, autorização, consultas a banco, APIs externas ou operações de arquivo num Client com codePath. Governa a postura de segurança do código gerado, não arquitetura (lt-architecture) nem ofício de código (lt-clean-code)."
trigger: "revisão de segurança, proteger isto, checar vulnerabilidades, fronteira de confiança, validação de entrada, OWASP, injeção de SQL, segredos no código, autorização"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Código Seguro

## Resolução de Configuração

Os projetos podem personalizar os padrões desta skill. Ordem de resolução:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se encontrado, verifique `paths.secure_coding` em busca de um caminho de documento personalizado.
3. Se existir um documento personalizado nesse caminho, leia-o e verifique no frontmatter YAML o campo `mode`:
   - **`mode: override`**: o documento personalizado tem precedência total. Use-o no lugar dos padrões embutidos. Ele precisa ser abrangente: trate-o como a única referência.
   - **`mode: overlay`** (ou sem campo mode): leia primeiro `./references/defaults.md` embutido e depois aplique por cima as seções do documento personalizado. Uma seção personalizada substitui a seção padrão correspondente (casada pelo título exato); seções novas entram depois dos padrões.
4. Se um caminho personalizado estiver configurado mas não existir documento nele → diga ao usuário qual caminho configurado está faltando e use `./references/defaults.md` como alternativa.
5. Se não houver arquivo de configuração ou chave `paths.secure_coding`, leia `./references/defaults.md`.
6. **Adaptação de linguagem**: se `paths.language_idioms` estiver definido na configuração e o documento existir, leia a seção **"Error Handling"** dele e adapte os padrões de mensagem de erro do §2 (Padrões de Validação de Entrada) aos idiomas da linguagem. Os idiomas da linguagem têm precedência sobre os padrões em pseudocódigo.

## Checklist de Autovalidação

**PARE depois de gerar cada componente. Verifique TODAS as checagens antes de continuar. Uma checagem claramente falhou → corrija o código antes de apresentar. Uma checagem é decisão de julgamento com várias abordagens válidas (veja Sinais de Ambiguidade) → sinalize: apresente opções e raciocínio em vez de escolher em silêncio.**

1. **FRONTEIRAS DE CONFIANÇA**: Onde o código confiável encontra dados não confiáveis? Todas as fronteiras estão identificadas de forma explícita?
2. **VALIDAÇÃO DE ENTRADA**: Toda entrada externa é validada na fronteira com uma lista de permissão (allowlist) antes de chegar à lógica de negócio?
3. **SEGURANÇA DE CONSULTAS**: Todas as consultas ao banco são parametrizadas? Há concatenação de strings na montagem de consultas?
4. **SEGURANÇA DE COMANDOS**: Há execução de shell/comando? Se sim, a entrada está estritamente em allowlist?
5. **SEGREDOS**: Há chaves de API, senhas, tokens ou strings de conexão no código? Se sim → mova para variáveis de ambiente ou um gerenciador de segredos.
6. **CODIFICAÇÃO DE SAÍDA**: A saída é codificada de forma apropriada ao contexto de renderização (HTML, JSON, URL)?
7. **AUTORIZAÇÃO**: A autorização é verificada na camada de serviço, não só no controller? Todo endpoint impõe privilégio mínimo?
8. **MENSAGENS DE ERRO**: As mensagens de erro expostas aos usuários evitam revelar detalhe interno (stack traces, consultas SQL, caminhos de arquivo)?
9. **DEPENDÊNCIAS**: Cada novo pacote de terceiros é necessário? As versões estão fixadas ou restritas? Algum pacote sabidamente vulnerável está sendo adicionado?

Todas as checagens passaram → declare "Passa em lt-secure-coding. [próximo passo]."

## Varredura Ativa de Antipadrões

**PARE:** Depois de verificar o checklist acima, varra a saída em busca de cada antipadrão abaixo. Qualquer caixa que você puder marcar → corrija antes de apresentar o código.

- [ ] **Confiar em Toda Entrada**: nenhuma validação nos parâmetros da requisição; os dados fluem direto para a lógica de negócio → valide na fronteira com allowlist.
- [ ] **Concatenação de String em SQL**: entrada do usuário interpolada numa consulta SQL → use consulta parametrizada ou o query builder do ORM.
- [ ] **Segredos Fixos no Código**: chave de API, senha ou token no código-fonte → use variável de ambiente ou gerenciador de segredos.
- [ ] **Autorização Ausente**: a autenticação é checada no login mas não reverificada no nível de serviço ou de recurso → cheque em todas as camadas.
- [ ] **Permissões Amplas Demais**: acesso de admin concedido onde somente leitura bastaria → aplique privilégio mínimo.
- [ ] **Redirecionamentos Não Validados**: uma URL controlada pelo usuário usada num redirecionamento → use allowlist de destinos permitidos.
- [ ] **Mensagens de Erro Verbosas**: stack trace ou SQL numa resposta de API → devolva uma mensagem genérica; registre os detalhes no servidor.
- [ ] **Log de Dados Sensíveis**: senhas, tokens ou PII em arquivos de log → registre o evento, não o valor; mascare campos sensíveis.

## Sinais de Ambiguidade

As checagens aqui costumam ter vários resultados válidos. Ao encontrar uma, apresente as opções em vez de escolher em silêncio. Se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela.

- **Escopo da Fronteira de Confiança**: uma API interna atrás de um gateway confiável pode ou não precisar de validação completa de fronteira.
- **Nível de Detalhe da Mensagem de Erro**: quanto detalhe é "acionável porém seguro" depende de o consumidor ser um usuário humano, um cliente frontend ou um serviço interno.
- **Profundidade da Validação**: revalidar nas camadas internas (defesa em profundidade) ou confiar só na validação da fronteira.
- **Resposta a Falha de Autenticação vs Autorização**: devolver 401 (não autenticado) ou 403 (não autorizado) depende de a identidade ser conhecida.

## Princípio Central

Governe a postura de segurança do código gerado: fronteiras de confiança, validação de entrada, prevenção de injeção, segredos, autorização.

Fronteira com lt-clean-code: o clean-code governa o ofício das mensagens de erro; esta skill governa o que as mensagens de erro não devem revelar (detalhe interno).

Fronteira com lt-architecture: a arquitetura define *onde* as checagens vivem (camada de serviço, não controller); esta skill define *o que* checar (identidade confirmada, permissão concedida, recurso possuído).

Veja `./references/defaults.md`.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, quando o Specialist `{client}-{papel}` escreve código que cruza fronteira de confiança, e de novo no FECHA como insumo do Quality Gate. Para a segurança da própria superfície pública do motor (segredo, identidade, publicação) vale a lista de segurança da casa (`macro-prova`, `alia-flow-lab-cipher`); esta skill cobre o código do Client.
- **Quem usa**: o Specialist técnico (dev, qa, arquiteto) em Client com `codePath` em `clients/<id>/client.md`.
- **Onde grava**: configuração em `clients/<id>/squad/knowledge/lattice/config.yaml` (`paths.secure_coding`); decisões e achados em `clients/<id>/squad/knowledge/lattice/`. Nunca grave segredo real em nota ou config.
