from django.urls import path
from . import views

app_name = 'treinamentos'

urlpatterns = [
     # Rotas de Trilhas e Aulas
    path('<slug:slug>/trilhas/<int:trilha_id>/', views.iniciar_trilha_view, name='iniciar_trilha'),
    path('<slug:slug>/trilhas/<int:trilha_id>/aulas/<int:aula_id>/', views.aula_detalhe_view, name='aula_detalhe'),
    path('<slug:slug>/trilhas/<int:trilha_id>/aulas/<int:aula_id>/concluir/', views.concluir_aula_view, name='concluir_aula'),
    
    # Rotas de Checklists:
    path('<slug:slug>/checklists/<int:checklist_id>/', views.checklist_detalhe_view, name='checklist_detalhe'),
    path('<slug:slug>/checklists/<int:checklist_id>/item/<int:item_id>/alternar/', views.alternar_item_checklist_view, name='alternar_item_checklist'),

        # Rota para responder o Quiz
    path('<slug:slug>/trilhas/<int:trilha_id>/aulas/<int:aula_id>/quiz/<int:quiz_id>/responder/', views.responder_quiz_view, name='responder_quiz'),
]