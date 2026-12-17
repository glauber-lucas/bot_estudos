# Guia de Engenharia de Questões — Padrão Vunesp TJ-SP (Escrevente)

Este manual define o padrão obrigatório para elaborar questões de alta fidelidade à banca **Vunesp** nos sprints diários e mini-simulados cumulativos, combatendo duas falhas estruturais comuns no estudo por IA:
1. **Repetição de clichês:** concentração recorrente nos mesmos 6–8 pontos de cada matéria enquanto dezenas de artigos/regras do edital ficam intocados.
2. **Ilusão do Treino Quente:** entregar um resumo 1:1 no Passo 2 e cobrar exatamente aqueles itens minutos depois, inflando a nota quente sem construir evocação real para a prova fria.

---

## 1. Fluxo Obrigatório Antes e Depois de Cada Sprint (Silencioso)

1. **Antes de redigir o sprint:** rodar `python3 scripts/planejar_sprint.py <CODIGO_TOPICO>` (ou `--simulado` no domingo) e seguir rigorosamente:
   - Os **8 slots de micro-unidades** alocados (priorizando `INEDITO` e `FRIO`).
   - A **Blacklist de Cooldown** (proibido repetir micro-unidades bloqueadas).
   - O **Modo do Sprint** (`MISTO` ou `FRIO-PRIMEIRO`).
   - As **Cotas de Arquétipo Vunesp** e a **distribuição balanceada de gabarito (`A–E`)**.
2. **Trava Anti-Spoiler (Provas Reais Futuras):** é **estritamente proibido** copiar, adaptar literalmente ou parafrasear enunciados, textos ou planilhas de provas reais antigas ainda não realizadas pelo aluno (`2014, 2015, 2017, 2018, 2021, 2025`). Use apenas o **DNA de estilo e dificuldade** descrito abaixo e a cobertura real de artigos do edital.
3. **Após corrigir o sprint:** registrar as questões aplicadas com `python3 scripts/planejar_sprint.py --registrar ...` (além de atualizar os 4 CSVs principais e o painel).

---

## 2. Protocolo Anti-Cola (2 Modos de Sprint)

### Modo A — Misto (Usado quando há micro-unidades inéditas no tópico)
- **Passo 1 (Radar — 5 min):** 2 questões-espelho rápidas mostrando *armadilhas estruturais* da Vunesp naquele recorte (não repetir o mesmo enunciado no Tiro).
- **Passo 2 (Fonte Primária / Lei Seca — 10 min):** apresentar **exclusivamente** os artigos/regras dos slots marcados como `INEDITO`.
  - **Regra anti-cola:** redija a norma/regra em formato técnico puro; **nunca** antecipe a situação hipotética nem frases idênticas às alternativas do Tiro.
  - **Proibido** incluir no Passo 2 os pontos dos slots marcados como `❄️ [SEM COLA NO PASSO 2]` (`FRIO` e `RESGATE_ERRO`) — esses devem testar evocação real sem memória imediata.
- **Passo 3 (Tiro Cronometrado — 15 min):** 8 questões sem gabarito nem comentários, misturando as micro-unidades novas + 2 frias + 1–2 resgates de erro em cenário inédito.

### Modo B — Frio-Primeiro (Usado em revisões quando ≥60% das micro-unidades do tópico já foram vistas)
- **Passo 1 (Tiro Cronometrado Direto — 15 min):** enviar imediatamente as **8 questões a frio**, **sem Radar e sem Regra Cirúrgica antes**.
- **Passo 2 (Correção + Lei Seca Direcionada — 10 min):** após receber respostas e tempo, mostrar o `%` de acerto na 1ª linha e entregar a **Lei Seca / Regra Cirúrgica focada exclusivamente nos erros e dúvidas**, fechando exatamente a lacuna real de memória.

---

## 3. DNA Vunesp por Bloco e Disciplina

### Bloco I — Língua Portuguesa (`LP-01`, `LP-02`, `LP-03`)
- **Texto-base obrigatório:** todo sprint de LP deve abrir com **1 texto curto inédito (12 a 18 linhas)** em estilo **editorial, crônica ou notícia** sobre temas variados (ciência, cultura, urbanismo, educação, tecnologia, comportamento). **Proibido** escrever todas as questões com frases artificiais repetitivas sobre *"o escrevente / o cartório / o juiz"*.
- **Ancoragem:** **4 a 5 questões** do sprint devem operar sobre passagens reais desse texto-base.
- **Arquétipos obrigatórios Vunesp:**
  1. **Compreensão / Inferência fina** (distinguir o que o texto permite inferir do que extrapola ou inverte causa/efeito).
  2. **Vocabulário contextual e Sentido Figurado** (pares ou trios de termos: *"significam, correta e respectivamente..."*, *"é antônimo de..."*, *"identifica-se termo em sentido figurado"*).
  3. **Lacunas triplas (`... / ... / ...`)** combinando regência, crase (incluindo `à qual / às quais`), pronomes ou concordância nominal armadilha (*meio-dia e meia*, *duzentos gramas*, *estigma enfrentado*, *anexas*, *bastantes*).
  4. **Combinação multi-regra na mesma alternativa:** concordância verbal + regência + colocação pronominal simultâneas (ex.: `lembrar-se-ão de ... coerente com`), ou pontuação + emprego de pronome oblíquo (`deixando-lhes` vs. `deixando-as`).
  5. **Função comparativa da vírgula:** dar 2 passagens do texto com vírgulas e pedir qual alternativa reproduz o **mesmo motivo de emprego** (ex.: expressão retificativa *ou melhor / isto é* + adjunto adverbial intercalado).
  6. **Relações semânticas de conectivos / preposições** (*Com*, *para*, *Mas*, *e*, *em razão de*, *conquanto*) e **concordância de verbos derivados** (`mantém/mantêm`, `dispõe/dispõem`, `transpõe/transpõem`).

