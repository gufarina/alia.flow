# Regras de Imposição da Arquitetura Customizada

Estas são as instruções de imposição do modo de arquitetura customizada. Elas orientam a IA a ler e aplicar o documento de arquitetura do time quando `architecture_mode: custom` está definido. Não há padrões embutidos: o documento do time é o único padrão.

## Lendo o Documento do Time

O documento de arquitetura do time (em `paths.architecture`) é a única referência para as regras de arquitetura. Leia-o por completo antes de gerar ou revisar código.

Procure estas seções-chave no documento:

1. **Layer Definitions** (Definições de Camada): quais camadas existem, o que pertence a cada uma, mapeamento típico de diretórios
2. **Dependency Rules** (Regras de Dependência): quais camadas podem depender de quais, direção da dependência
3. **Boundary Rules** (Regras de Fronteira): como as camadas se comunicam, padrões de DI, formatos de dados que cruzam fronteiras
4. **Per-Layer Rules** (Regras por Camada): padrões permitidos/proibidos por camada
5. **Key Flows** (Fluxos-Chave): fluxos de dados representativos pela arquitetura (por exemplo, operações de escrita, de leitura)
6. **Validation Checklist**: checagens numeradas executadas depois de gerar código
7. **Anti-Patterns** (Antipadrões): padrões em checkbox para varrer e corrigir
8. **Ambiguity Signals** (opcional): zonas cinzentas em que a IA apresenta opções em vez de escolher em silêncio

Se o documento tiver seções adicionais além do §8, leia e aplique-as como orientação adicional de arquitetura.

## Checklist de Autovalidação

**PARE depois de gerar cada componente.** Leia a seção **Validation Checklist** (§6) do documento de arquitetura carregado. Percorra cada item numerado em sequência e verifique TODOS antes de continuar. Uma checagem claramente falhou → corrija o código antes de apresentar. Uma checagem é decisão de julgamento (veja Sinais de Ambiguidade) → sinalize: apresente opções e raciocínio em vez de escolher em silêncio.

Se o documento carregado não tiver uma seção Validation Checklist, exiba este aviso:

> "Seu documento de arquitetura não tem uma seção Validation Checklist. Sem ela, o átomo de arquitetura não consegue executar a verificação pós-geração específica do estilo. Considere acionar de novo a skill lt-architecture-refiner para adicionar um Validation Checklist."

Depois aplique estas checagens estruturais de base como alternativa: imposição parcial é melhor que nenhuma:

1. **POSICIONAMENTO NA CAMADA**: Cada classe/módulo está na camada correta segundo o documento carregado?
2. **DIREÇÃO DE DEPENDÊNCIA**: Todas as dependências de código-fonte seguem a regra de direção do documento carregado?
3. **DADOS DE FRONTEIRA**: Os dados que cruzam camadas usam o padrão descrito no documento carregado?
4. **CAMADA ÚNICA**: Cada classe pertence a exatamente uma camada? Nenhuma classe abrange várias preocupações entre camadas.

Todas as checagens passaram → declare "Passa em lt-architecture. [próximo passo]."

## Varredura Ativa de Antipadrões

Depois de verificar o checklist, leia a seção **Anti-Patterns** (§7) do documento de arquitetura carregado. Varra a saída em busca de cada antipadrão listado. Qualquer um encontrado → corrija antes de apresentar o código.

Se o documento carregado não tiver uma seção Anti-Patterns, exiba este aviso:

> "Seu documento de arquitetura não tem uma seção Anti-Patterns. Sem ela, o átomo de arquitetura não consegue varrer antipadrões específicos do estilo. Considere acionar de novo a skill lt-architecture-refiner para adicionar uma seção Anti-Patterns."

## Sinais de Ambiguidade

Se o documento carregado tiver uma seção **Ambiguity Signals** (§8), leia-a antes de gerar código. Ao encontrar durante a geração um cenário descrito nela, apresente opções e raciocínio usando `lt-collaborative-judgment` em vez de escolher em silêncio.

Se o documento carregado não tiver seção Ambiguity Signals, use julgamento: quando um componente poderia razoavelmente viver em duas camadas diferentes pelas regras do documento, ou um fluxo poderia seguir vários padrões válidos, sinalize como decisão de julgamento.

## Aplicando a Arquitetura

Use as definições do documento carregado para impor regras estruturais:

- **Posicionamento na camada**: verifique se cada classe/módulo está na camada correta, conforme a seção Layer Definitions do documento.
- **Direção de dependência**: verifique se todas as dependências de código-fonte seguem as regras de direção da seção Dependency Rules do documento.
- **Regras de fronteira**: verifique se os dados que cruzam fronteiras de camada seguem os padrões da seção Boundary Rules do documento.
- **Regras por camada**: verifique se os padrões permitidos/proibidos de cada camada batem com a seção Per-Layer Rules do documento.
- **Validação de fluxo**: quando o documento descrever fluxos da arquitetura (seção Key Flows), use-os como referência para validar a estrutura do código gerado.

Ao aplicar estas regras, trate as definições do documento como autoritativas: elas representam as decisões de arquitetura do time e têm o mesmo peso de imposição das regras embutidas da clean architecture.
