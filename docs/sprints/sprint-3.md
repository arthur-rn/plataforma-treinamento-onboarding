# 🚀 Sprint 3: Checklists Operacionais (POPs) e Quizzes de Avaliação
**Meta da Sprint:** Desenvolver o módulo de tarefas práticas da rotina da clínica (Checklists de POPs) e o sistema de avaliação de retenção de conhecimento (Quizzes de múltipla escolha) com cálculo de nota e feedback imediato para o colaborador.

---

### 📝 Histórias de Usuário da Sprint 3

#### **US-11: Modelagem e Gestão de Checklists Operacionais**
* **Como** gestor da empresa,
* **Quero** cadastrar checklists com itens práticos direcionados por cargo ou trilha,
* **Para que** os novos funcionários saibam exatamente quais rotinas físicas e operacionais devem executar diariamente.
* **Critérios de Aceite:**
  - [X] Modelos `Checklist`, `ItemChecklist` e `ProgressoItemChecklist` criados.
  - [X] Vínculo com `Empresa` e `Cargo` (ou geral).
  - [X] Cadastro intuitivo no Django Admin via Inlines.
  - [X] Migrações aplicadas sem erros.

#### **US-12: Interface de Checklists para o Colaborador**
* **Como** novo colaborador,
* **Quero** acessar meus checklists no sistema e marcar as tarefas que já cumpri na empresa,
* **Para que** eu acompanhe minhas rotinas práticas e a empresa saiba o que já foi executado.
* **Critérios de Aceite:**
  - [X] Tela/aba no Dashboard listando os checklists disponíveis para o cargo do aluno.
  - [X] Interação para marcar/desmarcar itens com persistência no banco de dados.
  - [X] Barra de progresso visual de conclusão do checklist.

#### **US-13: Modelagem e Gestão de Quizzes de Fixação**
* **Como** gestor ou administrador,
* **Quero** criar quizzes de múltipla escolha vinculados a aulas ou módulos com nota mínima de corte,
* **Para que** possamos testar se o colaborador realmente entendeu procedimentos críticos.
* **Critérios de Aceite:**
  - [X] Modelos `Quiz`, `Pergunta`, `Opcao` e `TentativaQuiz` criados.
  - [X] Definição de nota mínima para aprovação (ex: 70%).
  - [X] Inlines no Django Admin para cadastrar perguntas e alternativas na mesma tela.

#### **US-14: Interface do Quiz e Validação de Conhecimento**
* **Como** novo colaborador,
* **Quero** responder ao questionário ao final do conteúdo e receber meu resultado na hora,
* **Para que** eu valide meu aprendizado e saiba se preciso revisar o conteúdo.
* **Critérios de Aceite:**
  - [X] Interface clara para responder às questões de múltipla escolha.
  - [X] Cálculo automático da pontuação com mensagem de "Aprovado" ou "Tente novamente".
  - [X] Registro histórico das tentativas no banco de dados.