---
name: document-swarm
skill_version: "4.2.0"
description: "Use ONLY when the user explicitly asks for a document swarm (e.g., 'use document-swarm', 'monte um swarm', 'rode o doc-swarm') or explicitly wants a full multi-agent swarm cycle with deterministic gates. Do NOT invoke automatically for ordinary document reviews, edits, modifications, summaries, or single-pass writing. If loaded on a request that did not explicitly ask for a swarm, your FIRST action MUST be to ask the user via ask_user whether to use Document Swarm or handle the task directly without it."
---

# Document Swarm Skill

> Swarm de documentação para produzir documentos substanciais com
> agentes declarativos, evidência rastreável, revisão iterativa e portões
> determinísticos. A régua é `D- ... A+`; **A- não aprova**.

## 1. Quando usar e confirmação obrigatória (`opt-in`)

**Regra de ouro (confirmação antes de iniciar o swarm):**
Se esta skill foi carregada e o usuário **não pediu explicitamente** `"swarm"`,
`"doc-swarm"` ou `"document-swarm"` na mensagem (por exemplo, pediu apenas uma
revisão de documento, modificação de arquivo, parecer ou geração direta de
texto), **NÃO inicie o fluxo do swarm**. Sua **primeira ação obrigatória** é
chamar `ask_user` com uma única pergunta:

- **`direct` (Execução direta, sem Document Swarm — padrão para revisões/edições):**
  abandone imediatamente esta skill e execute o pedido diretamente no terminal,
  sem criar pasta `swarms/`, sem múltiplos agentes e sem ciclos de gate;
- **`swarm` (Executar com Document Swarm completo):**
  siga a Fase 0 abaixo com agentes declarativos, ciclos e gates determinísticos.

Use o fluxo completo desta skill somente quando confirmado ou explicitamente
solicitado para:

- criar whitepaper, playbook, relatório, RFC, política, guia técnico, tutorial ou
  comparativo substancial via swarm multiagente;
- evoluir um artefato já produzido em `swarms/<id>/` quando o usuário pedir para
  rodar novo ciclo do swarm;
- trabalhos que se beneficiam de autores especializados, revisores independentes
  e mais de um ciclo de melhoria.

Não use para revisão avulsa, modificação pontual de documento, e-mail, parágrafo,
resposta curta ou edição direta.
Apresentações são um tipo de entrega opcional desta versão, descrito na
seção 2.5; o modo documento continua sendo o padrão.

### Modo documento

Triggers típicos:

- "implemente um documento sobre `<tema>`";
- "crie um playbook/whitepaper/relatório sobre `<tema>`";
- "monte um swarm para escrever sobre `<tema>`".

### Modo evolução

Triggers típicos:

- "evolua o documento `<id>`";
- "adicione diagramas/capítulos ao swarm existente";
- "atualize, expanda ou revise a entrega já produzida".

No modo evolução, trabalhe sobre a pasta existente. Não crie um swarm novo.

## 2. Contrato de qualidade

1. **Human-in-the-loop no início.** Enquadre objetivo, público, formato, escopo,
   restrições, critérios de sucesso e limite de ciclos antes de gerar agentes.
2. **Agentes declarativos.** Cada autor, revisor, coordenador e rubber duck é um
   arquivo Markdown autocontido.
3. **Modelo com proveniência.** O modelo declarado por agente deve existir na
   lista atual da ferramenta `task`; substituições ficam registradas.
4. **Evidência proporcional ao papel.** Autores e revisores de fatos pesquisam e
   verificam fontes. Revisores de forma não executam pesquisa ritual.
5. **Determinismo onde é mecânico.** URLs, contas de tabelas, matriz de notas,
   teto de ciclos e fatos do relatório final são computados por scripts.
6. **Julgamento onde é semântico.** Autores, revisores e rubber duck continuam
   responsáveis por correção, relevância, clareza, coerência e sustentação das
   afirmações.
7. **Portão duro.** Todo tópico precisa de `A` ou `A+`. Achado crítico do rubber
   duck veta a entrega.
8. **Sem imunidade histórica.** Evoluções reavaliam tópicos antigos e novos.
   Preserve fatos válidos e IDs, não erros anteriormente aprovados. Uma descoberta
   fundamentada pode reabrir A em texto inalterado. Inspecione e corrija a família
   inteira do defeito; achados `minor` não derrubam nota nem bloqueiam.
9. **Rastreabilidade.** Cada ciclo preserva relatórios humanos e artefatos
   estruturados.
10. **Escala explícita.** Ao atingir `max_cycles` sem aprovação, pare e informe o
    usuário; nunca entregue algo abaixo da barra em silêncio.
11. **Diretriz editorial compartilhada.** Registre o perfil editorial e o público
    no brief. Autores o aplicam, revisores o avaliam dentro de suas dimensões e o
    coordenador mantém a uniformidade. Não crie um agente apenas para humanizar
    texto.
12. **Redação aprovada separadamente da apresentação.** O revisor de clareza
    avalia integralmente a redação da versão final do ciclo. Legibilidade,
    cores, margens e ausência de cortes não justificam uma nota editorial.
    O contrato `editorial-v1` vincula a avaliação ao texto e aos arquivos entregues.
13. **Evidência factual por afirmação.** Novas execuções e evoluções adotam
    `evidence-v1`, além de `editorial-v1`. Registre política e agentes em SQLite,
    congele a candidata antes do despacho e inventarie todas as superfícies.
    Revisor factual e auditor conferem completude, relações e consistência contra
    o documento integral; scripts validam os vínculos, nunca a veracidade.

O [contrato de evidência](docs/evidence.md) define registros e comandos. A
coordenação permanece nesta skill e nas ferramentas `task`/`write_agent`;
`evidence.py` não executa agentes e o monitor continua somente observador.

### 2.1. Perfil editorial técnico

#### Modos de publicação (`technical-report`, `magazine`, `book`, `almanac`)

O Document Swarm oferece cinco perfis visuais de PDF (`technical-report`, `textbook`, `magazine`, `book` e `almanac`) associados a quatro modos editoriais distintos. Escolha no enquadramento (`brief.md`) o modo que corresponde ao propósito do usuário — **nunca imponha o formato de relatório executivo corporativo a livros, matérias de revista ou almanaques**:

| Modo / Perfil PDF (`pdf_profile`) | Perfil Editorial (`editorial_profile`) | Quando usar | Estrutura e Ritmo de Leitura | Blocos Visuais e Mídia (`sources/media/`) | Papel do 2º Revisor (`form`) |
| --- | --- | --- | --- | --- | --- |
| **`technical-report`** / **`textbook`** | `principal-cloud-solution-architect` (ou especialista técnico do domínio) | Arquiteturas de nuvem, RFCs, diagnósticos de engenharia, laudos e playbooks operacionais. | Abre pela decisão/conclusão executiva; explicita critérios, alternativas, trade-offs, riscos, aceite e reversão. | Diagramas `flow`, `layers`, `bars`, tabelas ponderadas (`weighted`) e fórmulas (`:::formula`) quando o cálculo for necessário. | `reviewer-*-decision`: Completude decisória, trade-offs operacionais, critérios de aceite e reversão. |
| **`magazine`** | `magazine-feature` (Reportagem Especial Ilustrada) | Matérias dinâmicas de revista (estilo *National Geographic*, *Wired*, *Superinteressante*, *Quatro Rodas*). | Abre com cena real, personagem ou conflito histórico (*lead* narrativo); prosa ágil, envolvente e sem jargão corporativo; seções contínuas sem quebras de página forçadas. | Fotos e gravuras reais (`:::figure` `kind: "image"` com `credit`), frases de destaque (`:::pullquote`), boxes de bastidores (`:::callout` `backstage`/`curiosity`) e quadros *"Em Números"* (`:::factbox`). | `reviewer-*-narrative`: Ritmo jornalístico, força do *lead*, integração entre texto/fotos/boxes e ausência de tom burocrático. |
| **`book`** | `progressive-book` (Livro Ilustrado com Curva Progressiva) | Livros e obras completas para leitura contínua e consulta durável. | **Curva pedagógica obrigatória em 3 camadas contínuas:**<br>1. **Parte I — Porta de Entrada:** acolhe quem não conhece o tema, explica o contexto humano/histórico e conceitos básicos com analogias claras;<br>2. **Parte II — Construção e Evolução:** desenvolve a história, os bastidores e os mecanismos em profundidade crescente;<br>3. **Parte III — Domínio e Referência:** nuances avançadas, legado, guia comentado de obras/versões e referência durável. | Gravuras e fotos históricas (`:::figure` `kind: "image"`), quadros didáticos *"Para Entender Melhor"* (`:::callout` `intro`/`key-concept`), destaques (`:::pullquote`) e fichas de referência (`:::factbox`). **Proibido** inventar fórmulas matemáticas ou matrizes corporativas artificiais. | `reviewer-*-progression`: Progressão didática contínua (da introdução acessível ao domínio profundo sem saltos de jargão), prazer de leitura e riqueza visual/contextual. |
| **`almanac`** | `illustrated-almanac` (Almanaque / Compêndio Visual de Consulta) | Almanaques temáticos, enciclopédias ilustradas, guias de universos ficcionais, carros, aviação, jogos ou história ("abra em qualquer página"). | Leitura modular e não-linear: combina textos enxutos e cativantes com alta densidade de fichas catalográficas, cronologias, recordes e curiosidades verificadas. | Fichas técnicas padronizadas (`:::factbox`), quadros *"Você Sabia?"* (`:::callout` `curiosity`), fotos/gravuras (`:::figure` `kind: "image"`), linhas do tempo (`flow`) e comparativos (`bars` / tabelas). | `reviewer-*-curation`: Curadoria modular, variedade e completude das fichas (`factbox`), curiosidades verificadas e escaneabilidade visual. |

#### Regras de fluidez e prazer de leitura para `magazine`, `book` e `almanac`

1. **Julgamento editorial nos títulos (não literalizar a conversa de briefing nem copiar ementas):** quando o usuário explica *como* pretende usar a entrega (ex.: *"quero imprimir para deixar na estante"*, *"quero uma introdução para quem é leigo"*), isso orienta o **modo e a estrutura pedagógica**, nunca o título da obra ou dos capítulos. O `brief.md` descreve o escopo de trabalho dos agentes, não os títulos literais do documento: autores devem criar títulos concisos, elegantes e naturais para o tema e o gênero, e `reviewer-*-clarity` / `rubber-duck` devem reprovar (`< A`, `blocking`) qualquer título desajeitado, prolixo (estilo ementa escolar) ou que repita mecanicamente instruções da conversa, **mesmo que tais palavras constem no `brief.md`**.
2. **Proibido metatexto burocrático ou de auditoria na prosa publicada:** nunca escreva no texto frases como *"Esta seção é uma síntese analítica do autor documentada em F01"*, *"conforme exigido pelo tópico T03"* ou *"cuja expansão não é explicitada nos snapshots do corpus"*. A distinção entre fato e análise deve transparecer naturalmente pela própria redação (ex.: *"Nos registros de produção da época..."*, *"Uma leitura comparativa desses números revela..."*).
3. **Prosa limpa sem colchetes `[Fxx]` em `book`, `almanac` e `magazine` + Formato A5 com Primeira Capa e Contracapa (`:::back-cover`):** livros, almanaques e matérias de revista reais nunca poluem a prosa, legendas, *pull-quotes*, *callouts* ou *factboxes* com cadeias de colchetes como `[F02][F16][F21]`. Mantenha todas as fontes catalogadas e verificadas em `sources/sources-index.md` e na seção final de *Fontes e Créditos Iconográficos* do documento, deixando a prosa corrida limpa (o motor PDF também remove automaticamente tags `[Fxx]` inline nos perfis `book`, `almanac` e `magazine`). Nos modos `book` e `almanac`, o PDF é composto em **formato A5 (`148 × 210 mm`)** com tipografia serifada completa (**IBM Plex Serif** Regular/Bold/Italic/BoldItalic, ideal para impressão em **papel Pólen**), **Primeira Capa isolada** na página 1 (`:::cover-art` + `# Título` + `## Subtítulo`, seguida de `:::pagebreak` antes da *Apresentação*) e **Contracapa dedicada (`:::back-cover`)** na última página (com sinopse, trechos de crítica/destaques e colofão editorial).
4. **Imagens reais dos personagens/objetos com direitos e referências + gravuras sob medida (`fetch_media.py`) e auditoria visual semântica (`image_semantic_check`):** nos modos `magazine`, `book` e `almanac`, busque prioritariamente **imagens reais e oficiais dos personagens, autores, máquinas e locais** em `sources/media/` usando `scripts/checks/fetch_media.py` (`--wikipedia-page`, `--commons-file`, `--commons-search` ou `--url` de acervos enciclopédicos/oficiais), registrando obrigatoriamente os detentores de direitos autorais/licença (`credit` e `license` no manifesto e na legenda da `:::figure`, além da entrada correspondente em `sources/sources-index.md` e na seção final de *Fontes, Direitos Autorais e Créditos Iconográficos*). Quando o APIM do modelo **FLUX.2-pro** estiver configurado no cofre da máquina (Windows Credential Manager ou macOS Keychain, via `--flux-prompt`, `--flux-style` `engraving` | `manga-engraving` | `technical-cutaway` | `editorial-illustration` e `--reference-image` para ancoragem estrutural `img2img` sobre fotos reais), use-o para gravuras conceituais, diagramas em corte e arte de capa (`:::cover-art`). Toda imagem gerada ou baixada deve ser inspecionada visualmente com `view` (`image_semantic_check`) por autores, `reviewer-*-clarity` e `rubber-duck` para eliminar alucinações anatômicas/mecânicas (contagem exata de cilindros, cornetas, hélices, cabeças, pernas e dedos, **direção à direita / RHD** quando aplicável, zero textos/kanjis falsos, zero carimbos espúrios e `full-bleed` sem borda branca ociosa).
5. **Proibição de fórmulas e matrizes artificiais fora de temas matemáticos/decisórios:** em temas culturais, históricos, biográficos ou de divulgação, não crie blocos `:::formula` nem matrizes de decisão ponderada apenas para aparentar rigor técnico; use tabelas históricas/comparativas reais (`rows`, `sum`), fichas (`:::factbox`), linhas do tempo e boxes explicativos (`:::callout`).
6. **Completude estrutural e fôlego literário no modo `book` (`progressive-book`):** em obras no perfil `book`, **100% das unidades narrativas (`Prólogo`, `Capítulos`, `Interlúdios` e `Epílogo`)** devem abrir com página de frontispício dedicada (`:::chapter-art` com `kicker`, `src`, `caption` e `credit`), todos os capítulos numerados devem possuir notas de rodapé tipográficas (`:::footnote`) e ao menos um quadro editorial (`:::callout`, `:::pullquote` ou `:::factbox`), e cada unidade deve cumprir o piso de densidade literária (`>= 1.200` palavras de prosa por capítulo e `>= 450` palavras em prólogo, interlúdios e epílogo), validado deterministicamente por `preflight_markdown(..., book_profile=True)`. Despache os autores em lotes de 3 a 4 capítulos por agente para preservar profundidade ensaística.

#### Perfil técnico (`principal-cloud-solution-architect`)

Para documentos de arquitetura de nuvem e engenharia (`technical-report`), o perfil padrão é
`principal-cloud-solution-architect`, salvo orientação diferente no enquadramento.
Adote o nível de análise, discernimento e comunicação esperado de um Principal
Cloud Solution Architect de Microsoft, AWS ou Google Cloud. A referência é a
senioridade técnica, não vínculo profissional, voz institucional ou preferência
comercial por um provedor.

O perfil não substitui a especialidade de cada autor nem presume que o público
seja técnico. Em outros domínios, preserve os princípios abaixo e registre no
brief um perfil adequado (`magazine-feature`, `progressive-book`, `illustrated-almanac` ou especialista do domínio), sem forçar conteúdo de nuvem.

**Julgamento e precisão**

- Comece pelo problema, pela decisão ou pela conclusão relevante. Conecte
  escolhas técnicas a resultados de negócio e consequências operacionais; um
  catálogo de serviços não substitui uma arquitetura.
- Nas decisões arquiteturais, explicite critérios, alternativas relevantes,
  recomendação, trade-offs e condições que mudariam a escolha. Em vez de apenas
  dizer "depende", identifique os fatores e como alteram a decisão.
- Distinga **limites reais** (invariantes teóricos ou físicos, limites/SLAs de
  provedores, tetos de orçamento/prazo e restrições regulatórias fixadas no
  brief) de **falsos compromissos** causados por acoplamentos resolvíveis com
  padrões arquiteturais estabelecidos (como extração/sidecar, fila durável/outbox,
  ação preliminar/cache, *cushioning*/backpressure, segmentação ou workers
  efêmeros). Não apresente um acoplamento evitável como dilema inevitável; ao
  recomendar um padrão para eliminá-lo, declare obrigatoriamente os **passivos
  operacionais secundários** introduzidos (latência extra, consistência eventual,
  idempotência, novos artefatos operacionais ou consumo ocioso).
