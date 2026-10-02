from django.urls import path
from . import views

app_name = 'treinamentos'

urlpatterns = [
    path('<slug:slug>/trilhas/<int:trilha_id>/', views.iniciar_trilha_view, name='iniciar_trilha'),
    path('<slug:slug>/trilhas/<int:trilha_id>/aulas/<int:aula_id>/', views.aula_detalhe_view, name='aula_detalhe'),
    path('<slug:slug>/trilhas/<int:trilha_id>/aulas/<int:aula_id>/concluir/', views.concluir_aula_view, name='concluir_aula'),
]