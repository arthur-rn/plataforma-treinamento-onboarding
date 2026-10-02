## 🚀 Sprint 2: Gestão de Trilhas e Experiência do Colaborador (Área do Aluno)
**Meta da Sprint:** Construir a estrutura de conteúdos de treinamento (Trilhas, Módulos e Aulas multimídia) e a interface de aprendizado do colaborador, permitindo que ele visualize suas trilhas, consuma as aulas e marque seu progresso de forma autônoma.

### 📝 Histórias de Usuário da Sprint 2

#### **US-06: App `treinamentos` e Modelagem de Conteúdo (Trilha, Módulo, Aula)**
* **Como** gestor ou administrador,
* **Quero** cadastrar trilhas de aprendizado vinculadas aos cargos da minha empresa, compostas por módulos e aulas,
* **Para que** o conteúdo seja organizado e direcionado automaticamente para o novo colaborador.
* **Critérios de Aceite:**
  - [X] App `treinamentos` criado e registrado no `settings.py`.
  - [X] Modelo `Trilha` vinculado a uma `Empresa` e a múltiplos `Cargos` (ManyToManyField).
  - [X] Modelo `Modulo` vinculado à `Trilha` com campo de ordenação.
  - [X] Modelo `Aula` vinculado ao `Modulo` com suporte a tipos: VÍDEO (URL Loom/YouTube), TEXTO/POP e ARQUIVO (PDF).
  - [X] Migrations criadas e aplicadas sem erros.

#### **US-07: Modelagem e Cálculo de Progresso do Aluno (`ProgressoAula`)**
* **Como** colaborador e gestor,
* **Quero** que o sistema registre quando uma aula foi concluída pelo aluno,
* **Para que** ambos saibam exatamente a porcentagem de conclusão da trilha.
* **Critérios de Aceite:**
  - [X] Modelo `ProgressoAula` vinculando `CustomUser` e `Aula`, com `concluida` (boolean) e `data_conclusao`.
  - [X] Método ou property para calcular a porcentagem de conclusão de uma trilha para um usuário específico.

#### **US-08: Gestão de Conteúdo no Django Admin com Inlines**
* **Como** gestor ou administrador,
* **Quero** uma interface administrativa intuitiva para montar as trilhas,
* **Para que** eu possa adicionar módulos e aulas diretamente na tela da trilha.
* **Critérios de Aceite:**
  - [X] Modelos registrados no `admin.py` do app `treinamentos`.
  - [X] Uso de `admin.TabularInline` ou `StackedInline` para facilitar a criação de módulos e aulas.
  - [X] Filtro por empresa para manter o isolamento multi-tenant no admin.

#### **US-09: Área do Aluno - Listagem de Trilhas do Cargo**
* **Como** novo colaborador,
* **Quero** acessar o dashboard e ver as trilhas de treinamento designadas para o meu cargo,
* **Para que** eu saiba por onde começar meu processo de integração.
* **Critérios de Aceite:**
  - [X] Dashboard atualizado para listar apenas as trilhas ativas vinculadas ao cargo do usuário logado (ou trilhas gerais da empresa).
  - [X] Cards visuais de trilha exibindo título, descrição, total de aulas e barra de progresso individual (ex: 40% concluído).

#### **US-10: Player e Visualizador da Aula com Ação de Conclusão**
* **Como** novo colaborador,
* **Quero** abrir uma aula, assistir ao vídeo ou ler o procedimento (POP) e marcar a aula como concluída,
* **Para que** meu progresso seja salvo e eu possa avançar para a próxima aula.
* **Critérios de Aceite:**
  - [X] Tela da aula com layout moderno: menu lateral com lista de aulas do módulo e área central com o conteúdo.
  - [X] Embed automático para vídeos do YouTube e Loom, ou leitor/download para PDFs.
  - [X] Botão "Marcar como Concluída" que atualiza o progresso e redireciona para a próxima aula.
  - [X] Navegação anterior/próxima funcional.