from django.db import models
from django.conf import settings
from empresas.models import Empresa
from usuarios.models import Cargo
import re
import markdown


class Trilha(models.Model):
    empresa = models.ForeignKey(
        Empresa, 
        on_delete=models.CASCADE, 
        related_name='trilhas', 
        verbose_name='Empresa'
    )
    cargos = models.ManyToManyField(
        Cargo, 
        blank=True, 
        related_name='trilhas', 
        verbose_name='Cargos Destinados',
        help_text='Selecione os cargos que devem fazer este treinamento. Se vazio, será exibido para todos os cargos da empresa.'
    )
    titulo = models.CharField('Título da Trilha', max_length=150)
    descricao = models.TextField('Descrição / Objetivo do Treinamento', blank=True)
    icone = models.CharField(
        'Ícone / Emoji', 
        max_length=10, 
        default='📚', 
        help_text='Ex: 📚, 🦷, 📋, 💻'
    )
    ordem = models.PositiveIntegerField('Ordem de Exibição', default=1)
    ativo = models.BooleanField('Ativa', default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Trilha de Treinamento'
        verbose_name_plural = 'Trilhas de Treinamento'
        ordering = ['ordem', 'titulo']

    def __str__(self):
        return f"{self.titulo} ({self.empresa.nome})"

    def total_aulas(self):
        """Retorna o número total de aulas em todos os módulos desta trilha."""
        return Aula.objects.filter(modulo__trilha=self).count()

    def progresso_usuario(self, usuario):
        """Retorna a porcentagem de conclusão (0 a 100) para um usuário específico."""
        total = self.total_aulas()
        if total == 0:
            return 0
        concluidas = ProgressoAula.objects.filter(
            usuario=usuario,
            aula__modulo__trilha=self,
            concluida=True
        ).count()
        return int((concluidas / total) * 100)


class Modulo(models.Model):
    trilha = models.ForeignKey(
        Trilha, 
        on_delete=models.CASCADE, 
        related_name='modulos', 
        verbose_name='Trilha'
    )

    titulo = models.CharField('Título do Módulo', max_length=150)
    descricao = models.TextField('Descrição do Módulo', blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=1)

    class Meta:
        verbose_name = 'Módulo'
        verbose_name_plural = 'Módulos'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.trilha.titulo} -> {self.titulo}"


class Aula(models.Model):
    class TipoConteudo(models.TextChoices):
        VIDEO = 'VIDEO', 'Vídeo (YouTubes)'
        TEXTO = 'TEXTO', 'Texto / Procedimento (POP)'
        PDF = 'PDF', 'Documento PDF (Manual)'

    modulo = models.ForeignKey(
        Modulo, 
        on_delete=models.CASCADE, 
        related_name='aulas', 
        verbose_name='Módulo'
    )

    titulo = models.CharField('Título da Aula', max_length=150)
    tipo = models.CharField(
        'Tipo de Conteúdo', 
        max_length=10, 
        choices=TipoConteudo.choices, 
        default=TipoConteudo.VIDEO
    )
    
    # Conteúdos multimídia
    conteudo_texto = models.TextField(
        'Texto / Procedimento Operacional Padrão (POP)', 
        blank=True,
        help_text='Orientações passo a passo, normas de biossegurança ou manuais.'
    )

    video_url = models.URLField(
        'URL do Vídeo (YouTube)', 
        blank=True,
        help_text='Ex: https://www.youtube.com/watch?v=...'
    )

    arquivo_pdf = models.FileField(
        'Arquivo PDF (Opcional)', 
        upload_to='treinamentos/pdfs/', 
        blank=True, 
        null=True,
        help_text='Faça upload de manuais de equipamentos, POPs em PDF ou cartilhas.'
    )

    duracao_minutos = models.PositiveIntegerField('Duração Estimada (minutos)', default=5)
    ordem = models.PositiveIntegerField('Ordem', default=1)

    class Meta:
        verbose_name = 'Aula'
        verbose_name_plural = 'Aulas'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.modulo.titulo} - Aula {self.ordem}: {self.titulo}"

    def get_video_embed_url(self):
        # Converte links do YouTube em URLs para carregar no <iframe> sem quebrar.
        if not self.video_url:
            return ""

        url = self.video_url.strip()

        # YouTube normal (watch?v=ID)
        youtube_match = re.search(r'(?:v=|\/)([0-9A-Za-z_-]{11}).*', url)
        if youtube_match:
            return f"https://www.youtube.com/embed/{youtube_match.group(1)}"

        return url

    def conteudo_html(self):
        """Converte o texto em Markdown para HTML formatado."""
        if not self.conteudo_texto:
            return ""
        
        return markdown.markdown(
            self.conteudo_texto,
            extensions=['extra', 'nl2br', 'sane_lists']
        )


class ProgressoAula(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='progressos', 
        verbose_name='Colaborador'
    )

    aula = models.ForeignKey(
        Aula, 
        on_delete=models.CASCADE, 
        related_name='progressos', 
        verbose_name='Aula'
    )

    concluida = models.BooleanField('Concluída', default=False)
    concluida_em = models.DateTimeField('Concluída em', null=True, blank=True)

    class Meta:
        verbose_name = 'Progresso de Aula'
        verbose_name_plural = 'Progressos de Aulas'
        unique_together = ['usuario', 'aula']  # Um usuário só tem um registro por aula

    def __str__(self):
        status = "Concluída" if self.concluida else "Pendente"
        return f"{self.usuario.email} - {self.aula.titulo} ({status})"