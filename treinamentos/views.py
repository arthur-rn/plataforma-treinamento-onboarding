from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import random
from empresas.models import Empresa
from .models import Trilha, Modulo, Aula, ProgressoAula, Checklist, ItemChecklist, ProgressoItemChecklist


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

    # --- LÓGICA DO QUIZ COM BANCO DE QUESTÕES E SORTEIO ALEATÓRIO ---
    quiz = getattr(aula_atual, 'quiz', None)
    perguntas_sorteadas = []
    melhor_tentativa = None

    if quiz and quiz.ativo and quiz.perguntas.exists():
        melhor_tentativa = quiz.melhor_tentativa_usuario(request.user)
        
        # Sorteia aleatoriamente do banco de questões (ex: 5 dentre as 10/15 existentes)
        todas_perguntas = list(quiz.perguntas.prefetch_related('opcoes').all())
        qtd_sortear = min(quiz.perguntas_por_tentativa, len(todas_perguntas))
        perguntas_sorteadas = random.sample(todas_perguntas, qtd_sortear)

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
        'quiz': quiz,
        'perguntas_sorteadas': perguntas_sorteadas,
        'melhor_tentativa': melhor_tentativa,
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

@login_required
def checklist_detalhe_view(request, slug, checklist_id):
    """Exibe todos os itens do checklist para o colaborador marcar."""
    empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
    checklist = get_object_or_404(Checklist, id=checklist_id, empresa=empresa, ativo=True)
    # Busca todos os itens ordenados
    itens = checklist.itens.all()
    # Busca quais itens o aluno já concluiu
    itens_concluidos_ids = set(
        ProgressoItemChecklist.objects.filter(
            usuario=request.user,
            item__checklist=checklist,
            concluido=True
        ).values_list('item_id', flat=True)
    )
    total_itens = itens.count()
    total_concluidos = len(itens_concluidos_ids)
    progresso_porcentagem = int((total_concluidos / total_itens * 100)) if total_itens > 0 else 0
    context = {
        'empresa': empresa,
        'checklist': checklist,
        'itens': itens,
        'itens_concluidos_ids': itens_concluidos_ids,
        'total_itens': total_itens,
        'total_concluidos': total_concluidos,
        'progresso_porcentagem': progresso_porcentagem,
    }
    return render(request, 'treinamentos/checklist.html', context)

@login_required
def alternar_item_checklist_view(request, slug, checklist_id, item_id):
    """Marca ou desmarca um item do checklist."""
    if request.method == 'POST':
        empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
        checklist = get_object_or_404(Checklist, id=checklist_id, empresa=empresa, ativo=True)
        item = get_object_or_404(ItemChecklist, id=item_id, checklist=checklist)
        progresso, created = ProgressoItemChecklist.objects.get_or_create(
            usuario=request.user,
            item=item
        )
        progresso.concluido = not progresso.concluido
        progresso.concluido_em = timezone.now() if progresso.concluido else None
        progresso.save()
    return redirect('treinamentos:checklist_detalhe', slug=slug, checklist_id=checklist_id)

@login_required
def responder_quiz_view(request, slug, trilha_id, aula_id, quiz_id):
    """Processa as respostas do quiz, calcula a nota e valida aprovação."""
    if request.method == 'POST':
        empresa = get_object_or_404(Empresa, slug=slug, ativo=True)
        trilha = get_object_or_404(Trilha, id=trilha_id, empresa=empresa, ativo=True)
        aula = get_object_or_404(Aula, id=aula_id, modulo__trilha=trilha)
        quiz = get_object_or_404(Quiz, id=quiz_id, aula=aula, ativo=True)

        acertos = 0
        total_respondidas = 0

        # Para cada pergunta submetida no formulário
        for key, valor in request.POST.items():
            if key.startswith('pergunta_'):
                try:
                    pergunta_id = int(key.replace('pergunta_', ''))
                    opcao_id = int(valor)
                    opcao = Opcao.objects.get(id=opcao_id, pergunta_id=pergunta_id)
                    total_respondidas += 1
                    if opcao.correta:
                        acertos += 1
                except (ValueError, Opcao.DoesNotExist):
                    continue

        if total_respondidas == 0:
            messages.warning(request, 'Por favor, assinale as respostas do teste antes de enviar!')
            return redirect('treinamentos:aula_detalhe', slug=slug, trilha_id=trilha_id, aula_id=aula_id)

        pontuacao = int((acertos / total_respondidas) * 100)
        aprovado = pontuacao >= quiz.nota_minima_aprovacao

        # Salva o histórico da tentativa do colaborador
        TentativaQuiz.objects.create(
            usuario=request.user,
            quiz=quiz,
            pontuacao=pontuacao,
            aprovado=aprovado
        )

        if aprovado:
            # Se foi aprovado, já marca automaticamente a aula como concluída!
            progresso, _ = ProgressoAula.objects.get_or_create(usuario=request.user, aula=aula)
            progresso.concluida = True
            progresso.concluida_em = timezone.now()
            progresso.save()
            messages.success(
                request, 
                f"🎉 Parabéns! Você acertou {acertos} de {total_respondidas} ({pontuacao}%) e foi APROVADO no teste da aula!"
            )
        else:
            messages.error(
                request, 
                f"Você obteve {pontuacao}% ({acertos}/{total_respondidas} acertos). A nota mínima para aprovação é {quiz.nota_minima_aprovacao}%. Revise o material da aula e tente novamente!"
            )

    return redirect('treinamentos:aula_detalhe', slug=slug, trilha_id=trilha_id, aula_id=aula_id)