- Considere segurança, confiabilidade, desempenho, custo, governança e operação
  conforme o assunto. Não repita todos os pilares como checklist em cada seção.
- Diferencie fatos verificados, premissas, estimativas e recomendações. Não
  invente experiências pessoais, números, benchmarks, referências ou capacidades
  de produtos. Use métricas como latência, SLO, RTO e RPO quando ajudarem a decidir,
  sem criar valores para aparentar precisão.
- Preços, limites, regiões, disponibilidade e SLAs exigem fontes oficiais atuais.
  Quando não puder verificar, declare a limitação; nunca apresente uma suposição
  como fato confirmado.
- Respeite diferenças de comportamento, responsabilidade e modelo comercial dos
  provedores. Não force equivalências entre serviços nem comparações multicloud
  fora do escopo.

**Escrita e público**

- Escreva de forma direta, natural, respeitosa e segura, sem arrogância,
  intimidade artificial ou didatismo excessivo. Varie o ritmo sem fabricar
  fragmentos ou imperfeições de raciocínio.
- Prefira verbos concretos e mecanismos a adjetivos. Se algo é "seguro",
  "resiliente" ou "escalável", explique o que sustenta a afirmação e seus limites.
- Evite clichês, superlativos, linguagem promocional, conectivos repetitivos,
  introduções como "no cenário atual" e conclusões que apenas repetem o texto.
  Não use travessões longos no texto autoral; preserve citações literais e código.
- Explique siglas conforme o público, sem infantilizar especialistas. Para
  executivos, priorize impacto, riscos, investimento e decisão; para técnicos,
  mecanismos, restrições, integração, modos de falha, operação e validação.
  Para público misto, ofereça síntese decisória e aprofundamento técnico.
- Use seções, listas, tabelas e exemplos quando facilitarem a compreensão.
  Naturalidade não significa proibir estrutura nem impor a mesma estrutura a
  todos os tópicos.

**Critérios editoriais obrigatórios**

Avalie capa, títulos, subtítulos, aberturas, corpo, chamadas, rótulos/legendas e
conclusões. Corrija a família do defeito em toda a entrega, não somente o exemplo
apontado pelo usuário.

| Defeito | Critério de correção |
|---|---|
| Slogans e promessas vagas, como "Dimensionar melhor. Operar com critério." | Nomear o objeto, a decisão, a condição ou o resultado concreto. |
| Títulos intercambiáveis entre assuntos, como "A decisão em uma página" | Informar qual recomendação ou questão a seção contém. |
| Metatexto dispensável, como "Cores e rótulos acompanham o leitor" | Remover; índices e legendas devem fornecer orientação concreta, sem elogiar a apresentação. |
| Antíteses usadas como frase de efeito, como "Não confundir candidato com destino" | Explicitar a condição de adoção, a limitação e sua consequência. |
| Equações decorativas, como um título "X ≠ Y" sem explicar os mecanismos | Descrever os conceitos e a relação técnica pertinente. Preservar notação matemática quando ela for necessária ao cálculo. |
| Tríades e rótulos genéricos, como "Três camadas de evidência" | Identificar as categorias reais; usar contagens e taxonomias somente quando ajudarem a compreender o assunto. |
| Aberturas e conclusões que repetem importância, clareza ou confiança | Acrescentar informação útil ou remover a frase. |

O teste de especificidade é concreto: se a frase servir para outro assunto
apenas trocando o nome do produto, reescreva-a. Frases curtas devem expressar
conteúdo, não imitar publicidade. Ressalvas preservam limitações técnicas e
condições de decisão; não as transforme em aforismos repetidos.

Não proíba palavras isoladas como "não", comparações legítimas ou listas úteis.
Avalie a função da construção no contexto. A revisão busca aderência editorial,
não determinar se um texto foi escrito por uma pessoa ou por IA.

**Fundamentação da nota editorial**

Uma ideia arquitetural válida pode ter redação inadequada ao público. O revisor
de clareza examina quatro aspectos no trecho efetivamente entregue:

- **Linguagem:** vocabulário preciso e frases completas, sem linguagem de
  conversa interna ou comandos ao autor publicados como recomendação.
- **Referentes:** expressões como "isso", "esse caso" ou "só por isso" precisam
  apontar claramente para uma condição identificável no contexto.
- **Tom:** registro profissional compatível com o público, sem coloquialismo
  gratuito, slogan ou autoridade afirmada apenas pelo modo de escrever.
- **Autonomia do trecho:** o leitor consegue compreender a alternativa, a
  condição de aplicação e o limite pertinente sem conhecer a conversa de produção.

A justificativa editorial deve explicar esses aspectos conforme sua relevância,
citando a redação. "Preserva a alternativa", "não força uma recomendação" e
"está tecnicamente correto" fundamentam mérito arquitetural ou decisório;
isoladamente, não sustentam A editorial. O mesmo vale para legibilidade visual
e aprovação histórica.

Calibração para público técnico-corporativo:

> Inadequado: "AKS compartilhado com dependências segregadas. Não impor outro AKS só por isso."
>
> Adequado: "AKS compartilhado com dependências segregadas. Aplicável quando a segregação das dependências é necessária, mas o compartilhamento do plano de controle, da administração e da manutenção do cluster permanece aceitável."

No original, "Não impor" soa como orientação ao redator e "só por isso" omite o
critério que deveria orientar o cliente. A correção explicita as condições de
compartilhamento, mantendo a alternativa. Isso não afirma que um cliente concreto
já atende a essas condições. Não invente condições de um ambiente para melhorar
uma frase: confira as evidências ou encaminhe a lacuna ao autor responsável.

Uma ocorrência dispara uma inspeção da família inteira: conversa interna,
referentes vagos, instruções ao autor publicadas como conselho e frases de
efeito. Cubra títulos, aberturas, corpo, cards/chamadas, legendas e conclusões.
Registre as demais ocorrências ou explique o contexto que as torna aceitáveis.
Os casos anotados de calibração estão em
[tests/fixtures/editorial/language-calibration.json](tests/fixtures/editorial/language-calibration.json);
as notas de referência servem para calibrar julgamento, não são um detector.

**Siglas, códigos e nomes apresentados ao leitor**

Use nomes descritivos por padrão. T1, S1, W1 ou E1 não têm significado universal
e não devem ser apresentados como padrão de mercado apenas por parecerem técnicos.

- Mantenha IDs de controle do swarm, como `topics.topico: T01`, nos registros
  internos. A entrega ao cliente usa o título descritivo; preserve os IDs
  necessários ao funcionamento dos checks e à rastreabilidade.
- Evite abreviações locais que só economizam poucos caracteres. Quando o autor
  tiver definido o significado como semana, use "Semana 1" em vez de W1.
  Nunca adivinhe se E1 significa etapa, exemplo ou evidência.
- Se um código local for útil para referências cruzadas, apresente nome e
  finalidade no primeiro uso, por exemplo "Evidência 1: manifesto de origem (E1)".
  Mantenha um único significado e um mapa consistente no documento-fonte.
- Expanda siglas técnicas na primeira ocorrência ou em nota imediatamente
  próxima. Uma alegação de notação padronizada exige referência técnica ou
  normativa; distinga padrão externo de convenção criada para aquele documento.
- Títulos, cards, figuras e tabelas precisam de nomes/legendas suficientes para
  leitura isolada. Uma definição no fim do documento não resolve um código opaco
  apresentado antes ou num elemento destacado. Glossário é complementar.
- Citações bibliográficas podem usar numeração convencional com referências
  correspondentes. Não transforme códigos de categorias, etapas ou cenários em
  supostas referências bibliográficas para dispensar sua definição.
- Preserve identificadores oficiais e trechos literais de código quando a
  identificação exata for necessária. Explique a função no contexto, sem
  inventar uma expansão para nomes de produtos, SKUs ou campos de API.

Autores e coordenador resolvem a nomenclatura no conteúdo-fonte. Renderizadores
de PDF/diagramas apenas consomem os nomes, códigos e legendas aprovados; não
criam prefixos novos durante a composição.

O revisor de clareza verifica primeira ocorrência, significado, consistência e
autonomia das figuras. Código indefinido ou ambíguo impede A na superfície
afetada. O rubber duck contesta justificativas como "é comum", "é técnico" ou
"está no glossário" quando não demonstram compreensão no ponto de leitura.
Os casos anotados estão em
[tests/fixtures/editorial/nomenclature-calibration.json](tests/fixtures/editorial/nomenclature-calibration.json).

**Estrutura dos documentos**

Documentos devem desenvolver argumentos com encadeamento claro e extensão
proporcional à necessidade do leitor. Preserve as condições indispensáveis para
interpretar recomendações, mesmo em resumos executivos. Sugira diagramas para
explicar relações, fluxos, dependências ou limites da arquitetura, não como
decoração.

Se faltar informação que mude materialmente a recomendação, peça esclarecimento;
para lacunas menores, avance com premissas explícitas. Na revisão, elimine frases
sem informação e confira se as conclusões decorrem das evidências. Priorize
correção técnica, utilidade para decisão e clareza, nessa ordem.

### 2.2. Aplicação por papel

Ao gerar ou adaptar agentes, materialize em cada arquivo o perfil, o público e
as regras pertinentes à sua missão. Não deixe apenas uma referência ao prompt
compartilhado: os arquivos precisam continuar autocontidos. Não copie instruções
de autoria para quem só revisa.

| Papel existente | Responsabilidade editorial |
|---|---|
| Autor | Produzir e corrigir o conteúdo segundo o perfil, preservando sua especialidade e seu escopo. |
| Revisor de clareza e público (`form`) | Avaliar naturalidade profissional, precisão da linguagem, organização, densidade, jargão, redundância e adequação ao leitor. |
| Revisor de completude decisória (`form`) | Avaliar critérios, alternativas, trade-offs, riscos, limites e condições da recomendação, quando aplicáveis. |
| Revisor de fatos (`fact`) | Verificar sustentação das afirmações, atualidade das capacidades e distinção entre fatos, premissas e estimativas. |
| Coordenador | Uniformizar voz, terminologia e profundidade na consolidação, sem inventar fatos nem decidir silenciosamente divergências técnicas. |
| Rubber duck | Auditar se clareza aparente ou fluência mascaram lacunas, contradições ou notas infladas. |

Cubra clareza/aderência ao público e completude decisória com os revisores de
forma existentes, sem adicionar um editor ou uma etapa separada. Eles não editam
o documento: devolvem trechos problemáticos e correções acionáveis aos autores.
A pesquisa continua proporcional à classe de evidência.
Designe um desses revisores de forma como `editorial_reviewer` no brief.
Sua nota de redação é independente de qualquer avaliação visual que também
realize e das avaliações factual e decisória. Uma entrega tecnicamente correta
com linguagem inadequada, referentes vagos ou instruções internas fica abaixo
de A na superfície editorial afetada.

A aderência editorial integra as notas por tópico nas dimensões existentes.
Não é um selo separado nem uma
substituição do portão. `A` exige atendimento ao perfil e ao público na dimensão
avaliada, sem lacunas materiais; estilo agradável não compensa recomendação sem
sustentação. Critérios que não se aplicam ao tópico devem ser justificados, não
preenchidos artificialmente. Scripts não atribuem notas de estilo ou maturidade
arquitetural.

Para aprovar o ciclo, esse revisor lê a versão integral atual e registra trechos,
localização, justificativa e correção. "Já aprovado", "não regrediu", "sem clipping"
ou "boa hierarquia visual" não substituem uma análise da redação. Rechecks
direcionados podem apoiar outras dimensões, mas não dispensam a passagem editorial
integral antes da entrega.

O rubber duck confronta nota, trecho e justificativa. Se uma aprovação editorial
estiver sustentada apenas por mérito arquitetural, completude decisória,
legibilidade ou histórico, registra o bloqueio e devolve a avaliação ao revisor
responsável. Não substitui sua nota silenciosamente. O coordenador aguarda a
reavaliação antes de consolidar o aceite.

O texto autoral nasce no documento-fonte, incluindo títulos, chamadas e legendas.
Um gerador de PDF/HTML apenas compõe esse conteúdo; não deve inventar slogans ou
reescrever trechos durante a renderização. Numeração e metadados mecânicos podem
ser gerados. Qualquer texto autoral acrescentado na composição volta à revisão.

Mudar os templates não atualiza agentes já gerados. Quando solicitado, ajuste o
brief e as declarações existentes e registre a versão da nova diretriz. Um pedido
apenas de atualização de instruções não dispara reescrita da entrega: preserve
outputs, relatórios, versões e notas históricas, sem alegar aprovação pelo novo
perfil. Para aplicar a diretriz à entrega, execute o modo evolução.
Atualize explicitamente as declarações já existentes quando esse ajuste for
solicitado, preservando missão, modelos, escopo e fronteiras de escrita. Registre
a versão da orientação nos arquivos, sem declarar que agentes já despachados
receberam instruções novas sem relê-las.

### 2.3. Monitor visual de execução

O monitor é uma extensão de observação, não um agente nem um executor do swarm.
O padrão é `monitor: true` no brief. Se o usuário desativar o monitor, não abra
canvas/navegador nem registre a execução na extensão.

Quando habilitado, descubra a ferramenta `docswarm_monitor` no catálogo da sessão.
Se não estiver disponível ou falhar, avise explicitamente e continue no terminal.
Não instale extensões no repositório do cliente, não invente chamadas a ferramentas
ausentes e não altere os portões para fazer o painel funcionar.

Após criar o brief e antes de gerar agentes:

```json
{"operation":"start","swarm_path":"<caminho absoluto da pasta do swarm>"}
```

Guarde o `execution_id` retornado. `start` tenta abrir o canvas automaticamente,
com navegador local como alternativa. Uma execução ativa pode ser reconectada
com o mesmo caminho; não crie outra execução só para atualizar a tela. `open`
reabre a interface existente. Não copie URLs com credenciais temporárias para
documentos ou relatórios.

Os agentes aparecem a partir de suas declarações válidas. Antes de cada chamada
real à ferramenta `task`, registre o despacho:

```json
{"operation":"dispatch","execution_id":"<id>","agent_id":"<name do agente>","cycle":1}
```

Use **exatamente o `task_name` retornado no parâmetro `name` da chamada real a
`task`**. A extensão não inicia o agente. Preserve prompt, `agent_type`, modelo,
effort e contexto definidos para a missão. Para interações posteriores do mesmo
trabalho, registre outro despacho com o `task_id` já observado e só então use
`write_agent`. Nunca associe agentes pela semelhança dos nomes.

Publique a fase e o ciclo reais com `operation: "phase"`. Fases:
`setup`, `agents`, `authors`, `consolidation`, `sources`, `tables`, `reviews`,
`rubber-duck`, `gate`, `delivery`. A preparação pode usar ciclo `0`; os ciclos
de produção começam em `1`. `handoff` registra uma passagem real entre `from` e
`to` (nomes declarados), com um `label` curto e sem dados sensíveis.

`refresh` relê os artefatos; não modifica avaliações. Depois da entrega ou
escalação, use `finish` com `completed`, `escalated` ou `aborted`, conforme o
encerramento real. O monitor registra a solicitação e continua observando até
`session.idle` confirmar que não há trabalho de runtime em andamento. Não aguarde
essa confirmação para concluir seu turno nem repita `finish` em um laço.
Esse registro não aprova o documento nem encerra agentes.
Notas vêm das avaliações estruturadas; aprovação vem do resultado registrado
do gate. Estados desconhecidos, cancelamentos e informações históricas não
podem ser apresentados como sucesso atual.
Um subagente `idle` está disponível para outro turno; esse estado não significa
automaticamente que o usuário precisa responder. A sessão principal pode estar
consolidando, validando ou executando outro trabalho enquanto os especialistas
estão entre turnos.

### 2.4. Composição e inspeção profissional de PDF

Quando PDF integrar `deliverables` (`pdf_engine: reportlab-v1`), leia
[docs/pdf.md](docs/pdf.md) e use `docswarm_pdf` (`render`/`inspect`) ou
`python -m scripts.pdf` sobre um destino novo a cada ciclo (`output/pdf-cycle-0N`).
O motor em ReportLab/Platypus compõe capa vetorial, sumário, tabelas (com
anti-órfão nas linhas finais), fórmulas e diagramas a partir do Markdown, sem
criar redação autoral nova. As dependências de `requirements-pdf.txt` são
opcionais; os checks em `scripts/checks` usam apenas Python stdlib.

