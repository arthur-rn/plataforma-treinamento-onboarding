from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from empresas.models import Empresa
from .models import Trilha, Modulo, Aula, ProgressoAula


@login_required
def iniciar_trilha_view(request, slug, trilha_id):
    """Encontra a próxima aula pendente do aluno e redireciona direto para ela."""
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
    trilha = get_object_or_404(Trilha, id=trilha_id, empresa=empresa, ativo=True)

    # Busca todas as aulas da trilha ordenadas por módulo e ordem da aula
    aulas = Aula.objects.filter(modulo__trilha=trilha).order_by('modulo__ordem', 'ordem')

    if not aulas.exists():
        messages.warning(request, 'Esta trilha ainda não possui aulas publicadas.')
        return redirect('usuarios:dashboard', slug=empresa.slug)

    # Descobre os IDs das aulas que o usuário já concluiu
    aulas_concluidas_ids = ProgressoAula.objects.filter(
        usuario=request.user,
        aula__in=aulas,
        concluida=True
    ).values_list('aula_id', flat=True)

    # Pega a primeira aula pendente. Se já concluiu todas, abre a primeira para revisão.
    proxima_aula = None
    for aula in aulas:
        if aula.id not in aulas_concluidas_ids:
            proxima_aula = aula
            break

    if not proxima_aula:
        proxima_aula = aulas.first()

    return redirect('treinamentos:aula_detalhe', slug=empresa.slug, trilha_id=trilha.id, aula_id=proxima_aula.id)


@login_required
def aula_detalhe_view(request, slug, trilha_id, aula_id):
    """Tela do Player com o menu lateral e o conteúdo da aula atual."""
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
    trilha = get_object_or_404(Trilha, id=trilha_id, empresa=empresa, ativo=True)
    aula_atual = get_object_or_404(Aula, id=aula_id, modulo__trilha=trilha)

    # Busca os módulos com suas respectivas aulas
    modulos = trilha.modulos.prefetch_related('aulas').all()

    # Todas as aulas da trilha em sequência (para achar a anterior e a próxima)
    todas_aulas = list(Aula.objects.filter(modulo__trilha=trilha).order_by('modulo__ordem', 'ordem'))

    index_atual = todas_aulas.index(aula_atual)
    aula_anterior = todas_aulas[index_atual - 1] if index_atual > 0 else None
    proxima_aula = todas_aulas[index_atual + 1] if index_atual < len(todas_aulas) - 1 else None

    # Lista de IDs das aulas concluídas pelo aluno para marcar os checks verdes no menu
    aulas_concluidas_ids = set(
        ProgressoAula.objects.filter(
            usuario=request.user,
            aula__in=todas_aulas,
            concluida=True
        ).values_list('aula_id', flat=True)
    )

    progresso_aula_atual = aula_atual.id in aulas_concluidas_ids
    progresso_total = trilha.progresso_usuario(request.user)

    context = {
        'empresa': empresa,
        'trilha': trilha,
        'aula_atual': aula_atual,
        'modulos': modulos,
        'aulas_concluidas_ids': aulas_concluidas_ids,
        'progresso_aula_atual': progresso_aula_atual,
        'progresso_total': progresso_total,
        'aula_anterior': aula_anterior,
        'proxima_aula': proxima_aula,
    }
    return render(request, 'treinamentos/aula.html', context)


@login_required
def concluir_aula_view(request, slug, trilha_id, aula_id):
    """Alterna o status de conclusão da aula e avança para a próxima."""
    if request.method == 'POST':
        empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
        trilha = get_object_or_404(Trilha, id=trilha_id, empresa=empresa, ativo=True)
        aula = get_object_or_404(Aula, id=aula_id, modulo__trilha=trilha)

        progresso, created = ProgressoAula.objects.get_or_create(
            usuario=request.user,
            aula=aula
        )

        # Alterna o status: se estava concluída, desmarca; se estava pendente, conclui!
        progresso.concluida = not progresso.concluida
        progresso.concluida_em = timezone.now() if progresso.concluida else None
        progresso.save()

        # Se acabou de concluir, tenta ir para a próxima aula
        if progresso.concluida:
            todas_aulas = list(Aula.objects.filter(modulo__trilha=trilha).order_by('modulo__ordem', 'ordem'))
            index_atual = todas_aulas.index(aula)
            if index_atual < len(todas_aulas) - 1:
                proxima = todas_aulas[index_atual + 1]
                messages.success(request, f'Aula "{aula.titulo}" concluída! Indo para a próxima.')
                return redirect('treinamentos:aula_detalhe', slug=empresa.slug, trilha_id=trilha.id, aula_id=proxima.id)
            else:
                messages.success(request, f'Parabéns! Você concluiu a última aula da trilha "{trilha.titulo}"! 🎉')

    return redirect('treinamentos:aula_detalhe', slug=slug, trilha_id=trilha_id, aula_id=aula_id)