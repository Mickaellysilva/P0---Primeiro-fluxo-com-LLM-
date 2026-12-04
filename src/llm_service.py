from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from src.config import AppConfig
from src.exceptions import LLMCommunicationError
from src.prompt import SYSTEM_INSTRUCTION

MODELOS_FALLBACK = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-1.5-flash"
]

def generate_script(prompt: str, config: AppConfig) -> str:
    # Garante que o modelo configurado no .env seja o primeiro da lista, seguido pelos backups
    modelos_para_tentar = [config.model] + [m for m in MODELOS_FALLBACK if m != config.model]
    
    ultimo_exc = None

    for modelo_atual in modelos_para_tentar:
        try:
            client = genai.Client(
                api_key=config.api_key,
                http_options={"timeout": config.timeout * 1000},
            )
            response = client.models.generate_content(
                model=modelo_atual,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=config.temperature,
                    max_output_tokens=config.max_tokens,
                ),
            )
            return response.text or ""
            
        except genai_errors.ClientError as exc:
            # Erros críticos de credencial ou limite não devem tentar outro modelo
            if exc.code in (401, 403):
                raise LLMCommunicationError(
                    "Credencial invalida ou sem permissao: verifique sua chave LLM_API_KEY."
                ) from exc
            if exc.code == 429:
                raise LLMCommunicationError(
                    "Limite de requisicoes atingido no provedor. Aguarde alguns instantes e tente novamente."
                ) from exc
            if exc.code == 404:
                ultimo_exc = exc
                continue
            raise LLMCommunicationError(
                f"Falha na solicitacao ao provedor (codigo {exc.code}). Verifique os parametros enviados."
            ) from exc
            
        except (genai_errors.ServerError, TimeoutError, Exception) as exc:
            # Guarda o erro e tenta o próximo modelo da lista
            ultimo_exc = exc
            continue

    # Se todos os modelos falharam, traduz o último erro para manter o padrão dos testes
    if isinstance(ultimo_exc, TimeoutError):
        raise LLMCommunicationError(
            f"Tempo limite esgotado ({config.timeout}s) aguardando resposta do LLM."
        ) from ultimo_exc
    if isinstance(ultimo_exc, genai_errors.ServerError):
        raise LLMCommunicationError(
            "Servico temporariamente indisponivel no provedor do LLM (erro interno ou alta demanda)."
        ) from ultimo_exc
    if isinstance(ultimo_exc, genai_errors.ClientError) and ultimo_exc.code == 404:
        raise LLMCommunicationError(
            f"Modelo '{config.model}' nao encontrado ou indisponivel para esta conta."
        ) from ultimo_exc

    raise LLMCommunicationError(
        "Falha de comunicacao com o servico de LLM. Verifique sua conexao com a internet."
    ) from ultimo_exc