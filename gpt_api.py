from openai import AsyncOpenAI  # Asinxron mijozni import qilish
from config import OPENAI_API_KEY

# Async mijoz yaratamiz
client = AsyncOpenAI(api_key=OPENAI_API_KEY)

async def ask_gpt(prompt: str) -> str:
    try:
        # 'await' qo'shiladi va asinxron metod chaqiriladi
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Siz foydalanuvchiga yordam beruvchi GPT botisiz."},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ Xatolik: {e}"