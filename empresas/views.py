from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from .forms import EmpresaIdentidadeVisualForm
from .models import Empresa
from .decorators import gestor_required
from usuarios.models import CustomUser
from treinamentos.models import (
    Trilha, ProgressoAula,
    Checklist, ProgressoItemChecklist,
    TentativaQuiz
)


@gestor_required
def dashboard_gestao_view(request, slug):
    """
    Dashboard Gerencial de Métricas da Empresa (US-16).
    Exibe indicadores panorâmicos (colaboradores, média de progresso, aprovação em quizzes)
    e tabela com a listagem dos novos funcionários e sua evolução.
    """
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)

    # 1. Busca todos os colaboradores da empresa (excluindo gestores)
    colaboradores_qs = CustomUser.objects.filter(
        empresa=empresa,
        tipo=CustomUser.TipoUsuario.COLABORADOR
    ).select_related('cargo').order_by('first_name', 'last_name', 'email')

    # Filtro opcional de busca por nome, email ou cargo
    busca = request.GET.get('q', '').strip()
    if busca:
        colaboradores_qs = colaboradores_qs.filter(
            Q(first_name__icontains=busca) |
            Q(last_name__icontains=busca) |
            Q(email__icontains=busca) |
            Q(cargo__nome__icontains=busca)
        )

    # Pré-carrega trilhas e checklists ativos da empresa
    todas_trilhas = list(Trilha.objects.filter(empresa=empresa, ativo=True).prefetch_related('cargos', 'modulos__aulas'))
    todos_checklists = list(Checklist.objects.filter(empresa=empresa, ativo=True).prefetch_related('cargos', 'itens'))

    # Pré-carrega todos os progressos dos colaboradores de uma vez (otimização de banco)
    progressos_aulas = ProgressoAula.objects.filter(
        usuario__in=colaboradores_qs,
        concluida=True
    ).values('usuario_id', 'aula_id')
    user_aulas_concluidas = {}
    for p in progressos_aulas:
        user_aulas_concluidas.setdefault(p['usuario_id'], set()).add(p['aula_id'])

    progressos_checklists = ProgressoItemChecklist.objects.filter(
        usuario__in=colaboradores_qs,
        concluido=True
    ).values('usuario_id', 'item_id')
    user_itens_concluidos = {}
    for p in progressos_checklists:
        user_itens_concluidos.setdefault(p['usuario_id'], set()).add(p['item_id'])

    todas_tentativas_empresa = TentativaQuiz.objects.filter(
        usuario__in=colaboradores_qs
    ).select_related('quiz')
    user_tentativas = {}
    for t in todas_tentativas_empresa:
        user_tentativas.setdefault(t.usuario_id, []).append(t)

    colaboradores_dados = []
    soma_progresso_trilhas = 0
    soma_progresso_checklists = 0

    for colab in colaboradores_qs:
        # Trilhas do cargo do colaborador (ou gerais)
        trilhas_colab = [
            t for t in todas_trilhas 
            if not t.cargos.exists() or (colab.cargo and t.cargos.filter(id=colab.cargo.id).exists())
        ]
        total_aulas = sum(t.total_aulas() for t in trilhas_colab)
        concluidas_set = user_aulas_concluidas.get(colab.id, set())
        
        aulas_colab_ids = {a.id for t in trilhas_colab for m in t.modulos.all() for a in m.aulas.all()}
        aulas_concluidas_count = len(concluidas_set.intersection(aulas_colab_ids))
        progresso_trilhas = int((aulas_concluidas_count / total_aulas) * 100) if total_aulas > 0 else 0
        soma_progresso_trilhas += progresso_trilhas

        # Checklists do cargo do colaborador (ou gerais)
        checklists_colab = [
            c for c in todos_checklists 
            if not c.cargos.exists() or (colab.cargo and c.cargos.filter(id=colab.cargo.id).exists())
        ]
        total_itens = sum(c.total_itens() for c in checklists_colab)
        itens_set = user_itens_concluidos.get(colab.id, set())
        itens_colab_ids = {item.id for c in checklists_colab for item in c.itens.all()}

        itens_concluidos_count = len(itens_set.intersection(itens_colab_ids))
        progresso_checklists = int((itens_concluidos_count / total_itens) * 100) if total_itens > 0 else 0
        soma_progresso_checklists += progresso_checklists

        # Quizzes do colaborador
        tentativas_colab = user_tentativas.get(colab.id, [])
        total_tentativas = len(tentativas_colab)
        total_aprovados = sum(1 for t in tentativas_colab if t.aprovado)
        media_notas = int(sum(t.pontuacao for t in tentativas_colab) / total_tentativas) if total_tentativas > 0 else 0

        colaboradores_dados.append({
            'usuario': colab,
            'progresso_trilhas': progresso_trilhas,
            'aulas_concluidas': aulas_concluidas_count,
            'total_aulas': total_aulas,
            'progresso_checklists': progresso_checklists,
            'itens_concluidos': itens_concluidos_count,
            'total_itens': total_itens,
            'total_tentativas_quiz': total_tentativas,
            'total_quizzes_aprovados': total_aprovados,
            'media_notas_quiz': media_notas,
        })

    # Métricas consolidadas nos Cards do Topo
    total_colaboradores = len(colaboradores_dados)
    media_progresso_geral = int(soma_progresso_trilhas / total_colaboradores) if total_colaboradores > 0 else 0
    media_checklists_geral = int(soma_progresso_checklists / total_colaboradores) if total_colaboradores > 0 else 0

    total_tentativas_global = todas_tentativas_empresa.count()
    total_aprovadas_global = todas_tentativas_empresa.filter(aprovado=True).count()
    taxa_aprovacao_quizzes = int((total_aprovadas_global / total_tentativas_global) * 100) if total_tentativas_global > 0 else 0

    context = {
        'empresa': empresa,
        'colaboradores_dados': colaboradores_dados,
        'total_colaboradores': total_colaboradores,
        'media_progresso_geral': media_progresso_geral,
        'media_checklists_geral': media_checklists_geral,
        'taxa_aprovacao_quizzes': taxa_aprovacao_quizzes,
        'total_tentativas_global': total_tentativas_global,
        'total_trilhas_ativas': len(todas_trilhas),
        'total_checklists_ativos': len(todos_checklists),
        'busca': busca,
    }
    return render(request, 'gestao/dashboard.html', context)

