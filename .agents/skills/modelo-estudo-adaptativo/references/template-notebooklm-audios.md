# Template de Plano de Áudios no NotebookLM

Use este modelo para gerar o arquivo `plano-notebooklm-{{PERFIL_SLUG}}.md` na raiz do workspace do aluno quando o objetivo possuir matérias compatíveis com áudio.

---

```markdown
# Plano NotebookLM: Áudios de Tempo Morto ({{OBJETIVO}})

> **Objetivo:** Transformar deslocamentos, trânsito, tarefas mecânicas e treino físico em **+3h a +6h semanais extras** de exposição ativa aos conceitos e pegadinhas de {{BANCA_OU_ESTILO}}, com zero perda de tempo de cadeira.

---

## 1. Triagem: O Que Funciona vs. O Que é Proibido em Áudio

* **ENTRADA LIBERADA em Áudio (100% verbal, conceitual, normativo ou histórico):**
  * {{MATERIAS_AUDIO_LIBERADO}}
  * *(Exemplos por área: legislação/normas para concursos ou OAB; biologia/história/geografia/atualidades para vestibulares; arquitetura conceitual e regras de negócio para certificações; literatura e vocabulário para idiomas.)*
* **PROIBIDO em Áudio (fica 100% nos Sprints de cadeira com tela/papel):**
  * {{MATERIAS_AUDIO_PROIBIDO}}
  * *(Exemplos: matemática com contas longas, raciocínio lógico simbólico/tabelas-verdade, escrita de código, fórmulas de planilhas, pontuação/crase visual.)*

---

## 2. Arquitetura em Cadernos Separados (Nunca misture tudo num caderno só!)

Se todas as matérias entrarem num único caderno, o NotebookLM produz resumos rasos e pula exceções importantes. Divida em **4 a 6 cadernos temáticos** e gere **1 áudio por episódio (12 a 18 min)** selecionando apenas a fonte daquele episódio:

| Caderno no NotebookLM | Episódios de Áudio (12 a 18 min cada) | Melhor momento de uso |
| :--- | :--- | :--- |
| **1. {{CADERNO_1}}** | **Ep. 1:** {{EP_1}}<br>**Ep. 2:** {{EP_2}} | {{MOMENTO_1}} |
| **2. {{CADERNO_2}}** | **Ep. 3:** {{EP_3}}<br>**Ep. 4:** {{EP_4}} | {{MOMENTO_2}} |
| **3. {{CADERNO_3}}** | **Ep. 5:** {{EP_5}}<br>**Ep. 6:** {{EP_6}} | {{MOMENTO_3}} |
| **4. {{CADERNO_4}}** | **Ep. 7:** {{EP_7}}<br>**Ep. 8:** {{EP_8}} | {{MOMENTO_4}} |

---

## 3. Prompts Prontos para Colar no Botão "Personalizar Áudio"

Nunca clique direto em *"Gerar"* no modo padrão. Abra **Personalizar (Customize)** no *Resumo em Áudio (Audio Overview)* e cole um dos dois modos abaixo:

### Modo 1: Trânsito / Deslocamento (Casos Práticos + Contraste de Pegadinhas)
```text
Falem em português do Brasil, direto ao ponto, sem introduções genéricas. Este áudio é para alguém se preparando para {{OBJETIVO}} (estilo {{BANCA_OU_ESTILO}}). Expliquem exclusivamente o conteúdo da fonte enviada usando exemplos práticos e concretos do dia a dia da área. Dêem foco total em: (1) diferenciar conceitos parecidos que costumam ser trocados nas questões, (2) destacar números, prazos ou limites exatos, e (3) alertar sempre que houver palavras de restrição ou exceção como "salvo", "exceto", "vedado", "apenas" ou "sempre". Não inventem regras nem tragam teoria fora do texto enviado.
```

### Modo 2: Academia / Caminhada (Pingue-Pongue de Quiz Oral)
```text
Falem em português do Brasil em ritmo dinâmico de treino de perguntas e respostas para {{OBJETIVO}} ({{BANCA_OU_ESTILO}}). Um apresentador lança uma afirmação curta estilo pegadinha real sobre a fonte ("Certo ou errado: ...?"), faz uma breve pausa para resposta mental, e o outro apresentador corrige na hora mostrando exatamente onde está a troca de termo, número ou exceção e qual é a regra correta. Cubram o máximo possível de detalhes da fonte sem enrolação.
```

---

## 4. Fluxo Zero Atrito com o Agente

1. **Zero trabalho braçal de edição:** quando quiser gravar um episódio novo, peça ao agente: *"me manda a fonte limpa do Ep. X"*.
2. **O agente entrega o arquivo `.md` enxuto** contendo apenas os tópicos/regras exatos daquela fonte + lista das pegadinhas clássicas de {{BANCA_OU_ESTILO}}.
3. **Suba no NotebookLM**, cole o Modo 1 ou Modo 2 e salve offline para ouvir antes de estudar o tema difícil (Modo 1) e na revisão de 2 a 7 dias depois (Modo 2).
```
