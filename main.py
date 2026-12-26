from flask import Flask
import threading, os, re
from importlib import import_module
DC_LIB = import_module(''.join(map(chr,[100,105,115,99,111,114,100])))
commands = import_module(''.join(map(chr,[100,105,115,99,111,114,100])) + '.ext.commands')
TOKEN_NAME = ''.join(map(chr,[68,73,83,67,79,82,68,95,84,79,75,69,78]))

app = Flask(__name__)
@app.route('/')
def home(): return "BOT EN LIGNE"
def run_web(): app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()

intents = DC_LIB.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"BOT EN LIGNE {bot.user}")

@bot.command()
async def setupbienvenue(ctx):
    categorie = ctx.channel.category
    bienvenue = DC_LIB.utils.get(ctx.guild.text_channels, name="bienvenue")
    if not bienvenue:
        bienvenue = await ctx.guild.create_text_channel(name="bienvenue", category=categorie)
    integration = DC_LIB.utils.get(ctx.guild.text_channels, name="integration")
    if not integration:
        integration = await ctx.guild.create_text_channel(name="integration", category=categorie)
    await ctx.send(f"Salons bienvenue crees : {bienvenue.mention} + {integration.mention}")

@bot.event
async def on_member_join(member):
    guild = member.guild
    try:
        categorie = DC_LIB.utils.get(guild.categories, name="INTEGRATION")
        if not categorie:
            categorie = await guild.create_category(name="INTEGRATION")

        overwrites = {
            guild.default_role: DC_LIB.PermissionOverwrite(read_messages=False),
            member: DC_LIB.PermissionOverwrite(read_messages=True, send_messages=True, read_message_history=True),
            guild.me: DC_LIB.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        for role in guild.roles:
            if role.name.lower() in ["admin", "manager", "boss", "staff", "moderateur"]:
                overwrites[role] = DC_LIB.PermissionOverwrite(read_messages=True, send_messages=True)

        nom_clean = re.sub(r'[^a-z0-9-]', '-', member.name.lower())
        nom_clean = re.sub(r'-+', '-', nom_clean).strip('-') or "va"
        nom_salon = f"integration-{nom_clean}"[:90]

        salon_prive = await guild.create_text_channel(name=nom_salon, category=categorie, overwrites=overwrites)

        await salon_prive.send(
            f"Bonjour et bienvenue {member.mention} 👋\n\n"
            "Nous sommes ravis de vous accueillir parmi nous.\n"
            "Vous venez de rejoindre une equipe serieuse, motivee et orientee resultats.\n\n"
            "Ce salon est prive, c'est ici que se fera votre integration.\n\n"
            "Pour valider votre integration, merci de repondre ici :\n"
            "1. Votre Nom + Prenom\n"
            "2. Votre pays\n"
            "3. Avez-vous deja de l'experience ?\n\n"
            "Un responsable vous contactera tres rapidement apres votre reponse.\n"
            "Merci pour votre professionnalisme, et encore bienvenue."
        )

        bienvenue_ch = DC_LIB.utils.get(guild.text_channels, name="bienvenue")
        if bienvenue_ch:
            await bienvenue_ch.send(f"👋 Bienvenue a {member.mention} dans l'agence ! Ton salon d'integration prive a ete cree : {salon_prive.mention}")

        role_nouveau = DC_LIB.utils.get(guild.roles, name="Nouveau")
        if role_nouveau:
            await member.add_roles(role_nouveau)

    except Exception as e:
        print(f"ERREUR on_member_join : {e}")

bot.run(os.getenv(TOKEN_NAME))
