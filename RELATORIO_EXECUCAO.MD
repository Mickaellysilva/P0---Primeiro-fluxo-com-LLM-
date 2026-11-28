# Relatório de Execução — P0: Primeiro Fluxo com LLM

## 1. Evolução por Nível

* **Nível Básico:** Implementação do fluxo mínimo funcional em linha de comando (CLI) capaz de receber uma ideia textual do usuário, montar um prompt estruturado, enviar a solicitação à API do Google Gemini e exibir o roteiro dividido em Gancho, Desenvolvimento e Chamada para Ação (CTA).
* **Nível Intermediário:** Refatoração arquitetural em módulos com responsabilidades isoladas (`cli`, `prompt`, `llm_service`, `parser`, `exceptions`), inclusão de validação de entrada vazia, verificação de integridade da resposta retornada pelo modelo e tratamento de exceções customizadas com mensagens claras ao usuário.
* **Nível Avançado:** Desacoplamento completo de parâmetros de geração via `.env` (`temperature`, `max_tokens`, `timeout`, `model` e `system_instruction` em `config.py`), implementação de logs técnicos seguros sem exposição de credenciais (`logger.py`), criação de suíte de testes unitários offline com mocks (`test_unit.py`) e teste de integração real (`test_integration.py`), além da validação de reprodutibilidade em ambiente virtual limpo.

---

## 2. Decisões Principais

1. **Imutabilidade e validação antecipada de configurações (`dataclass(frozen=True)`)**
   * **Decisão tomada:** Centralizar o carregamento e a validação do arquivo `.env` na estrutura imutável `AppConfig` em `src/config.py` logo no início da execução.
   * **Alternativa considerada:** Ler `os.getenv()` diretamente dentro do serviço de comunicação (`llm_service.py`) no momento da chamada à API.
   * **Justificativa:** Aplicar o princípio *fail-fast* garante que erros de configuração (como chave ausente ou parâmetros fora do intervalo) sejam detectados imediatamente antes de qualquer processamento, além de impedir alterações acidentais nos parâmetros em tempo de execução.

2. **Hierarquia de exceções customizadas por camada**
   * **Decisão tomada:** Definir exceções específicas (`ConfigurationError`, `InputValidationError`, `LLMCommunicationError`, `ResponseParsingError`) em `src/exceptions.py`.
   * **Alternativa considerada:** Permitir que exceções genéricas do Python ou do SDK (`ClientError`, `ServerError`, `ValueError`) fossem exibidas diretamente no terminal.
   * **Justificativa:** Traduz falhas técnicas de rede, autenticação (HTTP 401) ou indisponibilidade (HTTP 503) em mensagens compreensíveis para o usuário final, evitando a exposição de *stack traces* ou informações sensíveis da chave de API.

3. **Separação entre testes unitários simulados e teste de integração real**
   * **Decisão tomada:** Criar `tests/test_unit.py` utilizando `unittest.mock` e `monkeypatch` para simular o cliente da API, mantendo `tests/test_integration.py` isolado para chamadas reais.
   * **Alternativa considerada:** Realizar apenas testes manuais ou automatizados batendo diretamente na API real do Gemini.
   * **Justificativa:** Permite testar cenários críticos de falha (como *timeout*, erro 401 e erro 503) de forma determinística, instantânea e sem consumir cota da API, garantindo que qualquer pessoa consiga rodar `pytest` mesmo sem uma chave ativa.

---

