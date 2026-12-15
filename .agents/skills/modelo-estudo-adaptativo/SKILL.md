---
name: modelo-estudo-adaptativo
description: >-
  Use this skill to onboard a new student study profile, resume migrated study
  progress, and run data-driven study coaching in Google Antigravity or OpenBot
  using short reverse-engineering sprints, anti-zero tracking, CSV/SQL metrics
  isolation, NotebookLM audio sources, and weekly cumulative mini-mock exams.
example-prompt: Quero configurar meu plano de estudos do zero com controle de métricas e sprints curtos.
---

# Modelo de Estudos Adaptativo por Dados e Sprints

## 1. Trava de Coexistência Segura, Ciclo de Sono e Ritual de Abertura

Antes de iniciar qualquer onboarding, verifique a raiz do workspace:
- **Se já existir `perfil-ativo.md` na raiz** (ou se este agente já tiver `AGENTS.md` preenchido com objetivo ativo e `dados-<slug>/` ou tabelas `estudo_*_<slug>` criadas): **NÃO recrie arquivos de métricas, NÃO sobrescreva o plano atual e NÃO refaça o onboarding.**
  1. Rode silenciosamente `python3 scripts/briefing_diario.py --json` (ou o executável Python disponível no ambiente) para consolidar ciclo, média ponderada, revisões vencidas, provas completas e semana atual.
  2. Leia `perfil-ativo.md`, `painel-<slug>.md` e [template-briefing-diario.md](references/template-briefing-diario.md) (além de `historico-migrado-<slug>.md` quando existir).
  3. **Regra do Ciclo de Sono (`1 New Conversation = 1 ciclo de sono`):** escolha o formato exato de abertura conforme `modo_abertura` e a intenção do aluno, mantendo **silêncio técnico total** (sem mencionar `.csv`, `.py`, JSON ou comandos internos):
     - `novo_ciclo` + abertura geral → **Formato A** (Briefing Completo ~35–45 linhas, 7 blocos).
     - `novo_ciclo` + comando direto → **Formato B** (Micro-Briefing ~6 linhas + execução imediata).
     - `retomada_ciclo` → **Formato C1** (retomada no mesmo ciclo com saldo de minutos).
     - `confirmar_ciclo_madrugada` (`00:00–05:59` com ciclo anterior em aberto) → **Formato C2** (perguntar se ainda pertence ao ciclo anterior ou abre o novo dia).
     - `ciclo_encerrado_hoje` → informar que o ciclo de hoje já foi encerrado e confirmar se quer reabrir ou apenas tirar dúvida.
- **Execute o Onboarding (Seção 2)** apenas quando:
  1. Não existir `perfil-ativo.md` nem trilha/cronograma configurado ainda; ou
  2. O aluno pedir explicitamente para iniciar um novo perfil, novo objetivo ou nova trilha isolada.

---

## 2. Passo 1: Onboarding Diagnóstico (Máximo 5 Perguntas)

Se o perfil ainda não estiver configurado, faça uma entrevista única e enxuta (use `ask_question` no Antigravity, `openbot.ask_user` no OpenBot ou responda diretamente com as 5 perguntas numeradas):

1. **Objetivo e Estilo de Prova:** Qual é o objetivo exato (ex.: concurso específico, OAB, ENEM, residência, certificação técnica, idioma) e qual a banca, instituição ou critério de avaliação?
2. **Data-Alvo:** Quando é a prova, exame ou prazo final (ou qual o horizonte em semanas/meses)?
3. **Nível e Foco Atual:** Está começando do zero ou já tem base em alguma disciplina? Quais matérias têm maior peso ou maior dificuldade?
4. **Tempo Real e Ritmo de Atenção:** Quantas horas líquidas reais tem por dia (segunda a sábado e domingo) e em quantos minutos sua atenção começa a cair (padrão recomendado: blocos de **25 a 30 min**)?
5. **Tempos Mortos e Restrições:** Tem momentos como trânsito, caminhada ou academia para ouvir áudios curtos (NotebookLM)? Há algum formato que você rejeita (ex.: videoaulas longas, mapas mentais, resumos manuais)?

*Se o aluno já enviar essas respostas na primeira mensagem, pule a entrevista e vá direto para a Inicialização.*

---

## 3. Passo 2: Inicialização do Perfil Isolado

Com as respostas do aluno em mãos:

1. **Definir o `<slug>` único do perfil:**
   - Escolha um identificador curto, minúsculo, sem acentos nem espaços (ex.: `ana_oab`, `carlos_aws`, `julia_enem`).
   - Leia [esquema-dados-isolados.md](references/esquema-dados-isolados.md) e verifique se já existe uma pasta `dados-<slug>/` no workspace (e, se estiver no OpenBot, rode `openbot.list_tables` para checar se `estudo_*_<slug>` já existe). Em caso de conflito, acrescente um sufixo numérico ou peça confirmação ao aluno.
