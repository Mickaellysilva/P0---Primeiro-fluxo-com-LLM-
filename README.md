# P0 — Primeiro Fluxo com LLM

Aplicação em linha de comando (CLI) desenvolvida em Python para interpretar ideias informais de conteúdo e gerar roteiros estruturados para vídeos curtos (Reels/TikTok) utilizando um Modelo de Linguagem Grande (LLM).

---

## Sobre o Projeto

**Problema:** Uma pessoa que realiza **gestão de redes sociais e criação de conteúdo para negócios locais** precisa transformar **ideias brutas e anotações informais de clientes (mensagens curtas ou tópicos soltos)** em **um roteiro estruturado para vídeos curtos contendo Gancho, Desenvolvimento e Chamada para Ação (CTA)**, porque atualmente enfrenta **dificuldade e perda de tempo para organizar solicitações vagas em uma estrutura persuasiva pronta para gravação**.

- **Usuário ou público:** Social media managers freelancers, criadores de conteúdo e pequenos empreendedores que produzem vídeos curtos para divulgação local.
- **Entrada:** Texto livre em linguagem natural contendo o tema, produto, serviço ou promoção desejada.
- **Saída:** Roteiro estruturado em três blocos objetivos: Gancho (primeiros 3 segundos), Desenvolvimento e Chamada para Ação (CTA).

**Por que um LLM?**

A entrada é fornecida em linguagem natural desestruturada, com ampla variação de contexto, vocabulário e objetivo comercial. Regras fixas, templates estáticos ou expressões regulares não conseguem interpretar a intenção comercial de frases informais nem adaptar a abordagem criativa ao nicho de cada cliente.

### Exemplo de Entrada e Saída

**Entrada:**

```text
Promoção relâmpago de açaí na sexta-feira por 10 reais.
```

**Saída:**

```text
--- ROTEIRO GERADO ---

GANCHO (0-3s):
Cansado de saber que sexta-feira pede açaí, mas o bolso não aguenta?

DESENVOLVIMENTO:
Nesta sexta-feira, temos promoção relâmpago no nosso estabelecimento! Açaí caprichado por apenas R$ 10,00 para você começar o fim de semana com energia total. Venha garantir o seu antes que acabe o estoque!

CHAMADA PARA AÇÃO (CTA):
Clica no link da bio e avisa os amigos quem vai pagar o açaí hoje!
```

---

## Estrutura do Projeto

```text
P0---Primeiro-fluxo-com-LLM-/
│
├── src/
│   ├── config.py          # Carregamento e validação de variáveis de ambiente e parâmetros
│   ├── cli.py             # Captura e validação da entrada textual e exibição da saída
│   ├── prompt.py          # Instrução de sistema e montagem da solicitação
│   ├── llm_service.py     # Comunicação com a API do LLM (Google Gemini), timeout e tratamento de falhas
│   ├── parser.py          # Validação e limpeza da resposta retornada pelo modelo
│   ├── exceptions.py      # Exceções customizadas para mensagens de erro compreensíveis
│   └── main.py            # Orquestração do fluxo principal da aplicação
│
├── tests/
│   ├── test_unit.py       # Testes simulados (mocks) de validação, configuração e falhas
│   └── test_integration.py # Teste real com o provedor configurado
│
├── .env.example           # Modelo de variáveis de ambiente sem credenciais reais
├── .gitignore             # Exclusão de ambiente virtual, logs e arquivo .env
├── pytest.ini             # Configuração do pytest e marcador de testes de integração
├── requirements.txt       # Dependências com versões fixadas
├── RELATORIO_EXECUCAO.md  # Relatório de execução do projeto
├── LICENSE
└── README.md              # Documentação do projeto
```

---

## Pré-requisitos

Antes de começar, verifique se você possui:

- **Python 3.10 ou superior:** verifique com `python --version`.
- **Git:** instalado e configurado.
- **Chave de API do Google Gemini:** gerada gratuitamente pelo Google AI Studio.

