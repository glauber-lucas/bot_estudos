# Bot de Estudos Adaptativo (Antigravity e OpenBot)

Repositório estruturado para transformar qualquer workspace do **Google Antigravity** (ou do **OpenBot**) em um coach pessoal de estudos orientado por dados: sprints curtos com engenharia reversa da banca, trava anti-zero, revisão espaçada automática, fontes limpas para NotebookLM, mini-simulados cumulativos semanais, briefing diário por **Ciclo de Sono** e controle rigoroso em planilhas locais.

A branch `main` contém **zero dados pessoais** e é **100% agnóstica a concurso ou exame**. Toda configuração, meta, histórico e planilha de métricas de cada aluno fica exclusivamente local (ou em repositório/branch pessoal) e protegida pelo `.gitignore`.

---

## Starter Pack Pronto: Branch `tjsp-2026` (Escrevente TJ-SP)

Vai prestar **Escrevente Técnico Judiciário do TJ-SP (Edital nº 02/2026 · Vunesp · prova em 14/03/2027)**?
Existe uma branch pronta chamada **`tjsp-2026`** com todo o conhecimento estrutural do edital (matriz verticalizada zerada com 25 tópicos, pesos oficiais de 70 questões + Redação, atualizações legislativas de 2026, plano de 19 áudios para NotebookLM e radar de pegadinhas da Vunesp) e um **Mini-Onboarding de 3 perguntas** — mantendo **zero dados pessoais**:

```bash
git clone -b tjsp-2026 <URL-do-repositorio>
```

---

## Como o Motor Funciona no Dia a Dia (Ciclo de Sono)

* **Cadência oficial (`1 New Conversation = 1 ciclo de sono`):** abra uma conversa nova ao iniciar seu dia de estudos (mesmo se acordar de tarde ou estudar de madrugada).
* **Diagnóstico automático invisível:** ao iniciar o chat, o agente consulta `scripts/briefing_diario.py` e aplica [template-briefing-diario.md](.agents/skills/modelo-estudo-adaptativo/references/template-briefing-diario.md) sem expor termos técnicos:
  * **Formato A (Briefing Completo):** na abertura geral do ciclo em `0 min`, mostrando relógio & marcos, choque de realidade (média ponderada, espelho por bloco e provas completas), revisões vencidas, meta em 3 patamares e alavancas.
  * **Formato B (Micro-Briefing + Ação):** quando você já abre a conversa pedindo um sprint ou correção direta.
  * **Formato C (`C1` / `C2`):** retomada no mesmo ciclo (`C1`) ou confirmação de madrugada `00:00–05:59` quando o ciclo anterior ainda está aberto (`C2`).
  * **Formato D (Fechamento do Dia):** ao dizer `"fechei o dia"`, `"encerrar dia"` ou `"vou dormir"`, grava o encerramento e entrega um resumo frio com saldo, streak, média ponderada atualizada, variação do dia, ganho/vulnerabilidade e próximo passo.
* **Revisão Espaçada Automática:** após cada bateria corrigida, o tópico recebe nova data de revisão conforme seu desempenho (`<70%` → `+1d`, `70%–84%` → `+3d`, `≥85%` → `+7d` ou `+15d` na consolidação).
* **Confronto de Nota Fria:** o painel separa acerto em baterias curtas da média ponderada global e das provas antigas/simulados completos em relação à sua meta segura.

---

## Cenário 1: Começar um novo aluno do zero (qualquer concurso ou exame)

Escolha a opção mais prática na branch `main`:

* **Com conta no GitHub:** clone este repositório (ou faça *Use this template* / fork privado), abra a pasta no **Antigravity App** e envie `"Oi, quero começar meus estudos"`.
* **Sem configurar Git no computador:** baixe em **Code > Download ZIP** no GitHub, extraia tudo em uma pasta vazia (garantindo que a pasta oculta `.agents` esteja lá), abra no **Antigravity App** e envie `"Oi, quero começar meus estudos"`.

Como ainda não existe `perfil-ativo.md`, o agente inicia automaticamente as **5 perguntas do Onboarding Diagnóstico** e cria planilhas, cronograma e painel totalmente isolados para o seu objetivo.

---

## Cenário 2: Continuar estudo migrado (com dados existentes)

1. Clone o repositório (`git clone <URL-do-repositorio>`) ou abra a pasta local já preparada.
2. Extraia seu pacote de dados na raiz da pasta (todos os arquivos pessoais são ignorados pelo `.gitignore` na branch `main`).
3. Abra a pasta no **Antigravity App** e envie:

```text
Leia meu perfil-ativo.md, painel-<slug>.md e vamos retomar do próximo sprint.
```

---

## Cenário 3: Estudar no Celular/Web (Antigravity Remote Agents)

Para manter a branch `main` 100% limpa como modelo e ainda estudar pelo celular em [antigravity.google](https://antigravity.google):

1. Crie um **repositório privado** (ou uma **branch pessoal** isolada, ex.: `pessoal/<slug>`) a partir da `main`.
2. Apenas nesse repositório/branch pessoal, ajuste o `.gitignore` caso queira versionar `perfil-ativo.md`, `dados-*/`, `painel-*.md`, `cronograma-*.md`, `plano-notebooklm-*.md` e `provas-*/`, e faça push para seu remoto privado.
3. No celular, abra [antigravity.google](https://antigravity.google), conecte seu repositório privado na sua branch pessoal e estude de qualquer lugar com sincronização automática via Git.

---

## Estrutura de Arquivos e Privacidade

| Caminho | Função | Sobe para o GitHub? |
| :--- | :--- | :---: |
| `AGENTS.md` | Regra permanente com detecção de ciclo, revisão espaçada e método completo | Sim |
| `scripts/briefing_diario.py` | Motor Python (stdlib) que consolida ciclo de sono, média ponderada, revisões e provas completas | Sim |
| `.agents/skills/modelo-estudo-adaptativo/` | Skill principal + esquemas e templates (cronograma, NotebookLM e briefing diário) | Sim |
| `.gitignore` | Bloqueia envio de qualquer dado, métrica ou histórico pessoal | Sim |
| `perfil-ativo.md` | Perfil do aluno, banca, metas, marcos, restrições e fila de retomada | **Não** (ignorado) |
| `dados-<slug>/` | 4 planilhas CSV (`matriz.csv`, `controle-diario.csv`, `sessoes.csv`, `avaliacoes.csv`) | **Não** (ignorado) |
| `cronograma-<slug>.md`, `painel-<slug>.md`, `plano-notebooklm-<slug>.md` | Cronograma em sprints, placar/caderno de erros e plano de áudios | **Não** (ignorado) |
| `historico-migrado-<slug>.md` | Memória estratégica e histórico resumido migrado de outra plataforma | **Não** (ignorado) |
| `fontes-audio-<slug>/` | Textos limpos gerados para episódios do NotebookLM | **Não** (ignorado) |
| `provas-<slug>/` | Cadernos de provas antigas e gabaritos em PDF | **Não** (ignorado) |
