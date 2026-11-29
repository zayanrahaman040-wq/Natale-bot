import discord
from discord.ext import commands
import os
import json
from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo
import asyncio

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ==================================================
# ⏰ COMINCIA DA 30/11 ALLE 9:30 ITALIA
# ==================================================
ITALIA = ZoneInfo("Europe/Rome")
INIZIO = datetime(2026, 11, 30, 9, 30, tzinfo=ITALIA)  # 30/11 09:30 Italia = GIORNO 01

STAFF_REGALI_IDS = [
    1570446082496943446,
    157044612371184902,
    15709705763999002,
]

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
    """Quale casella si può aprire ORA?"""
    ora = ora_italia()
    # Se è prima del 30/11 09:30 -> 0 = non ancora iniziato
    if ora < INIZIO:
        return 0
    # Giorni passati da 30/11 09:30
    # Esempio: 30/11 09:30 = Giorno 1, 01/12 09:30 = Giorno 2
    delta = ora - INIZIO
    giorno = delta.days + 1
    # Se sono le 08:00 del 01/12, delta.days è ancora 0 -> Giorno 1 giusto!
    # Perché INIZIO è 09:30, quindi fino alle 09:30 del 01/12 sei ancora Giorno 1
    return min(giorno, 25)

def ora_prossima_casella(giorno):
    """Quando si sblocca una casella?"""
    return INIZIO + timedelta(days=giorno-1)

# ==================================================
# 🎄 CASELLE CASTREZZATO RP
# ==================================================
CASELLE = {
    1: ("🎄", "Oggi è il primo giorno! L'aria si fa frizzante a Castrezzato e le prime luci iniziano a brillare!"),
    2: ("🎅", "I primi fiocchi di neve si posano sui tetti: copritevi bene prima delle vostre prossime scene RP!"),
    3: ("🦌", "È il momento perfetto per una pausa al bar con una cioccolata calda fumante."),
    4: ("🎁", "La prima candela è accesa: anche nelle zone più oscure brilla una scintilla di festa."),
    5: ("🎄", "Tracce misteriose fuori città... sono già arrivate le renne?"),
    6: ("🎅", "Preparate gli inventari e appendete le calze: i folletti osservano chi si comporta bene!"),
    7: ("🦌", "Il suono delle campanelle risuona in piazza. Radunate la vostra fazione!"),
    8: ("🎁", "Buona Immacolata! È ora di addobbare case e negozi in giro per il server."),
    9: ("🎄", "Profumo di biscotti allo zenzero... occhio a non farvi rubare le provviste!"),
    10: ("🎅", "Chi costruirà il pupazzo di neve più epico nella prossima sessione?"),
    11: ("🦌", "La piazza si illumina! Fate un giro al Mercatino!"),
    12: ("🎁", "Le renne si allenano per la grande notte. Voi siete pronti?"),
    13: ("🎄", "Serata film di Natale in RP: chi porta i popcorn?"),
    14: ("🎅", "Babbo Natale è passato in città... ha lasciato qualcosa per te?"),
    15: ("🦌", "Giornata di regali: scambiate un pensiero con un altro giocatore!"),
    16: ("🎁", "Neve, luci e musica: Castrezzato è più magica che mai!"),
    17: ("🎄", "Preparate i costumi: sta arrivando la grande festa!"),
    18: ("🎅", "Ultimi giorni per le compere: il Mercatino vi aspetta!"),
    19: ("🦌", "Il camino è acceso, la cioccolata è pronta. Raccontate la vostra storia!"),
    20: ("🎁", "Vigilia vicina! Chi sarà il più buono di Castrezzato?"),
    21: ("🎄", "La magia è ovunque: fate un desiderio sotto l'albero di piazza!"),
    22: ("🎅", "Le campane suonano: è quasi Natale!"),
    23: ("🦌", "Ultima notte prima della Vigilia: preparate tutto!"),
    24: ("🎁", "VIGILIA DI NATALE! Buon Natale Castrezzato RP! ❤️"),
    25: ("🎄", "NATALE! Buon Natale a tutta Castrezzato RP! ❤️ Grazie per aver giocato con noi!"),
}

