from django.contrib import admin
from .models import (
    Trilha, Modulo, Aula, ProgressoAula,
    Checklist, ItemChecklist, ProgressoItemChecklist,
    Quiz, Pergunta, Opcao, TentativaQuiz
)
from django.contrib import messages
from .ai_service import gerar_perguntas_quiz_ia


class ModuloInline(admin.TabularInline):
    model = Modulo
    extra = 1
    fields = ('ordem', 'titulo', 'descricao')


class AulaInline(admin.StackedInline):
    model = Aula
    extra = 1
    fields = ('ordem', 'titulo', 'tipo', 'duracao_minutos', 'video_url', 'arquivo_pdf', 'conteudo_texto')


@admin.register(Trilha)
class TrilhaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'empresa', 'ordem', 'ativo', 'total_aulas_display', 'criado_em')
    list_filter = ('empresa', 'ativo')
    search_fields = ('titulo', 'descricao', 'empresa__nome')
    filter_horizontal = ('cargos',)  # Caixa seletora dupla para vincular cargos à trilha
    inlines = [ModuloInline]

    @admin.display(description='Total de Aulas')
    def total_aulas_display(self, obj):
        return obj.total_aulas()


@admin.register(Modulo)
class ModuloAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'trilha', 'ordem')
    list_filter = ('trilha__empresa', 'trilha')
    search_fields = ('titulo', 'trilha__titulo')
    inlines = [AulaInline]


@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'modulo', 'tipo', 'duracao_minutos', 'ordem')
    list_filter = ('tipo', 'modulo__trilha__empresa', 'modulo__trilha')
    search_fields = ('titulo', 'conteudo_texto', 'modulo__titulo')


@admin.register(ProgressoAula)
class ProgressoAulaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'aula', 'concluida', 'concluida_em')
    list_filter = ('concluida', 'aula__modulo__trilha__empresa')
    search_fields = ('usuario__email', 'usuario__first_name', 'aula__titulo')

class ItemChecklistInline(admin.TabularInline):
    model = ItemChecklist
    extra = 2
    fields = ('ordem', 'titulo', 'descricao')


@admin.register(Checklist)
class ChecklistAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'empresa', 'ordem', 'ativo', 'total_itens_display', 'criado_em')
    list_filter = ('empresa', 'ativo')
    search_fields = ('titulo', 'descricao', 'empresa__nome')
    filter_horizontal = ('cargos',)
    inlines = [ItemChecklistInline]

    @admin.display(description='Total de Itens')
    def total_itens_display(self, obj):
        return obj.total_itens()


@admin.register(ProgressoItemChecklist)
class ProgressoItemChecklistAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'item', 'concluido', 'concluido_em')
    list_filter = ('concluido', 'item__checklist__empresa')
    search_fields = ('usuario__email', 'item__titulo')

class OpcaoInline(admin.TabularInline):
    model = Opcao
    extra = 4  # Já abre com 4 linhas prontas para colocar as alternativas (A, B, C, D)
    fields = ('ordem', 'texto', 'correta')

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'empresa', 'aula', 'nota_minima_aprovacao', 'total_perguntas_display', 'ativo')
    list_filter = ('empresa', 'ativo')
    search_fields = ('titulo', 'descricao', 'empresa__nome')
    actions = ['gerar_perguntas_com_ia'] # <-- Registra a ação aqui

    @admin.display(description='Total de Perguntas')
    def total_perguntas_display(self, obj):
        return obj.total_perguntas()

    @admin.action(description="🤖 Gerar perguntas com IA (a partir do texto da aula vinculada)")
    def gerar_perguntas_com_ia(self, request, queryset):
        for quiz in queryset:
            if not quiz.aula or not quiz.aula.conteudo_texto:
                self.message_user(
                    request, 
                    f"Aviso: O quiz '{quiz.titulo}' não possui uma aula vinculada com conteúdo em texto!", 
                    level=messages.WARNING
                )
                continue

            try:
                # 1. Chama o serviço do Gemini
                perguntas_geradas = gerar_perguntas_quiz_ia(quiz.aula.conteudo_texto, qtd_perguntas=10)

                # 2. Ordem inicial baseada nas perguntas que já existem
                ordem_atual = quiz.perguntas.count() + 1

                # 3. Salva no banco de dados
                for item in perguntas_geradas:
                    pergunta_obj = Pergunta.objects.create(
                        quiz=quiz,
                        enunciado=item['enunciado'],
                        explicacao=item.get('explicacao', ''),
                        ordem=ordem_atual
                    )
                    ordem_atual += 1

                    for idx, op in enumerate(item['opcoes'], start=1):
                        Opcao.objects.create(
                            pergunta=pergunta_obj,
                            texto=op['texto'],
                            correta=op['correta'],
                            ordem=idx
                        )

                self.message_user(
                    request, 
                    f"🎉 Sucesso! {len(perguntas_geradas)} perguntas geradas com IA para o quiz '{quiz.titulo}'!", 
                    level=messages.SUCCESS
                )

            except Exception as e:
                self.message_user(
                    request, 
                    f"Erro ao gerar perguntas para '{quiz.titulo}': {e}", 
                    level=messages.ERROR
                )

@admin.register(Pergunta)
class PerguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado_curto', 'quiz', 'ordem')
    list_filter = ('quiz__empresa', 'quiz')
    search_fields = ('enunciado', 'quiz__titulo')
    inlines = [OpcaoInline]
    @admin.display(description='Enunciado')
    def enunciado_curto(self, obj):
        return obj.enunciado[:60] + ('...' if len(obj.enunciado) > 60 else '')
@admin.register(TentativaQuiz)
class TentativaQuizAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'quiz', 'pontuacao', 'aprovado', 'data_tentativa')
    list_filter = ('aprovado', 'quiz__empresa', 'quiz')
    search_fields = ('usuario__email', 'quiz__titulo')