### Bloco II — Direito e Legislação Interna (`DC`, `DA`, `DP`, `DPP`, `DPC`, `LI`, `NC`)
- **Regra dos 5/8 Casos Hipotéticos:** no mínimo **5 das 8 questões** devem narrar uma **situação hipotética concreta com personagens nomeados, datas, valores ou atos** (ex.: *"Marina, escrevente em estágio probatório..."*, *"O oficial compareceu num sábado às 21h..."*, *"A empresa X, principal empregadora do município..."*).
  - O aluno precisa **diagnosticar qual norma se aplica ao caso**, e não apenas reconhecer uma definição abstrata.
- **Profundidade além do caput:** cobrar **parágrafos, exceções, prazos secundários, requisitos cumulativos e consequências práticas** (ex.: o que ocorre se não entrar em exercício — *exoneração* vs. *tornar sem efeito*; se o advogado morre no prazo de apelação — *restituição* vs. *suspensão*; se o ofício pede sigilo fiscal — *quem assina*).
- **2/8 Questões literais/comparativas** (contrastando institutos gêmeos: impedimento vs. suspeição, corrupção passiva vs. concussão vs. prevaricação, sistema legado vs. eproc, demissão simples vs. a bem do serviço público).
- **1/8 Comando invertido (`INCORRETA` / `NÃO` / `EXCETO`) ou complemento literal de elemento típico**.

### Bloco III — Matemática (`MAT-01`, `MAT-02`) e RLM (`RLM-01`, `RLM-02`)
- **Matemática (mín. 5/8 multi-etapa):**
  - Combinar 2 conceitos no mesmo problema: razão + conjuntos/interseção; porcentagem parcial + taxa diária nos dias restantes; geometria composta (retângulos internos + área não ocupada → perímetro); média aritmética sequencial ao adicionar novos elementos; lucro/custo com lotes e combos.
  - Variar o formato da pergunta final no padrão Vunesp (*"o algarismo das unidades de N é..."*, *"a diferença entre X e Y..."*, *"o perímetro de cada retângulo..."*).
- **RLM:**
  - Alternar lógica formal (negação de condicional com antecedente composto, dedução de valores quando $p \to \sim q$ é falsa, quantificadores) com **puzzles reais Vunesp**: mesa circular com restrições esquerda/direita, verdades e mentiras com classificação de corrida/ranking, sequências por dígitos ou intercaladas, associação de lojas/filiais com restrições numéricas.
- **Auditoria obrigatória de gabarito:** resolver toda conta/dedução passo a passo antes de enviar — zero erro aritmético ou ambiguidade.

### Bloco III — Informática (`INF-01`, `INF-02`) e Atualidades/PCD (`ATU-01`)
- **Informática (mín. 4/8 rastreamento passo a passo / cenário real):**
  - **Word 365:** sequência numerada (10 a 17 ações de clicar em negrito/itálico/sublinhado, digitar palavras, selecionar parágrafo e alternar formatação → contar quantas palavras terminam com cada formatação); alteração de numeração de listas (`Definir Valor de Numeração...`).
  - **Excel 365:** mini-tabela em Markdown com valores reais + arraste da alça de preenchimento usando referência mista (`A$2:B$4`) dentro de `=PROCV(...)` ou fórmula aninhada `=SE(MAIOR(...);MENOR(...)+...;...)`.
  - **E-mail:** cadeia de envio com `De / Para / Cc / Cco` + múltiplos cliques em **Responder a Todos** → contar quantos e-mails cada usuário recebeu.
  - **Windows 11 / OneDrive / Teams / Google:** pesquisa com curinga (`ind*`, `*.txt`) em lista explícita de 5 arquivos; comportamento de *Arquivos Sob Demanda* por falta de espaço; operadores de busca (`allintext:`, `intext:`, `site:`); menção `@usuario` e permissões no Teams.
- **Estatuto PCD (`ATU-01`):** construir casos hipotéticos integrando múltiplos artigos da Lei 13.146/15 (barreiras + curatela + capacidade civil/adoção + atendimento prioritário e acompanhante + atendimento inconsciente/pesquisa científica).

---

## 4. Checklist de Qualidade dos Distratores (Anti-Obviedade)

Antes de enviar qualquer questão ao aluno, validar os 4 filtros:
1. **Simetria de tamanho:** a alternativa correta **NÃO** pode ser sistematicamente mais longa ou mais bem explicada que as 4 incorretas (manter proporção equilibrada entre A–E).
2. **Zero extremos caricatos:** evitar *"nunca"*, *"jamais"*, *"em nenhuma hipótese"*, *"exclusivamente"* como muleta de alternativa errada, a menos que a própria lei traga vedação absoluta ou que também apareça em alternativas corretas para não virar pista mecânica.
3. **Trocas cirúrgicas plausíveis:** cada alternativa errada deve falhar por **1 erro realista de banca** (prazo vizinho, sujeito trocado, exceção omitida, efeito invertido, requisito inventado plausível).
4. **Equilíbrio de gabarito (`A–E`):** seguir o orçamento de letras entregue pelo planejador de sprint (nenhuma letra repetida 4+ vezes em 8 questões).
