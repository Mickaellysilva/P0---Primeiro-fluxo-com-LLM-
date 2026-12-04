# Relatório de Execução — P0: Primeiro Fluxo com LLM

## 1. Evolução por Nível

- **Nível Básico:** Implementação do fluxo mínimo funcional em linha de comando (CLI) capaz de receber uma ideia textual do usuário, montar um prompt estruturado, enviar a solicitação à API do Google Gemini e exibir o roteiro dividido em Gancho, Desenvolvimento e Chamada para Ação (CTA).
- **Nível Intermediário:** Refatoração arquitetural em módulos com responsabilidades isoladas (`cli`, `prompt`, `llm_service`, `parser`, `exceptions`), inclusão de validação de entrada vazia, verificação de integridade da resposta retornada pelo modelo e tratamento de exceções customizadas com mensagens claras ao usuário.
- **Nível Avançado:** Desacoplamento completo de parâmetros de geração via `.env` (`temperature`, `max_tokens`, `timeout`, `model` e `system_instruction` em `config.py`), implementação de logs técnicos seguros sem exposição de credenciais (`logger.py`), criação de suíte de testes unitários offline com mocks (`test_unit.py`) e teste de integração real (`test_integration.py`), além da validação de reprodutibilidade em ambiente virtual limpo.
- **Aprimoramento de Resiliência:** Implementação de mecanismo de *fallback* em `llm_service.py`, permitindo tentativas automáticas com modelos alternativos do Gemini diante de indisponibilidade temporária do modelo principal.

### Organização do Desenvolvimento (Git Flow)

O projeto foi estruturado com evolução progressiva utilizando branches por funcionalidade, commits semânticos, Pull Requests integrados à branch principal e tags oficiais para marcar cada entrega (`p0-basico`, `p0-intermediario`, `p0-avancado`).

---

## 2. Decisões Principais

### 2.1. Imutabilidade e validação antecipada de configurações (`dataclass(frozen=True)`)

- **Decisão tomada:** Centralizar o carregamento e a validação do arquivo `.env` na estrutura imutável `AppConfig` em `src/config.py` logo no início da execução.
- **Alternativa considerada:** Ler `os.getenv()` diretamente dentro do serviço de comunicação (`llm_service.py`) no momento da chamada à API.
- **Justificativa:** Aplicar o princípio *fail-fast* garante que erros de configuração (como chave ausente ou parâmetros fora do intervalo) sejam detectados imediatamente antes de qualquer processamento, além de impedir alterações acidentais nos parâmetros em tempo de execução.

### 2.2. Hierarquia de exceções customizadas por camada

- **Decisão tomada:** Definir exceções específicas (`ConfigurationError`, `InputValidationError`, `LLMCommunicationError`, `ResponseParsingError`) em `src/exceptions.py`.
- **Alternativa considerada:** Permitir que exceções genéricas do Python ou do SDK (`ClientError`, `ServerError`, `ValueError`) fossem exibidas diretamente no terminal.
- **Justificativa:** Traduz falhas técnicas de rede, autenticação (HTTP 401) ou indisponibilidade (HTTP 503) em mensagens compreensíveis para o usuário final, evitando a exposição de *stack traces* ou informações sensíveis da chave de API.

### 2.3. Separação entre testes unitários simulados e teste de integração real

- **Decisão tomada:** Criar `tests/test_unit.py` utilizando `unittest.mock` e `monkeypatch` para simular o cliente da API, mantendo `tests/test_integration.py` isolado para chamadas reais.
- **Alternativa considerada:** Realizar apenas testes manuais ou automatizados batendo diretamente na API real do Gemini.
- **Justificativa:** Permite testar cenários críticos de falha (como *timeout*, erro 401 e erro 503) de forma determinística, instantânea e sem consumir cota da API, garantindo que qualquer pessoa consiga rodar `pytest` mesmo sem uma chave ativa.

### 2.4. Implementação de mecanismo de contingência (*Fallback*) para modelos LLM

- **Decisão tomada:** Implementar uma lista de modelos alternativos em `src/llm_service.py`, estabelecendo uma ordem de tentativa automática quando o modelo principal apresenta indisponibilidade temporária.
- **Modelos configurados para tentativa:**
  1. `gemini-3.5-flash-lite` — modelo principal.
  2. `gemini-3.5-flash` — primeiro modelo alternativo.
  3. `gemini-1.5-flash` — segundo modelo alternativo.
- **Alternativa considerada:** Manter exclusivamente o modelo principal e repassar imediatamente qualquer erro de comunicação ao usuário.
- **Justificativa:** A dependência de um único modelo pode comprometer a continuidade da aplicação diante de falhas temporárias do provedor. O mecanismo de *fallback* aumenta a resiliência do serviço, permitindo novas tentativas com modelos alternativos antes de retornar uma exceção ao usuário.