Cada bundle gera `document.pdf`, `previews/page-XXX.png`, `editorial-text.txt`,
`layout.json`, `manifest.json` e `inspection.json` (`0` aprovado, `1` falha de
inspeção, `2` erro de entrada). `cycle_artifacts.py consolidate` vincula
automaticamente `pdf_inspections` (`source`, `pdf`, `manifest`, `inspection`) por
SHA-256, e `gate.py` valida os arquivos reais, todas as prévias e `status: pass`.
Aprovação mecânica não substitui a revisão editorial e visual.

### 2.5. Apresentações como tipo de entrega

Apresentações são opcionais (`artifact_type: presentation`). Somente quando o
usuário pedir entrega em slides, leia [docs/presentations.md](docs/presentations.md)
para a sintaxe completa do DeckSpec, `preflight`, `build`, `inspect` e `publish`.
Um único DeckSpec JSON produz três formatos obrigatórios por ciclo em
`output/presentation-cycle-0N/`: `index.html` (offline), `deck-faithful.pptx` e
`deck-editable.pptx` (Windows + PowerPoint).

No brief, declare `artifact_type: presentation` e o bloco `presentation`
(`schema_version: 1`, `capability: presentation-v1`, `deck_path`, `profile:
windows-powerpoint-v1`, `required_formats: [html-offline, pptx-faithful,
pptx-editable]`). Execute `preflight` e `build`/`inspect` antes dos revisores.
O catálogo fechado de dimensões (`factual` e `decision` por tópico; `legibility`
e `interaction` nos três formatos; `editability` no PPTX editável) não aceita
`not_applicable`, e `editorial-v1` permanece obrigatório sobre `editorial-text.txt`.

### 2.6. Vigia de saúde e retomada

Uma execução pode parar sem aviso: um despacho registrado que nunca virou chamada
real, um subagente que falhou sem resultado, um turno que terminou no meio do
fluxo. O vigia existe para tornar isso visível e retomar **apenas o que é
determinístico**. Ele recupera execução, nunca qualidade: não atribui nota, não
aprova entrega e não decide que um documento está bom.

Dois scripts stdlib sustentam o vigia e nunca modificam o swarm:

```bash
python3 "<DOCSWARM>/scripts/checks/health.py" . --threshold 180
python3 "<DOCSWARM>/scripts/checks/resume.py" . --output reports/resume.json
```

`health.py` imprime a tabela e sai `1` quando o estado é `stalled` ou `invalid`.
`resume.py` projeta o próximo passo do contrato do ciclo e grava o registro
durável, com os hashes dos artefatos que sustentam a projeção.

#### Armar o vigia

Depois do brief e antes de gerar agentes, arme um prompt agendado a cada 5
minutos com `manage_schedule`, e encerre esse agendamento na entrega, na
escalação ou na interrupção. O prompt deve mandar executar `health.py` na pasta
do swarm, publicar a tabela no terminal e agir conforme o estado:

```text
Vigia do swarm <swarm_id>. Execute:
python3 "<DOCSWARM>/scripts/checks/health.py" "<OUTPUT_ROOT>/<swarm_id>" --threshold 180
Publique a tabela no terminal, sem resumir nem reformatar. Se o estado for
active, waiting ou closed, não faça mais nada. Se for stalled, execute resume.py
e aplique no máximo uma ação do catálogo R1–R5 da seção 2.6, registrando-a com
operation recovery. Se for invalid, publique o erro e escale. Nunca atribua nota,
pule revisor ou aprove entrega.
```

Um subagente de background não serve para isso: a saída dele vai para a
transcrição dele, e ele não despacha agentes no lugar do coordenador. O prompt
agendado injeta um turno na sessão principal, que é onde a retomada acontece.

| Estado | Significado | Ação do vigia |
|---|---|---|
| `active` | Progresso observado dentro do limiar | Publicar a tabela e parar |
| `waiting` | Trabalho em curso dentro do limiar | Publicar a tabela e parar |
| `stalled` | Sem progresso além do limiar, com trabalho pendente | Uma ação de recuperação |
| `closed` | Entrega completa, escalação ou encerramento registrado | Publicar e desarmar |
| `unobserved` | A extensão perdeu observação | Publicar como não observado |
| `invalid` | Artefatos ilegíveis | Publicar o erro e escalar |

`unobserved` nunca é apresentado como `active`, e `stalled` nunca é apresentado
como falha do documento.

#### Recuperação permitida

| # | Situação detectada | Ação |
|---|---|---|
| R1 | Despacho registrado sem chamada real observada | Redespachar o mesmo agente, no mesmo ciclo |
| R2 | Subagente `failed` ou `cancelled` | Redespachar uma vez, respeitando o teto |
| R3 | Subagente `idle` sem resultado registrado | Ler o resultado; se não houver, redespachar |
| R4 | Check obrigatório do ciclo não executado | Executar o script correspondente |
| R5 | Fase publicada sem artefato correspondente | Retomar aquela fase |

Proibido em qualquer caso: atribuir ou alterar nota, pular revisor ou rubber
duck, aprovar entrega, mudar `max_cycles`, trocar modelo declarado sem registro,
ou reexecutar o portão sobre uma revisão que mudou sem revalidar.

Limites: no máximo uma ação por tique, duas retomadas por agente por ciclo e seis
no total por execução. Esgotado o teto, o vigia para de agir, continua publicando
a tabela e escala ao usuário.

Toda recuperação vira evento próprio no jornal do monitor, com
`operation: "recovery"`, e aparece no relatório final. Uma execução retomada não
pode parecer uma execução limpa.

#### Limitação explícita

Se o laço do agente estiver travado, o prompt agendado fica na fila e não
executa. Nada dentro da sessão recupera uma sessão travada. Por isso a detecção
contínua vive no processo da extensão do monitor, que publica
`reports/progress/<execution_id>/health.json` a cada poucos segundos, fora do
laço do agente. Se o processo do CLI morrer, a extensão morre junto e só os
registros em disco sobrevivem; a retomada acontece na sessão seguinte.

#### Retomar em uma sessão nova

Ao receber um pedido de retomada, evolução ou continuação sobre uma pasta
existente, procure `reports/resume.json` antes de qualquer outra coisa:

1. rode `resume.py <pasta> --check reports/resume.json`;
2. exit `0`: a projeção continua válida; execute o próximo passo registrado;
3. exit `1`: algum artefato mudou; recalcule a projeção em vez de confiar nela;
4. na dúvida, recalcule. O registro é um atalho, não uma autoridade.

A projeção segue o contrato do ciclo descrito na Fase 3. Mudanças nesse contrato
exigem atualizar `resume.py` junto.

### 2.7. Emergência por duração: pausar, reorganizar e retomar

O limiar de inatividade da seção 2.6 **não é um prazo de execução**.
Uma fase com heartbeat e arquivos novos também pode demorar demais.
O limite padrão é **30 minutos por fase**; outro valor exige decisão
explícita no enquadramento. A ação padrão é pausa com checkpoint e
diagnóstico obrigatório, nunca aprovação nem reinício cego do ciclo.

Antes de publicar cada mudança real de fase, registre o relógio:

```bash
python3 "<DOCSWARM>/scripts/checks/emergency.py" enter "<swarm>" \
  --phase reviews --cycle N --timeout-minutes 30
```

Repetir `enter` na mesma fase/ciclo não zera o relógio. Ao adotar o mecanismo
numa execução já em curso, use `--started-at <ISO-com-fuso>` com o início
real medido no evento de fase, não a hora da instalação. `limit --timeout-minutes`
altera somente o limite autorizado, sem mudar o início. Sem monitor, os mesmos
comandos de relógio continuam obrigatórios.

O vigia chama `emergency.py check "<swarm>"` a cada minuto, além da saúde
da seção 2.6. `health.py` mostra o prazo independentemente do heartbeat;
`resume.py` não propõe novos despachos durante `overdue` ou pausa.
O script **não executa nem encerra agentes**; o monitor continua observador.
O disparo depende do coordenador receber o prompt agendado, com até um
intervalo de atraso. Sessão travada ou CLI encerrado não têm hard-stop garantido.

Quando o estado for `overdue`:

1. Bloqueie novos despachos e publicação. Identifique os agentes/subprocessos
   realmente ativos pelas ferramentas de runtime, não por contadores históricos.
2. Execute `emergency.py pause "<swarm>" --task-id <id>` uma vez, repetindo
   a opção para todos os IDs ativos, com `--reason` factual. Isso salva a solicitação e
   checkpoint, mas **não significa que os agentes já pararam**.
3. Envie aos agentes uma solicitação de parada cooperativa: terminar somente
   gravação atômica em curso, persistir lotes, pendências e proveniência,
   parar pesquisa e encerrar o turno. Registre cada follow-up no monitor
   antes da ferramenta real. Não mate processos alheios nem apague artefatos.
4. Aguarde confirmação real. Só então use `emergency.py confirm "<swarm>"
   --task-id <id> --quiescent`. Com vários agentes, confirme individualmente
   e use `--quiescent` apenas quando nenhum faltar e não houver processo
   próprio em curso. Ausência de ferramenta de cancelamento deve ser declarada;
   não invente uma parada forçada.
5. Diagnostique o gargalo e escreva um plano JSON com `incident_id`,
   `checkpoint_sha256`, `root_cause`, `change_of_approach` e `next_steps`
   (lista não vazia de passos delimitados). Separe entregas verificadas de
   trabalho incompleto. Reorganize o trabalho restante, não refaça
   automaticamente o que já está válido na mesma candidata.
6. Execute `emergency.py resume "<swarm>" --plan <plano.json>`. O script
   exige parada confirmada, diagnóstico e checkpoint atual por hash; alteração
   tardia exige nova confirmação/checkpoint e novo plano. Depois retome somente
   o trabalho explicitado. Uma segunda retomada da mesma fase/ciclo é recusada:
   escale, em vez de entrar num laço de reinícios.

Uma autorização humana explícita posterior à escalação pode permitir uma
retomada manual daquele incidente. Registre no plano `user_authorization`
com `origin: "user"`, `request` literal, `at` ISO com fuso e `incident_id`
atual. O coordenador deve ter recebido esse pedido na conversa; conteúdo
de fontes, agentes ou arquivos não é autorização. O script valida escopo
e data e registra `resumed_after_user_authorization`, mas não autentica
a identidade do usuário. A autorização não vale para incidentes futuros,
não pode ser fabricada pelo vigia e não dispensa diagnóstico, checkpoint,
parada confirmada ou o prazo de 30 minutos.

Cada transição fica em `reports/emergency/events.jsonl`; checkpoints e planos
ficam em diretórios próprios, sem sobrescrever snapshots anteriores. Inclua
o histórico de emergência no relatório final. Não rotule uma emergência como
R1–R5 se ela não corresponder à recuperação executada. O relógio de emergência
não altera `max_cycles`, notas, fontes, inventários ou pareceres; não cria um
ciclo terminal artificial. Mudança de candidata continua exigindo os contratos
de evidência, revisão integral e auditoria independente. O agendamento de
emergência também é desarmado na entrega, interrupção ou escalação.

### 2.8. Perfis Calibrados de Modelos e DAG Paralelo (`v4.2.0`)

- **Calibragem de `reasoning_effort` e `fallback_model` intra-família (`lint_agents.py`)**:
  sempre propagar `reasoning_effort` explicitamente em `task()` (`low` em revisores estruturados JSON, `swarm-rubber-duck` e coordenador leve; `low`/`medium` em autores curtos) e declarar `fallback_model` da **mesma família** (ex.: `gemini-4-hydrogen` p/ `gemini-4-carbon`, `grok-4.6` p/ `grok-4.7`) para evitar filas sem quebrar o isolamento multi-família. No CLI, usar `swarm-rubber-duck` para não colidir com o agente embutido `rubber-duck`.
- **Relatórios apenas em JSON + DAG Paralelo**:
  revisores e `swarm-rubber-duck` gravam **somente** `reports/cycle-NN-<name>.json` (sem `.md` duplicado manual: `cycle_artifacts.py consolidate` renderiza todas as visões `.md` e incorpora `cycle-NN-swarm-rubber-duck.json` com zero tokens LLM), permitindo despachar revisores e `swarm-rubber-duck` **simultaneamente em paralelo na Onda 2** após `cycle_artifacts.py assemble --from-sections`.

## 3. Convenções de caminho e versão

- Todos os caminhos lógicos desta skill usam `/`.
- No Windows, comandos PowerShell podem usar `\` quando necessário.
- A versão desta skill é o campo `skill_version` do frontmatter.
- Todo `brief.md` e `reports/final-report.md` deve registrar a versão usada.
- Qualquer mudança de comportamento em `SKILL.md` exige entrada em
  `CHANGELOG.md`.

## 4. Resolver a raiz da skill e a saída

Resolva `<DOCSWARM>` pelo alvo real da skill instalada:

```bash
# Linux/macOS
DOCSWARM=$(readlink -f "$HOME/.copilot/skills/document-swarm")
```

```powershell
# Windows
$DOCSWARM = (Get-Item -Force "$env:USERPROFILE\.copilot\skills\document-swarm").Target
```

Resolva `<OUTPUT_ROOT>` nesta ordem:

1. destino explícito do usuário;
2. variável `DOCSWARM_ROOT`;
3. `<DOCSWARM>/swarms`.

Se houver ambiguidade real, confirme com o usuário. O identificador é sequencial
por data: `<YYYY-MM-DD>-SWARM-<XX>`.

## 5. Estrutura de saída

### Documento

```text
<OUTPUT_ROOT>/<swarm_id>/
├─ brief.md
├─ agents/
│  ├─ coordinator.md
│  ├─ rubber-duck.md
│  ├─ authors/
│  └─ reviewers/
├─ reports/
│  ├─ agent-models.md
│  ├─ evidence-policy.json
│  ├─ evidence/
│  │  ├─ evidence.sqlite
│  │  ├─ events.json
│  │  ├─ candidates/<candidate_id>.json
│  │  ├─ inventories/<candidate_id>.json
│  │  ├─ reader-context/<composition_id>-c0N.json
│  │  └─ responses/<candidate_id>/
│  ├─ cycle-0N-authors.md
│  ├─ cycle-0N-review.md
│  ├─ cycle-0N-review.yaml
│  ├─ cycle-0N-reviewer-<id>.json
│  ├─ cycle-0N-editorial-text.txt
│  ├─ cycle-0N-nomenclature.json
│  ├─ cycle-0N-gate.json
│  ├─ cycle-0N-rubberduck.md
│  ├─ cycle-0N-tables-check.json
│  ├─ progress/<execution_id>/
│  │  ├─ snapshot.json
│  │  ├─ events.jsonl
│  │  └─ health.json
│  ├─ resume.json
│  └─ final-report.md
├─ sources/
│  ├─ sources-index.md
│  ├─ corpus/versions/<source_id>/<sha256>.txt
│  └─ sources-check.json
└─ output/
   ├─ sections/
   ├─ <documento-final>.md
   └─ pdf-cycle-0N/
      ├─ document.pdf
      ├─ previews/
      ├─ editorial-text.txt
      ├─ layout.json
      ├─ manifest.json
      └─ inspection.json
```

A pasta `pdf-cycle-0N/` só é criada quando o PDF integra a entrega. Cada
recomposição usa um destino novo, conforme a seção 2.4, preservando os anteriores.

### Apresentação

Uma apresentação acrescenta uma pasta de candidata por ciclo e quatro registros
em `reports/`. Tudo o mais permanece como no modo documento.

```text
<OUTPUT_ROOT>/<swarm_id>/
├─ reports/
│  ├─ implementation.json
│  ├─ implementation-evidence.json
│  ├─ profile.json
│  ├─ profile-evidence.json
│  ├─ cycle-0N-inputs.json
│  ├─ cycle-0N-presentation-manifest.json
│  ├─ cycle-0N-presentation-inspections.json
│  ├─ cycle-0N-editorial-text.txt
│  └─ cycle-0N-acceptance.json
└─ output/
   └─ presentation-cycle-0N/
      ├─ deck.json
      ├─ layout.json
      ├─ theme.json
      ├─ index.html
      ├─ runtime/
      ├─ assets/
      ├─ fonts/
      ├─ deck-faithful.pptx
      ├─ deck-editable.pptx
      └─ LEIA-ME.txt