## 3. Testes e Resultados

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| :--- | :--- | :--- | :--- |
| `test_capture_input_rejeita_entrada_vazia` | Entrada no terminal contendo apenas espaços (`"    "`) | Lançar `InputValidationError` informando que o texto não pode estar vazio | Passou (`InputValidationError` lançada conforme esperado) |
| `test_load_config_falha_quando_credencial_ausente` | Variável `LLM_API_KEY` ausente no ambiente | Lançar `ConfigurationError` alertando sobre credencial ausente | Passou (`ConfigurationError` lançada conforme esperado) |
| `test_load_config_falha_com_parametro_invalido` | `LLM_TEMPERATURE="texto-invalido"` no ambiente | Lançar `ConfigurationError` exigindo valores numéricos | Passou (`ConfigurationError` lançada conforme esperado) |
| `test_generate_script_credencial_invalida` | Simulação de erro HTTP 401 (`ClientError`) no cliente GenAI | Lançar `LLMCommunicationError` com aviso de credencial inválida | Passou (Erro tratado sem expor a chave) |
| `test_generate_script_indisponibilidade_servidor` | Simulação de erro HTTP 503 (`ServerError`) na API | Lançar `LLMCommunicationError` informando indisponibilidade temporária | Passou (`LLMCommunicationError` lançada conforme esperado) |
| `test_generate_script_timeout` | Simulação de `TimeoutError` durante a requisição ao modelo | Lançar `LLMCommunicationError` informando tempo limite esgotado | Passou (`LLMCommunicationError` lançada conforme esperado) |
| `test_generate_script_sucesso_simulado` | Simulação de resposta válida contendo Gancho, Desenvolvimento e CTA | Retornar string formatada com os blocos estruturados | Passou (Roteiro retornado e validado com sucesso) |
| `test_integration_gemini_real_call` | Ideia real: *"Promocao relampago de acai na sexta-feira por 10 reais"* com chave válida no `.env` | Receber roteiro estruturado real da API do Google Gemini | Passou (`1 passed in 3.66s` com roteiro válido gerado) |

---

## 4. Falhas e Limitações

* **O que aconteceu:** Durante a evolução para o Nível Avançado, ao adicionar o parâmetro opcional `system_instruction` na `dataclass` `AppConfig` para permitir customização via `.env`, a assinatura do construtor passou de 5 para 6 argumentos posicionais, gerando risco de quebra na instanciação direta de `AppConfig` nos testes unitários antigos.
* **Como foi identificado:** Durante a revisão de compatibilidade entre `src/config.py` e os casos de teste em `tests/test_unit.py`.
* **Como foi tratado:** Os argumentos de inicialização de `AppConfig` nos testes unitários foram atualizados para refletir a nova assinatura e validados com a execução completa do `pytest`.
* **Limitações que permanecem:** O módulo `parser.py` valida se a resposta do modelo não está vazia e realiza limpeza básica de texto, mas não impõe validação estrutural estrita (como JSON Schema), pois a finalidade da CLI é entregar texto fluido pronto para gravação. Além disso, o sistema processa uma ideia por execução, sem persistência de histórico.

---

## 5. Uso de IA no Desenvolvimento

* **Ferramenta utilizada:** Gemini (Assistente de IA).
* **Tarefa delegada:** Revisão arquitetural para os requisitos do Nível Avançado, elaboração de testes unitários com `unittest.mock`, estruturação da documentação (`README.md` e `RELATORIO_EXECUCAO.md`) e apoio na organização do fluxo de branches e tags no Git.
* **Resultado aproveitado:** Estrutura dos mocks para simular exceções específicas do SDK `google-genai` (`ClientError`, `ServerError`, `TimeoutError`), sugestão de desacoplamento do `system_instruction` no `config.py` e formatação dos guias técnicos.
* **Correções ou alterações realizadas:** Ajuste dos nomes das variáveis de ambiente (`LLM_API_KEY`, `LLM_MODEL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`, `LLM_TIMEOUT`) e das classes de exceção para manter total aderência ao código já implementado no projeto.
* **Forma de verificação:** Execução local de toda a suíte de testes (`pytest`), teste real com a API do Gemini, criação de ambiente virtual limpo para validar a instalação via `requirements.txt` e revisão manual de cada arquivo antes do commit.

---

## 6. Reflexão Final

* **Principal aprendizado:** Construir uma aplicação confiável com LLM exige muito mais do que escrever um bom prompt; envolve isolamento de responsabilidades, validação rigorosa de configuração, tratamento previsível de falhas externas e cobertura de testes que funcionem de forma independente da rede.
* **Competência mais desenvolvida:** Engenharia de software aplicada a sistemas com IA, destacando-se a modularização do código em Python, segurança no manuseio de credenciais (`.env` e logs sanitizados) e versionamento estruturado com Git (branches, Pull Requests e tags de entrega).
* **Aspecto que ainda precisa ser aprimorado:** Adotar saídas estruturadas (*Structured Outputs* / JSON Schema) nas chamadas ao modelo para garantir validação programática ainda mais rígida dos blocos gerados (Gancho, Desenvolvimento e CTA) e permitir exportação automática dos roteiros.