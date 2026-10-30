from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from empresas.models import Empresa
from .forms import LoginEmpresaForm
from .models import CustomUser
from django.db.models import Q
from treinamentos.models import Trilha, Checklist


def login_empresa_view(request, slug):
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)

    # 1. Se já estiver logado, redireciona para a tela certa conforme o cargo/tipo
    if request.user.is_authenticated and (request.user.is_superuser or request.user.empresa == empresa):
        if request.user.is_superuser or request.user.tipo == CustomUser.TipoUsuario.GESTOR:
            return redirect('gestao:dashboard', slug=empresa.slug)
        return redirect('usuarios:dashboard', slug=empresa.slug)

    if request.method == 'POST':
        form = LoginEmpresaForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            user = authenticate(request, username=email, password=password)

            if user is not None:
                if user.is_superuser or user.empresa == empresa:
                    login(request, user)
                    messages.success(request, f'Bem-vindo de volta, {user.first_name or user.username}!')
                    
                    # 2. Redirecionamento baseado no perfil (US-15)
                    if user.is_superuser or user.tipo == CustomUser.TipoUsuario.GESTOR:
                        return redirect('gestao:dashboard', slug=empresa.slug)
                    return redirect('usuarios:dashboard', slug=empresa.slug)
                else:
                    messages.error(request, 'Acesso negado: seu usuário não tem permissão de acesso nesta empresa.')
            else:
                messages.error(request, 'E-mail ou senha incorretos.')
    else:
        form = LoginEmpresaForm()

    context = {
        'empresa': empresa,
        'form': form,
    }
    return render(request, 'usuarios/login.html', context)


def logout_empresa_view(request, slug):
    empresa = get_object_or_404(Empresa, slug=slug)
    logout(request)
    messages.info(request, 'Você saiu da sua conta.')
    return redirect('usuarios:login', slug=empresa.slug)


@login_required
def dashboard_empresa_view(request, slug):
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)

    # Garante que um usuário logado não acesse o dashboard de outra empresa trocando a URL
    if not request.user.is_superuser and request.user.empresa != empresa:
        messages.error(request, 'Você não tem acesso a esta empresa.')
        return redirect('usuarios:login', slug=empresa.slug)

    # 1. Filtra as trilhas ativas da empresa
    trilhas_query = Trilha.objects.filter(empresa=empresa, ativo=True)

    # 2. Regra de Negócio: Se o colaborador tem cargo, mostra as trilhas do cargo dele
    #    OU trilhas sem cargo definido (que são gerais para toda a empresa)
    if request.user.cargo:
        trilhas_query = trilhas_query.filter(
            Q(cargos=request.user.cargo) | Q(cargos__isnull=True)
        ).distinct()
    else:
        trilhas_query = trilhas_query.filter(cargos__isnull=True).distinct()

    # 3. Monta os dados de cada trilha com seu respectivo progresso
    trilhas_dados = []
    for trilha in trilhas_query:
        total_aulas = trilha.total_aulas()
        progresso = trilha.progresso_usuario(request.user) if total_aulas > 0 else 0
        trilhas_dados.append({
            'trilha': trilha,
            'total_aulas': total_aulas,
            'progresso': progresso,
        })

    # 4. Busca os Checklists ativos para o cargo do colaborador (ou gerais da empresa)
    checklists_query = Checklist.objects.filter(empresa=empresa, ativo=True)
    if request.user.cargo:
        checklists_query = checklists_query.filter(
            Q(cargos=request.user.cargo) | Q(cargos__isnull=True)
        ).distinct()
    else:
        checklists_query = checklists_query.filter(cargos__isnull=True).distinct()
    checklists_dados = []
    for chk in checklists_query:
        total_itens = chk.total_itens()
        progresso = chk.progresso_usuario(request.user) if total_itens > 0 else 0
        checklists_dados.append({
            'checklist': chk,
            'total_itens': total_itens,
            'progresso': progresso,
        })

    context = {
        'empresa': empresa,
        'trilhas_dados': trilhas_dados,
        'checklists_dados': checklists_dados,
    }
    return render(request, 'usuarios/dashboard.html', context)