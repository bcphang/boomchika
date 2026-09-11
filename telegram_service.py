import httpx

from config import settings


TELEGRAM_API_BASE = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"


async def get_file_url(file_id: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TELEGRAM_API_BASE}/getFile",
            params={"file_id": file_id},
        )
        response.raise_for_status()
        data = response.json()
        file_path = data["result"]["file_path"]
        return f"https://api.telegram.org/file/bot{settings.TELEGRAM_BOT_TOKEN}/{file_path}"


async def download_file(file_url: str) -> bytes:
    async with httpx.AsyncClient() as client:
        response = await client.get(file_url)
        response.raise_for_status()
        return response.content


async def delete_message(chat_id: int | str, message_id: int) -> bool:
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{TELEGRAM_API_BASE}/deleteMessage",
                json={"chat_id": chat_id, "message_id": message_id},
            )
            response.raise_for_status()
            return response.json().get("ok", False)
        except httpx.HTTPStatusError:
            return False


async def send_message(chat_id: int | str, text: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{TELEGRAM_API_BASE}/sendMessage",
            json={"chat_id": chat_id, "text": text},
        )
        response.raise_for_status()
        return response.json()