### Step 1: Configuration & Environment Setup (`config.py`)
* Load environment variables using `python-dotenv`.
* Expose `TELEGRAM_BOT_TOKEN`, `GEMINI_API_KEY`, `WEBHOOK_URL`, and `PORT`.
* Raise a clear `ValueError` startup check if required keys (`TELEGRAM_BOT_TOKEN` or `GEMINI_API_KEY`) are missing.

### Step 2: Vision Classification Module (`classifier.py`)
* Initialize the Google GenAI client using `google-genai` with `GEMINI_API_KEY`.
* Implement an async function `is_boomer_image(image_bytes: bytes) -> bool`.
* Target model: `gemini-2.5-flash`.
* System / Vision Prompt requirements:
  > Analyze this image. Determine if it is a "boomer-style" greeting or message image. 
  > Characteristics include: text overlays like "Good Morning", "Have a blessed day", "Happy Weekend", bright floral borders, glitter effects, stock coffee cups, landscape backgrounds with decorative text, or overly sentimental inspirational quotes formatted as an image card.
  > Respond ONLY with JSON format: `{"is_boomer": true}` or `{"is_boomer": false}`.
* Parse the structured output and return the boolean flag safely.

### Step 3: Telegram Service (`telegram_service.py`)
Implement an async helper class or functions using `httpx.AsyncClient`:
* `get_file_url(file_id: str) -> str`: Calls Telegram `getFile` endpoint to resolve photo file paths.
* `download_file(file_path: str) -> bytes`: Downloads raw image bytes from Telegram servers.
* `delete_message(chat_id: int | str, message_id: int) -> bool`: Calls Telegram `deleteMessage`.
* `send_message(chat_id: int | str, text: str) -> dict`: Calls Telegram `sendMessage`.

### Step 4: FastAPI Application & Webhook Handler (`main.py`)
* Create the main FastAPI application instance.
* Include a `GET /health` endpoint returning `{"status": "ok"}`.
* Add a `lifespan` context manager to register the Telegram webhook using `WEBHOOK_URL + "/webhook"` on startup.
* Create `POST /webhook` endpoint:
  1. Parse incoming JSON payload from Telegram.
  2. Extract `chat_id`, `message_id`, and `photo` list from `message`.
  3. If no photo is present, return `{"status": "ignored"}` with HTTP 200.
  4. Select the photo with the highest resolution (last element in Telegram `photo` array).
  5. Fetch `file_id`, retrieve the file path, and download image bytes.
  6. Pass image bytes to `is_boomer_image()`.
  7. If `is_boomer == True`:
     * Call `delete_message(chat_id, message_id)`.
     * Call `send_message(chat_id, "⚠️ Boomer-style greeting image detected and automatically deleted.")`.
  8. Return `{"status": "processed"}` with HTTP 200.

### Step 5: README & Execution Instructions
Create or update `README.md` file explaining:
1. How to install Python 3.14.3 and manage virtual environments via `uv` (`uv python install 3.14.3`, `uv venv`, `uv sync`).
2. How to obtain a Gemini API key from Google AI Studio.
3. How to setup `@BotFather` (disable privacy mode and grant group admin deletion permissions).
4. How to run the app using `uv run uvicorn main:app --reload` and test webhooks via `ngrok`.

---

## Key Edge Cases to Handle
* **Bot Admin Privileges:** Wrap `delete_message` in a `try/except` block to log an error if the bot lacks "Delete Messages" permissions in the group.
* **Non-Photo Messages:** Skip text, stickers, documents, and system messages cleanly without throwing exceptions.
* **Gemini API Error Resilience:** If Gemini API fails or times out, default to keeping the image (`is_boomer = False`) to prevent accidental deletion during API downtime.