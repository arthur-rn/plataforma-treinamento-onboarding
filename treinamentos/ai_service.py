import json
import os
from django.conf import settings
from google import genai
from google.genai import types


def gerar_perguntas_quiz_ia(texto_material, qtd_perguntas=3):
    """
    Lê o material da aula (Markdown/POP) e utiliza o Google Gemini 
    para gerar perguntas de múltipla escolha com alternativas e explicações.
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', None) or os.getenv('GEMINI_API_KEY')
    
    if not api_key or api_key == 'coloque_sua_chave_aqui_sem_aspas':
        raise ValueError("Chave GEMINI_API_KEY não configurada no arquivo .env!")

    if not texto_material or len(texto_material.strip()) < 50:
        raise ValueError("O material da aula possui pouco ou nenhum texto para gerar perguntas!")

    prompt = f"""
Você é um especialista em treinamento e desenvolvimento corporativo.
Com base EXCLUSIVAMENTE no procedimento e material de estudo abaixo, crie {qtd_perguntas} perguntas de múltipla escolha para testar se o novo colaborador aprendeu as regras e processos da empresa.

Para cada pergunta:
1. Formule um enunciado claro e prático sobre a rotina de trabalho.
2. Crie exatamente 4 alternativas (opções de resposta).
3. Indique apenas 1 alternativa como correta (correta = true).
4. Escreva uma breve explicação didática justificando por que aquela é a alternativa correta de acordo com o material.

MATERIAL DE ESTUDO:
\"\"\"
{texto_material}
\"\"\"

Responda OBRIGATORIAMENTE em formato JSON puro, seguindo exatamente esta estrutura:
[
  {{
    "enunciado": "Texto da pergunta aqui?",
    "explicacao": "Explicação didática aqui...",
    "opcoes": [
      {{"texto": "Alternativa A", "correta": false}},
      {{"texto": "Alternativa B", "correta": true}},
      {{"texto": "Alternativa C", "correta": false}},
      {{"texto": "Alternativa D", "correta": false}}
    ]
  }}
]
"""

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )

    try:
        dados = json.loads(response.text)
        return dados
    except json.JSONDecodeError as e:
        raise ValueError(f"Erro ao processar a resposta da IA em formato JSON: {e}")