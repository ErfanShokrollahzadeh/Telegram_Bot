# 🤖 Telegram Bot — Django Webhook

A lightweight Telegram bot built with **Django** that receives messages via **webhooks**. No polling, no third-party bot frameworks — just Django, the Telegram Bot API, and `requests`.

## Features

- **Webhook-based** — Telegram pushes updates to your server instantly (no long-polling).
- **Command routing** — Handles `/start`, `/help`, and echoes plain text messages.
- **User tracking** — Stores Telegram users in a SQLite database via Django ORM.
- **Admin panel** — Manage and search users through the built-in Django admin.
- **Webhook management** — Custom management command to register, inspect, and delete the webhook.

## Project Structure

```
Telegram_Bot/
├── bot/                          # Main bot application
│   ├── handlers.py               # Command & message handlers
│   ├── telegram_api.py           # Lightweight Telegram Bot API wrapper
│   ├── views.py                  # Webhook endpoint (POST receiver)
│   ├── urls.py                   # Bot URL routes
│   ├── models.py                 # TelegramUser model
│   ├── admin.py                  # Django admin configuration
│   └── management/
│       └── commands/
│           └── set_webhook.py    # manage.py command to set/delete/inspect webhook
├── telebot_project/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── .env                          # Environment variables (not committed)
├── .env.example                  # Template for .env
├── manage.py
└── requirements.txt
```

## How It Works

```
User sends /start
       │
       ▼
┌─────────────┐     POST JSON      ┌──────────────────┐
│   Telegram   │ ─────────────────▶ │  Django Webhook   │
│   Servers    │                    │  /webhook/<token> │
└─────────────┘                    └────────┬─────────┘
       ▲                                    │
       │          Telegram Bot API          │
       │◄───────────────────────────────────┘
       │          send_message()
```

1. You register a **webhook URL** with Telegram using `manage.py set_webhook`.
2. When a user messages the bot, Telegram sends a **POST request** with the message data to your webhook endpoint.
3. Django validates the bot token in the URL, parses the JSON payload, and dispatches to the appropriate **handler**.
4. The handler calls the **Telegram Bot API** (via `requests`) to send a reply.

## Prerequisites

- **Python 3.10+**
- **ngrok** (or any tool that exposes a local port to the internet)
- A **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Telegram_Bot.git
cd Telegram_Bot
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install django requests python-dotenv
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```ini
TELEGRAM_BOT_TOKEN=123456789:ABCdefGhIjKlMnOpQrStUvWxYz
TELEGRAM_WEBHOOK_URL=https://your-subdomain.ngrok-free.app
```

> **How to get a bot token:** Open Telegram, search for [@BotFather](https://t.me/BotFather), send `/newbot`, and follow the prompts.

### 4. Run database migrations

```bash
python3 manage.py migrate
```

### 5. Start ngrok

Open a **new terminal** and run:

```bash
ngrok http 8000
```

Copy the `Forwarding` HTTPS URL (e.g. `https://abc-123.ngrok-free.app`) and paste it into your `.env` file as `TELEGRAM_WEBHOOK_URL`.

### 6. Start the Django server

```bash
python3 manage.py runserver
```

### 7. Register the webhook with Telegram

```bash
python3 manage.py set_webhook
```

You should see:

```
✅ Webhook set to: https://abc-123.ngrok-free.app/webhook/<your-token>/
```

### 8. Test the bot

Open Telegram, find your bot, and send `/start`. You should receive a welcome message! 🎉

## Bot Commands

| Command  | Description                          |
|----------|--------------------------------------|
| `/start` | Start the bot and register your user |
| `/help`  | Show available commands              |
| *text*   | Echo the message back                |

## Webhook Management

```bash
# Register the webhook
python3 manage.py set_webhook

# Check current webhook status
python3 manage.py set_webhook --info

# Remove the webhook
python3 manage.py set_webhook --delete
```

## Django Admin

Create a superuser and access the admin panel to view registered Telegram users:

```bash
python3 manage.py createsuperuser
```

Then visit `http://localhost:8000/admin/` in your browser.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'dotenv'` | Install it: `pip install python-dotenv` |
| `DisallowedHost` error | Make sure `DEBUG=True` in your `.env`, or add your ngrok domain to `ALLOWED_HOSTS` |
| Bot doesn't respond | Check that Django is running, ngrok is forwarding to port **8000**, and you ran `set_webhook` |
| `ERR_NGROK_8012` | ngrok is pointing to the wrong port — restart with `ngrok http 8000` |
| Webhook URL shows `your-domain.com` | Update `TELEGRAM_WEBHOOK_URL` in `.env` with your actual ngrok URL |

## License

This project is open source and available under the [MIT License](LICENSE).