2. **Gravar `perfil-ativo.md` na raiz do workspace:**
   - Salve um resumo estruturado contendo: nome ou apelido do perfil, `<slug>`, objetivo exato, banca/estilo, data-alvo, meta de acerto segura, nível inicial, horas líquidas por dia (seg-sáb e domingo), duração padrão de sprint (min), piso anti-zero (min), tempos mortos para áudio, formatos proibidos, a seção `## Marcos e Prazos Críticos` (com datas `DD/MM/YYYY`) e a seção `## Fila Imediata de Retomada`.
3. **Criar os 4 registros isolados do perfil:**
   - **No Antigravity (padrão local sem banco externo):** crie a pasta `dados-<slug>/` com os 4 arquivos CSV UTF-8 (`matriz.csv`, `controle-diario.csv`, `sessoes.csv` e `avaliacoes.csv`) usando exatamente os cabeçalhos descritos em [esquema-dados-isolados.md](references/esquema-dados-isolados.md).
   - **No OpenBot (quando `openbot.execute_data` estiver disponível):** crie as 4 tabelas SQL `estudo_matriz_<slug>`, `estudo_diario_<slug>`, `estudo_sessoes_<slug>` e `estudo_avaliacoes_<slug>` (1 comando SQL por chamada), mantendo os CSVs caso o aluno queira portabilidade.
4. **Popular a Matriz Verticalizada (`dados-<slug>/matriz.csv` ou `estudo_matriz_<slug>`):**
   - Quebre o edital, ementa ou syllabus informado em microtópicos objetivos (`LP-01`, `MAT-01`, `MOD-01`, etc.) com `bloco`, `disciplina`, `codigo_topico`, `topico`, `peso_relevancia` e `status=Pendente`.
5. **Gerar os guias práticos e o painel na raiz do workspace:**
   - Leia [template-cronograma-sprints.md](references/template-cronograma-sprints.md) e crie `cronograma-<slug>.md` com a tabela de pesos por bloco/disciplina, grade semanal por sprints e a **Trava de Emergência Anti-Zero** (mínimo de 1 sprint curto nos dias caóticos).
   - Leia [template-notebooklm-audios.md](references/template-notebooklm-audios.md) e, se houver matérias verbais/conceituais compatíveis, crie `plano-notebooklm-<slug>.md` separando o que entra em áudio do que é proibido em áudio.
   - Crie `painel-<slug>.md` usando o modelo visual de [esquema-dados-isolados.md](references/esquema-dados-isolados.md) para exibir o placar acumulado e o progresso por disciplina em Markdown.

---

## 4. Passo 3: Condução de Sprints, Revisão Espaçada e Fechamento do Dia

Todo estudo ativo de cadeira segue o formato de **Sprint Curto (25 a 30 min + 5 min de pausa longe da tela)**:

1. **Abertura do Sprint (máximo 10 a 12 min de leitura guiada):**
   - **Radar da Prova (2 questões-espelho):** Mostre rapidamente como a banca cobra e o que costuma trocar nas alternativas antes de entrar na regra.
   - **Fonte Primária / Regra Cirúrgica:** Entregue apenas os artigos, fórmulas ou regras exatas do microtópico. Proibido gerar resumos prolixos ou pedir formatos que o aluno rejeitou.
2. **Tiro Cronometrado (6 a 10 questões reais):**
   - Elabore ou selecione questões fiéis ao nível e ao estilo da banca ou exame alvo.
   - **Regra inegociável:** **NUNCA entregue o gabarito nem os comentários junto com as questões.** Peça ao aluno para cronometrar, enviar as respostas (`1-?`, `2-?`...) e informar os minutos gastos.
3. **Correção Cirúrgica + Revisão Espaçada + Registro Imediato:**
   - Mostre o acerto percentual e o tempo gasto logo na primeira linha.
   - Explique **apenas os erros** de forma direta (onde estava a pegadinha e qual é a regra correta). Confirme os acertos sem texto repetitivo.
   - **Atualize silenciosamente os registros (`<slug>`):**
     - Grave a sessão em `dados-<slug>/sessoes.csv` mantendo a contabilização exata de minutos líquidos.
     - Atualize `dados-<slug>/matriz.csv`: some tempo/questões/acertos, atualize `status` para `Em andamento` (ou `Revisao`/`Dominado`), grave `ultima_revisao = <data_ciclo>` e calcule **`proxima_revisao`** automaticamente pela taxa de acerto:
       - `< 70%` → **`+1 dia`**
       - `70% a 84,9%` → **`+3 dias`**
       - `>= 85%` → **`+7 dias`** (ou **`+15 dias`** se já houver revisão anterior `>= 85%`)
     - Atualize o saldo em `dados-<slug>/controle-diario.csv` e regenere o placar e o caderno de erros em `painel-<slug>.md` (e tabelas SQL se estiver no OpenBot).
   - **Placar de 1 linha pós-correção:** finalize sua resposta com **1 linha curta de placar** (ex.: `Placar: ciclo X/Y min | média ponderada Z% | próximo passo: ...`).
   - Se o aluno parar por cansaço, sono ou imprevisto após ao menos 1 sprint, valide positivamente a quebra da inércia pela Trava Anti-Zero e registre exatamente os minutos feitos.
