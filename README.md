# P0 - Primeiro Fluxo com LLM

Aplicação em linha de comando (CLI) desenvolvida em Python para interpretar ideias informais de conteúdo e gerar roteiros estruturados para vídeos curtos (Reels, TikTok e YouTube Shorts) utilizando a API oficial do Google Gemini (`google-genai`).

---

## 1. Problema Escolhido

Profissionais que atuam com **gestão de redes sociais e criação de conteúdo para negócios locais** frequentemente recebem ideias brutas, anotações informais ou mensagens soltas de clientes (ex.: *"promoção de terça na barbearia, corte e barba 50 reais, poucas vagas"*). Transformar essas solicitações vagas em um roteiro persuasivo e pronto para gravação exige tempo e estruturação criativa repetitiva.

### Usuário / Público-Alvo
* Social media managers freelancers;
* Criadores de conteúdo digital;
* Pequenos empreendedores e comerciantes locais que produzem vídeos curtos para divulgação.

### Justificativa para Utilizar um LLM
A entrada fornecida pelo usuário é composta por linguagem natural não estruturada, com ampla variação de contexto, vocabulário regional, gírias e objetivos comerciais distintos (alimentação, estética, varejo, serviços). Regras fixas (`if/else`), templates estáticos ou expressões regulares (`regex`) não conseguem interpretar a intenção comercial de frases informais nem adaptar o tom persuasivo ao nicho específico de cada negócio.

---

## 2. Funcionamento da Solução

A aplicação funciona via terminal (CLI) seguindo uma arquitetura modular com responsabilidades isoladas:

```text
P0-Primeiro-fluxo-LLM/
├── src/
│   ├── __init__.py
│   ├── main.py             # Ponto de entrada e orquestração do fluxo principal
│   ├── config.py           # Carregamento, tipagem (dataclass) e validação do .env
│   ├── cli.py              # Captura, sanitização da entrada textual e exibição da saída
│   ├── prompt.py           # Preparação da instrução de sistema e montagem do prompt
│   ├── llm_service.py      # Comunicação com a API Google GenAI, timeout e tratamento de erros
│   ├── parser.py           # Validação e limpeza da resposta retornada pelo modelo
│   ├── exceptions.py       # Hierarquia de exceções customizadas da aplicação
│   └── logger.py           # Registro técnico de execução sem exposição de dados sensíveis
├── tests/
│   ├── test_unit.py        # Testes unitários simulados (mocks) sem custo de API
│   └── test_integration.py # Teste de integração real com o provedor configurado
├── .env.example            # Modelo de variáveis de ambiente sem credenciais reais
├── .gitignore              # Exclusão de ambiente virtual, logs e arquivo .env
├── requirements.txt        # Dependências do projeto com versões fixadas
├── RELATORIO_EXECUCAO.md   # Relatório de evolução, decisões, testes e reflexão
└── README.md               # Documentação principal do projeto
```

### Fluxo Interno de Execução
1. **Configuração (`src/config.py`):** Lê o arquivo `.env`, valida a existência de `LLM_API_KEY` e verifica os limites numéricos de `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` e `LLM_TIMEOUT`.
2. **Entrada (`src/cli.py`):** Solicita a ideia do vídeo no terminal e rejeita entradas vazias (`InputValidationError`).
3. **Prompt (`src/prompt.py`):** Combina a instrução de comportamento do sistema com a ideia informada pelo usuário.
4. **Serviço LLM (`src/llm_service.py`):** Envia a requisição ao modelo configurado via SDK `google-genai`, aplicando o *timeout* e convertendo falhas de autenticação (`401`), indisponibilidade (`503`) ou rede em `LLMCommunicationError`.
5. **Parser (`src/parser.py`):** Valida se a resposta não veio vazia (`ResponseParsingError`) e formata o roteiro final dividido em **Gancho**, **Desenvolvimento** e **Chamada para Ação (CTA)**.
6. **Observabilidade (`src/logger.py`):** Registra eventos técnicos da execução sem expor chaves de API ou informações sensíveis.

---

## 3. Limites do Projeto e Limitações Conhecidas

### Limites do Projeto (Escopo Definido)
* A ferramenta atua exclusivamente na geração de roteiros textuais curtos via linha de comando.
* Não gera arquivos de áudio, vídeo, imagens ou legendas sincronizadas (`.srt`).
* Não possui interface gráfica (Web ou Desktop), banco de dados para histórico de roteiros ou integração direta com APIs de publicação de redes sociais.

