# tests/test_integration.py
import os
import pytest
from src.config import load_config
from src.llm_service import generate_script
from src.exceptions import LLMCommunicationError

def test_integration_gemini_real_call():
    """
    Teste de integração real com a API do Google Gemini.
    Só executa se houver uma chave de API válida configurada no ambiente.
    """
    # Tenta carregar a configuração
    try:
        config = load_config()
    except Exception:
        pytest.skip("Configuração ou chave de API ausente. Ignorando teste de integração.")

    # Se a chave for o padrão de exemplo, pula o teste
    if not config.api_key or config.api_key == "coloque_sua_chave_aqui":
        pytest.skip("Chave de API real não configurada no .env. Ignorando teste de integração.")

    ideia_teste = "Promocao relampago de açaí na sexta-feira por 10 reais"

    try:
        resultado = generate_script(ideia_teste, config)
        
        # Validações básicas da resposta real
        assert resultado is not None
        assert isinstance(resultado, str)
        assert len(resultado.strip()) > 0
        
        # Opcional: imprimir no console ao rodar com -s para conferência manual
        print("\n RESPOSTA REAL DA API")
        print(resultado)

    except LLMCommunicationError as e:
        pytest.fail(f"A chamada real à API falhou devido a um erro de comunicação: {e}")