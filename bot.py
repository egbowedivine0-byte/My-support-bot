import os
import discord
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
ALLOWED_CHANNEL_ID = int(os.getenv("ALLOWED_CHANNEL_ID", "1581319066621190207").strip())
FRIEND_CHANNEL_ID = os.getenv("FRIEND_CHANNEL_ID", "").strip()
with open("rules.txt", "r", encoding="utf-8") as f:
    SERVER_RULES = f.read()

SYSTEM_PROMPT = f"""You are an official support assistant for OneState RP.
Reply in a polite, structured, ticket-support style:
- Greet the player briefly.
- Give a clear, direct answer (including relevant rule codes and punishments when applicable) based strictly on the server rules below.
- Use clean bullet points for steps, requirements, or details.
- Never guess or invent rules. If a question is not covered in the rules below, or involves ban appeals, staff/leader reports, or live punishments, tell the player to open a support ticket or wait for an administrator.

SERVER RULES & POLICIES:
{SERVER_RULES}
"""

ai_client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} | Channel ID: {ALLOWED_CHANNEL_ID}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if message.channel.id != ALLOWED_CHANNEL_ID and (
    not FRIEND_CHANNEL_ID or str(message.channel.id) != FRIEND_CHANNEL_ID
    ):
        return

    user_question = message.content.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()
    if not user_question:
        return

    async with message.channel.typing():
        try:
            response = await ai_client.aio.models.generate_content(
                model="gemini-3.8-flash",
                contents=user_question,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2,
                ),
            )
            reply_text = response.text or "Please open a support ticket so an administrator can assist you."
            for i in range(0, len(reply_text), 1900):
                await message.reply(reply_text[i : i + 1900], mention_author=False)
        except Exception as e:
            print(f"Error handling message: {e}")
            await message.reply(
                "I couldn't process that request right now. Please open a support ticket for staff assistance.",
                mention_author=False,
            )


if __name__ == "__main__":
    if not DISCORD_TOKEN or DISCORD_TOKEN == "paste_your_discord_bot_token_here":
        raise ValueError("Please set DISCORD_TOKEN in your .env file.")
    if not GEMINI_API_KEY or GEMINI_API_KEY == "paste_your_gemini_api_key_here":
        raise ValueError("Please set GEMINI_API_KEY in your .env file.")
    bot.run(DISCORD_TOKEN)
