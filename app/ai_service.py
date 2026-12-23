import os
from google import genai
from google.genai import types
from app.schemas import LancamentoFinanceiro

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extrair_dados_documento(
    arquivo_bytes: bytes,
    mime_type: str,
    legenda_usuario: str = "",
    categorias_existentes: list[str] = None
) -> LancamentoFinanceiro:
    
    lista_categorias = ", ".join(categorias_existentes) if categorias_existentes else "Geral, Utilidades, Manutenção, Serviços, Impostos"
    
    prompt = f"""
    Analise este documento financeiro (foto ou PDF de boleto, nota fiscal ou comprovante).
    Extraia os dados para cadastrar um lançamento financeiro no sistema.
    
    Regras importantes:
    1. Se o usuário enviou uma legenda no WhatsApp, considere a intenção dele: "{legenda_usuario}".
    2. Para 'categoria_sugerida', dê preferência a uma destas categorias já cadastradas no sistema: [{lista_categorias}]. Se nenhuma servir, sugira uma nova.
    3. Caso não encontre a data de vencimento explícita, use a data de emissão ou pagamento do comprovante no formato AAAA-MM-DD.
    4. Em 'observacoes', inclua códigos de barras, linha digitável ou informações úteis para conferência.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            types.Part.from_bytes(data=arquivo_bytes, mime_type=mime_type),
            prompt
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=LancamentoFinanceiro,
            temperature=0.1,
        ),
    )

    # Retorna já validado como objeto Pydantic
    return LancamentoFinanceiro.model_validate_json(response.text)
