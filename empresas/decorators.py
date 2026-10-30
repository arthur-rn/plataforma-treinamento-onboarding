from functools import wraps
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from empresas.models import Empresa
from usuarios.models import CustomUser


def gestor_required(view_func):
    """
    Garante que o usuário esteja autenticado, pertença à empresa do slug na URL
    (ou seja superusuário) e possua o papel de GESTOR ou SUPERADMIN.
    """
    @wraps(view_func)
    def _wrapped_view(request, slug, *args, **kwargs):
        # 1. Verifica se está autenticado
        if not request.user.is_authenticated:
            messages.warning(request, 'Faça login para acessar esta página.')
            return redirect('usuarios:login', slug=slug)

        # 2. Busca a empresa da URL
        empresa = get_object_or_404(Empresa, slug=slug, ativo=True)

        # 3. Garante isolamento multi-tenant (não permite usuário da Empresa A ver Empresa B)
        if not request.user.is_superuser and request.user.empresa != empresa:
            messages.error(request, 'Você não tem permissão para acessar os dados desta empresa.')
            return redirect('usuarios:login', slug=empresa.slug)

        # 4. Bloqueia colaboradores comuns
        if not (request.user.is_superuser or request.user.tipo == CustomUser.TipoUsuario.GESTOR):
            messages.error(request, 'Acesso restrito: este painel é exclusivo para gestores da empresa.')
            return redirect('usuarios:dashboard', slug=empresa.slug)

        # Se passou em todas as validações, executa a view normalmente
        return view_func(request, slug, *args, **kwargs)

    return _wrapped_view