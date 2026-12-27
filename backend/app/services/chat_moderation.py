
from google import genai
from backend.app.core.config import settings


async def moderate_message(message: str) -> bool:

    # Basic validation
    if not message or not message.strip():
        return False

    if len(message) > 500:
        return False

    # Use Gemini when an API key is configured
    if settings.GEMINI_API_KEY:
        try:
            client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )

            prompt = f"""
            You are a cricket fan chat moderator.

            Review this message:
            {message}

            Return ONLY:
            ALLOW if appropriate.
            BLOCK if it contains abuse, hate speech,
            threats, harassment, or harmful content.
            """

            response = await client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            result = (response.text or "").strip().upper()

            return result == "ALLOW"

        except Exception as error:
            print("Gemini moderation error:", error)
            return False

    # No API key: allow ordinary messages during local development
    print("Gemini API key missing. Using basic validation.")
    return True
