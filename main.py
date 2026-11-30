import discord
from discord.ext import commands
from discord import app_commands
import datetime
import random

TOKEN = "METTI_QUI_IL_TUO_TOKEN"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# DATABASE CASELLE
# True = aperta, False = chiusa dallo Staff
caselle_aperte = set()
caselle_chiuse_staff = set()

PREMI = {
    1: "☃️ Pupazzo di neve + 1000 soldi RP",
    2: "🍫 Cioccolata calda + Ruolo Natalizio",
    3: "🎄 Albero di Natale per la casa",
    4: "🦌 Renna + Veicolo Natalizio",
    5: "🎅 Visita di Babbo Natale in RP",
    6: "❄️ Neve in piazza per 1 giorno",
    7: "🔔 Campane di Natale",
    8: "🎁 Pacco misterioso",
    9: "⭐ Stella di Natale",
    10: "🕯️ Candele + Casa addobbata",
    11: "🧦 Calza piena di dolci",
    12: "🎬 Film di Natale in piazza",
    13: "🍬 Caramelle per tutti",
    14: "🎶 Coro di Natale",
    15: "🏠 Casa di Pan di Zenzero",
    16: "🧝 Folletto aiutante per 1 giorno",
    17: "🎠 Giostra di Natale",
    18: "📬 Lettera di Babbo Natale",
    19: "🎻 Musica Natalizia",
    20: "🛷 Slitta di Babbo Natale",
    21: "🍪 Biscotti di Natale",
    22: "🎡 Mercatino di Natale",
    23: "🌟 Vigilia Speciale",
    24: "🎄 Vigilia di Natale - Cena in RP",
    25: "🎅🎁 NATALE - PREMIO FINALE LEGGENDARIO!",
}

# ============ VIEW APERTURA CASELLA ============
class AperturaView(discord.ui.View):
    def __init__(self, utente):
        super().__init__(timeout=120)
        self.utente = utente
        self.casella_scelta = None

    @discord.ui.select(
        placeholder="🎄 Tocca 1 casella...",
        min_values=1, max_values=1,
        options=[discord.SelectOption(label=f"Casella {i}", description=f"Giorno {i} Dicembre" if i != 25 else "NATALE!", emoji="🎁") for i in range(1, 26)]
    )
    async def scegli_casella(self, interaction: discord.Interaction, select: discord.ui.Select):
        if interaction.user.id != self.utente.id:
            await interaction.response.send_message("Non è il tuo pannello!", ephemeral=True)
            return
        self.casella_scelta = int(select.values[0])
        await interaction.response.send_message(f"Hai scelto la **Casella {self.casella_scelta}**! Ora premi **APRI** 👇", ephemeral=True)

    @discord.ui.button(label="🎁 APRI", style=discord.ButtonStyle.blurple, emoji="🎄")
    async def apri_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.utente.id:
            await interaction.response.send_message("Non è il tuo pannello!", ephemeral=True)
            return
        if self.casella_scelta is None:
            await interaction.response.send_message("Prima scegli 1 casella! 👆", ephemeral=True)
            return

        n = self.casella_scelta

        if n in caselle_chiuse_staff:
            await interaction.response.send_message(f"❌ Casella {n} è CHIUSA dallo Staff! X rossa!", ephemeral=True)
            return
        if n in caselle_aperte:
            await interaction.response.send_message(f"⚠️ Casella {n} già aperta!", ephemeral=True)
            return

        caselle_aperte.add(n)
        premio = PREMI.get(n, "🎁 Sorpresa!")
        e = discord.Embed(title=f"🎉 HAI APERTO LA CASELLA {n}! 🎉", description=f"| **Utente:** {interaction.user.mention}\n\n| **Casella:** {n}\n\n| **Premio:** {premio}\n\n| **Firma:** *Fondazione di Como RolePlay*\n\n| **Firma:** *Fondazione di Nord Italy RP*", color=0xFF0000)
        e.set_footer(text="Calendario dell'Avvento - Castrezzato RP")
        await interaction.response.send_message(embed=e, ephemeral=True)
        self.stop()

