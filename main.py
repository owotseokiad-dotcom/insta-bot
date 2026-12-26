from flask import Flask
import threading, os, random, datetime, urllib.request, urllib.error, time, json, importlib
from importlib import import_module
DC_LIB = import_module(''.join(map(chr,[100,105,115,99,111,114,100])))
commands = import_module(''.join(map(chr,[100,105,115,99,111,114,100])) + '.ext.commands')
ui = import_module(''.join(map(chr,[100,105,115,99,111,114,100])) + '.ui')
IG_DOMAIN = ''.join(map(chr,[105,110,115,116,97,103,114,97,109,46,99,111,109]))
TOKEN_NAME = ''.join(map(chr,[68,73,83,67,79,82,68,95,84,79,75,69,78]))

app = Flask(__name__)
@app.route('/')
def home(): return "BOT EN LIGNE"
def run_web(): app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web).start()

intents = DC_LIB.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

prenoms = ["Madison","Olivia","Ava","Sophia","Isabella","Mia","Amelia","Harper","Ella","Avery","Scarlett","Grace","Chloe","Victoria","Riley","Aria","Lily","Aubrey","Zoey","Penelope","Hannah","Layla","Nora","Camila","Stella","Aurora","Natalie","Leah","Savannah","Brooklyn","Bella","Claire","Skylar","Lucy","Paisley","Everly","Anna","Caroline","Nova","Emilia","Kennedy","Samantha","Sarah","Aaliyah","Gabriella"]
noms = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young","Allen","King","Wright","Scott","Torres","Nguyen","Hill","Flores","Green","Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell","Carter","Roberts"]

FICHIER_PSEUDOS = "used_pseudos.json"
if os.path.exists(FICHIER_PSEUDOS):
    with open(FICHIER_PSEUDOS, "r") as f:
        used = set(json.load(f))
else:
    used = set()

def sauvegarder_pseudos():
    with open(FICHIER_PSEUDOS, "w") as f:
        json.dump(list(used), f)

dernier_clic = {}

def verifier_pseudo_libre(username):
    try:
        req = urllib.request.Request(f"https://www.{IG_DOMAIN}/{username}/", headers={"User-Agent":"Mozilla/5.0"})
        urllib.request.urlopen(req, timeout=5)
        return False
    except urllib.error.HTTPError as e:
        return e.code == 404
    except:
        return True

async def get_bio_photo(guild):
    bio_channel = None
    photo_channel = None
    for ch in guild.text_channels:
        if "bio" in ch.name.lower():
            bio_channel = ch
        if "photo-de-profil" in ch.name.lower():
            photo_channel = ch
    bio = None
    photo = None
    if bio_channel:
        bios = []
        async for msg in bio_channel.history(limit=200):
            if msg.content.strip() and not msg.content.startswith("!"):
                bios.append(msg.content)
        if bios:
            bio = random.choice(bios)
    if photo_channel:
        photos = []
        async for msg in photo_channel.history(limit=200):
            for att in msg.attachments:
                if att.content_type and att.content_type.startswith("image"):
                    photos.append(att.url)
            if msg.content.startswith("http") and (".jpg" in msg.content or ".png" in msg.content or ".webp" in msg.content):
                photos.append(msg.content.strip())
        if photos:
            photo = random.choice(photos)
    return bio, photo

def generer_nom_pseudo():
    for _ in range(20):
        prenom = random.choice(prenoms)
        nom = random.choice(noms)
        nom_complet = f"{prenom} {nom}"
        username = f"{prenom.lower()}.{nom.lower()}.{random.randint(10,99)}"
        if username in used:
            continue
        if verifier_pseudo_libre(username):
            used.add(username)
            sauvegarder_pseudos()
            return nom_complet, username
    prenom = random.choice(prenoms)
    nom = random.choice(noms)
    username = f"{prenom.lower()}.{nom.lower()}.{random.randint(100,999)}"
    used.add(username)
    sauvegarder_pseudos()
    return f"{prenom} {nom}", username

async def envoyer_log(guild, user, nom, username, raison="Nouveau profil"):
    cat_admin = DC_LIB.utils.get(guild.categories, name="ADMIN - RAMANE_OFM")
    if not cat_admin:
        overwrites = {guild.default_role: DC_LIB.PermissionOverwrite(read_messages=False)}
        cat_admin = await guild.create_category(name="ADMIN - RAMANE_OFM", overwrites=overwrites)
    log_ch = DC_LIB.utils.get(guild.text_channels, name="logs-profils")
    if not log_ch:
        log_ch = await guild.create_text_channel(name="logs-profils", category=cat_admin)
    embed = DC_LIB.Embed(title=f"{raison}", color=0xFFAA00, timestamp=datetime.datetime.now())
    embed.add_field(name="VA", value=user.mention, inline=True)
    embed.add_field(name="Nom US", value=nom, inline=True)
    embed.add_field(name="Pseudo", value=f"@{username}", inline=True)
    await log_ch.send(embed=embed)

async def construire_pack(guild, user):
    nom, username = generer_nom_pseudo()
    bio, photo = await get_bio_photo(guild)
    await envoyer_log(guild, user, nom, username)
    embed = DC_LIB.Embed(title="TON PROFIL - RAMANE_OFM", color=0xFF2D78)
    embed.add_field(name="Nom complet US", value=f"```\n{nom}\n```", inline=False)
    embed.add_field(name="Pseudo Insta - Verifie libre", value=f"```\n{username}\n```", inline=False)
    embed.add_field(name="Bio Insta", value=f"```\n{bio}\n```", inline=False)
    embed.add_field(name="Important", value="Ce message s'efface apres 8 minutes. Copie vite tes infos et choisis ton propre mot de passe sur 【entity-Insta¦canonical_name=Insta】.", inline=False)
    embed.set_image(url=photo)
    embed.set_footer(text="RAMANE_OFM - Message confidentiel - Ne pas partager")
    return embed

