import json
from google import genai
from google.genai import types

from config import settings


client = genai.Client(api_key=settings.GEMINI_API_KEY)

BOOMER_PROMPT = (
    "Analyze this image. Determine if it is a \"boomer-style\" greeting or message image. "
    "Characteristics include: text overlays like \"Good Morning\", \"Have a blessed day\", "
    "\"Happy Weekend\", bright floral borders, glitter effects, stock coffee cups, "
    "landscape backgrounds with decorative text, or overly sentimental inspirational quotes "
    "formatted as an image card. "
    "Respond ONLY with JSON format: {\"is_boomer\": true} or {\"is_boomer\": false}."
)


async def is_boomer_image(image_bytes: bytes) -> bool:
    try:
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                BOOMER_PROMPT,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )

        result = json.loads(response.text or "{}")
        return bool(result.get("is_boomer", False))

    except Exception:
        return False