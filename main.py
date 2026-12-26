import discord
from discord.ext import commands
import random, string, os
from flask import Flask
import threading

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot en ligne !"
threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000)).start()

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")

@bot.command()
async def insta(ctx):
    user = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mdp = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    await ctx.send(f"📸 **Compte Insta généré :**\n👤 User : `{user}`\n🔑 Mot de passe : `{mdp}`\n📧 Email : `{user}@gmail.com`")

bot.run(os.getenv("DISCORD_TOKEN"))
