# Bot de Estudos Adaptativo (Antigravity e OpenBot)

Repositório privado estruturado para transformar qualquer workspace do **Google Antigravity App** (ou do **OpenBot**) em um coach pessoal de estudos orientado por dados: sprints curtos com engenharia reversa da banca, trava anti-zero, fontes limpas para NotebookLM, mini-simulados cumulativos semanais e controle rigoroso em planilhas locais.

Este repositório contém **zero dados pessoais** no histórico do Git. Toda configuração, meta, histórico migrado e planilha de métricas de cada aluno fica exclusivamente local e protegida pelo `.gitignore`.

---

## Cenário 1: Continuar estudo migrado do OpenBot (com dados existentes)

1. Clone o repositório (`git clone <URL-do-repositorio>`) ou abra diretamente a pasta local já preparada.
2. Extraia o arquivo `migracao-meus-dados-<slug>.zip` na raiz da pasta (todos os arquivos extraídos são ignorados pelo `.gitignore` na branch `main`).
3. Abra a pasta no **Antigravity App** e envie:

```text
Leia meu perfil-ativo.md, painel-<slug>.md e historico-migrado-<slug>.md e vamos retomar do próximo sprint.
```

---

## Cenário 2: Configurar um novo aluno do zero em repositório privado

Escolha a opção mais prática para quem vai começar do zero (ex.: outra pessoa com objetivo e concurso próprios):

* **Com conta no GitHub:** adicione o usuário da pessoa em **Settings > Collaborators > Add people** no repositório privado. Ela clona a pasta no Antigravity App e envia `"Oi, quero começar meus estudos"`.
* **Sem configurar Git no computador:** baixe o pacote em **Code > Download ZIP** no GitHub, extraia tudo em uma pasta vazia (garantindo que a pasta oculta `.agents` esteja lá), abra a pasta no Antigravity App e envie `"Oi, quero começar meus estudos"`.

Como ainda não existe `perfil-ativo.md` na pasta limpa, o agente inicia automaticamente as 5 perguntas de onboarding e cria planilhas, cronograma e painel totalmente isolados para o novo aluno.

---

## Como manter o contexto leve no Antigravity App por meses

1. **Use `/compact`** sempre que fizer vários sprints seguidos na mesma conversa para resumir enunciados antigos sem fechar a janela.
2. **Abra uma *New Conversation* semanalmente** (ex.: toda segunda-feira): como todo o progresso fica gravado em `perfil-ativo.md`, `painel-<slug>.md` e `dados-<slug>/*.csv`, você começa com contexto zerado e velocidade máxima sem perder uma única questão registrada.
3. **Use `@`** para anexar somente o arquivo necessário (ex.: `@painel-<slug>.md` ou `@cronograma-<slug>.md`) ao pedir revisões ou fontes para o NotebookLM.

---

## Cenário 3: Estudar no Celular/Web sem PC Ligado (Antigravity Remote Agents)

Para manter a branch `main` 100% limpa como modelo e ainda estudar pelo celular em [antigravity.google](https://antigravity.google):

1. Crie uma **branch pessoal** (ex.: `pessoal/<slug>`) a partir da `main`.
2. Nessa branch pessoal, remova do `.gitignore` os bloqueios de `perfil-ativo.md`, `dados-*/`, `painel-*.md`, `cronograma-*.md` e `provas-*/`, e faça push para o seu repositório privado no GitHub.
3. No celular, abra [antigravity.google](https://antigravity.google), conecte o repositório via **Remote Agents (Cloud Workspaces)** na sua branch pessoal e estude de qualquer lugar com sincronização automática via Git.

---

## Estrutura de Arquivos e Privacidade

| Caminho | Função | Sobe para o GitHub? |
| :--- | :--- | :---: |
| `AGENTS.md` | Regra permanente com detecção de onboarding/retomada e método completo | Sim |
| `.agents/skills/modelo-estudo-adaptativo/` | Skill descoberta automaticamente pelo Antigravity com esquemas e templates | Sim |
| `.gitignore` | Bloqueia envio de qualquer dado, métrica ou histórico pessoal | Sim |
| `perfil-ativo.md` | Perfil do aluno, banca, metas, restrições e fila de retomada | **Não** (ignorado) |
| `dados-<slug>/` | 4 planilhas CSV (`matriz.csv`, `controle-diario.csv`, `sessoes.csv`, `avaliacoes.csv`) | **Não** (ignorado) |
| `cronograma-<slug>.md`, `painel-<slug>.md`, `plano-notebooklm-<slug>.md` | Cronograma em sprints, placar/caderno de erros e plano de áudios | **Não** (ignorado) |
| `historico-migrado-<slug>.md` | Memória estratégica e histórico resumido migrado de outra plataforma | **Não** (ignorado) |
| `fontes-audio-<slug>/` | Textos limpos gerados para episódios do NotebookLM | **Não** (ignorado) |
| `provas-<slug>/` | Cadernos de provas antigas e gabaritos em PDF | **Não** (ignorado) |
