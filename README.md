
# 🤖 Instagram AI Bot

Bot inteligente para automação do Instagram, desenvolvido em Python com Flask e integração com a API oficial da Meta.

## 🚀 Funcionalidades

- 💬 Respostas automáticas no Direct
- 🗨️ Respostas automáticas a comentários
- 🧠 Integração opcional com inteligência artificial GPT-5
- 📊 Preparação para análise de métricas do Instagram
- 🌐 Servidor online com webhook
- ⚙️ Configuração por variáveis de ambiente
- 💰 Projeto desenvolvido para começar com custo zero

## 🛠️ Tecnologias

- Python
- Flask
- Meta Instagram Graph API
- OpenAI API (opcional)
- Gunicorn
- Render

## 📁 Estrutura

```text
instagram-ai-bot/
├── app.py
├── requirements.txt
├── render.yaml
├── README.md
└── .gitignore
```

## ⚙️ Configuração

Configure as seguintes variáveis de ambiente no servidor:

| Variável | Descrição |
|---|---|
| VERIFY_TOKEN | Token de verificação do webhook |
| INSTAGRAM_ACCESS_TOKEN | Token de acesso da Meta |
| INSTAGRAM_USER_ID | ID da conta profissional |
| OPENAI_API_KEY | Chave da API da OpenAI |
| AUTO_REPLY_DM | Ativar respostas no Direct |
| AUTO_REPLY_COMMENTS | Ativar respostas a comentários |

## 🌐 Hospedagem

O projeto pode ser hospedado no Render.

Build Command:

```bash
pip install -r requirements.txt
```

Start Command:

```bash
gunicorn app:app
```

## 🔐 Segurança

Nunca publique tokens de acesso ou chaves de API no código ou em repositórios públicos.

## 📌 Status

Projeto em desenvolvimento. A conexão com a Meta, as permissões e os testes de automação ainda precisam ser configurados.

## 📜 Licença

Projeto de código aberto para estudo e desenvolvimento.
