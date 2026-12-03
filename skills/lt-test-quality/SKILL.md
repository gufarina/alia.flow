---
name: lt-test-quality
description: "Aplica princípios de qualidade de teste ao gerar ou revisar código de teste: estrutura Arrange-Act-Assert, um comportamento por teste, qualidade das asserções, isolamento, nomes significativos e gestão de dados de teste. Use depois do brief da Task e antes do Specialist escrever ou revisar testes num Client com codePath. Governa o ofício de escrever casos de teste individuais (não o que testar, que vem do código implementado, mas como escrever testes confiáveis, legíveis e sustentáveis)."
trigger: "escrever testes, testar isto, qualidade de teste, revisão de testes, melhorar testes, estrutura de teste, teste frágil, teste lento, teste instável"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---
# Qualidade de Teste

## Resolução de Configuração

Os projetos podem personalizar os padrões desta skill. Ordem de resolução:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se encontrado, verifique `paths.test_quality` em busca de um caminho de documento personalizado.
3. Se existir um documento personalizado nesse caminho, leia-o e verifique no frontmatter YAML o campo `mode`:
   - **`mode: override`**: o documento personalizado tem controle total. Use-o no lugar dos padrões embutidos. Ele precisa ser completo: trate-o como a única referência.
   - **`mode: overlay`** (ou sem campo mode): leia primeiro `./references/defaults.md` embutido e depois aplique o documento personalizado por cima. Uma seção personalizada substitui a seção padrão correspondente (casada pelo título exato); seções novas entram depois dos padrões.
4. Se um caminho personalizado estiver configurado mas não existir documento nele → diga ao usuário qual caminho configurado está faltando e use `./references/defaults.md` como alternativa.
5. Se não houver arquivo de configuração ou chave `paths.test_quality`, leia `./references/defaults.md`.
6. **Adaptação de linguagem**: se `paths.language_idioms` estiver definido na configuração e o documento existir, leia a seção **"Testing Patterns"** dele e adapte o §5 (Convenções de Nomes de Teste), o §4 (Técnicas de Isolamento de Teste) e o §6 (Builders e Factories de Dados de Teste) aos idiomas do framework de testes da linguagem. Os idiomas da linguagem têm precedência sobre os padrões em pseudocódigo.

## Checklist de Autovalidação

**PARE depois de gerar cada teste. Verifique TODAS as checagens antes de continuar. Corrija toda checagem que falhar. Se uma checagem for ambígua (veja Sinais de Ambiguidade), sinalize: apresente opções e raciocínio.**

1. **ESTRUTURA AAA**: Arrange, act e assert estão visualmente separados (linhas em branco)? Há lógica (if/laço/try) dentro do arrange ou do assert?
2. **COMPORTAMENTO ÚNICO**: O teste verifica um comportamento conforme o documento carregado (padrão: um comportamento por teste; um nome que precisa de "e" → divida)?
3. **QUALIDADE DA ASSERÇÃO**: Ele assere comportamento observável em vez de implementação? É específico o bastante para pegar uma regressão?
4. **ISOLAMENTO**: O teste depende da saída ou dos efeitos de outro teste? Todo estado mutável é criado por teste?
5. **NOME DO TESTE**: O nome segue a convenção do time conforme o documento carregado (padrão: descreva o comportamento, não o método)? A mensagem de falha é clara?
6. **DADOS DE TESTE**: O arrange complexo usa builders/factories? Valores mágicos foram promovidos a constantes nomeadas? (Literais inline servem em testes triviais.)
7. **FRONTEIRAS DE MOCK**: Os mocks estão posicionados conforme o documento carregado (padrão: só em fronteiras arquiteturais, como I/O e serviços externos, não entre colaboradores internos)?
8. **CÓDIGO DE TESTE COMO CIDADÃO DE PRIMEIRA CLASSE**: O teste é estruturado como código de produção? Constantes compartilhadas no topo, helpers extraídos, sem código morto, organização de arquivo clara?

**Checagens específicas do projeto**: se o documento carregado (pela Resolução de Configuração) contiver uma seção de checklist de validação, aplique essas checagens depois do checklist base.

Todas as checagens passaram → declare "Passa em lt-test-quality. [próximo passo]."

## Varredura Ativa de Antipadrões

Depois do checklist, procure cada um destes. Qualquer caixa que você puder marcar → corrija antes de apresentar.

- [ ] **Teste por Método**: um teste por método independentemente dos comportamentos → um teste por cenário, nomeado pelo comportamento.
- [ ] **Roleta de Asserções**: várias asserções não relacionadas; não está claro qual quebrou → divida em um comportamento por teste.
- [ ] **Estado Mutável Compartilhado**: testes passam sozinhos mas falham juntos → isole o estado; setup por teste; sem dados estáticos mutáveis.
- [ ] **Testar Detalhes de Implementação**: o teste quebra numa refatoração que preserva o comportamento; mocks assertam contagem de chamadas → assere comportamento observável, não chamadas de método.
- [ ] **Convidado Misterioso**: o teste depende de arquivo/banco/variável de ambiente externo que não está visível no teste → coloque os dados inline ou use builders; deixe todas as pré-condições visíveis.
- [ ] **Testes Lentos por Padrão**: a suíte unitária leva minutos; testes batem em banco/rede/sistema de arquivos → mocke ou use fakes de I/O; use implementações em memória.
- [ ] **Lógica Condicional no Teste**: um teste contém if/laço/try (um teste que precisa dos próprios testes) → remova a lógica; use testes parametrizados; deixe as asserções falharem naturalmente.
- [ ] **Testes Copiados e Colados**: testes quase idênticos com pequenas mudanças → extraia o setup compartilhado em builders; parametrize.

