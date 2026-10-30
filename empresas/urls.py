from django.urls import path
from . import views

app_name = 'gestao'

urlpatterns = [
    # Dashboard Gerencial de Métricas (US-16)
    path('<slug:slug>/gestao/', views.dashboard_gestao_view, name='dashboard'),
    
    # Ficha Individual e Auditoria do Colaborador (US-17)
    path('<slug:slug>/gestao/colaboradores/<int:usuario_id>/', views.colaborador_detalhe_view, name='colaborador_detalhe'),

    # White-Label (US-18)
    path('<slug:slug>/gestao/configuracoes/', views.configuracoes_marca_view, name='configuracoes'),
]