---

## Como Configurar e Executar

### 1. Clonar o Repositório e Entrar na Pasta

```bash
git clone https://github.com/<seu-usuario>/P0---Primeiro-fluxo-com-LLM-.git

cd P0---Primeiro-fluxo-com-LLM-
```

### 2. Criar e Ativar o Ambiente Virtual

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Instalar as Dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as Variáveis de Ambiente

Copie o arquivo de exemplo para criar seu próprio arquivo `.env`.

**Linux / macOS:**

```bash
cp .env.example .env
```

**Windows:**

```cmd
copy .env.example .env
```

Abra o arquivo `.env` gerado e informe sua chave de API real:

```env
LLM_API_KEY=sua_chave_real_aqui
LLM_MODEL=gemini-3.5-flash-lite
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=500
LLM_TIMEOUT=15
```

**Tabela de Variáveis de Ambiente**

| Variável | Obrigatória | Padrão | Descrição |
| :--- | :---: | :--- | :--- |
| `LLM_API_KEY` | Sim | — | Chave de API do Google Gemini. Nunca a envie para o Git. |
| `LLM_MODEL` | Não | `gemini-3.5-flash-lite` | Modelo Gemini utilizado na geração. |
| `LLM_TEMPERATURE` | Não | `0.7` | Nível de criatividade da resposta, entre 0 e 2. |
| `LLM_MAX_TOKENS` | Não | `500` | Limite máximo de tokens na resposta. |
| `LLM_TIMEOUT` | Não | `15` | Tempo máximo de espera pela resposta, em segundos. |

> **Importante:** Nunca compartilhe sua chave de API ou envie o arquivo `.env` para o GitHub. O arquivo `.env` deve permanecer protegido pelo `.gitignore`.

### 5. Executar a Aplicação

Execute o comando a partir da raiz do projeto:

```bash
python -m src.main
```

---

## Executando os Testes

O projeto possui testes unitários simulados (*mocks*) e teste de integração real com a API do Google Gemini.

**Executar apenas os testes unitários (offline):**

```bash
pytest -m "not integration"
```

**Executar apenas o teste de integração:**

```bash
pytest -m integration
```

> O teste de integração exige conexão com a internet e uma chave de API válida configurada no arquivo `.env`.

**Executar toda a suíte de testes:**

```bash
pytest
```

---

## Solução de Problemas (Troubleshooting)

| Mensagem de erro | Causa provável | Como resolver |
| :--- | :--- | :--- |
| Credencial ausente | Arquivo `.env` inexistente ou sem chave preenchida. | Crie o `.env` na raiz do projeto e informe sua chave real. |
| Credencial inválida | Chave incorreta ou revogada. | Gere uma nova chave no Google AI Studio e atualize o `.env`. |
| Limite de requisições atingido (HTTP 429) | Cota do provedor esgotada. | Aguarde alguns instantes e tente novamente. |
| Tempo limite esgotado | A resposta demorou mais que o tempo definido em `LLM_TIMEOUT`. | Aumente o valor de `LLM_TIMEOUT` no `.env`. |
| `ModuleNotFoundError: No module named 'src'` | Comando executado fora da raiz do projeto. | Entre na pasta raiz do projeto e execute `python -m src.main`. |

---

## Limites e Limitações Conhecidas

- O sistema gera roteiros textuais (Gancho, Desenvolvimento e CTA), mas não produz arquivos de vídeo ou áudio automaticamente.
- Processa uma ideia por vez, sem histórico persistente de conversas anteriores.
- Depende de conexão com a internet e de cota ativa na API do Gemini.
- A saída do LLM pode variar ligeiramente entre execuções devido ao parâmetro de temperatura.

---

## Vídeo de Demonstração

**Assistir ao vídeo de demonstração da entrega:**

[https://youtu.be/hNvxK2xtpx0]