### 2.5. Quadro Resumo das Decisões do Enunciado

| Decisão | Escolha no Projeto | Justificativa / Contexto |
| :--- | :--- | :--- |
| **Problema escolhido** | Transformar anotações brutas de redes sociais em roteiros estruturados para vídeos curtos | Atende à dor real de pequenos empreendedores e social medias que perdem tempo organizando ideias vagas. |
| **Por que LLM?** | Linguagem natural e variação comercial | Templates fixos (*"Venha conhecer [PRODUTO]"*) não interpretam gírias, nichos ou intenção persuasiva como um LLM. |
| **Parâmetros** | `temperature=0.7`, `max_tokens=500` | Equilíbrio ideal entre criatividade para ganchos atrativos e concisão para vídeos de até 60 segundos. |
| **Disponibilidade** | Fallback entre modelos Gemini | Reduz a dependência de um único modelo e permite tentativas alternativas diante de indisponibilidades temporárias. |

---

## 3. Fluxo do Sistema (Arquitetura)

```mermaid
flowchart TD
    U[Usuário / CLI] -->|Ideia bruta| C[cli.py]
    C --> CF[config.py .env]
    C --> P[prompt.py]
    P --> L[llm_service.py]
    L --> G1[Modelo principal: gemini-3.5-flash-lite]
    G1 -->|Falha recuperável| G2[Fallback: gemini-3.5-flash]
    G2 -->|Falha recuperável| G3[Fallback: gemini-1.5-flash]
    G1 -->|Sucesso| PA[parser.py]
    G2 -->|Sucesso| PA
    G3 -->|Sucesso| PA
    G3 -->|Falha após tentativas| E[Exceção customizada]
    E --> U
    PA -->|Roteiro estruturado| U
```

---

## 4. Testes e Resultados

### 4.1. Testes Unitários Simulados (Offline / Mocks)

| **Teste** | **Entrada ou situação** | **Resultado esperado** | **Resultado obtido** |
| :--- | :--- | :--- | :--- |
| `test_capture_input_rejeita_entrada_vazia` | Entrada contendo apenas espaços (`"    "`) | Lançar `InputValidationError` informando que o texto não pode estar vazio | Passou (`InputValidationError` lançada com sucesso) |
| `test_load_config_falha_quando_credencial_ausente` | Variável `LLM_API_KEY` ausente no ambiente | Lançar `ConfigurationError` alertando sobre credencial ausente | Passou (`ConfigurationError` lançada com sucesso) |
| `test_load_config_falha_com_parametro_invalido` | `LLM_TEMPERATURE="texto-invalido"` | Lançar `ConfigurationError` exigindo valores numéricos | Passou (`ConfigurationError` lançada com sucesso) |
| `test_generate_script_credencial_invalida` | Simulação de erro HTTP 401 (`ClientError`) | Lançar `LLMCommunicationError` com aviso de credencial inválida | Passou (Erro tratado sem expor a chave) |
| `test_generate_script_indisponibilidade` | Simulação de erro HTTP 503 (`ServerError`) | Lançar `LLMCommunicationError` informando indisponibilidade temporária após esgotar as tentativas disponíveis | Passou (`LLMCommunicationError` lançada com sucesso) |
| `test_generate_script_timeout` | Simulação de `TimeoutError` na requisição | Lançar `LLMCommunicationError` informando tempo limite esgotado | Passou (`LLMCommunicationError` lançada com sucesso) |
| `test_generate_script_sucesso_simulado` | Simulação de resposta válida com blocos | Retornar string formatada contendo Gancho, Desenvolvimento e CTA | Passou (Roteiro retornado com sucesso) |

### 4.2. Teste de Integração Real

| **Teste** | **Entrada ou situação** | **Resultado esperado** | **Resultado obtido** |
| :--- | :--- | :--- | :--- |
| `test_integration_gemini_real_call` | Ideia real: *"Promoção relâmpago de açaí na sexta-feira por 10 reais"* com chave válida | Receber roteiro estruturado real da API do Google Gemini | Passou (`1 passed in 3.66s`) |

### 4.3. Teste Real de Contingência (*Fallback*)

Durante os testes manuais de execução da aplicação via CLI, foi identificada uma indisponibilidade temporária no modelo principal.

