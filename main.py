import discord
from discord.ext import commands
import os
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# ==================================================
# ⚙️ VARIABLES - RAILWAY
# ==================================================
TOKEN = os.getenv("DISCORD_TOKEN")

STAFF_REGALI_IDS = [
    int(os.getenv("STAFF_1", "1239576497933647936")),
    int(os.getenv("STAFF_2", "1561150861646757939")),
    int(os.getenv("STAFF_3", "1543324063987015765")),
]

# ==================================================
# ⏰ INIZIO: 29/11 ALLE 21:50 ITALIA
# ==================================================
ITALIA = ZoneInfo("Europe/Rome")
INIZIO = datetime(2026, 11, 29, 21, 50, tzinfo=ITALIA)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

DB_FILE = "premi.json"

def carica_db():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def salva_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f)

def ora_italia():
    return datetime.now(ITALIA)

def giorno_corrente():
    ora = ora_italia()
    if ora < INIZIO:
        return 0
    delta = ora - INIZIO
    giorno = delta.days + 1
    return min(giorno, 25)

def ora_sblocco(giorno):
    return INIZIO + timedelta(days=giorno-1)

# ==================================================
# 🎄 TESTI CASELLE - SOLO CASTREZZATO, NO IMMAGINI
# ==================================================
CASELLE = {
    1: "Oggi è il primo giorno! L'aria si fa frizzante a Castrezzato e le prime luci iniziano a brillare!",
    2: "I primi fiocchi di neve si posano sui tetti: copritevi bene prima delle vostre prossime scene RP!",
    3: "È il momento perfetto per una pausa al bar con una cioccolata calda fumante.",
    4: "La prima candela è accesa: anche nelle zone più oscure brilla una scintilla di festa.",
    5: "Tracce misteriose fuori città... sono già arrivate le renne?",
    6: "Preparate gli inventari e appendete le calze: i folletti osservano chi si comporta bene!",
    7: "Il suono delle campanelle risuona in piazza. Radunate la vostra fazione!",
    8: "Buona Immacolata! È ora di addobbare case e negozi in giro per il server.",
    9: "Profumo di biscotti allo zenzero... occhio a non farvi rubare le provviste!",
    10: "Chi costruirà il pupazzo di neve più epico nella prossima sessione?",
    11: "La piazza si illumina! Fate un giro al Mercatino!",
    12: "Le renne si allenano per la grande notte. Voi siete pronti?",
    13: "Serata film di Natale in RP: chi porta i popcorn?",
    14: "Babbo Natale è passato in città... ha lasciato qualcosa per te?",
    15: "Giornata di regali: scambiate un pensiero con un altro giocatore!",
    16: "Neve, luci e musica: Castrezzato è più magica che mai!",
    17: "Preparate i costumi: sta arrivando la grande festa!",
    18: "Ultimi giorni per le compere: il Mercatino vi aspetta!",
    19: "Il camino è acceso, la cioccolata è pronta. Raccontate la vostra storia!",
    20: "Vigilia vicina! Chi sarà il più buono di Castrezzato?",
    21: "La magia è ovunque: fate un desiderio sotto l'albero di piazza!",
    22: "Le campane suonano: è quasi Natale!",
    23: "Ultima notte prima della Vigilia: preparate tutto!",
    24: "VIGILIA DI NATALE! Buon Natale Castrezzato RP! ❤️",
    25: "NATALE! Buon Natale a tutta Castrezzato RP! ❤️ Grazie per aver giocato con noi!",
}

