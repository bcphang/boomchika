# Telegram Boomer Image Filter Bot

An asynchronous FastAPI application that acts as a Telegram Bot webhook handler. The bot monitors group chat messages for incoming images, uses Google's Gemini 2.5 Flash model to analyze whether the image fits a "boomer-style" morning/greeting image aesthetic, deletes offending messages, and posts a notification to the group.

## Prerequisites

- Python 3.14.3
- `uv` package manager
- Telegram Bot Token (from @BotFather)
- Gemini API Key (from Google AI Studio)

## Installation

### 1. Install Python 3.14.3 and Setup Environment

```bash
# Install Python 3.14.3 via uv
uv python install 3.14.3

# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv sync
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_google_gemini_api_key_here
WEBHOOK_URL=https://your-domain.com/webhook
PORT=8000
```

#### Obtaining a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key" → "Create API Key"
4. Copy the key and add it to your `.env` file

#### Setting Up @BotFather

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` and follow instructions to create a bot
3. Copy the bot token and add it to your `.env` file
4. Send `/setprivacy` → select your bot → choose **Disable** (to receive all group messages)
5. Send `/setjoingroups` → select your bot → choose **Enable**
6. Add the bot to your group and promote it to **Admin** with **Delete Messages** permission

### 3. Run the Application

```bash
# Development mode with auto-reload
uv run uvicorn main:app --reload

# Production mode
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000` (or the port specified in `.env`).

### 4. Test Webhooks via Cloudflare Tunnel

For local development, expose your local server to the internet using Cloudflare Tunnel (free, no account required, stable HTTPS URL):

```bash
# Install cloudflared
brew install cloudflared  # macOS
# or: curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-darwin-amd64.tgz | tar -xz && sudo mv cloudflared /usr/local/bin/

# Start tunnel to your local port
cloudflared tunnel --url http://localhost:8000
```

Copy the HTTPS URL provided (e.g., `https://random-name.trycloudflare.com`) and update your `.env`:

```env
WEBHOOK_URL=https://random-name.trycloudflare.com
```

Restart the application to register the new webhook URL.

> **Note:** The Cloudflare Tunnel URL changes on each restart. For a permanent URL, create a [named tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-local-tunnel/) with a DNS record.

## Project Structure

```
boomchika/
├── config.py              # Environment configuration
├── classifier.py          # Gemini vision classification
├── telegram_service.py    # Telegram API helpers
├── main.py                # FastAPI app & webhook handler
├── .env.example           # Environment template
├── .env                   # Your credentials (not committed)
├── pyproject.toml         # Project dependencies
└── README.md              # This file
```

## API Endpoints

- `GET /health` - Health check endpoint
- `POST /webhook` - Telegram webhook endpoint

## How It Works

1. Telegram sends updates to `POST /webhook`
2. Bot extracts the highest-resolution photo from messages containing images
3. Downloads the image bytes from Telegram servers
4. Sends image to Gemini 2.5 Flash with a structured prompt
5. If classified as "boomer-style" (`is_boomer: true`):
   - Deletes the original message
   - Sends a notification to the group
6. Returns `200 OK` to Telegram

## Edge Cases Handled

- **Bot lacks admin permissions**: Delete fails gracefully, error logged
- **Non-photo messages**: Text, stickers, documents, system messages ignored
- **Gemini API errors**: Defaults to `is_boomer = False` to prevent accidental deletions
- **Invalid JSON payloads**: Returns 400 error

## Dependencies

- `fastapi` - Web framework
- `uvicorn[standard]` - ASGI server
- `google-genai` - Google Gemini SDK
- `httpx` - Async HTTP client
- `python-dotenv` - Environment management

## License

MIT