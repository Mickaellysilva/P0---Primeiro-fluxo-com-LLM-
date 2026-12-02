# SUÍTE DE TESTES UNITÁRIOS (tests/test_unit.py)
# Objetivo: Validar o comportamento de cada módulo da aplicação de forma isolada
# e offline, sem realizar chamadas reais à API do Google Gemini.


# Importação de utilitários padrão do Python para criação de objetos simulados (mocks)
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# Framework principal de testes automatizados
import pytest

# Importação dos erros oficiais do SDK do Google GenAI para simular falhas da API
from google.genai import errors as genai_errors

# Importação das funções, configurações e exceções customizadas do nosso projeto
from src.cli import capture_input
from src.config import AppConfig, load_config
from src.exceptions import (
    ConfigurationError,
    InputValidationError,
    LLMCommunicationError,
    ResponseParsingError,
)
from src.llm_service import generate_script
from src.parser import parse_response
from src.prompt import build_prompt


# 1. TESTES DE INTERFACE DE LINHA DE COMANDO (CLI)
# 
def test_capture_input_rejeita_entrada_vazia(monkeypatch):
    """Verifica se a CLI bloqueia entradas contendo apenas espaços em branco."""
    # O monkeypatch substitui a função nativo input() do Python para simular
    # o usuário digitando apenas espaços e pressionando Enter
    monkeypatch.setattr("builtins.input", lambda _: "    ")
    
    # Garante que a exceção InputValidationError seja disparada com a mensagem esperada
    with pytest.raises(InputValidationError, match="nao pode estar vazio"):
        capture_input()



# 2. TESTES DE CARREGAMENTO E VALIDAÇÃO DE CONFIGURAÇÃO (.env)

def test_load_config_falha_quando_credencial_ausente(monkeypatch):
    """Garante que o sistema falhe rapidamente se LLM_API_KEY não estiver definida."""
    # Impede que o load_dotenv leia o arquivo .env real da máquina durante o teste
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    
    # Remove a variável LLM_API_KEY da memória do ambiente de teste
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    
    # Verifica se ConfigurationError é lançada alertando sobre a credencial ausente
    with pytest.raises(ConfigurationError, match="Credencial ausente"):
        load_config()


def test_load_config_falha_com_parametro_invalido(monkeypatch):
    """Verifica se parâmetros numéricos inválidos (ex: texto) são rejeitados."""
    # Isola o ambiente de teste do arquivo .env físico
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    
    # Define uma chave fictícia válida, mas injeta um texto inválido na temperatura
    monkeypatch.setenv("LLM_API_KEY", "chave-teste-valida")
    monkeypatch.setenv("LLM_TEMPERATURE", "texto-invalido")
    
    # Espera erro de conversão numérica tratado pela exceção ConfigurationError
    with pytest.raises(ConfigurationError, match="devem ser numericos"):
        load_config()


# 3. TESTES DE MONTAGEM DE PROMPT E VALIDAÇÃO DE RESPOSTA (PARSER)

def test_build_prompt_inclui_ideia_do_cliente():
    """Confirma se o texto digitado pelo usuário é incorporado ao prompt final."""
    prompt = build_prompt("Promocao de corte masculino")
    assert "Promocao de corte masculino" in prompt


def test_parse_response_rejeita_resposta_vazia():
    """Garante que respostas em branco retornadas pelo modelo não passem adiante."""
    with pytest.raises(ResponseParsingError, match="conteudo vazio"):
        parse_response("   ")


def test_parse_response_aceita_roteiro_valido():
    """Valida que um roteiro estruturado corretamente é retornado sem alterações indevidas."""
    texto = "GANCHO: Pare agora.\nDESENVOLVIMENTO: Conteudo.\nCTA: Clique no link."
    assert parse_response(texto) == texto


# 4. TESTES SIMULADOS (MOCKS) DE COMUNICAÇÃO COM A API DO GEMINI

# O decorador @patch intercepta a criação do cliente genai.Client em src/llm_service.py,
# impedindo qualquer tentativa real de conexão com a internet.
@patch("src.llm_service.genai.Client")
def test_generate_script_credencial_invalida(mock_client_cls):
    """Simula erro HTTP 401 (Chave inválida) e verifica o tratamento amigável."""
    # Cria um objeto falso para representar o cliente da API
    mock_client = MagicMock()
    
    # Configura o método generate_content para lançar um ClientError 401 ao ser chamado
    mock_client.models.generate_content.side_effect = genai_errors.ClientError(
        code=401, response_json={"error": {"message": "API key not valid"}}
    )
    # Faz a classe mockada retornar a nossa instância falsa configurada acima
    mock_client_cls.return_value = mock_client

    # Cria uma configuração de teste e executa o serviço
    config = AppConfig("chave-invalida", "gemini-3.5-flash-lite", 0.7, 500, 15)
    
    # Verifica se o erro técnico 401 foi traduzido para LLMCommunicationError
    with pytest.raises(LLMCommunicationError, match="Credencial invalida"):
        generate_script("Teste", config)


@patch("src.llm_service.genai.Client")
def test_generate_script_indisponibilidade_servidor(mock_client_cls):
    """Simula erro HTTP 503 (Servidor do Google indisponível) e valida a mensagem."""
    mock_client = MagicMock()
    
    # Simula falha interna no servidor do provedor (erro 503)
    mock_client.models.generate_content.side_effect = genai_errors.ServerError(
        code=503, response_json={"error": {"message": "Service unavailable"}}
    )
    mock_client_cls.return_value = mock_client

    config = AppConfig("chave-teste", "gemini-3.5-flash-lite", 0.7, 500, 15)
    
    # Confirma que o sistema informa a indisponibilidade de forma clara
    with pytest.raises(LLMCommunicationError, match="temporariamente indisponivel"):
        generate_script("Teste", config)


@patch("src.llm_service.genai.Client")
def test_generate_script_timeout(mock_client_cls):
    """Simula estourar o tempo limite de espera (Timeout) da requisição."""
    mock_client = MagicMock()
    
    # Força o lançamento de TimeoutError durante a chamada ao modelo
    mock_client.models.generate_content.side_effect = TimeoutError("Timed out")
    mock_client_cls.return_value = mock_client

    config = AppConfig("chave-teste", "gemini-3.5-flash-lite", 0.7, 500, 10)
    
    # Garante que o timeout seja capturado e convertido em LLMCommunicationError
    with pytest.raises(LLMCommunicationError, match="Tempo limite esgotado"):
        generate_script("Teste", config)


@patch("src.llm_service.genai.Client")
def test_generate_script_sucesso_simulado(mock_client_cls):
    """Simula o fluxo feliz onde a API responde com um roteiro válido."""
    mock_client = MagicMock()
    
    # SimpleNamespace cria um objeto leve com o atributo .text, imitando
    # exatamente a estrutura da resposta real do SDK google-genai
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="GANCHO: Olha isso.\nDESENVOLVIMENTO: Explicacao.\nCTA: Saiba mais."
    )
    mock_client_cls.return_value = mock_client

    config = AppConfig("chave-teste", "gemini-3.5-flash-lite", 0.7, 500, 15)
    
    # Executa a função e valida se o texto simulado foi extraído corretamente
    resultado = generate_script("Teste", config)
    assert "GANCHO:" in resultado