@gestor_required
def colaborador_detalhe_view(request, slug, usuario_id):
    """
    Ficha Individual do Colaborador (US-17).
    Auditoria completa do progresso aula por aula, status dos checklists operacionais
    e histórico de notas/tentativas em quizzes de um colaborador específico.
    """
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
    colaborador = get_object_or_404(CustomUser, id=usuario_id, empresa=empresa)

    # 1. Auditoria de Trilhas e Aulas
    trilhas_query = Trilha.objects.filter(empresa=empresa, ativo=True)
    if colaborador.cargo:
        trilhas_query = trilhas_query.filter(
            Q(cargos=colaborador.cargo) | Q(cargos__isnull=True)
        ).distinct()
    else:
        trilhas_query = trilhas_query.filter(cargos__isnull=True).distinct()

    # Mapeia progressos de aulas do colaborador
    progressos_map = {
        p.aula_id: p
        for p in ProgressoAula.objects.filter(usuario=colaborador).select_related('aula')
    }

    # Mapeia a melhor nota por quiz
    melhor_tentativa_por_quiz = {}
    for tentativa in TentativaQuiz.objects.filter(usuario=colaborador).select_related('quiz'):
        quiz_id = tentativa.quiz_id
        if quiz_id not in melhor_tentativa_por_quiz or tentativa.pontuacao > melhor_tentativa_por_quiz[quiz_id].pontuacao:
            melhor_tentativa_por_quiz[quiz_id] = tentativa

    trilhas_detalhadas = []
    total_aulas_geral = 0
    total_aulas_concluidas = 0

    for trilha in trilhas_query:
        modulos_dados = []
        aulas_trilha_total = 0
        aulas_trilha_concluidas = 0

        for modulo in trilha.modulos.prefetch_related('aulas').all():
            aulas_dados = []
            for aula in modulo.aulas.all():
                aulas_trilha_total += 1
                prog = progressos_map.get(aula.id)
                concluida = prog.concluida if prog else False
                concluida_em = prog.concluida_em if prog else None
                if concluida:
                    aulas_trilha_concluidas += 1

                # Quiz vinculado à aula
                quiz_info = None
                quiz = getattr(aula, 'quiz', None)
                if quiz and quiz.ativo:
                    melhor_tentativa = melhor_tentativa_por_quiz.get(quiz.id)
                    quiz_info = {
                        'quiz': quiz,
                        'melhor_tentativa': melhor_tentativa,
                    }

                aulas_dados.append({
                    'aula': aula,
                    'concluida': concluida,
                    'concluida_em': concluida_em,
                    'quiz_info': quiz_info,
                })

            modulos_dados.append({
                'modulo': modulo,
                'aulas_dados': aulas_dados,
            })

        progresso_trilha = int((aulas_trilha_concluidas / aulas_trilha_total) * 100) if aulas_trilha_total > 0 else 0
        total_aulas_geral += aulas_trilha_total
        total_aulas_concluidas += aulas_trilha_concluidas

        trilhas_detalhadas.append({
            'trilha': trilha,
            'modulos_dados': modulos_dados,
            'total_aulas': aulas_trilha_total,
            'aulas_concluidas': aulas_trilha_concluidas,
            'progresso': progresso_trilha,
        })

    progresso_trilhas_geral = int((total_aulas_concluidas / total_aulas_geral) * 100) if total_aulas_geral > 0 else 0

    # 2. Auditoria de Checklists Operacionais
    checklists_query = Checklist.objects.filter(empresa=empresa, ativo=True)
    if colaborador.cargo:
        checklists_query = checklists_query.filter(
            Q(cargos=colaborador.cargo) | Q(cargos__isnull=True)
        ).distinct()
    else:
        checklists_query = checklists_query.filter(cargos__isnull=True).distinct()

    progressos_checklist_map = {
        p.item_id: p
        for p in ProgressoItemChecklist.objects.filter(usuario=colaborador).select_related('item')
    }

    checklists_detalhados = []
    total_itens_geral = 0
    total_itens_concluidos = 0

    for chk in checklists_query:
        itens_dados = []
        chk_total = 0
        chk_concluidos = 0
        for item in chk.itens.all():
            chk_total += 1
            p_item = progressos_checklist_map.get(item.id)
            concluido = p_item.concluido if p_item else False
            concluido_em = p_item.concluido_em if p_item else None
            if concluido:
                chk_concluidos += 1

            itens_dados.append({
                'item': item,
                'concluido': concluido,
                'concluido_em': concluido_em,
            })

        prog_chk = int((chk_concluidos / chk_total) * 100) if chk_total > 0 else 0
        total_itens_geral += chk_total
        total_itens_concluidos += chk_concluidos

        checklists_detalhados.append({
            'checklist': chk,
            'itens_dados': itens_dados,
            'total_itens': chk_total,
            'itens_concluidos': chk_concluidos,
            'progresso': prog_chk,
        })

    progresso_checklists_geral = int((total_itens_concluidos / total_itens_geral) * 100) if total_itens_geral > 0 else 0

    # 3. Histórico Geral de Quizzes
    tentativas_quizzes = TentativaQuiz.objects.filter(
        usuario=colaborador
    ).select_related('quiz', 'quiz__aula').order_by('-data_tentativa')

    total_tentativas = tentativas_quizzes.count()
    total_aprovados = tentativas_quizzes.filter(aprovado=True).count()
    media_quizzes = int(sum(t.pontuacao for t in tentativas_quizzes) / total_tentativas) if total_tentativas > 0 else 0

    context = {
        'empresa': empresa,
        'colaborador': colaborador,
        'trilhas_detalhadas': trilhas_detalhadas,
        'progresso_trilhas_geral': progresso_trilhas_geral,
        'total_aulas_geral': total_aulas_geral,
        'total_aulas_concluidas': total_aulas_concluidas,
        'checklists_detalhados': checklists_detalhados,
        'progresso_checklists_geral': progresso_checklists_geral,
        'total_itens_geral': total_itens_geral,
        'total_itens_concluidos': total_itens_concluidos,
        'tentativas_quizzes': tentativas_quizzes,
        'total_tentativas_quizzes': total_tentativas,
        'total_quizzes_aprovados': total_aprovados,
        'media_quizzes': media_quizzes,
    }
    return render(request, 'gestao/colaborador_detalhe.html', context)

@gestor_required
def configuracoes_marca_view(request, slug):
    """
    Personalização White-Label da Marca (US-18).
    Permite que o gestor altere a logo e as cores primária/secundária da empresa,
    com aplicação imediata em todas as páginas do portal.
    """
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)

    if request.method == 'POST':
        form = EmpresaIdentidadeVisualForm(request.POST, request.FILES, instance=empresa)
        if form.is_valid():
            form.save()
            messages.success(request, 'Identidade visual da empresa atualizada com sucesso! As alterações já estão ativas.')
            return redirect('gestao:configuracoes', slug=empresa.slug)
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário antes de salvar.')
    else:
        form = EmpresaIdentidadeVisualForm(instance=empresa)

    context = {
        'empresa': empresa,
        'form': form,
    }
    return render(request, 'gestao/configuracoes_marca.html', context)