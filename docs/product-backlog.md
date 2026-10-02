# 📋 Planejamento Scrum & Product Backlog

## 🎯 Visão do Produto
Desenvolver uma plataforma web de onboarding e treinamento corporativo **multi-tenant** e **white-label**, que permita a empresas capacitar novos colaboradores de forma autônoma, padronizada e mensurável, reduzindo drasticamente a necessidade de acompanhamento presencial contínuo por funcionários veteranos.

---

## 👥 Personas

1. **Novo Colaborador:**
   * *Perfil:* Funcionário recém contratado.
   * *Objetivo:* Aprender a rotina do cargo, dominar procedimentos operacionais padrão (POPs) e ferramentas da clínica de forma autônoma e segura.
2. **Gestor / Líder da Empresa:**
   * *Perfil:* Responsável técnico, gerente de unidade ou gerente de RH.
   * *Objetivo:* Acompanhar a evolução dos novatos, garantir conformidade com normas (ex: biossegurança) e gerenciar conteúdos de treinamento.
3. **Superadministrador (Plataforma):**
   * *Perfil:* Administrador do sistema SaaS.
   * *Objetivo:* Cadastrar novas empresas clientes e gerenciar o ecossistema multi-tenant.

---

## 📌 Definições Ágeis (Padrões de Qualidade)

### Definition of Ready (DoR) - Quando uma história pode entrar na Sprint:
- [ ] O valor de negócio está claro ("Como... Quero... Para...").
- [ ] Os critérios de aceite estão definidos e testáveis.
- [ ] Dependências de banco de dados ou arquitetura foram mapeadas.

### Definition of Done (DoD) - Quando uma história é considerada concluída:
- [ ] Código implementado seguindo boas práticas do Django.
- [ ] Migrations criadas e aplicadas sem erros.
- [ ] Regras de isolamento multi-tenant validadas.
- [ ] Commit atômico com mensagem semântica (ex: `feat: ...`, `fix: ...`).
- [ ] Documentação técnica atualizada se necessário.

---

## 🗺️ Mapa de Épicos

* **EP-01:** Fundação Multi-tenant e Gestão de Acessos
* **EP-02:** Gestão de Conteúdo e Trilhas de Aprendizado
* **EP-03:** Experiência do Colaborador (Área do Aluno)
* **EP-04:** Checklists Operacionais (POPs) e Quizzes de Fixação
* **EP-05:** Painel de Acompanhamento e Métricas do Gestor
* **EP-06:** White-label e Customização de Marca

---