from django.test import TestCase, Client
from django.urls import reverse
from empresas.models import Empresa
from usuarios.models import CustomUser, Cargo
from treinamentos.models import Trilha, Modulo, Aula, Checklist, ItemChecklist, Quiz, TentativaQuiz


class Sprint4PainelGestorTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        # 1. Cria a empresa
        self.empresa = Empresa.objects.create(
            nome='Empresa Teste',
            slug='empresa-teste',
            cor_primaria='#2563EB',
            cor_secundaria='#1E40AF'
        )

        # 2. Cria os cargos
        self.cargo = Cargo.objects.create(empresa=self.empresa, nome='Recepcionista')

        # 3. Cria os usuários com diferentes papéis
        self.gestor = CustomUser.objects.create_user(
            username='gestor_teste',
            email='gestor@teste.com',
            password='senha123gestor',
            empresa=self.empresa,
            tipo=CustomUser.TipoUsuario.GESTOR,
            first_name='Carlos',
            last_name='Gestor'
        )

        self.colaborador = CustomUser.objects.create_user(
            username='aluno_teste',
            email='aluno@teste.com',
            password='senha123aluno',
            empresa=self.empresa,
            cargo=self.cargo,
            tipo=CustomUser.TipoUsuario.COLABORADOR,
            first_name='Mariana',
            last_name='Aluna'
        )

        # 4. Outra empresa para teste multi-tenant
        self.outra_empresa = Empresa.objects.create(
            nome='Outra Empresa',
            slug='outra-empresa'
        )
        self.gestor_outro = CustomUser.objects.create_user(
            username='gestor_outro',
            email='gestor_outro@teste.com',
            password='senha123outro',
            empresa=self.outra_empresa,
            tipo=CustomUser.TipoUsuario.GESTOR
        )

        # 5. Cria conteúdo de treinamento
        self.trilha = Trilha.objects.create(empresa=self.empresa, titulo='Trilha Geral')
        self.modulo = Modulo.objects.create(trilha=self.trilha, titulo='Módulo 1')
        self.aula = Aula.objects.create(modulo=self.modulo, titulo='Aula 1', tipo=Aula.TipoConteudo.TEXTO)

        # Checklist
        self.checklist = Checklist.objects.create(empresa=self.empresa, titulo='Checklist 1')
        self.item_chk = ItemChecklist.objects.create(checklist=self.checklist, titulo='Tarefa 1')

        # Quiz
        self.quiz = Quiz.objects.create(empresa=self.empresa, aula=self.aula, titulo='Quiz 1', nota_minima_aprovacao=70)

    # --- US-15: Controle de Acesso e Redirecionamento ---

    def test_login_gestor_redireciona_para_painel_gestao(self):
        """Gestor ao logar deve ser direcionado para /<slug>/gestao/"""
        url_login = reverse('usuarios:login', kwargs={'slug': self.empresa.slug})
        response = self.client.post(url_login, {
            'email': self.gestor.email,
            'password': 'senha123gestor'
        }, follow=False)
        self.assertRedirects(response, reverse('gestao:dashboard', kwargs={'slug': self.empresa.slug}))

    def test_login_colaborador_redireciona_para_portal_aluno(self):
        """Colaborador ao logar deve ser direcionado para /<slug>/"""
        url_login = reverse('usuarios:login', kwargs={'slug': self.empresa.slug})
        response = self.client.post(url_login, {
            'email': self.colaborador.email,
            'password': 'senha123aluno'
        }, follow=False)
        self.assertRedirects(response, reverse('usuarios:dashboard', kwargs={'slug': self.empresa.slug}))

    def test_colaborador_bloqueado_de_acessar_painel_gestao(self):
        """Colaborador comum não pode acessar /<slug>/gestao/"""
        self.client.login(username=self.colaborador.email, password='senha123aluno')
        url_gestao = reverse('gestao:dashboard', kwargs={'slug': self.empresa.slug})
        response = self.client.get(url_gestao, follow=False)
        self.assertRedirects(response, reverse('usuarios:dashboard', kwargs={'slug': self.empresa.slug}))

    def test_gestor_bloqueado_de_acessar_gestao_de_outra_empresa(self):
        """Isolamento Multi-tenant: Gestor da Empresa B não acessa gestão da Empresa A"""
        self.client.login(username=self.gestor_outro.email, password='senha123outro')
        url_gestao = reverse('gestao:dashboard', kwargs={'slug': self.empresa.slug})
        response = self.client.get(url_gestao, follow=False)
        self.assertRedirects(response, reverse('usuarios:login', kwargs={'slug': self.empresa.slug}))

    # --- US-16: Dashboard Gerencial de Métricas ---

    def test_dashboard_gestao_renderiza_com_sucesso(self):
        """Gestor acessa o dashboard de métricas com sucesso (HTTP 200)"""
        self.client.login(username=self.gestor.email, password='senha123gestor')
        url = reverse('gestao:dashboard', kwargs={'slug': self.empresa.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'gestao/dashboard.html')
        self.assertEqual(response.context['total_colaboradores'], 1)
        self.assertIn('colaboradores_dados', response.context)

    # --- US-17: Ficha Individual do Colaborador ---

    def test_ficha_individual_do_colaborador(self):
        """Gestor acessa a ficha individual e visualiza dados de auditoria"""
        self.client.login(username=self.gestor.email, password='senha123gestor')
        url = reverse('gestao:colaborador_detalhe', kwargs={'slug': self.empresa.slug, 'usuario_id': self.colaborador.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'gestao/colaborador_detalhe.html')
        self.assertEqual(response.context['colaborador'], self.colaborador)
        self.assertIn('trilhas_detalhadas', response.context)
        self.assertIn('checklists_detalhados', response.context)

    # --- US-18: Personalização White-Label da Marca ---

    def test_configuracao_marca_get_e_post(self):
        """Gestor visualiza e altera a paleta de cores da empresa"""
        self.client.login(username=self.gestor.email, password='senha123gestor')
        url = reverse('gestao:configuracoes', kwargs={'slug': self.empresa.slug})
        
        # GET
        response_get = self.client.get(url)
        self.assertEqual(response_get.status_code, 200)

        # POST alterando cores
        response_post = self.client.post(url, {
            'nome': 'Empresa Nova Marca',
            'cor_primaria': '#059669',
            'cor_secundaria': '#047857'
        }, follow=True)
        self.assertEqual(response_post.status_code, 200)

        # Recarrega a empresa do banco
        self.empresa.refresh_from_db()
        self.assertEqual(self.empresa.nome, 'Empresa Nova Marca')
        self.assertEqual(self.empresa.cor_primaria, '#059669')
        self.assertEqual(self.empresa.cor_secundaria, '#047857')