# ==================================================
# 🎄 SELECT MENU COME TICKET KING - Select an option
# ==================================================
class SelectCaselle(discord.ui.Select):
    def __init__(self):
        options = []
        for giorno in range(1, 26):
            emoji = "🎁"
            if giorno > giorno_corrente():
                emoji = "🔒"
            options.append(
                discord.SelectOption(
                    label=f"{giorno:02d} - Casella Natale",
                    description=f"Apri la Casella {giorno:02d} di Castrezzato RP" if giorno <= giorno_corrente() else f"Si sblocca il {ora_sblocco(giorno).strftime('%d/%m alle %H:%M')}",
                    emoji=emoji,
                    value=str(giorno)
                )
            )
        super().__init__(
            placeholder="Select an option",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="select_casella"
        )

    async def callback(self, interaction: discord.Interaction):
        giorno = int(self.values[0])
        ora = ora_italia()
        giorno_now = giorno_corrente()
        user = interaction.user

        if ora < INIZIO:
            await interaction.response.send_message(
                f"❌ NON È ANCORA INIZIATO!\nComincia **29/11 alle 21:50 Italia**!\nOra sono le {ora.strftime('%H:%M')} del {ora.strftime('%d/%m')}",
                ephemeral=True
            )
            return

        if giorno > giorno_now:
            prossimo = ora_sblocco(giorno)
            await interaction.response.send_message(
                f"❌ NON SI PUÒ!\nOggi è Casella {giorno_now:02d} (sono le {ora.strftime('%H:%M')}).\nLa Casella {giorno:02d} si sblocca il **{prossimo.strftime('%d/%m alle %H:%M')} Italia**! 🎄",
                ephemeral=True
            )
            return

        db = carica_db()
        chiave = f"{user.id}_{giorno}"
        gia_preso = chiave in db
        if not gia_preso:
            db[chiave] = True
            salva_db(db)

        embed = discord.Embed(
            title=f"🎁 Casella {giorno:02d} - APERTA!",
            description=CASELLE[giorno],
            color=0xFF0000
        )
        embed.set_footer(text="CASTREZZATO RP")
        await interaction.response.send_message(embed=embed, ephemeral=True)

        if not gia_preso:
            embed_staff = discord.Embed(
                title=f"🎁 {user.name} ha aperto Casella {giorno:02d}",
                description=f"**Utente:** {user.mention}\n**ID:** `{user.id}`\n**Casella:** {giorno:02d}\n**Ora:** {ora.strftime('%d/%m %H:%M')} Italia",
                color=0xFF0000
            )
            embed_staff.set_footer(text="CASTREZZATO RP")
            for staff_id in STAFF_REGALI_IDS:
                try:
                    membro = await bot.fetch_user(staff_id)
                    await membro.send(embed=embed_staff)
                except:
                    pass

class ViewSelect(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelectCaselle())

# ==================================================
# 🎄 PANNELLO - 1 BOTTONE CHE APRE IL SELECT
# ==================================================
class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎁 APRI CALENDARIO", style=discord.ButtonStyle.success, custom_id="apri_calendario")
    async def apri(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🎄 Calendario dell'Avvento - Castrezzato RP",
            description=(
                f"📅 Oggi è **Casella {giorno_corrente():02d}**\n"
                f"⏰ Ora Italia: **{ora_italia().strftime('%d/%m %H:%M')}**\n\n"
                "Scegli qui sotto la casella da aprire!\n"
                "Le caselle vecchie puoi aprirle quando vuoi!"
            ),
            color=0x8B00FF
        )
        embed.set_footer(text="CASTREZZATO RP")
        await interaction.response.send_message(embed=embed, view=ViewSelect(), ephemeral=True)

# ==================================================
# /pannello - COMANDO PRINCIPALE
# ==================================================
@bot.tree.command(name="pannello", description="Manda il pannello Natale Castrezzato RP")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Solo admin!", ephemeral=True)
        return

    embed = discord.Embed(
        title="🎄 Calendario dell'avvento",
        description=(
            "L'atmosfera natalizia è arrivata a Castrezzato!\n\n"
            "A partire dal **29/11 alle 21:50** fino alla **Vigilia di Natale**, apri ogni giorno una **nuova casella** del nostro **Calendario dell'Avvento** per scoprire fantastiche sorprese.\n\n"
            "Niente spoiler riguardo a cosa si nasconde nelle caselle!\n\n"
            "📌 **Come partecipare:**\n"
            "Clicca il pulsante qui sotto ogni giorno alle **21:50**! Se ti dimentichi non preoccuparti, puoi aprire la casella dimenticata quando vuoi.\n\n"
            "*Preparati a vivere la magia del Natale su Castrezzato RP!* 🎅✨"
        ),
        color=0x8B00FF
    )
    embed.set_footer(text="CASTREZZATO RP")

    await interaction.channel.send(embed=embed, view=PannelloView())
    await interaction.response.send_message("✅ Pannello Natale mandato!", ephemeral=True)

# ==================================================
# /ora
# ==================================================
@bot.tree.command(name="ora", description="Vedi che ora è in Italia")
async def ora_cmd(interaction: discord.Interaction):
    ora = ora_italia()
    await interaction.response.send_message(
        f"🇮🇹 Ora Italia: **{ora.strftime('%d/%m/%Y %H:%M')}**\n"
        f"🎁 Casella aperta: **{giorno_corrente():02d}**\n"
        f"⏰ Inizio: **29/11 alle 21:50 Italia**",
        ephemeral=True
    )

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"🎄 Bot online - Ora Italia: {ora_italia()} - Casella: {giorno_corrente()}")

bot.run(TOKEN)