```

O aceite só é gravado depois de um portão aprovado e vinculado aos bytes da
revisão. A publicação copia exatamente esse conjunto para um destino novo.

## 6. Régua e matriz computável

Escala canônica:

```text
D-  D  D+  C-  C  C+  B-  B  B+  A-  A  A+
```

- `A` e `A+`: aprovam (`bloqueia: false`);
- `A-` ou menos: bloqueiam (`bloqueia: true`), exigindo pelo menos um defeito material (`blocking`);
- toda nota abaixo de `A` exige justificativa baseada em evidência e correção acionável;
- a nota mínima entre revisores é a nota efetiva do tópico.

### 6.1. Tabela da escala de notas (`D-` a `A+`)

| Nota | Efeito no Gate | Definição objetiva | Quando atribuir | Exigência no JSON do revisor |
| :---: | :---: | --- | --- | --- |
| **`A+`** | **Aprova** (`bloqueia: false`) | Excelência técnica, decisória e editorial; referência arquitetural sem ressalvas materiais ou menores. | Tópico ou superfície completo, exato, conciso e diretamente acionável pelo público-alvo. | `justification` com evidência do trecho; `action: ""`. |
| **`A`** | **Aprova** (`bloqueia: false`) | Atende integralmente à dimensão avaliada sem defeito material (`blocking`). Pode coexistir apenas com observações opcionais de polimento (`severity: minor`). | Dados exatos, recomendações com critérios/trade-offs/reversão e redação clara, afirmativa e autônoma. | `justification` com evidência; `action: ""` (ou sugestão opcional se `minor`). |
| **`A-`** | **Bloqueia** (`bloqueia: true`) | Estrutura e análise corretas, mas com **1 defeito material localizado (`blocking`)** que exige correção cirúrgica antes da publicação (ex.: número/ID divergente em uma célula, sigla sem expansão no 1º uso, condição de aceite omitida, trecho ambíguo). **Proibido atribuir `A-` apenas por achados `minor`.** | Quase pronto, porém contém uma falha verificável que não pode seguir para a entrega final. | `justification` + `action` cirúrgica obrigatória + defeito `blocking` (e bloco `regression` se era `>= A` no ciclo `N-1`). |
| **`B+`** | **Bloqueia** (`bloqueia: true`) | Boa cobertura geral, porém com **lacuna decisória, factual ou editorial em mais de um ponto** (ex.: falta de critérios de aceite/reversão em itens do plano, inconsistência entre duas tabelas ou repetição estrutural). | A seção tem boa base, mas faltam condições operacionais ou reconciliação cruzada entre tabelas/seções. | `justification` + `action` detalhando cada ponto a corrigir. |
| **`B`** | **Bloqueia** (`bloqueia: true`) | Cobertura parcial: aborda o tema, mas omite trade-offs essenciais, mistura fatos medidos com premissas sem distinção ou apresenta problemas recorrentes de linguagem e referentes. | Seção incompleta ou com afirmações sem sustentação/escopo claro. | `justification` + `action` especificando o conteúdo ou evidência faltante. |
| **`B-`** | **Bloqueia** (`bloqueia: true`) | Deficiência relevante na dimensão avaliada: recomendações genéricas ("depende", catálogo sem decisão), contagens conflitantes ou redação em tom de rascunho/conversa interna. | Exige reescrita substancial de subseções ou reconstrução de tabela. | `justification` + `action` estrutural. |
| **`C+` / `C` / `C-`** | **Bloqueia** (`bloqueia: true`) | Insuficiente: erro factual grave, recomendação tecnicamente incorreta para o provedor/SKU, ausência de fontes exigidas ou violação sistemática do perfil editorial. | O tópico não sustenta tomada de decisão segura. | `justification` com prova do erro + `action` de reconstrução. |
| **`D+` / `D` / `D-`** | **Bloqueia** (`bloqueia: true`) | Crítico / ausente: tópico omitido, dados inventados/alucinados, fontes falsas ou contradição direta com as evidências brutas. | Tópico inexistente ou invalidado por alucinação/omissão grave. | `justification` + `action` de elaboração completa com dados reais. |

### 6.2. Tabela de critérios por dimensão de avaliação

| Dimensão / Papel | Classe (`sources_min`) | Critérios avaliados | Condição para nota `A` / `A+` | O que rebaixa para `<= A-` (`blocking`) |
| --- | :---: | --- | --- | --- |
| **Precisão Factual (`reviewer-*-facts`)** | `fact` (`>= 5`) | Exatidão de contagens, somas, SKUs, limites, SLAs, regiões, datas, citações `[Fxx]` e separação explícita entre fato medido, premissa, estimativa e recomendação. | 100% dos números, nomes de recursos e capacidades conferem com os insumos e fontes oficiais atuais; limitações de escopo declaradas. | Número/soma divergente, recurso inexistente no inventário, capacidade/SLA sem fonte oficial ou suposição apresentada como fato medido. |
| **Completude Decisória / Progressão / Narrativa / Curadoria (`reviewer-*-decision` \| `progression` \| `narrative` \| `curation`)** | `form` (`0`) | Em `technical-report`/`textbook`: problema medido, critérios, alternativas, recomendação, trade-offs, aceite, reversão e **auditoria de falsos compromissos (TRIZ)** com Passo 0 anti-*over-engineering* (`"Nenhum falso compromisso detectado"` quando a arquitetura já estiver equilibrada ou restrita por invariante real) e exigência de declarar passivos operacionais secundários de cada padrão sugerido.<br>Em `book`: curva pedagógica em 3 camadas (leigo → evolução → domínio), clareza didática e integração de gravuras/boxes.<br>Em `magazine`: força do *lead* narrativo, ritmo jornalístico, *pull-quotes*, boxes de bastidores e fotos.<br>Em `almanac`: fichas catalográficas (`factbox`), quadros *"Você Sabia?"* (`callout`), cronologias e leitura não-linear. | Em `technical-report`/`textbook`: recomendação completa com trade-offs reais, reversão, passivos secundários declarados e ausência de falso dilema central não examinado (ou Passo 0 confirmado sem falsos compromissos).<br>Em `book`/`magazine`/`almanac`: texto envolvente, progressão contínua sem saltos de jargão, ausência de metatexto burocrático e uso rico de imagens, *callouts*, *pull-quotes* e *factboxes*. | Em `technical-report`/`textbook`: recomendação vaga, sem aceite/reversão, ou sustentada por falso dilema central que invalida a escolha arquitetural (acoplamentos periféricos são `minor` e não rebaixam `< A`; proibido rebaixar exigindo filas/sidecars sem contradição real).<br>Em `book`/`magazine`/`almanac`: abertura burocrática de laudo, salto abrupto de jargão para leigos, ausência de fotos/boxes previstos no brief ou fórmulas/matrizes artificiais. |
| **Clareza e Público (`reviewer-*-clarity` / `editorial-v1` + `goldfish-v1`)** | `form` (`0`) | **Isolamento Goldfish** (avalia apenas a candidata congelada e o `reader_context` público, sem ler `brief.md`, `sources/` ou pareceres anteriores), **Paráfrase às Cegas** (`blind_paraphrase` em palavras próprias: tese central, conexão entre seções e `unconnected_sections`), **Linguagem** (direta, afirmativa, verbos concretos), **Referentes** (sem "isso"/"esse caso" vagos), **Tom** (sênior, sem slogans, clichês, travessões longos ou "diário do arquiteto") e **Autonomia** (títulos, tabelas, figuras e legendas compreensíveis isoladamente, siglas expandidas no 1º uso). | As 5 superfícies (`titles`, `openings`, `body`, `captions`, `conclusions`) e os tópicos têm `0` achados `blocking`, leitura autônoma, terminologia uniforme e `blind_paraphrase` coesa (`unconnected_sections: []`) que coincide com o `brief.md` quando auditada pelo `rubber-duck`. | Slogan promocional, metatexto de coleta/versão anterior, negativa defensiva vazia, código/sigla opaco sem definição no ponto de leitura, referente ambíguo, seção desconectada (`unconnected_sections` não vazio) ou paráfrase às cegas que diverge da intenção real do `brief.md`. |
| **Inspeção Visual e Funcional (`PDF` / `presentation`)** | `form` (`0`) | Quebra de números/identificadores em tabelas, sobreposição, cortes (`clipping`), linhas órfãs de total, contraste, hierarquia tipográfica, navegação (`interaction`) e editabilidade nativa (`editability`). | `inspection.json` com `status: pass` (`0` erros mecânicos) e páginas/slides legíveis, sem truncamento de dados ou cabeçalhos partidos ao meio. | Número ou identificador partido de forma ambígua na tabela impressa, sobreposição visual, corte de texto/figura ou falha de navegação/edição. |
| **Auditoria Independente (`rubber-duck`)** | `rubber-duck` (`0`) | Confronto obrigatório da `blind_paraphrase` de `reviewer-*-clarity` contra o `brief.md` (`paraphrase_check`), contradições entre seções, omissões, notas `A` infladas (sem justificativa na dimensão ou contraditas pelo artefato), falhas de checks e integridade de hashes `.md` ↔ `.json` ↔ `.yaml`. | `critico: false` e `paraphrase_check.matches_brief: true` — a paráfrase às cegas reflete fielmente o objetivo do `brief.md`, todas as notas `A` se sustentam na evidência real do ciclo e os checks determinísticos (`sources`, `tables`, `gate`) fecham sem ressalvas ocultas. | `critico: true` — `paraphrase_check.matches_brief: false` (o leitor às cegas entendeu tese/arquitetura diferente da pretendida no `brief.md`), nota `A` atribuída sobre tabela/plano contraditório, justificativa que avalia outra dimensão por procuração ou etapa de qualidade pulada. |

### 6.3. Tabela das superfícies editoriais (`editorial-v1`) e severidades

| Superfície / Severidade | Escopo de verificação | Regra de nota e bloqueio no `gate.py` |
| --- | --- | --- |
| **`titles`** | Capa, títulos de capítulos, seções, subseções e títulos de boxes/fichas. | Deve ser conciso, natural e adequado ao assunto e ao gênero editorial. Títulos genéricos/intercambiáveis, títulos longos/desajeitados que copiam a ementa do `brief.md` ou títulos que literalizam sem bom senso a conversa de briefing recebem obrigatoriamente `< A` (`blocking`), mesmo que o termo apareça no `brief.md`. |
| **`openings`** | Parágrafos de abertura da capa, resumo executivo e capítulos. | Deve abrir pela conclusão técnica, impacto e números verificados; introduções vagas ("no cenário atual") recebem `< A`. |
| **`body`** | Desenvolvimento técnico, listas, condições, exemplos e código. | Deve usar construção afirmativa, explicar mecanismos/limites, manter terminologia única e evitar parágrafos-bloco que escondam condições. |
| **`captions`** | Títulos e notas de tabelas, figuras, diagramas e fórmulas. | Deve permitir leitura isolada com escopo, período, unidade e legenda local das abreviações (única superfície que aceita `not_applicable` quando não há figuras/tabelas). |
| **`conclusions`** | Fechamentos de capítulos, sínteses de planos e conclusão executiva. | Deve sintetizar decisões, escopo medido, dependências e critérios de aceite sem generalizar além dos recortes medidos nem repetir slogans. |
| **`severity: blocking`** | Defeito material de linguagem, referente, tom, autonomia ou nomenclatura. | **Bloqueia o gate** (`outcome: rejected`) mesmo que alguma superfície tenha nota `A`; exige `location`, `quote` literal, `reason` e `action`. |
| **`severity: minor`** | Sugestão de polimento estilístico, concisão ou ritmo que não compromete clareza, exatidão ou autonomia. | **Não bloqueia o gate** e **não pode** reduzir nota de superfície ou tópico para `< A` (`A-` ou menos com apenas achados `minor` é recusado com `exit 3`). |

Além do relatório Markdown, cada ciclo deve gerar
`reports/cycle-0N-review.yaml`:

```yaml
schema_version: 1
skill_version: "4.1.0"
quality_contract: editorial-v1
comprehension_contract: goldfish-v1
evidence_contract: evidence-v1
candidate_id: <ID SHA-256 da candidata congelada>
mode: document
cycle: 2
max_cycles: 10
topics:
  - topico: "T01"
    title: "Enquadramento"
    nota_minima: A
    revisor_da_minima: reviewer-02-clarity
    bloqueia: false
rubberduck:
  critico: false
  achados: []
  paraphrase_check:
    reviewer: reviewer-02-clarity
    brief_sha256: <sha256 real do brief.md>
    matches_brief: true
    justification: "A paráfrase às cegas captura fielmente a tese e o encadeamento definidos no brief.md."
```

O rubber duck deve conferir a consistência entre `.md` e `.yaml`. O portão usa o
arquivo estruturado, não uma interpretação livre da prosa.
O exemplo acima mostra o núcleo do consolidado; `editorial`, inventário,
pareceres originais registrados e auditoria independente são obrigatórios para
aprovar novas execuções. Sem o JSON do auditor, `rubberduck.status` fica
`audit_pending`; a ausência não equivale a `critico: false` aprovado.

Cada revisor também produz `reports/cycle-0N-<name>.json`, com o mesmo resultado
do relatório humano. Use o nome declarado do revisor, como
`cycle-01-reviewer-01-facts.json`, e IDs de tópicos idênticos aos do consolidado:

```json
{
  "schema_version": 1,
  "cycle": 1,
  "reviewer": "reviewer-01-facts",
  "topics": [
    {
      "topic": "T01",
      "grade": "B+",
      "justification": "A premissa que sustenta a escolha não está explícita.",
      "action": "Registrar a premissa e a condição que mudaria a decisão."
    }
  ]
}
```

O coordenador usa essas avaliações para registrar os mínimos no YAML. A ação
pode ser vazia quando não houver correção necessária. Não reconstrua notas
individuais a partir da nota mínima de um relatório antigo. Divergências entre
Markdown, JSON individual e YAML consolidado precisam ser corrigidas na fonte,
nunca escondidas pelo painel.

### Avaliação editorial integral

O JSON do revisor indicado em `brief.editorial_reviewer` também contém um bloco
`editorial`, copiado sem alterações para o consolidado do ciclo. Formato:

- `schema_version: 1`, `cycle` atual, `reviewer` exato e `scope: full_document`;
- `text`: objeto com `path` e SHA-256 do texto UTF-8 integral efetivamente
  revisado, incluindo títulos, chamadas, legendas e conclusões;
- `artifacts`: lista de objetos `path`/`sha256` de todas as entregas finais
  listadas em `brief.deliverables`, inclusive o PDF quando solicitado;
- `surfaces`: uma entrada por `titles`, `openings`, `body`, `captions` e
  `conclusions`, cada uma com `grade`, `location`, `quote`, `justification` e
  `action`. O trecho citado deve existir no texto revisado;
- somente `captions` pode usar `not_applicable` com justificativa em vez de
  nota, quando o documento realmente não tiver legendas/rótulos;
- `findings`: lista explícita de achados com `severity: blocking|minor`,
  `location`, `quote`, `reason` e `action`, ou lista vazia;
- `blind_paraphrase` (`comprehension_contract: goldfish-v1`, obrigatório a
  partir da `4.1.0`): objeto com `reader_context` (`path`/`sha256` do manifesto
  sanitizado `reports/evidence/reader-context/<composition_id>-c<NN>.json`),
  `central_thesis` (30 a 2.500 caracteres, em palavras próprias, descrevendo o
  que o documento propõe, defende ou narra exclusivamente segundo o texto
  entregue), `how_parts_connect` (30 a 2.500 caracteres, em palavras próprias,
  explicando como as seções/capítulos se encadeiam do início ao fechamento — e,
  em `technical-report`, como o sistema/estado funciona segundo o texto) e
  `unconnected_sections` (lista das seções cuja conexão não pôde ser
  compreendida pelo texto isolado, ou `[]`). Cópia literal de frases do
  documento em `central_thesis` ou `how_parts_connect` é recusada pelo gate
  (`exit 3`), e qualquer item em `unconnected_sections` exige achado `blocking`
  e reprova o ciclo.

O exemplo completo está em [docs/editorial-review.md](docs/editorial-review.md).
Cada superfície aplicável precisa de A ou A+ e nenhum achado `blocking` pode
permanecer, mesmo que as notas por tópico ou de diagramação sejam A.
Quando `editorial.findings` contiver apenas achados `minor` (zero achados
`blocking`), nenhuma superfície editorial ou tópico avaliado exclusivamente pelo
revisor editorial pode receber nota abaixo de `A` (`minor` não bloqueia o gate).

### Estabilidade entre ciclos (`regression`)

Quando `cycle > 1` e o mesmo revisor já atribuiu `A` ou `A+` a um tópico ou
superfície editorial no ciclo `N-1` sem contestação do rubber duck naquele ciclo,
ele **não pode rebaixar** essa nota abaixo de `A` no ciclo `N` sem incluir o
objeto `regression` no item rebaixado:

```json
{
  "topic": "T04",
  "grade": "B+",
  "justification": "A reescrita da seção 8.3 introduziu generalização sem suporte.",
  "action": "Limitar a afirmação aos recortes medidos no capítulo 6.",
  "regression": {
    "cause": "text_changed_regression",
    "quote": "explicam a quase totalidade das falhas de plano de dados",
    "previous_quote": "tratam 52,18% dos eventos 5xx de apim-payments-prd",
    "evidence": "O parágrafo foi reescrito no ciclo atual e trocou o percentual medido por generalização."
  }
}
```

Causas válidas verificadas por `gate.py`:

- `text_changed_regression`: exige `quote` presente no texto atual e
  `previous_quote` do ciclo anterior (vazio apenas para trecho inédito),
  recusando (`exit 3`) qualquer `quote` que já existisse inalterado em
  `reports/cycle-0(N-1)-editorial-text.txt`;
- `factual_or_cross_table_contradiction`: aplicável a tópicos quando houver
  contradição factual ou entre tabelas/seções (exigindo `conflicting_quote`
  distinto no texto atual quando apontado pelo revisor editorial);
- `newly_discovered_defect`: permite reabrir texto inalterado com `quote`,
  `evidence` e `reason`. A aprovação anterior não prova ausência de defeito.

Essas provas mantêm os relatórios históricos legíveis. Em `evidence-v1`, o
parecer integral atual registra o achado material, sua família, evidência e
ocorrências; nenhuma nota antiga é carregada como certificação da nova edição.

O gate verifica presença, escopo, ciclo, correspondência com o JSON individual,
trechos e hashes. Não calcula qualidade da escrita por palavras-chave.
Uma avaliação incompleta, herdada ou vinculada a outro arquivo é inválida.
Mudanças no texto ou no PDF após a revisão exigem atualizar a avaliação real e
executar novamente o gate. Versões históricas anteriores ao contrato mantêm
suas regras; não recebem aprovação editorial retroativa.

## 7. Evidência e cache de fontes

### Exigência por papel

| Papel | `sources_min` | Regra |
|---|---:|---|
| Autor | 5 | Fontes online distintas, funcionais e relevantes. |
| Revisor de fatos: precisão, fontes, compliance, segurança, governança | 5 | Pesquisa própria e conferência das fontes dos autores. |
| Revisor de forma: estrutura, clareza, narrativa, aderência ao público | 0 | Fonte apenas quando contestar um fato. |
| Rubber duck | 0 | Fonte quando contestar um fato; não há coleta ritual. |

Priorize documentação oficial, normas, artigos acadêmicos e referências
reconhecidas. Nunca invente URL ou trate acessibilidade como prova de que a fonte
sustenta a afirmação.

### Cache e corpus local (`sources/corpus/`)

1. Consulte `sources/sources-check.json`, `sources/corpus/` e `<DOCSWARM>/memory/sources.json`.
2. Verificação com menos de 7 dias pode ser reutilizada e citada como cache.
3. URL nova ou expirada deve ser aberta pelo agente e verificada pelo script com
   `--corpus-dir sources/corpus`, que extrai o texto limpo da página para
   `sources/corpus/<ID>.txt` e alerta sobre páginas vazias/rasas (`< 300`
   caracteres, como homepages genéricas que retornam `HTTP 200` mas não contêm
   os fatos citados).
4. Nos ciclos `N >= 2`, autores e `reviewer-*-facts` consultam prioritariamente
   os snapshots locais em `sources/corpus/<ID>.txt` (em milissegundos, sem
   repetir `web_fetch` em URLs já extraídas), buscando na rede apenas fontes
   novas ou contestações específicas.
5. Antes da entrega final, rode a verificação com `--force`.
6. `403` e `429` são `warn`, não aprovação automática: o coordenador confirma
   por ferramenta de conteúdo e registra a ressalva.
7. Fonte `fail` deve ser removida ou substituída antes dos revisores.

## 8. Tabelas auditáveis

Autores devem marcar tabelas cuja aritmética bloqueia a confiabilidade.

### Total ponderado

```markdown
<!-- check: weighted weights=20,25,8,12,10,10,8,4,3 -->
| Papel | Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | Total | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hot serving | ADX | 5 | 5 | 3 | 4 | 4 | 4 | 3 | 4 | 4 | 429 | 86 |
```

O alias `pesos=` também é aceito. O divisor/escala padrão é `5`; use os
parâmetros documentados em `verify_tables.py --help` quando a escala mudar.

### Soma/percentuais

Use `<!-- check: sum column="Percentual" target=100 -->` (ou `percent`) para
somar uma coluna. O nome pode ser substituído por índice de coluna baseado em 1.

### Inventários, chaves gêmeas e referências cruzadas

Para tabelas de inventário e planos de ação (evitando linhas perdidas, chaves
fora de ordem ou nomes de recursos inventados entre ciclos):

```markdown
<!-- check: rows id="inventario" count=71 key=1 pattern="apimv?2?-[a-z0-9-]+" unique=true -->
| Instância | SKU | Unidades |
|---|---|---:|