### Limitações Conhecidas
* **Dependência de conectividade e cota externa:** Para gerar roteiros reais, o sistema exige acesso à internet e uma chave ativa com cota disponível no Google AI Studio.
* **Comportamento não determinístico:** Mesmo com temperatura controlada (`0.7`), execuções repetidas com a mesma entrada podem gerar variações de vocabulário e estrutura.
* **Execução única por ciclo:** A CLI processa uma ideia por execução, encerrando o programa após exibir o resultado.
* **Validação textual simples:** O parser garante que a resposta não esteja vazia, mas não impõe um contrato JSON rígido sobre os blocos retornados.

---

## 4. Instalação

### Pré-requisitos
* **Python:** Versão `3.10` ou superior (testado e validado em `Python 3.11+`).
* **Git:** Para clonar o repositório.
* **Chave de API:** Uma credencial válida do Google Gemini (para execução real).

### Passo a Passo
1. **Clone o repositório:**
   ```bash
   git clone <URL_DO_REPOSITORIO>
   cd P0-Primeiro-fluxo-LLM
   ```

2. **Crie e ative o ambiente virtual (`venv`):**
   * **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 5. Configuração do Acesso ao LLM

Crie o arquivo `.env` na raiz do projeto copiando o modelo `.env.example`:

* **Linux / macOS:**
  ```bash
  cp .env.example .env
  ```
* **Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```

Abra o arquivo `.env` e configure os parâmetros desejados (nenhuma alteração no código-fonte é necessária para ajustar o comportamento do modelo):

```env
LLM_API_KEY=coloque_sua_chave_aqui
LLM_MODEL=gemini-3.5-flash-lite
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=500
LLM_TIMEOUT=15
```

| Variável | Obrigatória | Padrão | Descrição |
| :--- | :--- | :--- | :--- |
| `LLM_API_KEY` | **Sim** | — | Chave secreta da API do Google Gemini. |
| `LLM_MODEL` | Não | `gemini-3.5-flash-lite` | Modelo Gemini utilizado na geração. |
| `LLM_TEMPERATURE` | Não | `0.7` | Grau de criatividade da resposta (`0.0` a `2.0`). |
| `LLM_MAX_TOKENS` | Não | `500` | Limite máximo de tokens da saída gerada. |
| `LLM_TIMEOUT` | Não | `15` | Tempo limite (em segundos) para resposta da API. |
| `LLM_SYSTEM_INSTRUCTION` | Não | *(Prompt padrão)* | Permite customizar a instrução base do sistema via `.env`. |

### Testes Simulados vs. Testes Reais
* **Testes Simulados (`tests/test_unit.py`):** Utilizam `unittest.mock` e `monkeypatch` para simular respostas e falhas da API (erro 401, erro 503, *timeout* e sucesso). **Não exigem chave de API real nem acesso à internet.**
* **Teste Real (`tests/test_integration.py`):** Realiza uma chamada real à API do Google Gemini utilizando a credencial configurada no `.env`. Caso a chave não esteja configurada ou mantenha o texto placeholder, o teste é automaticamente ignorado (`pytest.skip`).

---

## 6. Execução

Com o ambiente virtual ativado e o arquivo `.env` preenchido, execute a partir da raiz do projeto:

```bash
python -m src.main
```

### Exemplos de Entrada e Saída

**Exemplo 1 — Fluxo de Sucesso:**
* **Entrada:**
  ```text
  Digite a ideia para o vídeo:
  > Promoção de terça na barbearia, corte + barba por 50 reais, vagas limitadas
  ```
* **Saída:**
  ```text
  ========================================
  ROTEIRO ESTRUTURADO
  ========================================

  [GANCHO - 0 a 3s]
  Cansado de pagar caro para dar aquele trato no visual no meio da semana?

  [DESENVOLVIMENTO]
  Nesta terça-feira, a nossa barbearia liberou uma condição especial: corte de cabelo + barba completa por apenas R$ 50. É a oportunidade perfeita para alinhar o estilo sem pesar no bolso, mas atenção: são poucas vagas disponíveis para garantir o atendimento padrão que você já conhece.

  [CHAMADA PARA AÇÃO - CTA]
  Clique no link da bio agora mesmo e garanta o seu horário antes que a agenda feche!
  ========================================
  ```

**Exemplo 2 — Falha Controlada (Entrada Vazia):**
* **Entrada:** `    ` *(apenas espaços em branco)*
* **Saída:**
  ```text
  Erro de validacao: O texto da ideia nao pode estar vazio.
  ```

---

## 7. Execução dos Testes

* **Executar apenas os testes unitários simulados (offline):**
  ```bash
  pytest tests/test_unit.py -v
  ```
* **Executar o teste de integração real (requer chave válida no `.env`):**
  ```bash
  pytest tests/test_integration.py -v -s
  ```
* **Executar toda a suíte de testes:**
  ```bash
  pytest -v
  ```

---

## 8. Vídeo de Demonstração

* **Link para o vídeo:** `[INSERIR LINK DO VÍDEO AQUI]`