import os
from dataclasses import dataclass
from dotenv import load_dotenv
from src.exceptions import ConfigurationError


DEFAULT_SYSTEM_INSTRUCTION = (
    "Você é um especialista em roteiros curtos para redes sociais (Reels/TikTok) "
    "focado em negócios locais. Transforme ideias informais em roteiros persuasivos "
    "estruturados estritamente em: Gancho, Desenvolvimento e Chamada para Ação (CTA)."
)


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    model: str
    temperature: float
    max_tokens: int
    timeout: int
    system_instruction: str


def load_config() -> AppConfig:
    load_dotenv()

    api_key = os.getenv("LLM_API_KEY", "").strip()
    if not api_key or api_key == "coloque_sua_chave_aqui":
        raise ConfigurationError(
            "Credencial ausente: configure a variavel LLM_API_KEY no arquivo .env."
        )

    model = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
    if not model:
        raise ConfigurationError(
            "Configuracao invalida: a variavel LLM_MODEL nao pode estar vazia."
        )

    system_instruction = os.getenv(
        "LLM_SYSTEM_INSTRUCTION", DEFAULT_SYSTEM_INSTRUCTION
    ).strip()
    if not system_instruction:
        raise ConfigurationError(
            "Configuracao invalida: LLM_SYSTEM_INSTRUCTION nao pode estar vazia."
        )

    try:
        temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        max_tokens = int(os.getenv("LLM_MAX_TOKENS", "500"))
        timeout = int(os.getenv("LLM_TIMEOUT", "15"))
    except ValueError as exc:
        raise ConfigurationError(
            "Configuracao invalida: LLM_TEMPERATURE, LLM_MAX_TOKENS e LLM_TIMEOUT devem ser numericos."
        ) from exc

    if not (0.0 <= temperature <= 2.0) or max_tokens <= 0 or timeout <= 0:
        raise ConfigurationError(
            "Configuracao invalida: verifique os limites de temperatura (0 a 2), tokens (>0) e timeout (>0)."
        )

    return AppConfig(
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        system_instruction=system_instruction,
    )