| **Aspecto** | **Descrição** |
| :--- | :--- |
| **Modelo principal** | `gemini-3.5-flash-lite` |
| **Falha identificada** | Erro HTTP `503`, associado à alta demanda ou indisponibilidade temporária do serviço. |
| **Solução implementada** | Adição de uma lista de contingência (*fallback*) em `src/llm_service.py`. |
| **Modelos alternativos** | `gemini-3.5-flash` e `gemini-1.5-flash`. |
| **Comportamento esperado** | Tentar automaticamente os modelos alternativos antes de repassar o erro ao usuário. |
| **Compatibilidade** | Preservação da estrutura dos testes unitários existentes. |

A implementação busca garantir maior continuidade na geração dos roteiros, reduzindo o impacto de falhas temporárias de disponibilidade do modelo principal.

---

## 5. Falhas e Limitações

### 5.1. Incompatibilidade potencial na assinatura da configuração

- **O que aconteceu:** Durante a evolução para o Nível Avançado, ao adicionar o parâmetro opcional `system_instruction` na `dataclass` `AppConfig` para permitir customização via `.env`, a assinatura do construtor passou de 5 para 6 argumentos posicionais, gerando risco de quebra na instanciação direta de `AppConfig` nos testes unitários antigos.
- **Como foi identificado:** Durante a revisão de compatibilidade entre `src/config.py` e os casos de teste em `tests/test_unit.py`.
- **Como foi tratado:** Os argumentos de inicialização de `AppConfig` nos testes unitários foram atualizados para refletir a nova assinatura e validados com a execução completa do `pytest`.

### 5.2. Indisponibilidade temporária do modelo principal

- **O que aconteceu:** Durante os testes reais na CLI, o modelo principal (`gemini-3.5-flash-lite`) retornou erro HTTP `503`, indicando alta demanda ou indisponibilidade temporária do serviço.
- **Como foi identificado:** Durante a execução manual da aplicação, ao realizar uma solicitação real à API do Google Gemini.
- **Como foi tratado:** Foi implementado um mecanismo de *fallback* em `src/llm_service.py`, com tentativas automáticas de utilização dos modelos `gemini-3.5-flash` e `gemini-1.5-flash` antes de repassar o erro ao usuário.
- **Impacto da solução:** A aplicação passou a contar com uma estratégia de contingência para reduzir a dependência do modelo principal e aumentar a resiliência diante de falhas temporárias.

### Limitações que Permanecem

- **Variabilidade não determinística:** Devido ao parâmetro `temperature=0.7`, execuções com a mesma entrada podem gerar ganchos ligeiramente diferentes.
- **Ausência de histórico persistente:** A CLI processa uma ideia por ciclo, sem salvar os roteiros gerados em banco de dados ou arquivo local.
- **Dependência do provedor externo:** Mesmo com o mecanismo de *fallback*, a aplicação continua dependendo da disponibilidade da API do Google Gemini e dos modelos alternativos configurados.

---

## 6. Uso de IA no Desenvolvimento

- **Ferramenta utilizada:** Gemini (Assistente de IA).
- **Tarefa delegada:** Revisão arquitetural para os requisitos do Nível Avançado.
- **Resultado aproveitado:** Recomendações para adequação da arquitetura do projeto aos requisitos do Nível Avançado, especialmente quanto à centralização e ao desacoplamento das configurações de execução no `config.py`, à inclusão do parâmetro `system_instruction` por meio do `.env`, à organização das responsabilidades entre os módulos e ao aprimoramento do tratamento de falhas e da segurança na comunicação com a API.
- **Correções ou alterações realizadas:** Ajuste dos nomes das variáveis de ambiente e classes de exceção para manter total aderência ao código já implementado no projeto.
- **Forma de verificação:** Execução local da suíte de testes (`pytest`), teste real com a API do Gemini, criação de ambiente virtual limpo para validar a instalação via `requirements.txt` e revisão manual de cada arquivo antes do commit.

---

## 7. Reflexão Final

- **Principal aprendizado:** Construir uma aplicação confiável com LLM exige muito mais do que escrever um bom prompt; envolve isolamento de responsabilidades, validação rigorosa de configuração, tratamento previsível de falhas externas e cobertura de testes que funcionem de forma independente da rede.
- **Competência mais desenvolvida:** Engenharia de software aplicada a sistemas com IA, destacando-se a modularização do código em Python, segurança no manuseio de credenciais (`.env` e logs sanitizados), tratamento de falhas com mecanismos de contingência e versionamento estruturado com Git (branches, Pull Requests e tags de entrega).
- **Aspecto que ainda precisa ser aprimorado:** Adotar saídas estruturadas (*Structured Outputs* / JSON Schema) nas chamadas ao modelo para garantir validação programática ainda mais rígida dos blocos gerados e permitir exportação automática dos roteiros.