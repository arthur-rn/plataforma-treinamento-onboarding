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

class Checklist(models.Model):
    empresa = models.ForeignKey(
        Empresa, 
        on_delete=models.CASCADE, 
        related_name='checklists', 
        verbose_name='Empresa'
    )
    cargos = models.ManyToManyField(
        Cargo, 
        blank=True, 
        related_name='checklists', 
        verbose_name='Cargos Destinados',
        help_text='Selecione os cargos que devem cumprir este checklist. Se vazio, será exibido para todos os colaboradores da empresa.'
    )
    titulo = models.CharField('Título do Checklist', max_length=150)
    descricao = models.TextField('Descrição / Instruções Gerais', blank=True)
    icone = models.CharField('Ícone / Emoji', max_length=10, default='📋', help_text='Ex: 📋, ✅, ⚙️, 🏥')
    ordem = models.PositiveIntegerField('Ordem de Exibição', default=1)
    ativo = models.BooleanField('Ativo', default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Checklist Operacional'
        verbose_name_plural = 'Checklists Operacionais'
        ordering = ['ordem', 'titulo']

    def __str__(self):
        return f"{self.titulo} ({self.empresa.nome})"

    def total_itens(self):
        """Retorna o número total de tarefas deste checklist."""
        return self.itens.count()

    def progresso_usuario(self, usuario):
        """Calcula a porcentagem (0 a 100) de tarefas concluídas pelo colaborador."""
        total = self.total_itens()
        if total == 0:
            return 0
        concluidos = ProgressoItemChecklist.objects.filter(
            usuario=usuario,
            item__checklist=self,
            concluido=True
        ).count()
        return int((concluidos / total) * 100)


class ItemChecklist(models.Model):
    checklist = models.ForeignKey(
        Checklist, 
        on_delete=models.CASCADE, 
        related_name='itens', 
        verbose_name='Checklist'
    )
    titulo = models.CharField('Tarefa / Procedimento', max_length=255)
    descricao = models.TextField('Instruções / Observações (Opcional)', blank=True)
    ordem = models.PositiveIntegerField('Ordem', default=1)

    class Meta:
        verbose_name = 'Item do Checklist'
        verbose_name_plural = 'Itens do Checklist'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.checklist.titulo} -> {self.titulo}"


class ProgressoItemChecklist(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='progressos_checklists', 
        verbose_name='Colaborador'
    )
    item = models.ForeignKey(
        ItemChecklist, 
        on_delete=models.CASCADE, 
        related_name='progressos', 
        verbose_name='Item'
    )
    concluido = models.BooleanField('Concluído', default=False)
    concluido_em = models.DateTimeField('Concluído em', null=True, blank=True)

    class Meta:
        verbose_name = 'Progresso de Item de Checklist'
        verbose_name_plural = 'Progressos de Itens de Checklist'
        unique_together = ['usuario', 'item']

    def __str__(self):
        status = "Concluído" if self.concluido else "Pendente"
        return f"{self.usuario.email} - {self.item.titulo} ({status})"

class Quiz(models.Model):
    empresa = models.ForeignKey(
        Empresa, 
        on_delete=models.CASCADE, 
        related_name='quizzes', 
        verbose_name='Empresa'
    )
    aula = models.OneToOneField(
        Aula, 
        on_delete=models.CASCADE, 
        related_name='quiz', 
        null=True, 
        blank=True,
        verbose_name='Aula Vinculada (Opcional)',
        help_text='Vincule este quiz a uma aula específica para exibi-lo ao final dela.'
    )
    titulo = models.CharField('Título do Quiz', max_length=150)
    descricao = models.TextField('Instruções do Questionário', blank=True)
    nota_minima_aprovacao = models.PositiveIntegerField(
        'Nota Mínima para Aprovação (%)', 
        default=70, 
        help_text='Porcentagem mínima de acertos necessária (ex: 70%)'
    )
    perguntas_por_tentativa = models.PositiveIntegerField(
        'Qtd de Perguntas por Tentativa',
        default=5,
        help_text='Quantas perguntas serão sorteadas do banco para o colaborador responder a cada tentativa.'
    )
    ativo = models.BooleanField('Ativo', default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Quiz de Fixação'
        verbose_name_plural = 'Quizzes de Fixação'
        ordering = ['titulo']

    def __str__(self):
        return f"{self.titulo} ({self.empresa.nome})"

    def total_perguntas(self):
        return self.perguntas.count()

    def melhor_tentativa_usuario(self, usuario):
        """Retorna a tentativa com maior nota do usuário neste quiz."""
        return self.tentativas.filter(usuario=usuario).order_by('-pontuacao').first()


class Pergunta(models.Model):
    quiz = models.ForeignKey(
        Quiz, 
        on_delete=models.CASCADE, 
        related_name='perguntas', 
        verbose_name='Quiz'
    )
    enunciado = models.TextField('Enunciado da Questão')
    explicacao = models.TextField(
        'Explicação / Feedback da Resposta (Opcional)', 
        blank=True,
        help_text='Texto explicativo exibido após a resposta para reforçar o aprendizado.'
    )
    ordem = models.PositiveIntegerField('Ordem', default=1)

    class Meta:
        verbose_name = 'Pergunta'
        verbose_name_plural = 'Perguntas'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.quiz.titulo} -> Pergunta {self.ordem}"


class Opcao(models.Model):
    pergunta = models.ForeignKey(
        Pergunta, 
        on_delete=models.CASCADE, 
        related_name='opcoes', 
        verbose_name='Pergunta'
    )
    texto = models.CharField('Texto da Alternativa', max_length=255)
    correta = models.BooleanField('Alternativa Correta?', default=False)
    ordem = models.PositiveIntegerField('Ordem', default=1)

    class Meta:
        verbose_name = 'Opção de Resposta'
        verbose_name_plural = 'Opções de Resposta'
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.texto} {'(Correta)' if self.correta else ''}"


class TentativaQuiz(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='tentativas_quiz', 
        verbose_name='Colaborador'
    )
    quiz = models.ForeignKey(
        Quiz, 
        on_delete=models.CASCADE, 
        related_name='tentativas', 
        verbose_name='Quiz'
    )
    pontuacao = models.PositiveIntegerField('Pontuação Obtida (%)')
    aprovado = models.BooleanField('Aprovado?')
    data_tentativa = models.DateTimeField('Data da Tentativa', auto_now_add=True)

    class Meta:
        verbose_name = 'Tentativa de Quiz'
        verbose_name_plural = 'Tentativas de Quizzes'
        ordering = ['-data_tentativa']

    def __str__(self):
        status = "Aprovado" if self.aprovado else "Reprovado"
        return f"{self.usuario.email} - {self.quiz.titulo}: {self.pontuacao}% ({status})"