## Revisão em Nível de Classe

**Dispara quando**: (1) todos os testes de uma classe estão completos, novos ou existentes; (2) qualquer teste de uma classe existente é adicionado ou editado.

**PARE antes de apresentar.** As checagens por teste verificam a qualidade individual; esta revisão verifica se a suíte de testes cobre o contrato da classe.

### Revisão completa (classe nova ou adições significativas)

1. **Inventário de comportamentos**: liste todo método/comportamento público da classe sob teste. Se a classe não estiver disponível, peça ao usuário que os enumere.
2. **Matriz de cobertura**: mapeie cada teste para o comportamento que ele cobre. Qualquer comportamento com zero testes → **bloqueante**. Não apresente até o usuário fechar a lacuna ou aceitá-la explicitamente.
3. **Checagem de caminhos de erro**: varra a classe sob teste em busca de throws explícitos, ramos condicionais de erro e guardas de borda. Para cada um encontrado: algum teste exercita esse caminho? Se não → sinalize pelo nome. Caminhos de erro com zero cobertura são bloqueantes, a menos que o usuário os aceite explicitamente.
4. **Duplicação comportamental**: compare as cláusulas "then" de todos os testes. O mesmo resultado observável apesar de diferenças estruturais → sinalize como provável duplicação; nomeie os dois testes.
5. **Sinal de equilíbrio**: qualquer comportamento que tem testes mas nenhum cobrindo uma falha ou caso de borda → levante como pergunta, não como falha dura: "`deleteUser` tem 1 teste (só o caminho feliz): tem casos de erro?"

### Revisão restrita à edição (adicionar ou mudar um teste numa classe existente)

Rode apenas os passos 3 a 5, restritos ao teste alterado:

- Este teste duplica o resultado observável de algum teste existente?
- Ele cobre um comportamento ou caminho de erro antes não coberto?

## Sinais de Ambiguidade

Existem vários resultados válidos. Apresente as opções em vez de escolher em silêncio. Se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela. Veja `./references/defaults.md` para a orientação de resolução.

- **Unitário vs Integração**: um serviço coordena vários componentes: testá-lo isolado (com mocks) ou com colaboradores reais? Depende do acoplamento e do que o teste precisa verificar.
- **Profundidade do Mock**: mockar as dependências diretas ou deixar as chamadas passarem? Mock demais testa a implementação; mock de menos cria testes lentos e instáveis.
- **Granularidade do Teste**: um teste com várias asserções vs vários testes com uma asserção cada? Quando as asserções verificam facetas do mesmo comportamento, agrupar é aceitável.

## Código de Teste como Código de Primeira Classe

**Trate os arquivos de teste como classes de produção:**

- Constantes compartilhadas e valores de fronteira no topo do arquivo (nomeados, não mágicos)
- Builders/factories compartilhados extraídos para helpers, não copiados e colados por teste
- Métodos de setup ou fixtures para padrões de arrange repetidos
- Agrupamento lógico: comportamentos relacionados juntos (por feature, por tipo de cenário)
- Testes mortos removidos, não comentados
- A refatoração se aplica: extraia um método quando o arrange for longo, renomeie quando a intenção for pouco clara, mova o setup compartilhado quando duplicado

**Oportunidades de refatoração a levantar de forma proativa:**

- Vários testes repetem o mesmo arrange → extraia um builder ou fixture compartilhada
- O mesmo padrão de asserção em vários testes → extraia um helper de asserção customizada
- Um arquivo de teste passa de ~300 linhas → divida por grupo de comportamento
- Constantes espalhadas inline → reúna no topo com nomes descritivos
- Estruturas de teste muito aninhadas → achate com nomes claros

Veja `./references/defaults.md` para exemplos de estrutura AAA, padrões de asserção, técnicas de isolamento, convenções de nomes, padrões de builders de dados de teste e orientação de distribuição da pirâmide.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, quando o Specialist `{client}-{papel}` (dev ou qa) escreve ou revisa testes, e alimenta o FECHA: o Quality Gate exige prova, e teste bem escrito é parte dela. Para a prova do próprio motor vale `python v2/proof/check.py`; esta skill cobre os testes do código do Client.
- **Quem usa**: o Specialist técnico (dev, qa) em Client com `codePath` em `clients/<id>/client.md`.
- **Onde grava**: configuração em `clients/<id>/squad/knowledge/lattice/config.yaml` (`paths.test_quality`); revisões de classe e lacunas aceitas em `clients/<id>/squad/knowledge/lattice/`.
