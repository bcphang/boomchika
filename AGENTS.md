# Project Spec: Telegram Boomer Image Filter Bot

## Overview
Build an asynchronous FastAPI application that acts as a Telegram Bot webhook handler. The bot monitors group chat messages for incoming images, uses Google's Gemini 2.5 Flash model (via `google-genai`) to analyze whether the image fits a "boomer-style" morning/greeting image aesthetic, deletes offending messages, and posts a notification to the group.

---

## Technical Stack & Tooling
* **Package Manager & Environment:** `uv`
* **Python Target:** Python 3.14.3
* **Framework:** FastAPI
* **Server:** Uvicorn (`uvicorn[standard]`)
* **LLM Engine:** Google GenAI SDK (`google-genai` using `gemini-2.5-flash`)
* **HTTP Client:** `httpx`
* **Environment Management:** `python-dotenv`

---

## Architecture & Workflow
1. **Webhook Endpoint (`POST /webhook`):** Receives updates from the Telegram Bot API.
2. **Image Extractor:** Checks if `message` contains a `photo`. If true, fetches the highest-resolution photo file path via Telegram API and downloads the image bytes.
3. **Multimodal Evaluation:** Sends image bytes to Gemini 2.5 Flash with a structured prompt.
4. **Classification Logic:**
   * Evaluates if the image matches "boomer-style" characteristics (e.g., bright text, glitter/flowers, "Good Morning", "Happy Tuesday", coffee cups, religious/blessing images, decorative font overlay).
5. **Action Execution:**
   * If **True**: Calls Telegram `deleteMessage` API for the photo message, then calls `sendMessage` to notify the group.
   * If **False**: Returns `200 OK` and takes no further action.

---

## Environment Variables (`.env`)

Create or update `.env.example` file with the following variables:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_google_gemini_api_key_here
WEBHOOK_URL=[https://your-domain.com/webhook](https://your-domain.com/webhook)
PORT=8000