# ==================================================
# /setup_natale - EMBED + SONDAGGIO COME SARDEGNA
# ==================================================
@bot.tree.command(name="setup_natale", description="Crea Calendario Avvento Castrezzato RP")
async def setup_natale(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Solo admin!", ephemeral=True)
        return

    await interaction.response.send_message("🎄 Creo Calendario... ⏳", ephemeral=True)
    guild = interaction.guild

    categoria = await guild.create_category("🎄・CALENDARIO-DELL-AVVENTO")
    canale = await guild.create_text_channel("🎄・┃calendario-dell-avvento", category=categoria)

    # EMBED PRINCIPALE - COME SCREENSHOT
    embed = discord.Embed(
        title="🎄 Calendario dell'avvento",
        description=(
            "L'atmosfera natalizia è arrivata a Castrezzato!\n\n"
            "A partire dal **30/11 alle 09:30** fino alla **Vigilia di Natale**, apri ogni giorno una **nuova casella** del nostro **Calendario dell'Avvento** per scoprire fantastiche sorprese.\n\n"
            "Niente spoiler riguardo a cosa si nasconde nelle caselle!\n\n"
            "📌 **Come partecipare:**\n"
            "Clicca il pulsante qui sotto ogni giorno alle **09:30**! Se ti dimentichi non preoccuparti, puoi aprire la casella dimenticata quando vuoi.\n\n"
            f"⏰ **COMINCIA: 30/11 alle 09:30 Italia!**\n"
            f"📅 Oggi: {ora_italia().strftime('%d/%m %H:%M')} - Casella aperta: {giorno_corrente():02d}\n\n"
            "*Preparati a vivere la magia del Natale su Castrezzato RP!* 🎅✨"
        ),
        color=0x8B00FF
    )
    embed.set_footer(text="CASTREZZATO RP • Calendario dell'Avvento")

    await canale.send(embed=embed)

    # SONDAGGI COME SCREENSHOT - 3 sondaggi perché Discord ha limite 10 risposte
    # Sondaggio 1: 1-10
    poll1 = discord.Poll(
        question="Apri una casella 🎁",
        duration=24*30,
        multiple=True,
        answers=[discord.PollAnswer(text=f"Casella {i} - {CASELLE[i][0]}") for i in range(1, 11)]
    )
    await canale.send(poll=poll1)

    # Sondaggio 2: 11-20
    poll2 = discord.Poll(
        question="Apri una casella 🎁",
        duration=24*30,
        multiple=True,
        answers=[discord.PollAnswer(text=f"Casella {i} - {CASELLE[i][0]}") for i in range(11, 21)]
    )
    await canale.send(poll=poll2)

    # Sondaggio 3: 21-25
    poll3 = discord.Poll(
        question="Apri una casella 🎁",
        duration=24*30,
        multiple=True,
        answers=[discord.PollAnswer(text=f"Casella {i} - {CASELLE[i][0]}") for i in range(21, 26)]
    )
    await canale.send(poll=poll3)

    # BOTTONE MERCATINO VERDE
    view = discord.ui.View(timeout=None)
    btn = discord.ui.Button(label="🎁 Mercatino di Natale", style=discord.ButtonStyle.success, custom_id="mercatino")
    async def mercatino_callback(interaction: discord.Interaction):
        await interaction.response.send_message("🎄 Benvenuto al Mercatino di Natale di Castrezzato RP! Vai in #mercatino-di-natale!", ephemeral=True)
    btn.callback = mercatino_callback
    view.add_item(btn)
    await canale.send(view=view)

    await interaction.followup.send(f"✅ FATTO! Comincia 30/11 alle 09:30 Italia! Ora è {ora_italia().strftime('%d/%m %H:%M')} - Casella {giorno_corrente():02d}", ephemeral=True)

# ==================================================
# /casella - Apri casella con controllo 09:30 Italia
# ==================================================
@bot.tree.command(name="casella", description="Apri una casella")
async def casella(interaction: discord.Interaction, numero: int):
    ora = ora_italia()
    giorno_now = giorno_corrente()

    if numero < 1 or numero > 25:
        await interaction.response.send_message("❌ Casella da 1 a 25!", ephemeral=True)
        return

    # NON È ANCORA INIZIATO?
    if ora < INIZIO:
        await interaction.response.send_message(f"❌ NON È ANCORA INIZIATO!\nComincia **30/11 alle 09:30 Italia**!\nOra sono le {ora.strftime('%H:%M')} del {ora.strftime('%d/%m')} - Manca ancora!", ephemeral=True)
        return

    # TROPPO PRESTO PER QUESTA CASELLA?
    if numero > giorno_now:
        prossimo = ora_prossima_casella(numero)
        await interaction.response.send_message(f"❌ NON SI PUÒ!\nOggi è Casella {giorno_now:02d} (sono le {ora.strftime('%H:%M')}).\nLa Casella {numero:02d} si sblocca il **{prossimo.strftime('%d/%m alle %H:%M')} Italia**! 🎄", ephemeral=True)
        return

    # OK - SE È VECCHIA SI PUÒ APRIRE QUANDO VUOI (come Sardegna)
    emoji, testo = CASELLE[numero]
    embed = discord.Embed(
        title=f"Casella {numero:02d} - {emoji} APERTA! 🎁",
        description=testo,
        color=0xFF0000
    )
    embed.set_footer(text=f"IL NATALE CASTREZZATO RP ❤️ • Aperta il {ora.strftime('%d/%m alle %H:%M')}")

    await interaction.response.send_message(embed=embed, ephemeral=True)

    # Manda richiesta ai 3 staff come prima
    db = carica_db()
    chiave = f"{interaction.user.id}_{numero}"
    if chiave not in db:
        db[chiave] = True
        salva_db(db)
        embed_staff = discord.Embed(
            title=f"🎁 {interaction.user.name} ha aperto Casella {numero:02d}",
            description=f"**Utente:** {interaction.user.mention}\n**ID:** `{interaction.user.id}`\n**Casella:** {numero:02d}\n**Ora:** {ora.strftime('%d/%m %H:%M')} Italia",
            color=0xFF0000
        )
        for staff_id in STAFF_REGALI_IDS:
            try:
                membro = await bot.fetch_user(staff_id)
                await membro.send(embed=embed_staff)
            except:
                pass

# ==================================================
# /ora - Che ora vede il bot in Italia?
# ==================================================
@bot.tree.command(name="ora", description="Vedi che ora è in Italia per il bot")
async def ora_cmd(interaction: discord.Interaction):
    ora = ora_italia()
    await interaction.response.send_message(
        f"🇮🇹 Ora Italia: **{ora.strftime('%d/%m/%Y %H:%M:%S')}**\n"
        f"🎁 Casella aperta ora: **{giorno_corrente():02d}**\n"
        f"⏰ Inizio: **30/11 alle 09:30 Italia**\n"
        f"⏭️ Prossima casella {giorno_corrente()+1:02d}: **{ora_prossima_casella(giorno_corrente()+1).strftime('%d/%m alle %H:%M')}**",
        ephemeral=True
    )

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"🎄 Bot online - Ora Italia: {ora_italia()} - Casella: {giorno_corrente()}")

bot.run(TOKEN)