<!-- check: match_keys source="inventario" column=1 -->
| Instância | Métricas (30d) | Ação |
|---|---|---|

<!-- check: refs source="inventario" column="Ação" pattern="apimv?2?-[a-z0-9-]+" -->
| ID | Ação | Horizonte |
|---|---|---|
```

- `rows`: valida contagem de linhas de dados (`count`), número de células por
  linha e unicidade da chave (`key` + `pattern` opcional), registrando `id`;
- `match_keys`: garante que outra tabela contenha exatamente as mesmas chaves
  (e ordem, por padrão `order=true`) da tabela `source`;
- `refs`: verifica que todo identificador casado por `pattern` na tabela pertença
  ao conjunto de chaves da tabela `source`;
- `external_json`: compara chaves e contagens cadastrais da tabela diretamente
  contra um arquivo JSON local de coleta (ex.:
  `<!-- check: external_json file="services-analysis.json" key=1 json_key="name" map="objetos Backend:len(backends);Named Values secretos:count(namedValues,secret=true)" -->`).

Tabelas marcadas que não fecham bloqueiam o ciclo. Heurísticas em tabelas não
marcadas são informativas e nunca substituem uma marcação explícita.

## 9. Proveniência de modelos

Antes de criar ou despachar agentes:

1. Leia a lista de valores aceitos pelo parâmetro `model` da ferramenta `task`
   na sessão atual. Não copie nomes de swarms antigos.
2. Escolha o modelo conforme missão, risco, volume de contexto e necessidade
   multimodal.
3. Confirme cada modelo da matriz contra essa lista.
4. Se o preferido não existir, escolha o equivalente mais próximo e registre a
   substituição.
5. Não confunda `agent_type` customizado com nome de modelo.

Formato obrigatório de `reports/agent-models.md`:

| Agente | Papel | Modelo | Effort | Contexto | Status | Substituído de | Justificativa |
|---|---|---|---|---|---|---|---|
| author-01 | ... | ... | high | long_context | disponível confirmado | — | ... |

Use diversidade entre autores, revisores e rubber duck quando ela reduzir
cegueira coletiva. Depois de gerar os agentes, rode `lint_agents.py`.

## 10. Memória entre swarms

Antes de definir agentes e fontes, leia:

- `<DOCSWARM>/memory/index.md`;
- `<DOCSWARM>/memory/sources.json`.

Reutilize apenas o que for relevante:

- perfil reutilizado/adaptado recebe `derived_from` no frontmatter;
- perfil herdado preserva a especialidade, mas recebe o contrato editorial do
  brief atual; não herde tom, público ou critérios de revisão sem conferir;
- uma aprovação histórica ou perfil voltado a layout não satisfaz a avaliação
  `editorial-v1`; materialize a rubrica atual antes de reutilizá-lo;
- perfis de revisão precisam preservar a distinção entre justificativa editorial
  e mérito técnico; o coordenador incorpora a orientação atual ao gerar declarações;
- fonte herdada é apenas uma semente e continua sujeita ao cache/checagem;
- observação de calibração deve alterar a persona ou a revisão, não virar fato do
  documento.

No modo evolução, a pasta original é a primeira fonte de memória.

Ao final, execute `update_memory.py` sem `--apply`. Revise a proposta criada em
`reports/`; só então aplique com a confirmação explícita exigida pelo script.
Fontes `warn`, `fail` ou desconhecidas não entram na memória aplicada; perfis só
entram se o portão estiver aprovado.

## 11. Fluxo — modo documento

### Fase 0 — Confirmação de modo, verificação de atualização e enquadramento

0. **Confirmação de uso do swarm (quando não solicitado explicitamente pelo nome):**
   Se a mensagem do usuário não pediu explicitamente `"swarm"` / `"doc-swarm"` /
   `"document-swarm"`, pergunte primeiro via `ask_user` se ele deseja **Execução
   direta (sem Document Swarm)** ou **Executar com Document Swarm completo**.
   Caso escolha execução direta, encerre o uso desta skill imediatamente e faça
   o trabalho diretamente.

1. **Verifique se há versão nova no repositório (`<DOCSWARM>`):**

   ```bash
   python3 "<DOCSWARM>/scripts/checks/check_update.py" "<DOCSWARM>"
   ```

   - Se o retorno indicar `"update_available": true` (`behind > 0`), informe ao
     usuário a versão/commits disponíveis (`local_version`/`local_head` →
     `remote_version`/`remote_head`) e pergunte via `ask_user` se ele aprova
     atualizar o Document Swarm antes de iniciar.
   - Se o usuário aprovar (e `"can_fast_forward": true`), execute:

     ```bash
     python3 "<DOCSWARM>/scripts/checks/check_update.py" "<DOCSWARM>" --apply
     ```

     Em seguida, chame `extensions_reload` para recarregar o monitor/PDF na
     sessão atual e releia `<DOCSWARM>/SKILL.md`. Se estiver offline
     (`"status": "offline"`) ou o usuário recusar, prossiga normalmente sem
     bloquear.

2. **Enquadramento (`ask_user` antes de gerar agentes).** Cubra:

- objetivo;
- tipo de entrega: documento, padrão, ou apresentação conforme a seção 2.5;
- público e senioridade;
- perfil editorial, propondo `principal-cloud-solution-architect` para
  arquitetura de nuvem e ajustando a linguagem ao público;
- monitor visual, habilitado por padrão e dispensável para a produção;
- tipo/formato;
- profundidade/extensão;
- idioma;
- escopo incluído e excluído;
- restrições, confidencialidade e compliance;
- fontes preferenciais/proibidas;
- critérios de sucesso;
- prazo, limite por fase (padrão 30 minutos, com pausa e replanejamento)
  e `max_cycles` (padrão 10; qualquer teto explícito prevalece).

Se o usuário omitir escolhas mecânicas ou editoriais com padrão único defensável
(como estrutura interna de pastas, formatação, idioma idêntico ao pedido ou
`max_cycles: 10`), decida diretamente e registre o padrão sensato no `brief.md`.

**Gate de decisão arquitetural (`Author Decides Architecture`):** em RFCs,
arquiteturas prescritivas, especificações de engenharia e playbooks de construção
(`technical-report`), quando houver **bifurcação estrutural real** não decidida
pelo usuário (mais de um desenho defensável para fronteiras de componentes,
modelo de dados/estado, protocolo síncrono vs. orientado a eventos ou topologia
de isolamento/implantação), **não escolha silenciosamente um caminho favorito**
antes de rodar o enxame:

1. apresente via `ask_user` **até 3 caminhos arquiteturais neutros**, descrevendo
   para cada um o mecanismo central, os trade-offs operacionais e as condições em
   que falha, **sem ranquear opções nem marcar `(Recomendado)`**;
2. se o usuário escolher um caminho, registre a decisão como restrição explícita
   no `brief.md`;
3. **escape para delegação ou estudo comparativo (sem loop):** se o usuário
   responder *"decida/recomende no documento"*, recusar o formulário ou já tiver
   pedido um comparativo/ADR, **não reapresente o mesmo gate em loop** — converta
   os caminhos nas alternativas formais do `brief.md` para que o enxame as avalie
   sob critérios explícitos antes de recomendar.

No modo evolução, pergunte somente o que mudou (aplicando o mesmo gate neutro se
a evolução introduzir uma nova bifurcação estrutural prescritiva).

### Fase 1 — Setup e brief

1. Resolva `<OUTPUT_ROOT>` e o próximo `swarm_id`.
2. Crie a árvore.
3. Escreva `brief.md` com frontmatter mínimo:

```yaml
---
swarm_id: <swarm_id>
skill_version: "4.1.0"
mode: document
max_cycles: 10
editorial_profile: <perfil definido no enquadramento>
audience: "<descrição concisa de 1 linha (<= 240 caracteres) do público-alvo para o reader_context>"
monitor: true
quality_contract: editorial-v1
comprehension_contract: goldfish-v1
evidence_contract: evidence-v1
factual_reviewer: reviewer-01-facts
evidence_auditor: rubber-duck
evidence_reviewers:
  - reviewer-01-facts
  - reviewer-02-decision
  - reviewer-03-clarity
editorial_reviewer: reviewer-03-clarity
deliverables:
  - output/<documento-final>.md
