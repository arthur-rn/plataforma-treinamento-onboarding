from django.contrib import admin
from .models import Trilha, Modulo, Aula, ProgressoAula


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