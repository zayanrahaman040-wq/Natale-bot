import discord
from discord.ext import commands
import os
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TOKEN = os.getenv("DISCORD_TOKEN")

STAFF_REGALI_IDS = [
    int(os.getenv("STAFF_1", "1239576497933647936")),
    int(os.getenv("STAFF_2", "1561150861646757939")),
    int(os.getenv("STAFF_3", "1543324063987015765")),
]

CANALE_REGALI_ID = 1576702293242544289
FIRME_PERMESSE = ["Zayan", "Venox", "Pablo"]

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

CASELLE = {
    1: "Oggi e il primo giorno! Aria frizzante a Castrezzato e prime luci!",
    2: "Primi fiocchi di neve sui tetti: copritevi bene prima delle scene RP!",
    3: "Momento perfetto per una pausa al bar con cioccolata calda!",
    4: "Prima candela accesa: anche nelle zone oscure brilla una scintilla!",
    5: "Tracce misteriose fuori citta... sono gia arrivate le renne?",
    6: "Preparate gli inventari e appendete le calze: i folletti osservano!",
    7: "Suono di campanelle in piazza. Radunate la vostra fazione!",
    8: "Buona Immacolata! E ora di addobbare case e negozi!",
    9: "Profumo di biscotti allo zenzero... occhio alle provviste!",
    10: "Chi costruira il pupazzo di neve piu epico?",
    11: "La piazza si illumina! Fate un giro al Mercatino!",
    12: "Le renne si allenano per la grande notte. Pronti?",
    13: "Serata film di Natale in RP: chi porta i popcorn?",
    14: "Babbo Natale e passato in citta... ha lasciato qualcosa per te?",
    15: "Giornata di regali: scambiate un pensiero con un altro giocatore!",
    16: "Neve, luci e musica: Castrezzato e piu magica che mai!",
    17: "Preparate i costumi: sta arrivando la grande festa!",
    18: "Ultimi giorni per le compere: il Mercatino vi aspetta!",
    19: "Il camino e acceso, la cioccolata e pronta. Raccontate la storia!",
    20: "Vigilia vicina! Chi sara il piu buono di Castrezzato?",
    21: "La magia e ovunque: fate un desiderio sotto l'albero di piazza!",
    22: "Le campane suonano: e quasi Natale!",
    23: "Ultima notte prima della Vigilia: preparate tutto!",
    24: "VIGILIA DI NATALE! Buon Natale Castrezzato RP!",
    25: "NATALE! Buon Natale a tutta Castrezzato RP! Grazie per aver giocato!",
}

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
                data = datetime.fromisoformat(chiuso["until"])
                desc = "CHIUSA! Sblocco: " + data.strftime("%d/%m alle %H:%M")
            elif chiuso:
                desc = "CHIUSA PERMANENTE"
            elif giorno <= giorno_corrente():
                desc = "Apri la Casella " + str(giorno) + " di Castrezzato RP"
            else:
                desc = "Si sblocca il " + ora_sblocco(giorno).strftime("%d/%m alle %H:%M")
            options.append(
                discord.SelectOption(
                    label=str(giorno) + " - Casella Natale",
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
                msg = "CASELLA " + str(giorno) + " CHIUSA!\n"
                msg += "Si sblocca il " + until.strftime("%d/%m alle %H:%M")
                msg += " Italia. Non puoi aprirla!"
                await interaction.response.send_message(msg, ephemeral=True)
            else:
                msg = "CASELLA " + str(giorno) + " CHIUSA PERMANENTE!\n"
                msg += "Solo lo Staff puo sbloccarla!"
                await interaction.response.send_message(msg, ephemeral=True)
            return
        if ora < INIZIO:
            await interaction.response.send_message(
                "NON E ANCORA INIZIATO! Comincia 29/11 alle 21:50 Italia!",
                ephemeral=True
            )
            return
        if giorno > giorno_now:
            prossimo = ora_sblocco(giorno)
            msg = "NON SI PUO! Oggi e Casella " + str(giorno_now) + ".\n"
            msg += "La Casella " + str(giorno) + " si sblocca il "
            msg += prossimo.strftime("%d/%m alle %H:%M") + " Italia!"
            await interaction.response.send_message(msg, ephemeral=True)
            return
        db = carica_db()
        chiave = str(user.id) + "_" + str(giorno)
        gia_preso = chiave in db
        if not gia_preso:
            db[chiave] = True
            salva_db(db)
        embed = discord.Embed(
            title="Casella " + str(giorno) + " - APERTA!",
            description=CASELLE[giorno],
            color=0xFF0000
        )
        embed.set_footer(text="CASTREZZATO RP")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        if not gia_preso:
            testo = "Utente: " + user.mention + "\n"
            testo += "ID: " + str(user.id) + "\n"
            testo += "Casella: " + str(giorno) + "\n"
            testo += "Ora: " + ora.strftime("%d/%m %H:%M") + " Italia"
            embed_staff = discord.Embed(
                title=user.name + " ha aperto Casella " + str(giorno),
                description=testo,
                color=0xFF0000
            )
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

    @discord.ui.button(
        label="APRI CALENDARIO",
        style=discord.ButtonStyle.success,
        custom_id="apri_calendario"
    )
    async def apri(self, interaction: discord.Interaction, button: discord.ui.Button):
        testo = "Oggi e Casella " + str(giorno_corrente()) + "\n"
        testo += "Ora Italia: " + ora_italia().strftime("%d/%m %H:%M") + "\n\n"
        testo += "Scegli qui sotto la casella da aprire!"
        embed = discord.Embed(
            title="Calendario dell'Avvento - Castrezzato RP",
            description=testo,
            color=0x8B00FF
        )
        embed.set_footer(text="CASTREZZATO RP")
        await interaction.response.send_message(embed=embed, view=ViewSelect(), ephemeral=True)

@bot.tree.command(name="pannello", description="Manda il pannello Natale Castrezzato RP")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Solo admin!", ephemeral=True)
        return
    testo = "L'atmosfera natalizia e arrivata a Castrezzato!\n\n"
    testo += "A partire dal 29/11 alle 21:50 fino alla Vigilia di Natale, "
    testo += "apri ogni giorno una nuova casella del nostro Calendario dell'Avvento.\n\n"
    testo += "Clicca il pulsante qui sotto ogni giorno alle 21:50! "
    testo += "Se ti dimentichi puoi aprire la casella dimenticata quando vuoi.\n\n"
    testo += "Preparati a vivere la magia del Natale su Castrezzato RP!"
    embed = discord.Embed(
        title="Calendario dell'avvento",
        description=testo,
        color=0x8B00FF
    )
    embed.set_footer(text="CASTREZZATO RP")
    await interaction.channel.send(embed=embed, view=PannelloView())
    await interaction.response.send_message("Pannello Natale mandato!", ephemeral=True)

@bot.tree.command(name="ora", description="Vedi che ora e in Italia")
async def ora_cmd(interaction: discord.Interaction):
    ora = ora_italia()
    msg = "Ora Italia: " + ora.strftime("%d/%m/%Y %H:%M") + "\n"
    msg += "Casella aperta: " + str(giorno_corrente()) + "\n"
    msg += "Inizio: 29/11 alle 21:50 Italia"
    await interaction.response.send_message(msg, ephemeral=True)

class ModalRegalo(discord.ui.Modal, title="Scrivi Regalo"):
    def __init__(self, view_ref):
        super().__init__()
        self.view_ref = view_ref
        self.regalo_input = discord.ui.TextInput(
            label="Regalo",
            placeholder="Scrivi qui il regalo...",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=500
        )
        self.add_item(self.regalo_input)
        self.firma_input = discord.ui.TextInput(
            label="Firma (Zayan / Venox / Pablo)",
            placeholder="Zayan, Venox o Pablo - oppure lascia vuoto",
            required=False,
            max_length=20
        )
        self.add_item(self.firma_input)

    async def on_submit(self, interaction: discord.Interaction):
        utente = self.view_ref.utente_scelto
        regalo = self.regalo_input.value.strip()
        firma_raw = self.firma_input.value.strip()
        if firma_raw == "":
            firma = "Senza firma"
        elif firma_raw in FIRME_PERMESSE:
            firma = firma_raw
        else:
            msg = "FIRMA RIFIUTATA! Hai scritto " + firma_raw + "\n"
            msg += "Puoi usare SOLO: Zayan / Venox / Pablo oppure vuoto!"
            await interaction.response.send_message(msg, ephemeral=True)
            return
        if utente is None:
            await interaction.response.send_message("Prima scegli l'utente!", ephemeral=True)
            return
        ora = ora_italia()
        autore = interaction.user
        testo = "A: " + utente.mention + "\n"
        testo += "Da: " + autore.mention + "\n"
        testo += "Regalo: " + regalo + "\n"
        testo += "Firma: " + firma + "\n"
        testo += "Ora: " + ora.strftime("%d/%m %H:%M") + " Italia"
        embed_esito = discord.Embed(
            title="Regalo Inviato!",
            description=testo,
            color=0x00FF00
        )
        try:
            canale = bot.get_channel(CANALE_REGALI_ID)
            if canale is None:
                canale = await bot.fetch_channel(CANALE_REGALI_ID)
            await canale.send(embed=embed_esito)
        except Exception as e:
            print("Errore canale regali")
            print(e)
        testo_dm = "Regalo: " + regalo + "\n\n"
        testo_dm += "Firma: " + firma + "\n\n"
        testo_dm += "Buon Natale da Castrezzato RP!"
        embed_dm = discord.Embed(
            title="Hai ricevuto un Regalo!",
            description=testo_dm,
            color=0xFF0000
        )
        try:
            await utente.send(embed=embed_dm)
            dm_ok = "DM inviato!"
        except:
            dm_ok = "DM non inviato (DM chiusi)"
        msg = "Regalo inviato!\n"
        msg += "A: " + utente.mention + "\n"
        msg += "Regalo: " + regalo + "\n"
        msg += "Firma: " + firma + "\n" + dm_ok
        await interaction.response.send_message(msg, ephemeral=True)

class ViewRegalo(discord.ui.View):
    def __init__(self, autore):
        super().__init__(timeout=300)
        self.autore = autore
        self.utente_scelto = None

    @discord.ui.select(
        cls=discord.ui.UserSelect,
        placeholder="Cerca e clicca utente...",
        min_values=1,
        max_values=1
    )
    async def seleziona_utente(self, interaction: discord.Interaction, select: discord.ui.UserSelect):
        self.utente_scelto = select.values[0]
        msg = "Utente scelto: " + self.utente_scelto.mention + "\n"
        msg += "Ora clicca Scrivi Regalo!"
        await interaction.response.send_message(msg, ephemeral=True)

    @discord.ui.button(label="Scrivi Regalo", style=discord.ButtonStyle.success)
    async def scrivi_regalo(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.utente_scelto is None:
            await interaction.response.send_message("Prima cerca e clicca l'utente!", ephemeral=True)
            return
        await interaction.response.send_modal(ModalRegalo(self))

@bot.tree.command(name="regalo", description="Spawna pannello regalo")
async def regalo_cmd(interaction: discord.Interaction):
    is_admin = interaction.user.guild_permissions.administrator
    is_staff = interaction.user.id in STAFF_REGALI_IDS
    if not is_admin and not is_staff:
        await interaction.response.send_message("Solo Staff puo dare regali!", ephemeral=True)
        return
    testo = "Come si fa:\n"
    testo += "1. Cerca utente e cliccalo\n"
    testo += "2. Clicca Scrivi Regalo\n"
    testo += "3. Scrivi Regalo\n"
    testo += "4. Scrivi Firma: Zayan / Venox / Pablo oppure lascia vuoto\n\n"
    testo += "Se scrivi Zayan13 -> RIFIUTATO!\n"
    testo += "Senza firma -> OK!"
    embed = discord.Embed(
        title="Pannello Regalo - Castrezzato RP",
        description=testo,
        color=0xFF0000
    )
    await interaction.response.send_message(embed=embed, view=ViewRegalo(interaction.user), ephemeral=True)

class ViewDMChiusura(discord.ui.View):
    def __init__(self, giorno):
        super().__init__(timeout=None)
        self.giorno = giorno

    @discord.ui.button(label="Sblocca", style=discord.ButtonStyle.success, custom_id="dm_sblocca")
    async def sblocca(self, interaction: discord.Interaction, button: discord.ui.Button):
        is_staff = interaction.user.id in STAFF_REGALI_IDS
        is_admin = interaction.user.guild_permissions.administrator
        if not is_staff and not is_admin:
            await interaction.response.send_message("Solo Staff!", ephemeral=True)
            return
        chiusure = carica_chiusure()
        if str(self.giorno) in chiusure:
            del chiusure[str(self.giorno)]
            salva_chiusure(chiusure)
        msg = "Casella " + str(self.giorno) + " SBLOCCATA!\n"
        msg += "Ora tutti possono aprirla!"
        await interaction.response.send_message(msg, ephemeral=True)

    @discord.ui.button(label="Aggiungi Tempo", style=discord.ButtonStyle.primary, custom_id="dm_aggiungi")
    async def aggiungi(self, interaction: discord.Interaction, button: discord.ui.Button):
        is_staff = interaction.user.id in STAFF_REGALI_IDS
        is_admin = interaction.user.guild_permissions.administrator
        if not is_staff and not is_admin:
            await interaction.response.send_message("Solo Staff!", ephemeral=True)
            return
        embed = discord.Embed(
            title="Aggiungi Tempo - Casella " + str(self.giorno),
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
        nuovo_dato = {}
        nuovo_dato["until"] = None
        nuovo_dato["by"] = interaction.user.id
        nuovo_dato["motivo"] = "Permanente"
        chiusure[str(self.giorno)] = nuovo_dato
        salva_chiusure(chiusure)
        msg = "Casella " + str(self.giorno) + " ora PERMANENTE!"
        await interaction.response.send_message(msg, ephemeral=True)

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
        nuovo_dato = {}
        nuovo_dato["until"] = nuovo.isoformat()
        nuovo_dato["by"] = interaction.user.id
        nuovo_dato["motivo"] = "+" + str(ore) + "h"
        chiusure[str(self.giorno)] = nuovo_dato
        salva_chiusure(chiusure)
        msg = "Aggiunto +" + str(ore) + "h!\n"
        msg += "Casella " + str(self.giorno) + " fino al "
        msg += nuovo.strftime("%d/%m alle %H:%M")
        await interaction.response.send_message(msg, ephemeral=True)

async def manda_dm_chiusura(autore, giorno, tipo_testo, until_testo):
    testo = "Hai chiuso la Casella " + str(giorno) + "\n"
    testo += "Tipo: " + tipo_testo + "\n"
    testo += "Fino a: " + until_testo
    embed = discord.Embed(
        title="Casella " + str(giorno) + " CHIUSA - " + tipo_testo,
        description=testo,
        color=0xFF0000
    )
    try:
        await autore.send(embed=embed, view=ViewDMChiusura(giorno))
    except:
        pass

def reset_aperture_casella(giorno):
    db = carica_db()
    chiavi = []
    for k in list(db.keys()):
        if k.endswith("_" + str(giorno)):
            chiavi.append(k)
    for k in chiavi:
        del db[k]
    salva_db(db)
    return len(chiavi)

class ViewSceltaChiusura(discord.ui.View):
    def __init__(self, giorno):
        super().__init__(timeout=300)
        self.giorno = giorno

    @discord.ui.button(label="Chiusura 24h", style=discord.ButtonStyle.danger)
    async def chiudi24(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.chiudi(interaction, 24, "24h")

    @discord.ui.button(label="Chiusura 60h", style=discord.ButtonStyle.danger)
    async def chiudi60(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.chiudi(interaction, 60, "60h")

    @discord.ui.button(label="Chiusura Permanente", style=discord.ButtonStyle.danger)
    async def chiudi_perm(self, interaction: discord.Interaction, button: discord.ui.Button):
        giorno = self.giorno
        chiusure = carica_chiusure()
        chiusure[str(giorno)] = {"until": None, "by": interaction.user.id, "motivo": "Permanente"}
        salva_chiusure(chiusure)
        reset_aperture_casella(giorno)
        msg = "Casella " + str(giorno) + " CHIUSA PERMANENTE!\n"
        msg += "Reset aperture fatto!"
        await interaction.response.send_message(msg, ephemeral=True)
        await manda_dm_chiusura(interaction.user, giorno, "PERMANENTE", "Per sempre")

    async def chiudi(self, interaction, ore, tipo_testo):
        giorno = self.giorno
        ora = ora_italia()
        nuovo = ora + timedelta(hours=ore)
        chiusure = carica_chiusure()
        chiusure[str(giorno)] = {"until": nuovo.isoformat(), "by": interaction.user.id, "motivo": tipo_testo}
        salva_chiusure(chiusure)
        reset_aperture_casella(giorno)
        msg = "Casella " + str(giorno) + " CHIUSA per " + tipo_testo + "!\n"
        msg += "Fino al " + nuovo.strftime("%d/%m alle %H:%M") + " Italia\n"
        msg += "Reset aperture fatto!"
        await interaction.response.send_message(msg, ephemeral=True)
        await manda_dm_chiusura(interaction.user, giorno, tipo_testo, nuovo.strftime("%d/%m alle %H:%M"))

@bot.tree.command(name="chiusura", description="Chiudi una casella (Solo Staff)")
async def chiusura_cmd(interaction: discord.Interaction, giorno: int):
    is_staff = interaction.user.id in STAFF_REGALI_IDS
    is_admin = interaction.user.guild_permissions.administrator
    if not is_staff and not is_admin:
        await interaction.response.send_message("Solo Staff!", ephemeral=True)
        return
    if giorno < 1 or giorno > 25:
        await interaction.response.send_message("Casella 1-25!", ephemeral=True)
        return
    embed = discord.Embed(
        title="Chiudi Casella " + str(giorno),
        description="Scegli quanto chiuderla:",
        color=0xFF0000
    )
    await interaction.response.send_message(embed=embed, view=ViewSceltaChiusura(giorno), ephemeral=True)

@bot.tree.command(name="sblocca", description="Sblocca una casella (Solo Staff)")
async def sblocca_cmd(interaction: discord.Interaction, giorno: int):
    is_staff = interaction.user.id in STAFF_REGALI_IDS
    is_admin = interaction.user.guild_permissions.administrator
    if not is_staff and not is_admin:
        await interaction.response.send_message("Solo Staff!", ephemeral=True)
        return
    chiusure = carica_chiusure()
    if str(giorno) in chiusure:
        del chiusure[str(giorno)]
        salva_chiusure(chiusure)
        await interaction.response.send_message("Casella " + str(giorno) + " SBLOCCATA!", ephemeral=True)
    else:
        await interaction.response.send_message("Casella " + str(giorno) + " non era chiusa!", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Bot online come {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizzati {len(synced)} comandi")
    except Exception as e:
        print(e)

bot.run(TOKEN)
