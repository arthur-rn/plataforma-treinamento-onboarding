# 🏢 Plataforma de Onboarding e Treinamento Corporativo (Multi-Tenant, White-Label & IA)

> Sistema web desenvolvido em **Python + Django** para automatizar o onboarding e a capacitação contínua de colaboradores em múltiplas empresas, combinando **arquitetura multi-tenant**, **personalização white-label**, **painel gerencial de métricas**, **checklists operacionais (POPs)** e **geração automática de avaliações com Inteligência Artificial (Google Gemini)**.

---

## 🎯 Problema & Solução

Em muitas empresas, o treinamento de novos colaboradores depende do acompanhamento presencial constante de profissionais experientes, gerando gargalos operacionais e falta de padronização.

Esta plataforma centraliza o processo de ponta a ponta:
- **Trilhas de Aprendizado por Cargo:** aulas em texto (Markdown) e vídeo organizadas em módulos progressivos.
- **Checklists Operacionais (POPs):** acompanhamento prático de rotinas e procedimentos padrão.
- **Quizzes de Fixação:** validação de aprendizado por aula com correção automática e histórico de tentativas.
- **Geração de Quizzes com IA (Google Gemini):** criação automatizada de questões de múltipla escolha diretamente a partir do conteúdo da aula via Django Admin.
- **Painel do Gestor & Auditoria:** acompanhamento em tempo real do progresso por colaborador, taxas de aprovação e personalização visual da marca.

---

## 🏗️ Arquitetura Multi-Tenant & White-Label

A aplicação atende múltiplas empresas a partir de uma única base de código com isolamento lógico:
- **Portais por Slug:** cada empresa acessa seu ambiente exclusivo em `/<slug-da-empresa>/login/`.
- **White-Label Dinâmico:** carregamento automático e configurável de logo, nome e paleta de cores (primária e secundária) da empresa via painel gerencial, sem alteração no código-fonte.
- **Autenticação Customizada & Controle de Acesso:** `CustomUser` com login por e-mail, papéis (`Superadmin`, `GESTOR` e `COLABORADOR`), redirecionamento automático por perfil e bloqueio de acesso entre tenants diferentes.

### Estrutura Modular do Projeto

```text
plataforma-treinamento-onboarding/
├── config/           # Configurações globais (settings, urls, wsgi/asgi)
├── core/             # Recursos compartilhados da aplicação
├── empresas/         # Modelagem de tenants, painel do gestor, auditoria e white-label
├── usuarios/         # CustomUser, autenticação por e-mail, login/logout e portal do colaborador
├── treinamentos/     # Trilhas, aulas, checklists, quizzes e ai_service.py (Gemini)
├── templates/        # Templates Django (gestão, treinamentos e usuários) + Tailwind CSS
├── docs/             # Product backlog e planejamento de sprints (Scrum)
├── .env.example      # Modelo de variáveis de ambiente
├── manage.py
└── requirements.txt
```

---

## 🤖 Integração com IA Generativa (`ai_service.py`)

O módulo `treinamentos/ai_service.py` integra a API oficial do Google Gemini (`google-genai`) para acelerar a criação de avaliações pelos gestores:
- **Geração Estruturada (JSON):** utiliza `response_mime_type="application/json"` e temperatura `0.3` para gerar questões padronizadas estritamente baseadas no conteúdo da aula/POP.
- **Ação no Django Admin:** através da action `🤖 Gerar perguntas com IA` no `QuizAdmin`, o sistema lê o texto da aula vinculada, gera perguntas com 4 alternativas, identifica a resposta correta e cria explicações didáticas salvando automaticamente os modelos `Pergunta` e `Opcao` no banco de dados.

---

## 🛠️ Tecnologias Utilizadas

- **Back-End:** Python 3.10+, Django 5.2 (Arquitetura MVT)
- **IA Generativa:** Google Gemini API (`google-genai`)
- **Frontend:** Django Templates + Tailwind CSS (via CDN)
- **Banco de Dados:** SQLite (desenvolvimento)
- **Utilitários:** `Markdown`, `Pillow`, `python-dotenv`, `Pydantic`
- **Gestão:** Scrum (backlog documentado em [`docs/product-backlog.md`](docs/product-backlog.md))

---

## 🔗 Principais Rotas Implementadas

- **Administração & Ação de IA:** `/admin/`
- **Autenticação & Portal do Colaborador:** `/<slug>/login/`, `/<slug>/logout/`, `/<slug>/`
- **Trilhas & Aulas:** `/<slug>/trilhas/<trilha_id>/`, `/<slug>/trilhas/<trilha_id>/aulas/<aula_id>/`, `/<slug>/trilhas/<trilha_id>/aulas/<aula_id>/concluir/`
- **Checklists Operacionais:** `/<slug>/checklists/<checklist_id>/`, `/<slug>/checklists/<checklist_id>/item/<item_id>/alternar/`
- **Quizzes:** `/<slug>/trilhas/<trilha_id>/aulas/<aula_id>/quiz/<quiz_id>/responder/`
- **Painel Gerencial & White-Label:** `/<slug>/gestao/`, `/<slug>/gestao/colaboradores/<usuario_id>/`, `/<slug>/gestao/configuracoes/`

---

## 📊 Status do Desenvolvimento (Scrum)

- [x] **Sprint 1 — Fundação Multi-Tenant & Autenticação:** setup modular (`core`, `empresas`, `usuarios`), tenant por slug/paleta, `CustomUser` por e-mail e isolamento por empresa.
- [x] **Sprint 2 — Trilhas, Módulos e Aulas:** estruturação e consumo de trilhas e aulas com player de vídeo, suporte a Markdown e cálculo de progresso.
- [x] **Sprint 3 — Checklists (POPs), Quizzes & IA:** checklists interativos, quizzes de fixação e ação no Django Admin para geração automática de perguntas com Google Gemini.
- [x] **Sprint 4 — Painel do Gestor & White-Label:** controle de acesso por perfil, dashboard gerencial de métricas, ficha de auditoria do colaborador e personalização visual da marca.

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
   Copie o arquivo `.env.example` para `.env` na raiz do projeto e ajuste os valores:
   * **Windows (PowerShell):**
     ```powershell
     Copy-Item .env.example .env
     ```
   * **Linux / macOS:**
     ```bash
     cp .env.example .env
     ```
   Preencha `SECRET_KEY` e, se for usar a geração de quizzes com IA, adicione sua `GEMINI_API_KEY`.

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
   - **Portal da Empresa (Colaborador/Gestor):** `http://127.0.0.1:8000/<slug-da-empresa>/login/`

---

## 🧪 Testes Automatizados

Para executar a suíte de testes do Django:

```bash
python manage.py test
```

---

## 📄 Autoria

Projeto desenvolvido por **Arthur Rodrigues Neto** · [LinkedIn](https://www.linkedin.com/in/arthur-rodrigues-neto-281463220/)
