# P0 - Primeiro Fluxo com LLM

Aplicação em linha de comando (CLI) desenvolvida em Python para interpretar ideias informais de conteúdo e gerar roteiros estruturados para vídeos curtos (Reels/TikTok) utilizando um Modelo de Linguagem Grande (LLM).

---

## 1. Definição do Problema

Uma pessoa que realiza **gestão de redes sociais e criação de conteúdo para negócios locais** precisa transformar **ideias brutas e anotações informais de clientes (mensagens curtas ou tópicos soltos)** em **um roteiro estruturado para vídeos curtos contendo Gancho, Desenvolvimento e Chamada para Ação (CTA)**, porque atualmente enfrenta **dificuldade e perda de tempo para organizar solicitações vagas em uma estrutura persuasiva pronta para gravação**.

### Público-Alvo
Social media managers freelancers, criadores de conteúdo e pequenos empreendedores que produzem vídeos curtos para divulgação local.

### Especificação de Entrada e Saída
* **Entrada:** Texto livre em linguagem natural contendo o tema, produto, serviço ou promoção desejada.
* **Saída:** Texto estruturado em três blocos objetivos: Gancho (primeiros 3 segundos), Desenvolvimento e Chamada para Ação (CTA).

### Por que o uso de um LLM é justificável?
A entrada é fornecida em linguagem natural desestruturada, com ampla variação de contexto, vocabulário e objetivo comercial. Regras fixas, templates estáticos ou expressões regulares não conseguem interpretar a intenção comercial de frases informais nem adaptar a abordagem criativa ao nicho de cada cliente.

---

## 2. Arquitetura e Decisões Técnicas

O projeto foi estruturado para manter responsabilidades isoladas, facilitando a manutenção, os testes automatizados e a segurança de credenciais:

```text
P0---Primeiro-fluxo-com-LLM-/
├── src/
│   ├── config.py        # Carregamento e validação de variáveis de ambiente e parâmetros
│   ├── cli.py           # Captura e validação da entrada textual e exibição da saída
│   ├── prompt.py        # Instrução de sistema e montagem da solicitação
│   ├── llm_service.py   # Comunicação com a API do LLM (Google Gemini), timeout e tratamento de falhas
│   ├── parser.py        # Validação e limpeza da resposta retornada pelo modelo
│   ├── exceptions.py    # Exceções customizadas para mensagens de erro compreensíveis
│   └── main.py          # Orquestração do fluxo principal da aplicação
├── tests/
│   ├── test_unit.py        # Testes simulados (mocks) de validação, configuração e falhas
│   └── test_integration.py # Teste real com o provedor configurado
├── .env.example          # Modelo de variáveis de ambiente sem credenciais reais
├── .gitignore            # Exclusão de ambiente virtual, logs e arquivo .env
├── pytest.ini            # Configuração do pytest e marcador de testes de integração
├── requirements.txt      # Dependências com versões fixadas
├── RELATORIO_EXECUCAO.MD # Relatório de execução do projeto
├── LICENSE
└── README.md             # Documentação do projeto
```

---

## 3. Como Executar

### Pré-requisitos

* **Python 3.10 ou superior** (`python --version`)
* **Git** (opcional, apenas para clonar o repositório)
* Uma **chave de API do Google Gemini**, que pode ser gerada gratuitamente no [Google AI Studio](https://aistudio.google.com/apikey)

### Passo a passo

**1. Clone o repositório e entre na pasta do projeto**

```bash
git clone https://github.com/<seu-usuario>/P0---Primeiro-fluxo-com-LLM-.git
cd P0---Primeiro-fluxo-com-LLM-
```

> Se baixou o projeto em `.zip`, basta extrair e abrir um terminal dentro da pasta extraída.

**2. Crie e ative um ambiente virtual**

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat
```

**3. Instale as dependências**

```bash
pip install -r requirements.txt
```

**4. Configure as variáveis de ambiente**

Copie o arquivo de exemplo para `.env`:

```bash
# Linux / macOS
cp .env.example .env

# Windows (PowerShell / CMD)
copy .env.example .env
```

Abra o `.env` e substitua `coloque_sua_chave_aqui` pela sua chave real:

```env
LLM_API_KEY=sua_chave_real_aqui
LLM_MODEL=gemini-3.5-flash-lite
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=500
LLM_TIMEOUT=15
```

| Variável | Obrigatória | Padrão | Descrição |
| :--- | :---: | :--- | :--- |
| `LLM_API_KEY` | Sim | — | Chave de API do provedor. Nunca a envie para o Git (o `.env` já está no `.gitignore`). |
| `LLM_MODEL` | Não | `gemini-3.5-flash-lite` | Modelo Gemini usado na geração. |
| `LLM_TEMPERATURE` | Não | `0.7` | Criatividade da resposta, entre `0` e `2`. |
| `LLM_MAX_TOKENS` | Não | `500` | Limite de tokens na resposta (deve ser maior que 0). |
| `LLM_TIMEOUT` | Não | `15` | Tempo máximo de espera, em segundos (deve ser maior que 0). |

**5. Execute a aplicação**

Rode o comando **a partir da raiz do projeto** (a mesma pasta que contém `src/` e `.env`):

```bash
python -m src.main
```

> Use `python -m src.main` e não `python src/main.py`, pois os módulos importam uns aos outros pelo pacote `src`.

### Exemplo de uso

```text
$ python -m src.main
Digite a ideia do post ou video curto: Promocao relampago de acai na sexta-feira por 10 reais

--- ROTEIRO GERADO ---

GANCHO (0-3s):
...
DESENVOLVIMENTO:
...
CHAMADA PARA ACAO (CTA):
...
```

O conteúdo exato do roteiro varia a cada execução, pois é gerado pelo LLM.

### Executando os testes

```bash
# Testes unitários (offline, com mocks; não precisam de chave nem de internet)
pytest -m "not integration"

# Teste de integração (chamada real à API; exige .env configurado)
pytest -m integration

# Toda a suíte
pytest
```

### Solução de problemas

| Mensagem | Causa provável | Como resolver |
| :--- | :--- | :--- |
| `Credencial ausente: configure a variavel LLM_API_KEY...` | `.env` inexistente, fora da raiz ou com a chave de exemplo | Crie o `.env` na raiz e informe sua chave real. |
| `Credencial invalida ou sem permissao...` | Chave incorreta, revogada ou sem acesso ao modelo | Gere uma nova chave no Google AI Studio. |
| `Modelo '...' nao encontrado...` | Valor de `LLM_MODEL` inexistente para sua conta | Ajuste `LLM_MODEL` no `.env`. |
| `Limite de requisicoes atingido...` | Cota do provedor esgotada (HTTP 429) | Aguarde alguns instantes e tente de novo. |
| `Tempo limite esgotado...` | Resposta demorou mais que `LLM_TIMEOUT` | Aumente `LLM_TIMEOUT` ou verifique a conexão. |
| `Entrada invalida: o texto nao pode estar vazio` | Nenhum texto foi digitado | Informe uma ideia antes de pressionar Enter. |
| `ModuleNotFoundError: No module named 'src'` | Comando executado fora da raiz do projeto | Entre na raiz e use `python -m src.main`. |