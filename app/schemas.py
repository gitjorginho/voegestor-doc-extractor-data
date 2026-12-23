from pydantic import BaseModel, Field
from typing import Literal, Optional

class FornecedorSchema(BaseModel):
    nome: str = Field(description="Nome fantasia ou razão social do fornecedor/cliente")
    cnpj: Optional[str] = Field(None, description="CNPJ ou CPF formatado, se houver no documento")

class LancamentoFinanceiro(BaseModel):
    tipo_lancamento: Literal["despesa", "receita"] = Field(
        description="Define se é uma conta a pagar (despesa) ou valor recebido (receita)"
    )
    nome: str = Field(description="Título curto e claro do lançamento (ex: Conta de Energia - Dez/2026)")
    categoria_sugerida: str = Field(description="Categoria financeira mais adequada para o lançamento")
    fornecedor: FornecedorSchema
    metodo_pagamento: Literal["boleto", "pix", "cartao_credito", "cartao_debito", "transferencia", "dinheiro"] = Field(
        description="Forma de pagamento identificada no documento"
    )
    valor: float = Field(description="Valor total numérico usando ponto como separador decimal (ex: 245.90)")
    data_vencimento: str = Field(description="Data de vencimento ou pagamento no formato AAAA-MM-DD")
    observacoes: Optional[str] = Field(
        None, description="Linha digitável do boleto, chave Pix, número da NF ou detalhes relevantes"
    )