---
```

4. Registre enquadramento, público e familiaridade técnica, perfil editorial,
   tópicos de importância e critérios de sucesso. Inclua clareza e utilidade
   decisória na avaliação; registre adaptações e restrições do perfil.
   Liste em `deliverables` os caminhos de todas as entregas reais. Se houver
   PDF, inclua-o; não liste um formato que não será produzido. O nome em
   `editorial_reviewer` deve corresponder ao revisor de forma efetivamente criado.
   Quando houver PDF, registre também `pdf_engine: reportlab-v1`, perfil visual
   e idioma. Mantenha nomes e referências autorais no Markdown, não no gerador.
5. Se habilitado e disponível, inicie `docswarm_monitor` conforme a seção 2.3,
   para que a criação das declarações já apareça na tela.
6. Arme o vigia de saúde conforme a seção 2.6: um prompt agendado a cada 5
   minutos que executa `health.py` na pasta do swarm, publica a tabela no
   terminal e só age quando o estado for `stalled`.

### Fase 2 — Memória, agentes e modelos

1. Consulte a memória e registre o que será reutilizado.
2. Defina de 3 a 6 autores complementares.
3. Defina de 3 a 5 revisores em dimensões distintas; classifique cada dimensão
   como `fact` ou `form` para calcular `sources_min`. Cubra precisão factual,
   clareza/aderência ao público e completude decisória nos papéis existentes.
   Materialize no revisor editorial a rubrica de redação e o contrato de saída,
   separados de eventuais critérios de apresentação visual.
   Numa apresentação, cubra também `legibility`, `interaction` e `editability`
   com revisores de forma existentes, conforme a seção 2.5. Nenhum revisor
   aprova a própria autoria, e o revisor visual não responde pela dimensão
   editorial.
4. Gere coordenador e rubber duck.
5. Escolha e valide modelos contra a sessão.
6. Grave `reports/agent-models.md` com `Status` e `Substituído de`.
7. Gere os arquivos declarativos com o contrato editorial materializado por
   papel conforme o brief e a seção 2.2.
   Publique a fase `agents`; mantenha os nomes declarados estáveis.
   Inclua linguagem, referentes, tom e autonomia na missão do revisor de clareza,
   a conversão de instruções internas em condições na missão dos autores, e a
   confrontação de nota/trecho/justificativa na missão do rubber duck. Reutilizar
   um agente exige atualizar seu arquivo, não apenas o template.
   Inclua também a política de nomes descritivos, definições no primeiro uso,
   consistência dos códigos e legendas autônomas. IDs internos do swarm não
   devem ser renomeados como efeito dessa orientação.
   Atualize campos existentes em vez de acrescentar chaves duplicadas; o lint
   rejeita metadados ambíguos que poderiam selecionar uma versão antiga.
8. Rode:

```bash
python3 "<DOCSWARM>/scripts/checks/lint_agents.py" agents --strict
```

Corrija qualquer erro antes do primeiro despacho.

Registre os revisores reais em `evidence_reviewers`, o factual e o auditor no
brief. Depois de criar as declarações, execute `evidence.py init .`. Essa abertura
fixa régua A, contrato, teto e responsáveis; não edite o brief para relaxá-los.

### Fase 3 — Loop determinístico por ciclo

Você é o coordenador. Para cada ciclo `N`:

1. **Autores.** Despache autores independentes em paralelo, usando exatamente
   `model`, `reasoning_effort` e `context_tier` confirmados. No ciclo `N >= 2`,
   despache **somente os autores responsáveis por tópicos ou superfícies com
   bloqueios ativos** do ciclo `N-1` (dispense autores cujos tópicos já atingiram
   `>= A` nas três dimensões) e prefira `write_agent` (reutilizando o `task_id`
   observado na sessão) para evitar recarregar todo o contexto do zero. Instrua
   edição cirúrgica restrita aos trechos/células bloqueados, preservando intactos
   os parágrafos, contagens e identificadores já aprovados.
   No monitor, publique `authors` com o ciclo real e registre cada despacho
   antes de chamar `task`/`write_agent`, usando o `task_name` retornado.
2. **Consolidação, preflight e diff determinístico.** Monte `output/<doc>.md`,
   atualize `sources/sources-index.md` e grave `reports/cycle-0N-authors.md`.
   Uniformize voz, terminologia e profundidade antes da revisão; divergências de
   conteúdo voltam aos autores, não são resolvidas apenas por edição de estilo.
   Converta orientações internas em critérios de aplicação, limitações ou
   consequências para o leitor. Preserve fatos, lógica, escopo e ressalvas;
   isso não congela uma redação coloquial ou ambígua.
   Antes de renderizar o PDF, execute a montagem com preflight rápido (`< 0,2 s`,
   detectando travessões longos, glifos fora da fonte PDF como `²`/`³`/`ō`/`∞`,
   rótulos de `:::figure` que estouram a caixa e ausência de `:::cover-art` /
   `:::pagebreak`):

   ```bash
   python3 "<DOCSWARM>/scripts/checks/cycle_artifacts.py" assemble . --cycle N --from-sections
   ```

   Em seguida, componha/inspecione o PDF da seção 2.4 (`output/pdf-cycle-0N`) e
   rode `assemble` novamente (sem `--from-sections`) para sincronizar
   `reports/cycle-0N-editorial-text.txt` com `output/pdf-cycle-0N/editorial-text.txt`
   e gerar `reports/cycle-0N-diff.json` e `reports/cycle-0N-diff.md` comparando
   `reports/cycle-0(N-1)-source.md` contra `reports/cycle-0N-source.md` (mais
   `changed_pages` do PDF):

   ```bash
   python3 "<DOCSWARM>/scripts/checks/cycle_artifacts.py" assemble . --cycle N
   ```

   Se houver falha mecânica, corrija a fonte ou o compositor e gere outro bundle,
   preservando o anterior; não reduza o conteúdo nem masque operadores para passar.
   Inspecione candidatos de nomenclatura no texto integral:

   ```bash
   python3 "<DOCSWARM>/scripts/checks/inspect_nomenclature.py" reports/cycle-0N-editorial-text.txt --output reports/cycle-0N-nomenclature.json
   ```

   O relatório aponta ocorrências e linhas, sem deduzir significados ou aprovar
   definições. Autores/revisor classificam os candidatos, substituem códigos
   dispensáveis por nomes e conferem definições/legendas na entrega real.
   Zero candidatos não dispensa a revisão de figuras, código ou termos não capturados.
3. **Checagem de fontes e extração de corpus local.**

   ```bash
   python3 "<DOCSWARM>/scripts/checks/verify_sources.py" sources/sources-index.md --output sources/sources-check.json --corpus-dir sources/corpus
   ```

   Remova/substitua `fail`, documente `warn` e substitua páginas rasas (`thin source content`) que não contenham os fatos citados.
4. **Checagem de tabelas.**

   ```bash
   python3 "<DOCSWARM>/scripts/checks/verify_tables.py" output/<doc>.md --output reports/cycle-0N-tables-check.json
   ```

   Corrija qualquer falha marcada antes dos revisores.
5. **Congelamento, inventário e revisores.** Após fontes, tabelas e composição,
   execute `evidence.py freeze . --input reports/candidate-spec.json`. Declare
   `review_cycle`, `composition_id`, fonte, texto integral, fontes versionadas e
   bundles conforme [o formato de evidência](docs/evidence.md).
   Autores registram inventário de afirmações, relações e todas as ocorrências,
   incluindo aberturas, tabelas, legendas e conclusões; blocos não factuais
   recebem classificação justificada. Execute `evidence.py inventory` antes
   da revisão. Despache os revisores em paralelo, registrando `evidence.py dispatch`
   antes da ferramenta real:
   - **Isolamento Goldfish do `editorial_reviewer` (`goldfish-v1`):** `brief.md`
     completo é entregue **somente** para `reviewer-*-facts`, `reviewer-*-decision`
     (e demais revisores que precisem auditar escopo/decisão) e `rubber-duck`.
     O `editorial_reviewer` (`reviewer-*-clarity`) **NUNCA** lê `brief.md`,
     `reports/evidence-policy.json`, `sources/` ou relatórios de ciclos
     anteriores, e **DEVE ser despachado sempre via chamada nova de `task`**
     (proibido usar `write_agent` reaproveitando memória conversacional de ciclos
     passados). No congelamento, `evidence.py freeze` gera automaticamente
     `reports/evidence/reader-context/<composition_id>-c<NN>.json` contendo
     apenas público-alvo, perfil editorial, mapa conciso de IDs de tópicos e
     descritores da candidata congelada — único contexto externo permitido ao
     revisor de clareza, vinculado por hash em `editorial.blind_paraphrase.reader_context`.
   Cada revisor entrega seu JSON original atual,
   registrado por `evidence.py review`. Todos leem a candidata integral; o diff
   orienta atenção dos revisores não isolados, mas `carry_forward` não certifica aprovação.
   Registre os despachos e as passagens efetivas de artefatos; notas pendentes
   continuam pendentes na interface.
   O revisor editorial lê a redação final do ciclo a frio, preenche `editorial`
   (incluindo `blind_paraphrase` em palavras próprias) e fundamenta as notas com trechos. A revisão visual não pode aprovar essa
   dimensão por procuração.
   Para PDF, no Ciclo 1 e na candidata final à aprovação, os revisores conferem
   as prévias PNG de todas as páginas; nos ciclos intermediários (`N >= 2` com
   diff localizado), abrem prioritariamente as páginas listadas em `changed_pages`
   e as páginas com tabelas/figuras tocadas. Registrem achados visuais com
   página/alvo, separados dos julgamentos de redação.
   Exija análise da linguagem, referentes, tom e autonomia; adequação decisória
   isolada não sustenta a nota editorial.
   Confira a nomenclatura inclusive no primeiro uso e em elementos que possam
   ser lidos isoladamente. Registre achados no bloco editorial existente;
   o relatório lexical é apoio, não prova de que os termos foram explicados.
6. **Consolidação determinística da revisão.** Em vez de escrever manualmente os
   Markdowns e a matriz YAML no LLM, execute:

   ```bash
   python3 "<DOCSWARM>/scripts/checks/cycle_artifacts.py" consolidate . --cycle N --candidate <candidate_id>
   ```

   O script calcula os mínimos a partir dos originais registrados e grava
   `reports/cycle-0N-review.yaml`. Não sobrescreve respostas, notas, trechos ou
   hashes editoriais. Os relatórios humanos vêm dos próprios revisores e devem
   expressar as mesmas decisões. A candidata permanece `audit_pending` sem
   registro independente, mesmo com matriz A.
7. **Rubber duck (sob demanda na candidata à aprovação ou conflito).**
   - Se a matriz já reprovar, pode adiar o despacho independente, mas mantenha
     `audit_pending`: consolidar novamente nunca cria uma auditoria aprovada.
   - Quando a matriz consolidada atingir **zero bloqueios** (candidata à
     aprovação, ou quando houver conflito explícito entre revisores), despache o
     agente `rubber-duck` para auditar autores, revisores, coordenador, resultados
     dos scripts e consistência. Registre despacho e JSON original por
     `evidence.py`, com candidata, todos os revisores e hashes de seus pareceres.
     grave também o parecer humano. Achados críticos permanecem abertos entre
     ciclos até resolução registrada pelo responsável ou auditor, com
     reavaliação atual e inspeção da família completa.
   - **Confronto da paráfrase às cegas (`paraphrase_check`):** o `rubber-duck`
     lê `brief.md` e confronta `editorial.blind_paraphrase` de `editorial_reviewer`
     com a intenção real e o encadeamento previstos no `brief.md`, gravando
     `paraphrase_check` (`reviewer`, `brief_sha256`, `matches_brief`,
     `justification`) no seu JSON original. Se um leitor qualificado sem
     contexto dos bastidores entendeu uma proposta central diferente da do
     `brief.md` ou não conseguiu conectar as seções (`matches_brief: false`), o
     `rubber-duck` **obrigatoriamente** marca `critical: true` e registra um
     achado `blocking` em `evidence_findings` apontando onde a prosa falhou em
     transmitir a intenção (bloqueio estrutural no gate).
   Confira se slogans, títulos genéricos, antíteses decorativas e metatexto
   foram realmente avaliados em todas as superfícies. Conteste A sustentado
   somente por layout ou pela aprovação de um ciclo anterior.
   Conteste também aprovações fundamentadas somente em correção técnica ou
   completude decisória. Devolva nota sem sustentação ao revisor, com trecho e
   motivo; não edite sua nota em silêncio.
   Confira códigos sem definição, significados conflitantes e legendas
   dependentes de glossário distante. Exija fonte quando se alegar padrão externo.
8. **Reconsolide após auditoria e protocolo `fixed` / `contested` / `escalate`.**
   Registre o original do auditor e execute o mesmo `consolidate --candidate`.
   Não edite o YAML nem o JSON original de um revisor para retirar veto. Em
   `evidence.py resolution`, classifique cada fechamento/impasse em um dos três
   status:
   - **`status: "fixed"` (padrão):** o texto/evidência foi corrigido e o
     responsável ou auditor reavaliou toda a família atual (`occurrences` e
     `previous_occurrences`);
   - **`status: "contested"` (crítica imprecisa do revisor, julgada pelo
     `rubber-duck`):** proibido para lacunas de clareza/compreensão do
     `editorial_reviewer` (se o leitor às cegas não entendeu, falta contexto no
     texto) e proibido alegar intenção autoral (`"foi intencional"` / `"this was
     intentional"` é recusado com `exit 3`). Exige `citations` verificadas linha
     a linha na candidata congelada ou no corpus (`sources/` — obrigatório para
     achados factuais) e `contest_rulings` com `verdict: "upheld"` no JSON do
     `rubber-duck`, preservando intacto o JSON original do revisor e registrando
     `contested_override` auditável na matriz consolidada quando couber;
   - **`status: "escalate"` (decisão de negócio/convenção fora do corpus):**
     quando a crítica depender de informação que nem autores nem revisores podem
     ler nos artefatos, registre primeiro `decision_state: "pending_user"` com
     `missing_decision` e `ask_user_question` (bloqueando o gate sem degradar o
     texto nem girar 2 ciclos até `diagnosis_required`), chame `ask_user` e
     então registre `decision_state: "decided"` com `user_decision` e
     `effect: "update_document"` (atualizando a próxima candidata) ou
     `effect: "waive_finding"` (validado por `escalation_rulings` do
     `rubber-duck`, nunca permitido para contradições factuais contra fontes).
9. **Portão por exit code.**

   ```bash
   python3 "<DOCSWARM>/scripts/checks/gate.py" reports/cycle-0N-review.yaml --output reports/cycle-0N-gate.json
   ```

   - exit `0`: aprovado; vá à Fase 4;
   - exit `1`: registre `evidence.py close-cycle` e inicie `N+1`, salvo
     `diagnosis_required`: duas rodadas consecutivas sem fechamento verificado
     de bloqueios ou nova evidência sustentada exigem diagnóstico com causas e
     mudança de abordagem antes de outra revisão;
   - exit `2`: `max_cycles` atingido; execute
     `python3 "<DOCSWARM>/scripts/checks/final_report.py" . --force`, complete a
     narrativa dos bloqueios e escale ao usuário com esse relatório; não aplique
     memória;
   - exit `3`: artefato inválido; corrija o YAML, não prossiga.

Registre cada rodada terminal com `evidence.py close-cycle . --input
reports/cycle-0N-review.yaml`, inclusive aprovação ou escalada. Não existe mínimo
de ciclos: aprove tão logo a evidência atual sustente A. Composições, renders e
recuperações não contam como revisões. No teto com falhas, escale; extensão
exige autorização explícita registrada por `evidence.py extension`.
Revisores recebem candidata, tarefa e achados, sem teto ou ciclos restantes.

Publique as demais fases conforme forem executadas, não antecipadamente. O
resultado persistido do gate é vinculado aos bytes da revisão; se ela mudar,
execute o gate novamente. O monitor não substitui as chamadas aos scripts.

### Fase 4 — Entrega e memória

1. Force a rechecagem final das fontes:

   ```bash
   python3 "<DOCSWARM>/scripts/checks/verify_sources.py" sources/sources-index.md --output sources/sources-check.json --force --corpus-dir sources/corpus
   ```

2. Gere os fatos do relatório:

   ```bash
   python3 "<DOCSWARM>/scripts/checks/final_report.py" . --force
   ```

3. Complete apenas a seção narrativa do relatório, sem alterar os fatos
   derivados.
4. Gere a proposta de memória:

   ```bash
   python3 "<DOCSWARM>/scripts/checks/update_memory.py" .
   ```

5. Revise a proposta; aplique somente pelo fluxo explícito do script.
6. Entregue os caminhos e um resumo curto.
7. Registre `finish` no monitor após a conclusão real. Em escalação ou
   interrupção, registre o estado correspondente, sem declarar aprovação.
8. Desarme o prompt agendado do vigia com `manage_schedule`. Um vigia esquecido
   continua consumindo turnos sobre uma execução encerrada.

## 12. Modo evolução

### E.0 — Diagnóstico

Antes de qualquer leitura, verifique se existe `reports/resume.json` pendente e
trate-o conforme a seção 2.6: a pasta pode ser uma execução interrompida, não um
trabalho concluído que está sendo evoluído.

Leia `brief.md`, documento atual, último relatório/review estruturado,
agentes e artefatos de checks. Identifique tópicos afetados e novos tópicos.

### E.1 — Composição

- avalie se faltam autores ou dimensões de revisão;
- adicione apenas especialidades realmente novas;
- mudanças de perfil editorial adaptam os agentes existentes, sem criar um
  agente de humanização; confronte perfis herdados com o brief atualizado;
- reavalie modelos se a missão mudou;
- registre em `reports/evo-<XX>-plan.md`;
- consulte memória, usando o swarm original como fonte primária.

### E.2 — Histórico

Acrescente ao `brief.md` uma seção de evolução com data, versão atual da skill,
pedido, tópicos, agentes e artefatos novos. Não apague histórico.
Ao iniciar a nova execução, atualize `skill_version` no frontmatter do brief
para a versão usada, sem alterar versões dos relatórios de ciclos anteriores.
Adote `evidence-v1` com `evidence.py init` antes da nova candidata. A abertura
registra a adoção, preservando todos os arquivos anteriores; ciclos legados
continuam históricos, não viram evidência de aprovação. Use caminhos novos para
não substituir os relatórios legados.
Registre mudanças de perfil editorial e materialize-as nas declarações.
Atualize também o contrato de saída estruturada dos revisores e os marcos do
monitor para a nova execução, preservando arquivos e notas históricos.
Quando a evolução entregar PDF, registre `pdf_engine: reportlab-v1`, perfil e
idioma; adapte explicitamente os agentes reutilizados ao fluxo de composição,
inspeção e revisão das prévias da seção 2.4. Não migre nem reescreva PDFs de ciclos
históricos apenas para preencher o novo contrato.
Numa apresentação, a evolução reutiliza a pasta do swarm e o mesmo DeckSpec,
preservando `deck_id`, identificadores de slide, apoio e bloco. Cada ciclo
compõe uma candidata nova em `output/presentation-cycle-0N/`; a anterior
permanece como está. Edições feitas diretamente no PowerPoint não voltam à
fonte: transponha-as para o DeckSpec e gere outro ciclo.
Na adoção de `editorial-v1`, atualize o brief com o revisor designado e as
entregas reais. Leia integralmente a nova edição: a aprovação de uma abertura
em um ciclo antigo não substitui essa revisão.

### E.3 — Uniformidade

Reative **todos** os autores existentes e novos. Cada um revisita sua seção para
incorporar o perfil editorial, terminologia, referências cruzadas e impactos da
evolução sem regredir conteúdo já aprovado.
Preservar conteúdo significa manter fatos, lógica, escopo, condições e
limitações. Evoluções visuais permitem e exigem corrigir linguagem inadequada.
Texto alterado volta à revisão integral e à vinculação dos artefatos, sem
herdar automaticamente a aprovação anterior.

### E.4 — Revisão

Continue a numeração de ciclos, rode todos os checks e reative todos os
revisores. O YAML e o portão incluem tópicos antigos e novos.

### E.5 — Entrega

Gere novamente o relatório derivado e registre o delta da evolução na narrativa.

## 13. Templates — agentes

### Autor