# ============ COMANDI ============

@bot.event
async def on_ready():
    print(f"Bot online come {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizzati {len(synced)} comandi")
    except Exception as e:
        print(e)

@bot.tree.command(name="pannello", description="Manda il pannello ufficiale del Calendario")
async def pannello(interaction: discord.Interaction):
    e = discord.Embed(title="🎄 CALENDARIO DELL'AVVENTO UFFICIALE 🎄", description="| **Nome evento:** Calendario dell'Avvento\n\n| **Server:** Castrezzato RP\n\n| **Data inizio:** 29/11/2026 ore 21:50\n\n| **Data fine:** 25/12/2026\n\n| 🔴 **Motivazioni Evento** 🔴\n\n| 🔴 1. Portare il Natale a Castrezzato RP.\n\n| 🔴 2. Unire tutte le fazioni in piazza.\n\n| 🔴 3. Premiare chi e stato buono e attivo.\n\n| 🔴 4. 25 giorni di eventi, storie e sorprese.\n\n| **Come funziona:** Usa /apertura casella, scegli la casella del giorno e scopri la sorpresa!\n\n| **Regole:** Solo la casella del giorno. Le future sono BLOCCATE. Ogni apertura viene registrata. Se una casella e CHIUSA dallo Staff, ha la X rossa.\n\n| **Cosa troverai:** Neve, luci, cioccolata calda, Mercatino, renne, folletti, pupazzi di neve, film di Natale, campane, Vigilia e Natale!\n\n| **L' Alta Fondazione chiede la presa visione di ogni cittadino ✅.**\n\n| **Firma:** *Fondazione di Como RolePlay*\n\n| **Firma:** *Fondazione di Nord Italy RP*\n\n| @everyone - @here", color=0x8B00FF)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="apertura", description="Apri 1 casella del calendario - solo tu lo vedi")
@app_commands.describe(casella="Quale casella vuoi aprire?")
async def apertura(interaction: discord.Interaction):
    e = discord.Embed(title="🎄 APRI LA TUA CASELLA 🎄", description=f"| Ciao {interaction.user.mention}!\n\n| **Scegli 1 casella** dal menu qui sotto.\n\n| Poi premi il bottone **🎁 APRI**\n\n| Solo tu vedi questo pannello!\n\n| **Firma:** *Fondazione di Como RolePlay*", color=0x8B00FF)
    view = AperturaView(interaction.user)
    await interaction.response.send_message(embed=e, view=view, ephemeral=True)

@bot.tree.command(name="regalo", description="Dai un regalo a un utente")
@app_commands.describe(utente="A chi dai il regalo?", regalo="Che regalo?")
async def regalo(interaction: discord.Interaction, utente: discord.Member, regalo: str):
    e = discord.Embed(title="🎁 REGALO DI NATALE 🎁", description=f"| **Da:** {interaction.user.mention}\n\n| **A:** {utente.mention}\n\n| **Regalo:** {regalo}\n\n| **Firma:** *Fondazione di Como RolePlay*", color=0x00FF00)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="chiusura", description="Chiudi una casella (Solo Staff)")
@app_commands.describe(casella="Numero casella da chiudere")
async def chiusura(interaction: discord.Interaction, casella: int):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("Non hai permessi Staff!", ephemeral=True)
        return
    caselle_chiuse_staff.add(casella)
    await interaction.response.send_message(f"❌ Casella {casella} CHIUSA con X rossa dallo Staff!", ephemeral=True)

@bot.tree.command(name="ora", description="Vedi che ora è a Castrezzato")
async def ora(interaction: discord.Interaction):
    adesso = datetime.datetime.now().strftime("%H:%M:%S - %d/%m/%2026")
    await interaction.response.send_message(f"🕐 Ora a Castrezzato: **{adesso}**", ephemeral=True)

bot.run(TOKEN)
