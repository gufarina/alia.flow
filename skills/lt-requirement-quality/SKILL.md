---
name: lt-requirement-quality
description: "Aplica princípios de qualidade de requisitos ao gerar ou validar especificações de feature. Impõe completude da feature, estrutura de cenário, verificabilidade dos critérios de aceitação (AC) e independência da feature. Governa o ofício de escrever especificações individuais de feature: não é design técnico (veja lt-design-blueprint) nem implementação (veja lt-code-forge). Use ao escrever ou validar uma spec de feature de um Client com codePath, dentro do lt-requirement-forge ou isoladamente."
trigger: "validar esta spec, conferir esta feature, qualidade de requisitos, esta spec está completa, requirement quality"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Requirement Quality

> Convenção desta tradução: os rótulos das verificações (PROBLEM STATEMENT, SCOPE etc.), os títulos de seção dos standards (`§1 Epic Definition` etc.), os campos de frontmatter (`status`, `depends_on`, `draft`, `approved`) e os nomes de seção como `Open Questions` ficam em inglês, como no original, porque o documento de standards custom é casado por título exato e outras skills os leem literalmente.

## Resolução de config (Config Resolution)

A skill suporta standards específicos do projeto. Ordem:

1. Procure `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório
2. Se encontrado, verifique `paths.requirement_standards` por um caminho de documento custom
3. Se existe um documento custom nesse caminho, leia-o e verifique o seu frontmatter YAML por `mode`:
   - **`mode: override`**: o documento custom tem precedência total. Use-o no lugar dos defaults embutidos. Ele deve ser abrangente: trate-o como a única referência.
   - **`mode: overlay`** (ou sem campo mode): leia primeiro o `./references/defaults.md` embutido e então aplique as seções do documento custom por cima. Uma seção custom substitui a seção default correspondente (casada por título exato); seções novas são acrescentadas depois dos defaults.
4. Se um caminho custom está configurado mas não existe documento nele → diga ao usuário qual caminho configurado está faltando e então use `./references/defaults.md`
5. Se não há arquivo de config nem a chave `paths.requirement_standards` → leia `./references/defaults.md`

Standards custom produzidos pelo `lt-requirement-forge-refiner` → consumidos por este atom → compostos pela molécula `lt-requirement-forge`.

## Self-Validation Checklist

**PARE:** antes de escrever qualquer arquivo de feature, verifique TODAS as checagens. Se uma checagem claramente falha → corrija antes de escrever. Se é uma decisão de julgamento (veja Ambiguity Signals) → sinalize e traga opções.

**Se estiver validando uma spec existente** (não gerando), valem as mesmas checagens: "corrija antes de escrever" significa "corrija antes de marcar approved". Apresente os achados como um relatório de qualidade com severidade.

**Rigor de draft vs approved**: para `status: draft`, os itens 1 e 2 são obrigatórios. Os itens 3 a 11 são avisos: sinalize os achados mas não bloqueie a escrita. Para `status: approved`, todos os itens são obrigatórios, sem exceções.

1. **PROBLEM STATEMENT**: nomeia uma necessidade ou dor específica do usuário: não uma solução disfarçada, não uma melhoria vaga? Identifica QUEM tem o problema (tipo de usuário ou papel específico, não "usuários")?
2. **SCOPE**: tem itens explicitamente fora de escopo: não só dentro do escopo?
3. **BOUNDARY CONDITIONS**: casos de borda da feature inteira, limites do sistema e restrições estão documentados?
4. **ASSUMPTIONS**: as afirmações que o time assume como verdadeiras estão explícitas: não enterradas nos ACs nem não declaradas? Se uma premissa se provar errada, os cenários afetados são identificáveis?
5. **SCENARIO NAMES**: cada cenário tem um nome em locução verbal (caixa de frase) que descreve a situação: não um nome de feature, não um AC?
6. **AC FORMAT**: cada AC segue o formato acordado (padrão: Given/When/Then)? Cada um tem uma condição clara de passa/falha: um tester consegue escrever uma verificação automatizada sem fazer uma pergunta de esclarecimento?
7. **FAILURE COVERAGE**: pelo menos um cenário cobre uma falha, erro ou caso de borda?
8. **SCENARIO COUNT**: a feature não tem mais que o máximo acordado (padrão: 5) de cenários? Se está no limite ou acima → questione se é uma feature ou duas.
9. **AC COUNT**: cada cenário não tem mais que o máximo acordado (padrão: 6) de ACs? Se está no limite ou acima → questione se o cenário é amplo demais.
10. **INDEPENDENCE**: a feature é autocontida: nenhuma incógnita externa não resolvida necessária antes de o lt-design-blueprint poder começar? Qualquer Open Questions não resolvida que afete escopo, comportamento ou ACs é um bloqueio, a menos que cada uma esteja marcada como não bloqueante com um motivo declarado.
11. **COHERENCE**: todos os cenários atendem à mesma necessidade do usuário do Problem Statement? Se um cenário atende a outra necessidade, ele pertence a uma feature separada.

Checagens específicas do projeto: se o documento carregado contém uma seção de validation checklist, aplique-as depois do checklist base.

Quando todas as checagens passam: emita "Spec passes requirement-quality - ready for write." (modo pré-escrita) ou "Spec passes requirement-quality - status: approved." (modo validação).

## Active Anti-Pattern Scan

**PARE:** depois do checklist, varra por estes. Se achar → corrija ou questione antes de escrever.

- [ ] **Solution as problem**: o enunciado do problema diz "precisamos de X" em vez de "usuários não conseguem fazer Y" → pergunte que necessidade do usuário X atende; reescreva em torno da necessidade
- [ ] **Vague problem**: "melhorar a experiência", "deixar mais rápido", "melhor UX" → sem resultado verificável; empurre para um impacto específico e observável no usuário
- [ ] **Persona-less problem**: o enunciado do problema diz "usuários" sem identificar que tipo de usuário ou papel → empurre por especificidade; personas diferentes produzem ACs diferentes
- [ ] **Hidden assumption**: um AC ou cenário depende de uma premissa não declarada ("assume que o usuário está logado" mas nenhuma seção Assumptions registra isso) → torne a premissa explícita ou adicione um cenário cobrindo o caso em que ela não vale
- [ ] **Boundaryless scope**: a seção de escopo lista só o que está dentro, nada explicitamente fora → force pelo menos 3 exclusões explícitas; escopo indefinido = escopo infinito
- [ ] **Happy-path-only spec**: todo cenário é um caminho de sucesso, nenhum cenário de falha ou erro → adicione pelo menos um cenário de falha antes de a feature estar completa
- [ ] **AC sprawl**: um único cenário acumula 7+ ACs → cenário amplo demais; proponha dividir em dois cenários nomeados
- [ ] **Scenario sprawl**: a feature tem 6+ cenários → a feature pode ser duas; pause e questione o escopo antes de adicionar mais
- [ ] **Vague AC**: "o sistema deve tratar erros com elegância", "a resposta deve ser rápida", "deve funcionar corretamente" → sem condição de passa/falha; reescreva como Given/When/Then concreto
- [ ] **Implementation AC**: o AC especifica uma abordagem técnica ("o sistema deve usar Redis", "deve chamar o endpoint /api/v2") → reescreva como resultado observável
- [ ] **Orphaned feature**: `depends_on` está vazio mas a feature referencia dados ou comportamento de outra feature nos seus cenários → sinalize a dependência ausente
- [ ] **Cross-epic feature undocumented**: os cenários da feature referenciam comportamentos de um épico diferente mas nenhuma dependência entre épicos está registrada → coloque a feature no seu épico primário, adicione o outro épico como referência cruzada e registre a dependência no frontmatter `depends_on`
- [ ] **Technical task as feature**: o nome da feature ou o enunciado do problema descreve infraestrutura, ferramental ou trabalho de engenharia ("Configurar schema do banco", "Configurar CI/CD", "Escrever testes unitários") → redirecione para a camada de implementação, questione que necessidade do usuário ela atende
- [ ] **Wrong granularity - too fine**: a feature é na verdade um único critério de aceitação ou um micro-comportamento ("Mostrar erro na senha errada") → una a uma feature maior que represente o comportamento completo voltado ao usuário
- [ ] **Wrong granularity - too coarse**: a feature engloba uma área inteira de produto com 10+ comportamentos implícitos ("Gestão de usuários") → decomponha em features discretas implementáveis de forma independente
- [ ] **Undefined domain terms**: os cenários usam termos especializados/de domínio não definidos em lugar nenhum da spec → adicione definições inline ou uma seção Glossary

## Ambiguity Signals

Sinalize estes: apresente opções e raciocínio. Se `framework:collaborative-judgment` está carregado, use-o para estruturar a apresentação.

- **Feature boundary**: dois comportamentos relacionados: uma feature ou duas? Se o Comportamento A exige conhecer o design do Comportamento B para especificar os seus próprios ACs, são uma feature.
- **Scenario granularity**: um cenário com mais ACs, ou dois cenários separados? Se as duas situações compartilham a mesma pré-condição e gatilho, agrupe. Se diferem em qualquer um → cenários separados.
- **Priority**: a feature atende a vários tipos de usuário ou épicos com urgências diferentes → traga para decisão de produto; não atribua em silêncio.
- **Independence borderline**: a feature depende de outra mas a dependência é bem entendida e estável → julgamento se marca como dependente ou segue como independente.
- **Assumption vs. requirement**: uma afirmação soa tanto como premissa quanto como requisito → traga para decisão de produto.

Veja `./references/defaults.md` para definições de épico/feature/cenário, exemplos de formato de AC, notação de prioridade, workflow de status e convenções de nomenclatura.

## Na Alia

- **Onde entra**: no passo IDENTIFICA/REGISTRA do protocolo (engine/orchestration.md), como o atom de qualidade que a molécula `lt-requirement-forge` compõe ao escrever specs num Client com `codePath`. Também serve isolado para validar uma spec existente antes do design.
- **Quem usa**: a Alia coordenando a entrevista de requisitos, ou o Specialist de produto `{client}-{papel}` quando a Alia o delegar. Quem escreve a spec não é quem a aprova: a aprovação final é do usuário/Quality Gate.
- **Onde grava**: não grava arquivos próprios. Lê os standards de `clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md` (ou o caminho de `paths.requirement_standards`) e valida as specs em `clients/<id>/squad/knowledge/lattice/requirements/`.
