# Regras de Imposição da Clean Architecture

Estas são as instruções de imposição do modo clean architecture. Elas definem o Checklist de Autovalidação, a Varredura de Antipadrões, os Sinais de Ambiguidade e os princípios estruturais que o átomo de arquitetura aplica quando `architecture_mode` é `clean` (o padrão).

O conteúdo detalhado (tabelas de responsabilidade por camada, regras por camada, exemplos de fluxo de comando/consulta, pares violação/correção) mora em `./clean-architecture-defaults.md` ou no documento de overlay/override do time.

## Checklist de Autovalidação

**PARE depois de gerar cada componente. Verifique TODAS as checagens antes de continuar. Uma checagem falhou → corrija o código antes de apresentar. Uma checagem é decisão de julgamento com várias abordagens válidas (veja Sinais de Ambiguidade abaixo) → sinalize: apresente opções e raciocínio em vez de escolher em silêncio.**

1. **TIPO DE OPERAÇÃO**: É uma mudança de estado (comando) ou uma leitura (consulta)? Determine PRIMEIRO: isso dita o fluxo inteiro.
2. **FLUXO DE COMANDO**: Em operações de mudança de estado, os dados passam pelo domínio antes do Repository? As invariantes de domínio são impostas antes de persistir?
3. **FLUXO DE CONSULTA**: Em operações de leitura, usa-se um Provider (não um Repository)? Objetos de domínio são evitados onde nenhuma invariante precisa ser imposta?
4. **DIREÇÃO DE DEPENDÊNCIA**: Todas as dependências de código-fonte apontam para dentro? A camada de domínio tem zero imports de camadas externas?
5. **POSICIONAMENTO NA CAMADA**: Cada classe está na camada correta? Controllers só traduzem, serviços de aplicação orquestram, o domínio impõe regras, a infraestrutura implementa interfaces.
6. **DADOS DE FRONTEIRA**: Os dados que cruzam fronteiras de camada usam estruturas simples (DTOs, objetos simples)? Nenhum tipo específico de framework nem entidade vaza para fora.
7. **PROPRIEDADE DA INTERFACE**: As interfaces de Repository são definidas na camada de domínio? Os contratos de Provider estão ausentes da camada de domínio?
8. **CAMADA ÚNICA**: Cada classe pertence a exatamente uma camada arquitetural? Nenhuma classe abrange parsing HTTP, lógica de negócio E acesso a banco.

Todas as checagens passaram → declare "Passa em lt-architecture. [próximo passo]."

## Varredura Ativa de Antipadrões

Depois de verificar o checklist acima, varra a saída em busca destes antipadrões. Qualquer caixa que você puder marcar → corrija antes de apresentar o código.

- [ ] **Lógica de Negócio em Controllers**: um controller toma decisões de negócio além da tradução → extraia para o domínio ou para um caso de uso.
- [ ] **Domínio Dependendo de Infraestrutura**: o domínio importa um cliente de banco, biblioteca HTTP ou serviço externo → defina uma interface no domínio e implemente-a na infraestrutura.
- [ ] **Classes Deus**: uma única classe muda a cada tipo de requisito → decomponha em classes focadas por camada.
- [ ] **Arquitetura Anêmica**: as camadas existem como pastas mas a regra de dependência não é imposta → verifique os imports, adicione interfaces.
- [ ] **Formatos de Dados Vazando**: uma mudança no esquema do banco quebra um contrato de API → mapeie entre DAO, objeto de domínio e DTO de resposta em cada fronteira.
- [ ] **Dependência Circular**: duas camadas importam uma à outra (por exemplo, a aplicação importa um tipo da infraestrutura e vice-versa) → introduza uma interface na camada interna.
- [ ] **Serviço de Aplicação Gordo**: regras de negócio se acumulam na camada de orquestração → mova as decisões para entidades de domínio ou serviços de domínio.
- [ ] **Entidade Vazando**: um objeto de domínio devolvido direto de um controller em vez de mapeado para um DTO de resposta → adicione um passo de mapeamento na fronteira.

## Sinais de Ambiguidade

Estas checagens costumam ter vários resultados válidos. Ao encontrar uma, apresente as opções em vez de escolher em silêncio. Se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela.

- **Posicionamento na Camada**: uma lógica que coordena objetos de domínio mas também contém regras de negócio pode ser um serviço de domínio ou um serviço de aplicação. A distinção: a lógica em si é uma regra de negócio, ou ela orquestra regras de negócio?
- **Complexidade da Consulta**: uma leitura que precisa impor regras de negócio antes de devolver dados borra a fronteira entre Provider e Repository.
- **Granularidade do DTO**: um DTO por endpoint vs DTOs compartilhados entre endpoints relacionados: um tradeoff entre segurança de tipos e duplicação.

## Princípio Central

Clean Architecture trata de **estrutura**: onde o código mora, quais camadas existem, em que direção as dependências fluem. É distinta do DDD, que trata de elaborar a lógica de domínio *dentro* da camada de domínio. Esta skill cuida do envelope estrutural; o DDD cuida do ofício de domínio dentro dele.

Restrições estruturais: as regras de negócio são testáveis de forma independente, sem acoplamento a frameworks, UI, banco de dados ou agentes externos. Qualquer componente de camada externa é substituível sem tocar a lógica de domínio.

## A Regra de Dependência

Uma única regra faz a arquitetura funcionar: **as dependências de código-fonte só apontam para dentro.**

Nada numa camada interna sabe qualquer coisa sobre uma camada externa. Nenhum nome declarado numa camada externa (função, classe, variável, formato de dados) é mencionado por código numa camada interna.

O motivo é isolamento. Quando as camadas internas ignoram as externas, você pode trocar, reescrever ou remover qualquer camada externa sem mudanças em cascata para dentro.

Quando o fluxo de controle precisa ir para fora (por exemplo, um caso de uso precisa chamar um repository), use **Inversão de Dependência**: a camada interna define uma interface e a camada externa a implementa. A dependência de código-fonte aponta para dentro mesmo que a chamada em tempo de execução vá para fora. Os dados que cruzam fronteiras devem ser estruturas simples (DTOs, objetos simples, primitivos), nunca tipos específicos de framework.

Veja `./clean-architecture-defaults.md` para as tabelas de responsabilidade por camada, regras por camada, exemplos de fluxo de comando/consulta e pares violação/correção.