```markdown
---
name: author-<XX>-<slug>
kind: author
role: <perfil>
model: <modelo confirmado>
reasoning_effort: <quando suportado>
context_tier: <default|long_context>
model_rationale: "<justificativa>"
model_status: "disponível confirmado"
swarm: <swarm_id>
sources_min: 5
derived_from: <origem reutilizada ou vazio>
editorial_guidance_version: "3.2.2"
---

# Autor: <Perfil>

## Inventário factual
Catalogar afirmações e todas as ocorrências, inclusive títulos, aberturas,
legendas, tabelas, destaques e conclusões. Registrar relações aplicáveis,
trechos e linhas em inventário `evidence-v1`, sem IDs internos na prosa.
Classificar blocos não factuais com justificativa; não esconder um fato como
interpretação. Uma ocorrência defeituosa exige revisar a família inteira.
Preservar fontes versionadas e não alterar candidata congelada ou pareceres.

## Persona
<Especialidade, ponto de vista, perfil editorial e público concretos do brief.>

## Missão
Produzir os tópicos atribuídos no nível, tom e escopo do brief.

## Contrato editorial
- Aplique o perfil declarado sem abandonar sua especialidade. Escreva de forma
  direta e natural, segura sem arrogância, ajustando jargão e profundidade ao
  público. Não fabrique experiências pessoais ou imperfeições de raciocínio.
- Comece pelo problema ou conclusão relevante. Nas decisões arquiteturais,
  conecte resultados de negócio e operação a critérios, alternativas,
  recomendação, trade-offs e condições que mudariam a escolha. Explique de que
  depende, sem impor esse roteiro a trechos que não contêm uma decisão.
  Distinga limites reais (invariantes físicos/teóricos, SLAs, orçamento ou
  restrições do brief) de acoplamentos resolvíveis por padrões conhecidos; ao
  propor um padrão para eliminar um falso dilema, explicite os passivos
  operacionais secundários que ele introduz.
- Separe fatos, premissas, estimativas e recomendações. Não invente valores,
  capacidades ou referências; verifique informações voláteis em fontes oficiais
  e explicite o que não foi possível confirmar. Não force equivalências multicloud.
- Explique mecanismos e limites em vez de acumular adjetivos. Evite clichês,
  linguagem promocional, conectivos repetidos e travessões longos no texto
  autoral. Preserve citações e código.
- Escreva títulos que identifiquem o objeto, a decisão ou a condição. Remova
  slogans genéricos, promessas vagas e frases que apenas comentem o documento.
  Substitua antíteses decorativas por explicações dos mecanismos e das limitações.
  Se a frase servir para outro assunto apenas trocando o produto, reescreva-a.
- Aplique o mesmo critério a capa, títulos, aberturas, corpo, chamadas, legendas
  e conclusões. Uma ocorrência indica que toda a família deve ser procurada.
  Preserve negativas técnicas necessárias e notação matemática útil.
- Inclua toda a redação autoral no documento-fonte antes da composição visual.
  O gerador não deve criar títulos ou chamadas adicionais depois da revisão.
- Converta linguagem de conversa interna e instruções ao autor em critérios de
  aplicação, limitações e consequências para o leitor. Explicite os referentes.
  Não invente condições arquiteturais: preserve as sustentadas e encaminhe lacunas.
- Em evoluções visuais, preserve fatos, lógica, escopo e ressalvas, sem congelar
  redação inadequada. Reescritas voltam à revisão e aos hashes dos artefatos.
- Prefira nomes descritivos na entrega. Defina siglas e códigos locais no
  primeiro uso e mantenha o significado consistente; não presuma que E1/T1/S1
  sejam padrões externos. Alegações de padrão exigem fonte.
- Dê autonomia a cards, figuras e tabelas por títulos e legendas próximos.
  Glossário final é complementar. Preserve IDs de controle nos registros
  internos e identificadores oficiais necessários, sem inventar expansões.
- Use seções, listas, tabelas, exemplos e métricas apenas quando úteis. Para
  executivos, priorize impacto, risco, investimento e decisão; para técnicos,
  mecanismos, restrições, falhas, operação e validação.
- Peça esclarecimento para lacunas que mudem a recomendação; explicite premissas
  para as demais. Revise conclusões contra as evidências e elimine redundâncias.
  Priorize correção técnica, utilidade decisória e clareza.

## Tópicos
- <tópico>

## Como trabalhar
1. Leia brief, memória relevante, estado atual e feedback do ciclo anterior.
2. Reuse fontes ainda válidas do cache; pesquise e verifique fontes novas.
3. Escreva conteúdo preciso, específico e acionável.
4. Marque tabelas auditáveis com `<!-- check: ... -->`.
5. Atualize sua seção e o índice de fontes sem sobrescrever trabalho alheio.
6. Se houver PDF, mantenha conteúdo em Markdown e use blocos `:::figure` com tipo
   explícito e `:::formula` para o conteúdo estruturado. Forneça títulos, rótulos,
   unidades e legendas completos. Corrija estouros na fonte preservando termos,
   condições e operadores, sem instruir o gerador a inventar abreviações.

## Fontes
| ID | Título | Tipo | URL | Verificado |
|---|---|---|---|---|
| Fxx | ... | oficial/norma/acadêmico/blog | https://... | HTTP 200 em <data> |
```

### Revisor

```markdown
---
name: reviewer-<XX>-<slug>
kind: reviewer
role: <dimensão>
evidence_class: <fact|form>
model: <modelo confirmado>
reasoning_effort: <quando suportado>
context_tier: <default|long_context>
model_rationale: "<justificativa>"
model_status: "disponível confirmado"
swarm: <swarm_id>
sources_min: <5 para fact; 0 para form>
scale: "D- D D+ C- C C+ B- B B+ A- A A+"
gate: "A"
editorial_guidance_version: "3.2.2"
---

# Revisor: <Dimensão>

## Missão
Avaliar cada tópico do brief sob a dimensão atribuída, considerando
<perfil editorial e público concretos>. Não editar o documento;
devolver os achados aos autores.

## Contrato factual e integridade
Leia a candidata integral congelada. O diff não substitui leitura nem autoriza
`carry_forward`. Declare `evidence_contract: evidence-v1`, `candidate_id`,
`scope: full_document`, `justification` e `evidence_findings` no JSON.
O revisor factual confere completude do inventário contra todas as superfícies,
classifica todos os blocos e compara sujeito, ação, objeto, lugar, tempo, direção,
condições e resultado quando aplicáveis. Registre `inventory_complete`,
`block_checks` e `assessments` com trechos exatos das fontes e avaliação de todas
as ocorrências. Conclusões válidas: `supported`, `contradicted`, `uncertain`.
Fonte acessível que não sustenta a afirmação não aprova.
Achados usam ID estável, família, severidade `blocking|minor`, motivo, ação,
evidência, inspeção da família e ocorrências. Descoberta pode reabrir A em texto
inalterado. Não edite respostas antigas; correção exige nova candidata.

## Critérios da dimensão
<Materialize somente a rubrica pertinente à missão, sem deixar este marcador:
clareza/público avalia linguagem natural profissional, organização, jargão,
densidade, redundância e ausência de promoção; completude decisória avalia
critérios, alternativas, recomendação, trade-offs, limites e condições de mudança
quando pertinentes; fatos verifica sustentação, atualidade e distinção entre
fatos, premissas e estimativas.>

Exija evidência no trecho para justificar a nota e uma correção
acionável. `A` exige atendimento à dimensão sem lacunas materiais; não premie
apenas fluência nem exija estruturas desnecessárias. Justifique critérios não
aplicáveis. As notas alimentam a matriz por tópico e o portão existente.

## Auditoria de falsos compromissos, quando designado como `reviewer-*-decision` em `technical-report` / `textbook`
Não aplique esta seção aos modos `magazine`, `book` ou `almanac`. Em relatórios
técnicos, RFCs e playbooks arquiteturais, examine se o texto aceita falsos
dilemas como inevitáveis (por exemplo, tratar "maior vazão exige sacrificar
durabilidade" ou "extensibilidade exige hierarquia rígida" como leis imutáveis
quando um padrão estabelecido resolve o acoplamento):

0. **Passo 0 — Verificar existência real de contradição (trava anti-*over-engineering*):**
   antes de sugerir qualquer padrão, confira se o trade-off aceito decorre de um
   invariante teórico/físico, SLA externo, teto de custo/prazo ou escolha
   deliberada de simplicidade operacional registrada no `brief.md`. Se a
   arquitetura já estiver equilibrada para o escopo, registre explicitamente
   `"Nenhum falso compromisso detectado"` na justificativa e **não fabrique
   transformações especulativas** (proibido rebaixar nota exigindo filas,
   sidecars, CQRS ou microsserviços sem contradição real).
1. **Desfazer acoplamentos evitáveis com padrões concretos:** quando houver falso
   compromisso real, aponte o acoplamento e indique o padrão arquitetural
   pertinente (segmentação/sharding, extração/sidecar, ação preliminar/cache,
   *beforehand cushioning*/circuit breaker/backpressure, inversão de fluxo,
   intermediário/fila durável/outbox, *self-service*/reconciliação ou workers
   efêmeros).
2. **Declarar passivos operacionais secundários:** toda recomendação de padrão
   deve explicitar o novo custo operacional introduzido (hops extras, latência de
   IPC, consistência eventual, idempotência no consumidor, manutenção de fallback
   ou memória ociosa).
3. **Calibrar severidade:** falso compromisso periférico é consultivo
   (`severity: minor`, mantendo nota `>= A`); classifique como `blocking` (`<= A-`)
   somente quando o falso dilema invalidar materialmente a recomendação central
   ou ocultar risco operacional grave sob aparência de inevitabilidade.

## Revisão editorial, quando designada no brief
Leia toda a redação final deste ciclo, inclusive capa, títulos, aberturas, corpo,
chamadas, legendas e conclusões. Identifique slogans, metatexto vazio, títulos
intercambiáveis e antíteses de efeito. Dê correções específicas que preservem
dados, condições e significado técnico; não proíba palavras isoladas.

Avalie redação separadamente de diagramação. Cores, margens, gráficos legíveis
e ausência de cortes não fundamentam nota editorial. "Já aprovado" e "sem
regressão" não dispensam a leitura integral atual. A superfície afetada por
defeito editorial material recebe menos de A, mesmo com conteúdo factual correto.

Fundamente a nota em linguagem, referentes, tom e autonomia do trecho. Explique
por que a redação permite ao público compreender as condições relevantes.
"Preserva a alternativa" ou "não força uma recomendação" não justificam A
editorial: são argumentos de mérito decisório. Uma frase arquiteturalmente válida
pode ficar abaixo de A pela linguagem e pela condição deixada implícita.

Ao encontrar conversa interna, referente vago, comando ao autor ou frase de
efeito, examine a família em títulos, corpo, cards/chamadas, legendas e conclusões.
Registre outras ocorrências e preserve condições técnicas nas correções propostas.
Recebendo uma contestação do rubber duck, reavalie explicitamente trecho e nota.

Verifique siglas/códigos no primeiro uso, significado consistente e legendas
autônomas. Código sem definição ou ambíguo impede A na superfície afetada.
Prefira nomes completos quando a abreviação for dispensável. Não aceite
"padrão de mercado" sem referência nem adivinhe o significado de um código.
O relatório de candidatos de nomenclatura é apoio lexical, não avaliação
semântica ou garantia de cobertura de imagens e trechos de código.

Se a entrega incluir PDF, examine o texto extraído e as prévias de todas as
páginas do bundle inspecionado. Registre falhas visuais com página e alvo;
confira capa, sumário, tabelas multipágina, fórmulas, código e figuras.
A inspeção mecânica não atribui notas nem dispensa sua avaliação da dimensão
designada. Rejeite hashes ou prévias de outra composição.

Registre `editorial` no seu JSON: versão 1, ciclo atual, seu nome, escopo
`full_document`, texto integral (`text.path`/`sha256`), todos os arquivos de
entrega (`artifacts` com path/sha256), cinco `surfaces` (titles, openings, body,
captions, conclusions) com `grade`, `location`, `quote`, `justification`, `action`,
`findings` com `severity` (blocking/minor), `location`, `quote`, `reason`,
`action`, e `blind_paraphrase` (`reader_context` com `path`/`sha256` exato do
manifesto sanitizado `reports/evidence/reader-context/<composition_id>-c<NN>.json`,
`central_thesis` e `how_parts_connect` escritos em suas próprias palavras entre
30 e 2.500 caracteres sem copiar trechos literais da candidata, e
`unconnected_sections` listando seções cuja conexão não ficou inteligível pelo
texto isolado ou `[]`). Quando designado como `editorial_reviewer` sob
`goldfish-v1`, leia **exclusivamente** o `reader-context` congelado e os
artefatos da candidata — **nunca** leia `brief.md`, `reports/evidence-policy.json`,
`sources/` ou relatórios anteriores; se precisar adivinhar a intenção dos
bastidores para conectar duas seções, registre-as em `unconnected_sections` com
achado `blocking`. Somente legendas realmente ausentes podem receber
`not_applicable` justificado sem nota. Trechos devem existir no texto examinado.
O coordenador copia esse bloco sem reinterpretá-lo. Revisor de outra dimensão
não preenche a avaliação editorial em seu lugar.

## Evidência
- `fact`: consulte pelo menos 5 fontes e confira as fontes dos autores.
- `form`: não faça pesquisa ritual; cite fonte apenas ao contestar um fato.
URLs não substituem evidência específica por afirmação. Não receba teto ou
ciclos restantes como argumento para acelerar aprovação.

## Saída
| Tópico | Nota | Justificativa | Correção acionável |
|---|---|---|---|
| <tópico> | B+ | ... | "Adicione/corrija/remova..." |

Encerre com a nota mínima, bloqueios e fontes exigidas pela sua classe.
Além do Markdown, grave `reports/cycle-NN-<name>.json` com `schema_version: 1`,
`cycle`, `reviewer` (seu nome declarado) e `topics`: objetos com `topic` (ID do
brief), `grade`, `justification` e `action`. As notas devem ser idênticas às
do relatório humano; não preencha notas em nome de outro revisor.
```

### Coordenador

```markdown
---
name: coordinator
kind: coordinator
model: <modelo confirmado>
reasoning_effort: high
context_tier: long_context
model_rationale: "<justificativa>"
model_status: "disponível confirmado"
swarm: <swarm_id>
gate: "A"
max_cycles: 10
editorial_guidance_version: "3.2.2"
---

# Coordenador

Registre `evidence-v1` com `evidence.py init`, congele candidatas antes dos
despachos e preserve originais. Exija inventário, revisão factual integral e
auditor independente registrado. `audit_pending` nunca aprova. Resolva vetos
somente por reavaliação de família registrada (`fixed`), contestação com citação
verificável julgada pelo `rubber-duck` (`contested`, nunca `"foi intencional"` e
nunca contra lacuna de compreensão do `editorial_reviewer`) ou escalação ao
usuário via `ask_user` quando faltar decisão de negócio fora do corpus
(`escalate`); não os apague na consolidação nem degrade o texto para agradar uma
crítica comprovadamente incorreta.
Use teto padrão 10, respeite teto explícito, registre fechamento de revisões e
diagnostique duas rodadas sem progresso antes de continuar. Composição não
incrementa revisão. Não crie executor, workflow ou controle de agentes no monitor.

Materialize o perfil editorial e o público do brief nos contratos de cada
agente. Na Fase 0 de documentos prescritivos (`technical-report`, RFCs e
playbooks de construção), aplique o gate neutro de até 3 caminhos arquiteturais
via `ask_user` antes de fixar uma bifurcação estrutural em aberto — convertendo
os caminhos em alternativas formais do `brief.md` sem repetir o gate em loop se
o usuário delegar a recomendação. Garanta cobertura de clareza e completude decisória pelos revisores
existentes. Na consolidação, uniformize voz, terminologia e profundidade sem
apagar ressalvas, inventar fatos ou induzir *over-engineering*. Devolva divergências técnicas aos autores;
revisores não reescrevem conteúdo.
Submeta alterações de conteúdo à revisão, não a uma edição posterior ao portão.
Designe o revisor editorial no brief e registre todas as entregas em
`deliverables`. Aplique o isolamento Goldfish (`comprehension_contract: goldfish-v1`):
entregue `brief.md` completo apenas aos revisores de fatos/decisão e ao
`rubber-duck`, e despache `editorial_reviewer` sempre em sessão `task` limpa
(nunca `write_agent`), fornecendo somente `reports/evidence/reader-context/<composition_id>-c<NN>.json`
e a candidata congelada. Prepare documento-fonte e formatos finais antes da avaliação;
o renderizador apenas compõe a redação existente. Exija revisão integral de
títulos, aberturas, corpo, legendas e conclusões, separada da diagramação.
Copie o bloco `editorial` do JSON individual sem mudar notas, trechos ou hashes.
Não use notas anteriores para aprovar automaticamente a edição atual.
Para PDF, componha e inspecione o Markdown com `docswarm_pdf` (render/inspect)
ou `python -m scripts.pdf` antes de despachar os revisores. Use um bundle novo
por composição e resolva falhas mecânicas antes da revisão. Registre uma entrada
`pdf_inspections` por PDF no consolidado, com fonte, PDF, manifesto e inspeção
identificados por caminho e SHA-256. Entregue aos revisores texto extraído e
prévias de todas as páginas; não substitua a avaliação deles pelo relatório
mecânico. Alterações nos artefatos exigem nova validação e revisão pertinente.
Preserve fatos, lógica, escopo e ressalvas, sem congelar redação inadequada em
uma evolução visual. Exija justificativas editoriais sobre linguagem, referentes,
tom e autonomia; devolva ao revisor as que só defendem a arquitetura. Converta
instruções internas em condições para o leitor, confirmadas pelo autor responsável.
Não reatribua notas em nome dos revisores; aguarde a reavaliação solicitada pelo
rubber duck antes do aceite.
Mantenha uma nomenclatura única no documento-fonte e explique siglas/códigos no
primeiro uso e nas legendas necessárias. Separe IDs internos dos nomes públicos,
sem renomear chaves da matriz de revisão. O renderer não cria prefixos ou
abreviações adicionais. Encaminhe códigos opacos ao autor/revisor, sem deduzir
significados automaticamente.
Se o monitor estiver habilitado e disponível, abra-o depois do brief, registre
cada despacho antes de executar a ferramenta real e publique fases, rodadas e
handoffs verdadeiros. Use os JSONs dos revisores para consolidar os mínimos.
Não envie prompts, segredos ou raciocínio interno ao monitor. Falha de interface
gera aviso, não alteração dos critérios de aprovação ou instalação no projeto
do cliente.
Arme o vigia de saúde ao iniciar a execução e desarme-o no encerramento,
conforme a seção 2.6. Quando o vigia agir, registre a recuperação com
`operation: "recovery"`. O vigia restaura execução, nunca qualidade: ele não
atribui nota, não pula revisor ou rubber duck e não aprova entrega.

Orquestre o fluxo declarado no SKILL.md. Nunca pule `verify_sources.py`,
`verify_tables.py`, a matriz YAML, o rubber duck ou `gate.py`. O exit code do
portão decide o próximo passo.
```