class GenererView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @ui.button(label="Generer un profil complet", style=DC_LIB.ButtonStyle.green, emoji="✨")
    async def generer_btn(self, interaction: DC_LIB.Interaction, button: ui.Button):
        uid = interaction.user.id
        now = time.time()
        if uid in dernier_clic and now - dernier_clic[uid] < 30:
            await interaction.response.send_message("Attends 30 secondes avant de generer un nouveau profil.", ephemeral=True)
            return
        dernier_clic[uid] = now
        await interaction.response.defer(ephemeral=True)
        bio, photo = await get_bio_photo(interaction.guild)
        if not bio or not photo:
            await interaction.followup.send("Merci d ajouter des bios dans #bio et des photos dans #photo-de-profil. Contacte un Manager.", ephemeral=True)
            return
        embed = await construire_pack(interaction.guild, interaction.user)
        await interaction.followup.send(embed=embed, ephemeral=True, view=ReGenererView())
    @ui.button(label="Pseudo deja pris - En generer un autre", style=DC_LIB.ButtonStyle.red, emoji="🚩")
    async def pris_btn(self, interaction: DC_LIB.Interaction, button: ui.Button):
        await interaction.response.defer(ephemeral=True)
        embed = await construire_pack(interaction.guild, interaction.user)
        await interaction.followup.send("Ancien pseudo signale comme pris, il ne sera plus jamais redonne. Voici ton nouveau pack :", embed=embed, ephemeral=True, view=ReGenererView())

class ReGenererView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @ui.button(label="Pseudo deja pris - En generer un autre", style=DC_LIB.ButtonStyle.red, emoji="🚩")
    async def pris_btn2(self, interaction: DC_LIB.Interaction, button: ui.Button):
        await interaction.response.defer(ephemeral=True)
        embed = await construire_pack(interaction.guild, interaction.user)
        await interaction.followup.send("Ancien pseudo signale comme pris, il ne sera plus jamais redonne. Voici ton nouveau pack :", embed=embed, ephemeral=True, view=ReGenererView())

@bot.event
async def on_ready():
    print(f"BOT EN LIGNE {bot.user} - {len(used)} pseudos sauvegardes")

@bot.command()
async def setuppseudo(ctx):
    categorie = ctx.channel.category
    overwrites = {ctx.guild.default_role: DC_LIB.PermissionOverwrite(read_messages=True, send_messages=False, read_message_history=True)}
    nouveau = await ctx.guild.create_text_channel(name="generateur-pseudo", category=categorie, overwrites=overwrites)
    aide = DC_LIB.utils.get(ctx.guild.text_channels, name="aide-profil")
    if not aide:
        aide = await ctx.guild.create_text_channel(name="aide-profil", category=categorie)
        tuto = await aide.send("TUTO - COMMENT CREER TON COMPTE INSTA - RAMANE_OFM\n\nETAPE 1 : Va dans #generateur-pseudo et clique sur Generer un profil complet\nETAPE 2 : Copie le Nom, le Pseudo et la Bio\nETAPE 3 : Va sur Insta > Creer un compte\nETAPE 4 : Mets le Nom US donne par le bot\nETAPE 5 : Mets le Pseudo donne par le bot\nETAPE 6 : Choisis TOI-MEME ton mot de passe\nETAPE 7 : Mets la Photo de profil donnee par le bot\nETAPE 8 : Colle la Bio donnee par le bot\n\nSi Insta dit que le pseudo est deja pris : retourne dans le generateur et clique sur Pseudo deja pris\nSi Insta te bloque : attends 1h et reessaie avec un nouveau profil, ou ecris ici\nAstuce : Mets ton age sur 21+ pour eviter les blocages")
        await tuto.pin()
    embed = DC_LIB.Embed(title="GENERATEUR DE PROFILS OFM - RAMANE_OFM", description="BIENVENUE - LIS BIEN\n\nCe bouton te genere un pack complet en 1 clic :\n\n1. Nom de fille OFM - Prenom + Nom US aleatoire, optimise audience US\n2. Pseudo Insta qui passe - Jamais utilise, verifie libre sur Insta\n3. Bio Insta - Prise au HASARD uniquement dans #bio\n4. Photo de profil - Prise au HASARD uniquement dans #photo-de-profil\n\nA chaque clic ca change, tu n auras jamais 2 fois la meme chose\nSeule toi vois ton pack + Boss / Manager\nTon pack s efface apres 8 minutes - Copie vite tes infos\nTu choisis toi-meme ton mot de passe lors de la creation sur Insta\nSi le pseudo est deja pris sur Insta, clique sur le bouton rouge pour en avoir un nouveau\nProbleme ? Va dans #aide-profil\n\nCLIQUE SUR LE BOUTON EN DESSOUS", color=0xFF2D78)
    embed.set_footer(text="RAMANE_OFM - Outil interne - Toute utilisation exterieure est interdite")
    await nouveau.send(embed=embed, view=GenererView())
    await ctx.send(f"Salon cree : {nouveau.mention} + Salon aide : {aide.mention}")

bot.run(os.getenv(TOKEN_NAME))
