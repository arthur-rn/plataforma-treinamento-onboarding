# 🏢 Plataforma de Onboarding e Treinamento Corporativo (Multi-Tenant, White-Label & IA)

> Sistema web desenvolvido em **Python + Django** para automatizar o onboarding e a capacitação contínua de colaboradores em múltiplas empresas, combinando **arquitetura multi-tenant**, **checklists operacionais (POPs)** e **geração de avaliações com Inteligência Artificial (Google Gemini)**.

---

## 🎯 Problema & Solução

Em muitas empresas, o treinamento de novos colaboradores depende do acompanhamento presencial constante de profissionais experientes, gerando gargalos operacionais e falta de padronização.

Esta plataforma centraliza o processo de ponta a ponta:
- **Trilhas de Aprendizado por Cargo:** aulas em texto (Markdown) e vídeo organizadas em módulos progressivos.
- **Checklists Operacionais (POPs):** acompanhamento prático de rotinas e procedimentos padrão.
- **Quizzes de Fixação:** validação de aprendizado por aula com correção automática.
- **Geração de Quizzes com IA (Google Gemini):** criação automatizada de questões de múltipla escolha diretamente a partir do conteúdo da aula via Django Admin.

---

## 🏗️ Arquitetura Multi-Tenant & White-Label

A aplicação atende múltiplas empresas a partir de uma única base de código com isolamento lógico:
- **Portais por Slug:** cada empresa acessa seu ambiente exclusivo em `/<slug-da-empresa>/login/`.
- **White-Label Dinâmico:** carregamento automático de logo, nome e paleta de cores da empresa sem alteração no código-fonte.
- **Autenticação Customizada & Controle de Acesso:** `CustomUser` com login por e-mail, papéis (Superadmin, Gestor e Colaborador) e bloqueio de acesso entre tenants diferentes.

### Estrutura Modular do Projeto

```text
plataforma-treinamento-onboarding/
├── config/           # Configurações globais (settings, urls, wsgi/asgi)
├── core/             # Recursos compartilhados da aplicação
├── empresas/         # Modelagem de tenants (slug, identidade visual, cargos)
├── usuarios/         # CustomUser, autenticação por e-mail, login/logout e dashboard
├── treinamentos/     # Trilhas, aulas, checklists, quizzes e ai_service.py (Gemini)
├── templates/        # Templates Django + Tailwind CSS
├── docs/             # Product backlog e planejamento de sprints
├── manage.py
└── requirements.txt
```

---

## 🤖 Integração com IA Generativa (`ai_service.py`)

O módulo `treinamentos/ai_service.py` integra a API oficial do Google Gemini (`google-genai`) para acelerar a criação de avaliações pelos gestores:
- **Geração Estruturada (JSON):** utiliza `response_mime_type="application/json"` e baixa temperatura (`0.3`) para gerar questões padronizadas estritamente baseadas no conteúdo da aula/POP.
- **Ação no Django Admin:** através da action `🤖 Gerar perguntas com IA` no `QuizAdmin`, o sistema lê o texto da aula vinculada, gera perguntas com 4 alternativas, identifica a resposta correta e cria explicações didáticas salvando automaticamente os modelos `Pergunta` e `Opcao` no banco de dados.

---

## 🛠️ Tecnologias Utilizadas

- **Back-End:** Python 3.10+, Django 5.2 (Arquitetura MVT)
- **IA Generativa:** Google Gemini API (`google-genai`)
- **Frontend:** Django Templates + Tailwind CSS
- **Banco de Dados:** SQLite (desenvolvimento)
- **Utilitários:** `Markdown`, `Pillow`, `python-dotenv`, `Pydantic`
- **Gestão:** Scrum (documentação na pasta [`docs/`](docs/))

---

## 🔗 Principais Rotas Implementadas

- **Administração & Ação de IA:** `/admin/`
- **Autenticação & Portal da Empresa:** `/<slug>/login/`, `/<slug>/logout/`, `/<slug>/`
- **Trilhas & Aulas:** `/<slug>/trilhas/<trilha_id>/`, `/<slug>/trilhas/<trilha_id>/aulas/<aula_id>/`
- **Checklists Operacionais:** `/<slug>/checklists/<checklist_id>/`
- **Quizzes:** `/<slug>/trilhas/<trilha_id>/aulas/<aula_id>/quiz/<quiz_id>/responder/`

---

## 📊 Status do Desenvolvimento

- [x] **Sprint 1 — Fundação Multi-Tenant & Autenticação:** setup modular (`core`, `empresas`, `usuarios`), tenant por slug/paleta, `CustomUser` por e-mail e isolamento por empresa.
- [x] **Sprint 2 — Trilhas, Módulos e Aulas:** estruturação e consumo de trilhas e aulas com suporte a conteúdo em Markdown e conclusão de aulas.
- [x] **Sprint 3 — Checklists (POPs), Quizzes & IA:** checklists interativos, quizzes de fixação e ação no Django Admin para geração automática de perguntas com Google Gemini.
- [ ] **Sprint 4 — Dashboard do Gestor & Relatórios:** indicadores consolidados de progresso por colaborador/equipe e exportação de relatórios.

---

## 🚀 Como Executar Localmente

### Pré-requisitos
- Python 3.10+
- Git
- Chave de API do Google Gemini (opcional — necessária apenas para a ação de geração de quizzes com IA)

### Passo a passo

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/arthur-rn/plataforma-treinamento-onboarding.git
   cd plataforma-treinamento-onboarding
   ```

2. **Crie e ative o ambiente virtual:**
   * **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   * **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente:**
   Crie um arquivo `.env` na raiz do projeto com sua chave do Gemini:
   ```env
   GEMINI_API_KEY=sua_chave_aqui
   ```

5. **Execute as migrações e crie o superusuário:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Inicie o servidor:**
   ```bash
   python manage.py runserver
   ```

7. **Acesse no navegador:**
   - **Painel Admin:** `http://127.0.0.1:8000/admin/`
   - **Portal da Empresa:** `http://127.0.0.1:8000/<slug-da-empresa>/login/`

---

## 📄 Autoria

Desenvolvido por **Arthur Rodrigues Neto** · [LinkedIn](https://www.linkedin.com/in/arthur-rodrigues-neto-281463220/)
