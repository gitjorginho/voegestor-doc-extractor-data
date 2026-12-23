import os
import httpx
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from dotenv import load_dotenv
from app.ai_service import extrair_dados_documento
from app.schemas import LancamentoFinanceiro

load_dotenv()

app = FastAPI(title="VoeGestor AI Finance Extractor")

# 1. Rota para testar facilmente via Swagger (/docs)
@app.post("/extrair-teste", response_model=LancamentoFinanceiro)
async def testar_extracao(
    arquivo: UploadFile = File(...),
    legenda: str = Form(default="")
):
    if arquivo.content_type not in ["application/pdf", "image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Formato não suportado. Envie PDF, JPG, PNG ou WEBP.")

    conteudo = await arquivo.read()
    
    # Exemplo de categorias que podem vir do seu banco Laravel
    categorias_sistema = ["Energia Elétrica", "Água e Saneamento", "Internet e Telefonia", "Peças e Manutenção", "Fornecedores"]
    
    resultado = extrair_dados_documento(
        arquivo_bytes=conteudo,
        mime_type=arquivo.content_type,
        legenda_usuario=legenda,
        categorias_existentes=categorias_sistema
    )
    return resultado

# 2. Função em segundo plano para processar o WhatsApp sem travar o webhook
async def processar_mensagem_whatsapp(url_midia: str, mime_type: str, legenda: str, telefone_remetente: str):
    async with httpx.AsyncClient() as client:
        # Baixa o arquivo enviado no WhatsApp
        resp_midia = await client.get(url_midia)
        arquivo_bytes = resp_midia.content

        # Extrai os dados com a IA
        dados_extraidos = extrair_dados_documento(
            arquivo_bytes=arquivo_bytes,
            mime_type=mime_type,
            legenda_usuario=legenda
        )

        # Envia o JSON + arquivo original para a API do Laravel cadastrar no VoeGestor
        laravel_url = os.getenv("LARAVEL_API_URL", "http://localhost:8000/api/lancamentos/ia")
        await client.post(
            laravel_url,
            data={"dados_json": dados_extraidos.model_dump_json(), "telefone": telefone_remetente},
            files={"anexo": ("comprovante", arquivo_bytes, mime_type)}
        )

# 3. Rota de Webhook que a API do WhatsApp vai chamar
@app.post("/webhook/whatsapp")
async def receber_webhook_whatsapp(payload: dict, background_tasks: BackgroundTasks):
    # Exemplo genérico de payload (adaptável para Evolution API, Z-API ou Meta Cloud API)
    telefone = payload.get("sender")
    url_midia = payload.get("media_url")
    mime_type = payload.get("mime_type")
    legenda = payload.get("caption", "")

    # Validação de segurança (Whitelist de números autorizados)
    numeros_autorizados = os.getenv("ALLOWED_PHONES", "").split(",")
    if telefone not in numeros_autorizados:
        return {"status": "ignorado", "motivo": "Número não autorizado"}

    if url_midia and mime_type:
        background_tasks.add_task(processar_mensagem_whatsapp, url_midia, mime_type, legenda, telefone)

    return {"status": "processando"}
