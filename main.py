import logging
import random
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from config import settings
from classifier import is_boomer_image
from telegram_service import get_file_url, download_file, delete_message, send_message


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOOMER_DELETE_MESSAGES = [
    "🗑️ Another 'Good Morning' masterpiece bites the dust — your aunt would be proud.",
    "✨ Deleted: a glitter explosion disguised as a greeting. You're welcome.",
    "☕ That coffee cup sunrise didn't survive the night shift. Gone.",
    "🌸 Floral border? Check. Blessed day? Check. Deleted? Check.",
    "📸 Grandma's forward chain just got cut. No 'Happy Tuesday' for you.",
    "🕊️ Blessings returned to sender — this group runs on caffeine, not glitter.",
    "🌅 Another motivational sunrise blocked. Rise and grind without the JPEG.",
    "💐 That inspirational quote card? Recycled. Your feed stays clean.",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    webhook_url = f"{settings.WEBHOOK_URL}/webhook"
    async with __import__("httpx").AsyncClient() as client:
        try:
            response = await client.post(
                f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/setWebhook",
                json={"url": webhook_url},
            )
            response.raise_for_status()
            logger.info(f"Webhook registered: {webhook_url}")
        except Exception as e:
            logger.error(f"Failed to register webhook: {e}")
    yield


app = FastAPI(title="Boomer Image Filter Bot", lifespan=lifespan)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/webhook")
async def webhook_handler(request: Request):
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(
            {"status": "error", "detail": "Invalid JSON"}, status_code=400
        )

    message = payload.get("message") or payload.get("edited_message")
    if not message:
        return {"status": "ignored"}

    photo = message.get("photo")
    if not photo:
        return {"status": "ignored"}

    chat_id = message.get("chat", {}).get("id")
    message_id = message.get("message_id")

    if not chat_id or not message_id:
        return {"status": "ignored"}

    highest_res_photo = photo[-1]
    file_id = highest_res_photo.get("file_id")

    try:
        file_url = await get_file_url(file_id)
        image_bytes = await download_file(file_url)
    except Exception as e:
        logger.error(f"Failed to download image: {e}")
        return {"status": "error", "detail": "Download failed"}

    is_boomer = await is_boomer_image(image_bytes)

    if is_boomer:
        deleted = await delete_message(chat_id, message_id)
        if deleted:
            await send_message(
                chat_id,
                random.choice(BOOMER_DELETE_MESSAGES),
            )
        else:
            logger.warning(f"Failed to delete message {message_id} in chat {chat_id}")

    return {"status": "processed"}
