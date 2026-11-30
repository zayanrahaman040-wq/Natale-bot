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

# Canale dove il bot manda l'esito del regalo
CANALE_REGALI_ID = 1576702293242544289

# Firme permesse - SOLO QUESTE!
FIRME_PERMESSE = ["Zayan", "Venox", "Pablo"]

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
CHIUSURE_FILE = "chiusure.json"

def carica_db():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def salva_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f)

def carica_chiusure():
    try:
        with open(CHIUSURE_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def salva_chiusure(d):
    with open(CHIUSURE_FILE, "w") as f:
        json.dump(d, f)

def casella_chiusa(giorno):
    chiusure = carica_chiusure()
    info = chiusure.get(str(giorno))
    if not info:
        return None
    if info.get("until"):
        try:
            until = datetime.fromisoformat(info["until"])
            if datetime.now(ITALIA) >= until:
                del chiusure[str(giorno)]
                salva_chiusure(chiusure)
                return None
            return info
        except:
            return info
    return info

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
# 🎄 SELECT MENU CALENDARIO COME TICKET KING
# ==================================================
class SelectCaselle(discord.ui.Select):
    def __init__(self):
        options = []
        for giorno in range(1, 26):
            chiuso = casella_chiusa(giorno)
            emoji = "🎁"
            if chiuso:
                emoji = "⛔"
            elif giorno > giorno_corrente():
                emoji = "🔒"
            if chiuso and chiuso.get("until"):
                desc = f"⛔ CHIUSA! Sblocco: {datetime.fromisoformat(chiuso['until']).strftime('%d/%m alle %H:%M')}"
            elif chiuso:
                desc = "⛔ CHIUSA PERMANENTE"
            elif giorno <= giorno_corrente():
                desc = f"Apri la Casella {giorno:02d} di Castrezzato RP"
            else:
                desc = f"Si sblocca il {ora_sblocco(giorno).strftime('%d/%m alle %H:%M')}"
            options.append(
                discord.SelectOption(
                    label=f"{giorno:02d} - Casella Natale",
                    description=desc,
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

        chiuso = casella_chiusa(giorno)
        if chiuso:
            if chiuso.get("until"):
                until = datetime.fromisoformat(chiuso["until"])
                await interaction.response.send_message(
                    f"⛔ **CASELLA {giorno:02d} CHIUSA!**\nÈ stata chiusa dallo Staff.\nSi sblocca il **{until.strftime('%d/%m alle %H:%M')} Italia**.\nNon puoi aprirla ora! 🙏",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    f"⛔ **CASELLA {giorno:02d} CHIUSA PERMANENTE!**\nÈ stata chiusa dallo Staff per sempre.\nSolo lo Staff può sbloccarla!",
                    ephemeral=True
                )
            return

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
# /pannello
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

# ==================================================
# 🎁 /regalo - SPAWNA PANNELLO
# ==================================================
class ModalRegalo(discord.ui.Modal, title="🎁 Scrivi Regalo"):
    def __init__(self, view_ref):
        super().__init__()
        self.view_ref = view_ref
        self.regalo_input = discord.ui.TextInput(
            label="Regalo",
            placeholder="Scrivi qui il regalo... Es: 1x Auto, 50k, ecc.",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=500
        )
        self.add_item(self.regalo_input)
        self.firma_input = discord.ui.TextInput(
            label="Firma (Zayan / Venox / Pablo)",
            placeholder="Scrivi Zayan, Venox o Pablo - oppure lascia vuoto",
            required=False,
            max_length=20
        )
        self.add_item(self.firma_input)

    async def on_submit(self, interaction: discord.Interaction):
        view_ref = self.view_ref
        utente = view_ref.utente_scelto
        regalo = self.regalo_input.value.strip()
        firma_raw = self.firma_input.value.strip()

        if firma_raw == "":
            firma = "Senza firma"
        elif firma_raw in FIRME_PERMESSE:
            firma = firma_raw
        else:
            await interaction.response.send_message(
                f"❌ **FIRMA RIFIUTATA!**\nHai scritto `{firma_raw}`\n\nPuoi usare **SOLO:** `Zayan` / `Venox` / `Pablo`\nOppure lascia vuoto = Senza firma.\n\nEsempio `Zayan13` NON va bene! Riprova!",
                ephemeral=True
            )
            return

        if utente is None:
            await interaction.response.send_message("❌ Prima scegli l'utente!", ephemeral=True)
            return

        ora = ora_italia()
        autore = interaction.user

        embed_esito = discord.Embed(
            title="🎁 Regalo Inviato!",
            description=f"**A:** {utente.mention}\n**Da:** {autore.mention}\n**Regalo:** {regalo}\n**Firma:** {firma}\n**Ora:** {ora.strftime('%d/%m %H:%M')} Italia",
            color=0x00FF00
        )
        embed_esito.set_footer(text="CASTREZZATO RP - Sistema Regali")

        try:
            canale = bot.get_channel(CANALE_REGALI_ID) or await bot.fetch_channel(CANALE_REGALI_ID)
            await canale.send(embed=embed_esito)
        except Exception as e:
            print(f"Errore canale regali: {e}")

        embed_dm = discord.Embed(
            title="🎁 Hai ricevuto un Regalo!",
            description=f"**Regalo:** {regalo}\n\n**Firma:** {firma}\n\nBuon Natale da Castrezzato RP! 🎄",
            color=0xFF0000
        )
        embed_dm.set_footer(text="CASTREZZATO RP")
        try:
            await utente.send(embed=embed_dm)
            dm_ok = "✅ DM inviato!"
        except:
            dm_ok = "⚠️ DM non inviato (DM chiusi)"

        await interaction.response.send_message(
            f"✅ **Regalo inviato!**\n**A:** {utente.mention}\n**Regalo:** {regalo}\n**Firma:** {firma}\n{dm_ok}\n📢 Log mandato in <#{CANALE_REGALI_ID}>",
            ephemeral=True
        )

class ViewRegalo(discord.ui.View):
    def __init__(self, autore):
        super().__init__(timeout=300)
        self.autore = autore
        self.utente_scelto = None

    @discord.ui.select(cls=discord.ui.UserSelect, placeholder="🔍 Cerca e clicca utente...", min_values=1, max_values=1)
    async def seleziona_utente(self, interaction: discord.Interaction, select: discord.ui.UserSelect):
        self.utente_scelto = select.values[0]
        await interaction.response.send_message(
            f"✅ Utente scelto: {self.utente_scelto.mention}\nOra clicca **✍️ Scrivi Regalo**!",
            ephemeral=True
        )

    @discord.ui.button(label="✍️ Scrivi Regalo", style=discord.ButtonStyle.success)
    async def scrivi_regalo(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.utente_scelto is None:
            await interaction.response.send_message("❌ Prima cerca e clicca l'utente sopra!", ephemeral=True)
            return
        await interaction.response.send_modal(ModalRegalo(self))

@bot.tree.command(name="regalo", description="Spawna pannello regalo - scegli utente, scrivi regalo, firma")
async def regalo_cmd(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator and interaction.user.id not in STAFF_REGALI_IDS:
        await interaction.response.send_message("❌ Solo Staff può dare regali!", ephemeral=True)
        return
    embed = discord.Embed(
        title="🎁 Pannello Regalo - Castrezzato RP",
        description=(
            "**Come si fa:**\n"
            "1️⃣ **Cerca utente** qui sotto e cliccalo\n"
            "2️⃣ Clicca **✍️ Scrivi Regalo**\n"
            "3️⃣ Scrivi il **Regalo**\n"
            "4️⃣ Scrivi **Firma:** `Zayan` / `Venox` / `Pablo` - oppure lascia vuoto\n\n"
            "⚠️ Se scrivi `Zayan13` o altro -> **RIFIUTATO!**\n"
            "✅ Senza firma -> **OK!**\n\n"
            "Il bot manderà l'esito nel canale log + in DM alla persona!"
        ),
        color=0xFF0000
    )
    embed.set_footer(text="CASTREZZATO RP")
    await interaction.response.send_message(embed=embed, view=ViewRegalo(interaction.user), ephemeral=True)

# ==================================================
# 🔒 /chiusura - PANNELLO SOLO TU VEDI
# ==================================================
class ViewDMChiusura(discord.ui.View):
    def __init__(self, giorno):
        super().__init__(timeout=None)
        self.giorno = giorno

    @discord.ui.button(label="🔓 Sblocca", style=discord.ButtonStyle.success, custom_id="dm_sblocca")
    async def sblocca(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id not in STAFF_REGALI_IDS and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Solo Staff può sbloccare!", ephemeral=True)
            return
        chiusure = carica_chiusure()
        if str(self.giorno) in chiusure:
            del chiusure[str(self.giorno)]
            salva_chiusure(chiusure)
        await interaction.response.send_message(
            f"✅ **Casella {self.giorno:02d} SBLOCCATA!**\nOra tutti possono aprirla di nuovo! 🎄",
            ephemeral=True
        )

    @discord.ui.button(label="⏰ Aggiungi Tempo", style=discord.ButtonStyle.primary, custom_id="dm_aggiungi")
    async def aggiungi(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id not in STAFF_REGALI_IDS and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Solo Staff!", ephemeral=True)
            return
        embed = discord.Embed(
            title=f"⏰ Aggiungi Tempo - Casella {self.giorno:02d}",
            description="Quanto tempo vuoi aggiungere?",
            color=0xFFAA00
        )
        await interaction.response.send_message(embed=embed, view=ViewAggiungiTempo(self.giorno), ephemeral=True)

class ViewAggiungiTempo(discord.ui.View):
    def __init__(self, giorno):
        super().__init__(timeout=300)
        self.giorno = giorno

    @discord.ui.button(label="+24h", style=discord.ButtonStyle.primary)
    async def piu24(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.aggiungi_tempo(interaction, 24)

    @discord.ui.button(label="+60h", style=discord.ButtonStyle.primary)
    async def piu60(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.aggiungi_tempo(interaction, 60)

    @discord.ui.button(label="Permanente", style=discord.ButtonStyle.danger)
    async def perm(self, interaction: discord.Interaction, button: discord.ui.Button):
        chiusure = carica_chiusure()
        chiusure[str(self.giorno)] = {"until": None, "by": interaction.user.id, "motivo": "Permanente (da Aggiungi Tempo)"}
        salva_chiusure(chiusure)
        await interaction.response.send_message(
            f"⛔ Casella {self.giorno:02d} ora **PERMANENTE**!",
            ephemeral=True
        )

    async def aggiungi_tempo(self, interaction, ore):
        chiusure = carica_chiusure()
        info = chiusure.get(str(self.giorno))
        ora = ora_italia()
        if info and info.get("until"):
            base = datetime.fromisoformat(info["until"])
            if base < ora:
                base = ora
            nuovo = base + timedelta(hours=ore)
        else:
            nuovo = ora + timedelta(hours=ore)
        chiusure[str(self.giorno)] = {"until": nuovo.isoformat(), "by": interaction.
