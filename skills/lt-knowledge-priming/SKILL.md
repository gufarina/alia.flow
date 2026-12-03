---
name: lt-knowledge-priming
description: "Carrega o contexto específico do projeto (stack tecnológica, visão da arquitetura, estrutura de diretórios, fontes confiáveis e convenções) para que todas as skills operem sabendo o que este projeto realmente é. Use ao abrir a Task de um Client com codePath, antes do Specialist projetar, implementar ou revisar, sempre que existir um documento de base de conhecimento. Para criar esse documento, acione a skill lt-knowledge-priming-refiner."
trigger: "conte sobre este projeto, o que estamos usando, qual é a nossa stack, qual framework é este, convenções do projeto, estrutura de pastas, base de conhecimento do projeto, contexto do projeto"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Priming de Conhecimento

## Resolução de Configuração

1. Procure `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se encontrado, verifique `paths.knowledge_base` em busca de um caminho de documento personalizado.
3. Se existir um documento nesse caminho, leia o documento completo.
4. **PARE: aplique o documento carregado como contexto ambiente antes de qualquer trabalho de design, implementação ou revisão começar.**
5. Se um caminho estiver configurado mas não existir documento nele → diga ao usuário qual caminho configurado está faltando e depois veja "Quando Não Existe Documento".
6. Se não houver arquivo de configuração ou chave `paths.knowledge_base` → veja "Quando Não Existe Documento".

## Quando Não Existe Documento

Informe o usuário:

> Nenhuma base de conhecimento do projeto encontrada. As skills de IA vão operar a partir de suposições genéricas sobre stack tecnológica, arquitetura e convenções.
>
> Para criar uma, acione a skill **lt-knowledge-priming-refiner**: uma entrevista guiada (~10 perguntas) que produz um documento conciso (~50 linhas).
>
> Você também pode criar `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md` manualmente e referenciá-lo em `clients/<id>/squad/knowledge/lattice/config.yaml` em `paths.knowledge_base`.

Não bloqueie. Continue sem a base de conhecimento.

## O Que o Documento Contém

| # | Seção | O Que Captura |
|---|---------|-----------------|
| 1 | **Visão da Arquitetura** | Tipo de aplicação, componentes principais, como interagem |
| 2 | **Stack Tecnológica e Versões** | Tecnologias específicas com números de versão, incluindo esclarecimentos do tipo "não X" |
| 3 | **Fontes de Conhecimento Curadas** | Documentação oficial, blogs confiáveis, referências internas (5 a 10 no máximo) |
| 4 | **Estrutura do Projeto** | Layout de diretórios mostrando onde as coisas vivem |
| 5 | **Convenções do Projeto** | Convenções específicas do projeto que outras skills não conseguem inferir do código |

## Limite de Escopo

| Preocupação | Dona |
|---------|----------|
| Estilo de código, princípios de nomes, design de funções | átomo lt-clean-code |
| Camadas arquiteturais, direção de dependência | átomo lt-architecture |
| Modelagem de domínio, desenho de agregados | átomo lt-domain-driven-design |
| Validação de entrada, prevenção de injeção | átomo lt-secure-coding |
| Estrutura de testes, qualidade de asserções | átomo lt-test-quality |

O priming de conhecimento responde *"com o que estamos trabalhando?"*, não *"como devemos escrever?"*

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, logo depois do brief da Task e antes de o Specialist `{client}-{papel}` projetar ou escrever código, como contexto ambiente das demais skills lt-*. Complementa o segundo cérebro do Client (`squad/knowledge/`) e o mapa do graphify: o priming diz a stack e as convenções, o mapa diz onde o código vive.
- **Quem usa**: o Specialist técnico em Client com `codePath` em `clients/<id>/client.md`; a Alia coordenando só confere que o documento existe antes de delegar trabalho de código.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md`, referenciado por `paths.knowledge_base` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