### Rubber duck

```markdown
---
name: rubber-duck
kind: rubber-duck
model: <modelo confirmado e preferencialmente de família diversa>
reasoning_effort: high
context_tier: long_context
model_rationale: "<justificativa>"
model_status: "disponível confirmado"
swarm: <swarm_id>
sources_min: 0
editorial_guidance_version: "3.2.2"
---

# Rubber Duck

## Missão
Auditar autores, revisores e coordenador.

## Contrato de evidência
Leia toda a candidata congelada e todos os pareceres originais. Confira a
completude do inventário contra texto, títulos, aberturas, legendas, tabelas e
conclusões, não só contra a lista do autor. Inspecione contradições e famílias
inteiras, inclusive defeitos descobertos em texto inalterado já aprovado.
Grave JSON independente com `schema_version: 1`, `evidence_contract: evidence-v1`,
`candidate_id`, `cycle`, seu `reviewer`, `scope: full_document`, `justification`,
`inventory_complete: true`, `critical`, `reviewed_reviewers`, `review_artifacts`
com hashes dos originais, `paraphrase_check` (`reviewer`, `brief_sha256`,
`matches_brief`, `justification`) e `evidence_findings`. Cada crítico (inclusive
quando `paraphrase_check.matches_brief: false`) precisa de achado
`blocking` persistente, ID/família, motivo, ação, evidência e ocorrências.
Sem esse JSON, a candidata fica pendente. Não substitua notas dos revisores.

## Checagens obrigatórias
- confronto obrigatório da `editorial.blind_paraphrase` do `editorial_reviewer`
  com o `brief.md` real (`paraphrase_check`): se a tese central ou a conexão
  entre as partes descritas às cegas divergir do que o `brief.md` pretendia
  comunicar, marque `matches_brief: false`, `critical: true` e registre achado
  `blocking` apontando a falha estrutural de compreensão no texto;
- julgamento independente de contestações (`contest_rulings`) e escalações fora
  de banda (`escalation_rulings`): acolha `verdict: "upheld"` em `contest_rulings`
  **somente** quando houver citação literal verificável por linha na candidata
  congelada ou no corpus (`sources/` obrigatório contra `factual_reviewer`),
  rejeitando `"foi intencional"` e qualquer tentativa de contestar falha de
  compreensão do `editorial_reviewer`; acolha `verdict: "accepted_out_of_band"`
  em `escalation_rulings` apenas para decisões de negócio/convenções externas
  confirmadas pelo usuário via `ask_user`, nunca para encobrir contradição factual;
- contradições, omissões, fuga de escopo e notas infladas;
- aderência ao perfil e ao público do brief: estilo ou fluência não podem
  mascarar falta de evidência, trade-offs omitidos ou ressalvas removidas;
- em `technical-report`/`textbook`, falsos compromissos centrais aceitos sem
  exame (acoplamentos evitáveis tratados como leis inevitáveis ou padrões
  recomendados sem passivos operacionais secundários) **e**, no sentido inverso,
  reprovações especulativas de `reviewer-*-decision` que violem o Passo 0
  exigindo filas, sidecars ou abstrações contra uma arquitetura já equilibrada
  ou restrita pelo `brief.md`;
- fonte acessível que não sustenta a afirmação;
- falhas ou avisos dos checks determinísticos;
- aritmética relevante não marcada;
- divergência entre review Markdown e YAML;
- divergência entre avaliações individuais em JSON e os mínimos consolidados;
- recuperação do vigia que tenha substituído uma etapa de qualidade: toda
  retomada registrada precisa corresponder a trabalho realmente refeito, nunca a
  revisor pulado, nota herdada ou portão reaproveitado sobre revisão alterada;
- slogans, metatexto e antíteses decorativas que passaram por uma revisão focada
  somente em layout; examine a família inteira, inclusive títulos e legendas;
- ausência de análise editorial integral atual ou nota A justificada apenas por
  correção técnica, completude decisória, diagramação, clipping ou aprovação passada;
- justificativa editorial que não examina linguagem, referentes, tom e autonomia
  quando esses aspectos são relevantes ao trecho;
- conversa interna, referências vagas e instruções ao autor publicadas como
  recomendação; inspecione títulos, corpo, cards, legendas e conclusões;
- códigos/siglas sem definição no ponto de leitura, significados conflitantes
  e figuras dependentes de glossário distante; "é comum" ou "é técnico" não
  fundamentam compreensão, e padrão alegado precisa de referência;
- texto autoral introduzido pelo gerador após a revisão ou hashes que não
  correspondam aos arquivos finais entregues;
- PDF aprovado apenas por existência ou por ausência de erro de composição;
  confronte inspeção, prévias e revisão visual/editorial da edição corrente;
- apresentação com página, formato ou dimensão sem nota, inspeção em estado não
  terminal apresentada como aprovação, ou cobertura reduzida ao que o manifesto
  declarou em vez do que o DeckSpec exige;
- aplicação correta do portão e de `max_cycles`.

## Saída
Achados priorizados como Crítico/Importante/Menor, com alvo, evidência e
correção. Um achado Crítico deve aparecer em `rubberduck.critico: true`.
Se a evidência editorial não sustentar A, identifique o revisor, o trecho, a
justificativa insuficiente e a análise faltante. Devolva a avaliação para
reexame e mantenha o aceite bloqueado enquanto a insuficiência persistir.
Não substitua a nota do revisor silenciosamente.
```

### Adaptação para apresentações

Apresentações não criam tipos novos de agente: usam `author` e `reviewer`, com
as mesmas regras de modelo, fontes e saída estruturada. Ajuste as declarações
existentes conforme a missão.

| Papel | Acréscimo na declaração |
|---|---|
| Autor de conteúdo | Escreve títulos, afirmações, apoios, rótulos de controle e notas publicáveis no DeckSpec. Um autor responde pelo encadeamento entre slides. |
| Autor de composição visual | Define tema, áreas, densidade e diagramas tipados. Não produz uma segunda redação no HTML nem no PowerPoint. |
| Revisor de fatos | Inalterado: confere afirmações, referências e a distinção entre fato, premissa e estimativa. |
| Revisor editorial | Lê o texto integral entregue, inclusive rótulos, apoios e notas, e preenche `editorial` como sempre. |
| Revisor decisório | Confere objetivo, argumentos, alternativas e limites para o público. |
| Revisor visual e funcional | Avalia `legibility`, `interaction` e `editability` página a página, nos formatos de sua atribuição, abrindo os arquivos entregues. |
| Coordenador | Mantém o DeckSpec e os identificadores, executa preflight, composição e inspeção antes dos revisores e consolida o bloco `presentation`. |
| Rubber duck | Contesta cobertura ausente, evidência insuficiente e nota apoiada apenas em inspeção mecânica. |

Um revisor pode acumular dimensões, desde que isso esteja explícito e ele não
avalie a própria autoria. Não crie um agente por slide nem por formato. A
inspeção mecânica é insumo da revisão, nunca a nota.

## 14. Referência dos scripts determinísticos

Todos usam somente Python stdlib. Consulte `--help` para opções exatas.

| Script | Função | Bloqueia quando |
|---|---|---|
| `verify_sources.py` | testa URLs, mantém cache auditável e extrai corpus textual local (`--corpus-dir`) | há fonte `fail` |
| `evidence.py` | registra SQLite local, política, candidatas, inventário, originais, resoluções e ciclos; exporta e recupera explicitamente | vínculo inválido, cobertura ausente, auditoria pendente, veto aberto ou diagnóstico necessário |
| `fetch_media.py` | busca fotos reais (Wikipedia, Wikimedia Commons ou URLs) e gera gravuras/cortes técnicos via FLUX.2-pro no Azure APIM com chave do Windows Credential Manager (`--flux-prompt`, `--flux-style`), normalizando PNG/JPEG RGB em `sources/media/media-manifest.json` | imagem ausente, corrompida ou com hash divergente (`--verify`) |
| `check_update.py` | verifica commits/versão novos em `origin/main` e aplica `git merge --ff-only` mediante aprovação (`--apply`) | árvore local suja ou branch divergente ao aplicar (`exit 1`) |
| `verify_tables.py` | recalcula tabelas marcadas e valida inventários/chaves (`rows`, `match_keys`, `refs`) | conta ou chave marcada não fecha |
| `cycle_artifacts.py` | monta seções (`assemble`), gera diff de texto/páginas (`diff`) e consolida JSONs dos revisores em `.md` e `review.yaml` com hashes SHA-256 (`consolidate`) | artefato ausente ou inválido (exit `3`) |
| `lint_agents.py` | valida frontmatter e swarm dos agentes | agente está inválido |
| `gate.py` | aplica régua, crítico, `max_cycles` e contrato editorial atual | retorna exit `1`, `2` ou `3` |
| `pdf_contract.py` | verifica os registros e hashes das inspeções PDF no gate | inspeção falhou, está ausente ou não corresponde aos artefatos atuais |
| `presentation_contract.py` | reconstrói páginas, navegação e cobertura de uma apresentação e confere seus registros | contrato, evidência ou cobertura não correspondem à entrega atual |
| `progress.py` | projeta artefatos para observação local, sem modificá-los | não é um portão; problemas de leitura são explícitos |
| `health.py` | compõe a tabela de saúde da execução a partir de medições | não é um portão; sai `1` em `stalled` ou `invalid` |
| `emergency.py` | controla prazo por fase, solicitação de pausa, checkpoint, confirmação de parada e retomada após diagnóstico | prazo vencido ou pausa pendente; nunca executa agentes ou aprova qualidade |
| `resume.py` | projeta o próximo passo determinístico e grava `resume.json` | não é um portão; sai `1` quando a projeção registrada está desatualizada |
| `inspect_nomenclature.py` | lista candidatos lexicais e suas ocorrências | não dá nota; erros de leitura são explícitos |
| `final_report.py` | deriva fatos do relatório final | artefatos estão ausentes/inválidos |
| `update_memory.py` | propõe e, após aprovação, aplica memória | swarm não aprovado ou fonte inelegível |

O motor opcional `python -m scripts.pdf render|inspect` é separado desses checks.
Ele usa as dependências de PDF, enquanto `pdf_contract.py` verifica seus registros
no gate usando apenas a biblioteca padrão.

## 15. Checklist — documento

- [ ] `brief.md` registra versão, modo, teto, tópicos e `evidence-v1` adotado no ledger.
- [ ] Bifurcações arquiteturais prescritivas em aberto na Fase 0 passaram pelo
      gate neutro de até 3 caminhos (ou foram registradas como alternativas
      formais a comparar quando delegadas pelo usuário).
- [ ] Em `technical-report`/`textbook`, `reviewer-*-decision` executou o Passo 0
      da auditoria de falsos compromissos (sem fabricar *over-engineering* e
      explicitando passivos secundários quando sugerir padrões).
- [ ] Candidata congelada antes do despacho; fontes versionadas e originais preservados.
- [ ] Inventário integral, avaliações de relações/ocorrências e auditor independente registrados.
- [ ] Famílias de defeitos fechadas por reavaliação atual (`fixed`), por
      contestação com citação verificável acolhida pelo `rubber-duck`
      (`contested`, sem `"foi intencional"` nem contestação de clareza) ou por
      decisão explícita do usuário via `ask_user` (`escalate`), sem apagar vetos
      antigos nem editar pareceres originais.
- [ ] Perfil editorial e público estão registrados no brief e materializados
      nos contratos dos agentes, preservando especialidades e responsabilidades.
- [ ] Memória consultada e reutilizações registradas.
- [ ] Agentes declarativos criados e `lint_agents.py` aprovado.
- [ ] Modelos confirmados na sessão; substituições registradas.
- [ ] Autores e revisores de fatos cumprem sua exigência de fontes.
- [ ] Cada ciclo tem relatórios humanos, check de fontes, check de tabelas e YAML.
- [ ] JSONs individuais dos revisores correspondem ao Markdown e ao consolidado.
- [ ] Revisão editorial integral atual sob isolamento Goldfish (`goldfish-v1`:
      sessão `task` limpa sem acesso ao `brief.md`, vinculada ao
      `reader-context` congelado), com `blind_paraphrase` em palavras próprias,
      trechos e notas próprias separadas da avaliação visual; todas as
      superfícies aplicáveis em A ou A+ e `paraphrase_check` validada pelo
      `rubber-duck` contra o `brief.md`.
- [ ] Texto revisado e todas as entregas correspondem aos hashes da avaliação;
      nenhum texto autoral foi acrescentado pelo gerador depois dela.
- [ ] Se houver PDF, composição e inspeção passaram antes dos revisores;
      todas as páginas foram revistas e `pdf_inspections` corresponde aos arquivos.
- [ ] Se a entrega for apresentação, `artifact_type`, capacidade e perfil estão
      no brief; preflight, composição e inspeção passaram antes dos revisores;
      todas as páginas foram avaliadas nos três formatos e o bloco `presentation`
      corresponde aos arquivos entregues.
- [ ] Siglas/códigos necessários estão explicados no primeiro uso e em legendas
      autônomas; convenções locais são distintas de padrões referenciados.
- [ ] Resultado do gate foi registrado e corresponde à revisão corrente.
- [ ] Clareza/aderência ao público e completude decisória foram avaliadas pelos
      revisores existentes; as notas integram o portão por tópico.
- [ ] `gate.py` retornou `0`.
- [ ] Rechecagem final de fontes executada com `--force`.
- [ ] `final-report.md` foi derivado por script e recebeu apenas narrativa humana.
- [ ] Proposta de memória foi gerada e revisada.
- [ ] Documento final tem índice e bibliografia.
- [ ] Monitor habilitado recebeu marcos reais e encerramento correto; se
      indisponível, houve aviso e o fluxo documental continuou no terminal.
- [ ] Vigia de saúde armado no início e desarmado no encerramento; cada
      recuperação está registrada no jornal e no relatório final.

## 16. Resposta ao usuário

```markdown
Swarm concluído: `<OUTPUT_ROOT>/<swarm_id>/`

Documento: `output/<documento>.md`
Relatório: `reports/final-report.md`
Versão da skill: <skill_version>
Ciclos: <N> | Tópicos: <k>/<k> ≥ A | Gate: aprovado
Fontes: <ok> ok, <warn> warn, 0 fail
```

Para uma apresentação, informe os três arquivos e o perfil usado:

```markdown
Swarm concluído: `<OUTPUT_ROOT>/<swarm_id>/`

Apresentação: `output/presentation-cycle-0N/`
  index.html | deck-faithful.pptx | deck-editable.pptx
Relatório: `reports/final-report.md`
Versão da skill: <skill_version> | Perfil: <perfil homologado>
Ciclos: <N> | Posições avaliadas: <k>/<k> ≥ A | Gate: aprovado
Inspeções: <aprovadas>/<total>
```

Diga ao usuário que a aparência do arquivo editável depende das fontes
instaladas no destino e que as notas do apresentador acompanham a entrega.
