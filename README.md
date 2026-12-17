# Monitoramento de vagas por e-mail

Aplicacao Python que monitora a caixa de entrada do Gmail, identifica e-mails relacionados a vagas, gera um resumo com Ollama e envia uma notificacao formatada para um webhook do Discord.

## Recursos

- Consulta periodica de e-mails nao lidos marcados como importantes no Gmail.
- Filtro por palavras-chave positivas e termos negativos.
- Resumo de vagas usando um modelo Ollama local.
- Notificacao no Discord.
- Marcacao dos e-mails processados como lidos.

## Requisitos

- Python 3.11 ou superior.
- Conta Gmail com verificacao em duas etapas.
- Senha de app do Gmail.
- Ollama em execucao com o modelo configurado.
- Webhook de um canal do Discord.

## Instalacao

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite o arquivo `.env` e preencha suas configuracoes reais.

## Configuracao

| Variavel | Obrigatoria | Descricao |
|---|---:|---|
| `EMAIL` | Sim | Endereco da conta Gmail usada para a leitura. |
| `APP_PASSWORD` | Sim | Senha de app gerada pelo Google; nao use a senha normal da conta. |
| `DISCORD_WEBHOOK` | Sim | URL completa do webhook do Discord. |
| `CHECK_INTERVAL_MINUTES` | Nao | Intervalo entre verificacoes. Padrao: `15`. |
| `KEYWORDS` | Nao | Palavras positivas separadas por virgula. |
| `MODEL_NAME` | Nao | Modelo Ollama. Padrao: `llama3.1:latest`. |
| `OLLAMA_URL` | Nao | URL do Ollama. Padrao: `http://localhost:11434`. |

## Executando

Com o ambiente virtual ativo:

```powershell
python -m src.main
```

No Windows, tambem pode ser usado o `exec.bat`.

Para iniciar o Ollama e verificar os modelos instalados:

```powershell
ollama serve
ollama list
```

## Estrutura

- `src/main.py`: inicializa o ciclo periodico.
- `src/config.py`: carrega e valida as configuracoes.
- `src/imap_client.py`: conecta ao Gmail por IMAP.
- `src/email_parser.py`: extrai remetente, assunto e corpo dos e-mails.
- `src/keyword_filter.py`: aplica filtros positivos e negativos.
- `src/ollama_client.py`: solicita o resumo ao Ollama.
- `src/discord_notifier.py`: envia a notificacao ao Discord.
- `src/orchestrator.py`: coordena o processamento.

## Seguranca

- Nunca publique o arquivo `.env`.
- Nao compartilhe a senha de app ou a URL do webhook.
- A senha de app pode ser revogada nas configuracoes de seguranca da conta Google.
- O webhook pode ser revogado nas configuracoes do canal no Discord.
- Revogue imediatamente credenciais que tenham sido expostas antes deste projeto ser publicado.


<img width="658" height="459" alt="image" src="https://github.com/user-attachments/assets/7c1a1e09-43bc-418e-a07f-08d14d899348" />

