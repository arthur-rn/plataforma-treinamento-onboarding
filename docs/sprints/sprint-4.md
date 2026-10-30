# 🚀 Sprint 4: Painel do Gestor (Dashboard de Métricas) e White-Label
**Meta da Sprint:** Desenvolver o painel de controle gerencial para que líderes e RH da empresa acompanhem em tempo real a evolução, notas e tarefas práticas de cada novo colaborador, além de fornecer configurações visuais de marca (White-Label).

---

### 📝 Histórias de Usuário da Sprint 4

#### **US-15: Controle de Acesso e Redirecionamento por Perfil**
* **Como** usuário do sistema (Gestor ou Aluno),
* **Quero** ser direcionado para o painel correspondente ao meu papel ao fazer login,
* **Para que** eu acesse as ferramentas adequadas à minha função.
* **Critérios de Aceite:**
  - [X] Usuários com tipo `GESTOR` redirecionados para o Dashboard Gerencial (`/<slug>/gestao/`).
  - [X] Usuários com tipo `COLABORADOR` direcionados para a Área do Aluno (`/<slug>/`).
  - [X] Proteção de rotas para impedir que colaboradores acessem dados gerenciais.

#### **US-16: Dashboard Gerencial de Métricas da Empresa**
* **Como** gestor da empresa,
* **Quero** visualizar uma visão panorâmica com métricas e lista de colaboradores em treinamento,
* **Para que** eu saiba quem está progredindo e quem precisa de suporte.
* **Critérios de Aceite:**
  - [X] Cards de métricas no topo: Total de colaboradores, média de progresso e taxa de aprovação em quizzes.
  - [X] Tabela com listagem de colaboradores da empresa exibindo cargo, progresso nas trilhas e status geral.

#### **US-17: Ficha Individual do Colaborador**
* **Como** gestor da empresa,
* **Quero** clicar em um colaborador e ver o relatório detalhado do seu treinamento,
* **Para que** eu audite quais aulas foram assistidas, rotinas cumpridas e notas obtidas.
* **Critérios de Aceite:**
  - [X] Tela de detalhes do aluno com progresso aula por aula.
  - [X] Visualização do status dos checklists operacionais marcados pelo funcionário.
  - [X] Histórico de tentativas e notas nos quizzes.

#### **US-18: Personalização White-Label da Marca**
* **Como** gestor da empresa,
* **Quero** alterar a logo e as cores primária/secundária da minha empresa em uma tela de configurações,
* **Para que** o sistema reflita a identidade visual da organização sem necessidade de mexer em código.
* **Critérios de Aceite:**
  - [X] Formulário de edição de identidade visual (Logo, Cor Primária, Cor Secundária).
  - [X] Aplicação imediata das novas cores em todas as páginas da empresa.