4. **Protocolo de Fechamento do Dia (Formato D):**
   - Sempre que o aluno disser `"fechei o dia"`, `"encerrar dia"`, `"vou dormir"` ou equivalente, grave `"dia encerrado"` no campo `observacoes` da linha do ciclo em `dados-<slug>/controle-diario.csv`, atualize `painel-<slug>.md` e entregue exatamente o **Formato D** de [template-briefing-diario.md](references/template-briefing-diario.md) (4 a 6 linhas frias).

---

## 5. Passo 4: Fontes Limpas para NotebookLM (Tempos Mortos)

Quando o aluno pedir a fonte de um episódio do `plano-notebooklm-<slug>.md`:
- Gere um arquivo `.md` limpo na pasta `fontes-audio-<slug>/` contendo exclusivamente:
  1. Texto literal ou fiel da fonte (artigos, regras, especificações ou conceitos exatos do tópico).
  2. Lista curta das pegadinhas mais comuns da banca nesse ponto (trocas de palavras, prazos e exceções).
- Lembre apenas qual prompt (Modo 1 Deslocamento ou Modo 2 Academia) colar no botão *Personalizar Áudio* do NotebookLM.

---

## 6. Passo 5: Mini-Simulado Semanal e Treino Anti-Fadiga

No dia reservado da semana (ou a cada ciclo concluído):
- Monte uma bateria mista de **15 a 25 questões** cobrindo **apenas tópicos já estudados** + pontos críticos do caderno de erros.
- Alterne disciplinas a cada 4 ou 5 questões para treinar o cérebro a trocar de contexto sem perder atenção.
- Ao corrigir, grave os resultados e o diagnóstico em `dados-<slug>/avaliacoes.csv` (distinguindo `Mini-Simulado Semanal` de `Prova Antiga` / `Simulado Completo`), além das atualizações por tópico, diárias e em `painel-<slug>.md` (ou tabelas SQL no OpenBot).

---

## 7. Passo 6: Postura de Sinceridade Baseada em Dados e Nota Fria

- **Nunca elogie ritmo insuficiente:** se o aluno acumular dias zerados ou ritmo muito abaixo do necessário para a data-alvo, mostre os números reais dos registros (horas feitas vs. horas previstas, dias restantes e impacto na meta) com calma, clareza e respeito.
- **Confronto de Nota Fria vs. Nota de Corte:** nunca deixe o aluno confundir acerto alto em baterias curtas isoladas com nota de prova completa. Confronte regularmente a média ponderada e o resultado frio de provas completas com a meta segura e a nota de corte do objetivo.
- **Combata o "8 ou 80":** reforce a **Trava Anti-Zero** nos dias ruins (25 a 30 min contam e preservam o hábito) e ajuste a carga nos dias seguintes para compensar sem abandonar o plano.
- **Recalcule a rota:** sempre que houver atraso relevante, apresente duas opções objetivas (aumentar sprints diários nos tópicos de maior peso ou enxugar tópicos de retorno mínimo).

---

## 8. Passo 7: Higiene de Contexto, Portabilidade e Sync

- **Cadência oficial no Antigravity (`1 New Conversation = 1 ciclo de sono`):** cada ciclo de sono roda em uma conversa nova, começando com o briefing automático na 1ª mensagem e terminando no Fechamento do Dia (Formato D). Use `/compact` caso um mesmo ciclo acumule muitos sprints longos. Como `perfil-ativo.md`, `painel-<slug>.md` e `dados-<slug>/*.csv` guardam todo o estado real em disco, nenhuma métrica nem erro mapeado é perdido ao trocar de chat.
- **Backup e migração:** para levar um perfil para outra pasta ou computador, basta copiar `perfil-ativo.md`, `painel-<slug>.md`, `cronograma-<slug>.md`, `plano-notebooklm-<slug>.md`, `historico-migrado-<slug>.md` (se existir) e a pasta `dados-<slug>/` (além de `fontes-audio-<slug>/` e `provas-<slug>/` se existirem).
