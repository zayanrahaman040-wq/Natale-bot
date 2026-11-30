import discord
from discord.ext import commands
import os
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TOKEN = os.getenv("DISCORD_TOKEN")
STAFF = [1239576497933647936, 1561150861646757939, 1543324063987015765]
CANALE = 1576702293242544289
FIRME = ["Zayan", "Venox", "Pablo"]
ITALIA = ZoneInfo("Europe/Rome")
INIZIO = datetime(2026, 11, 29, 21, 50, tzinfo=ITALIA)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

def carica_db():
    try:
        with open("premi.json") as f:
            return json.load(f)
    except:
        return {}

def salva_db(db):
    with open("premi.json", "w") as f:
        json.dump(db, f)

def carica_ch():
    try:
        with open("chiusure.json") as f:
            return json.load(f)
    except:
        return {}

def salva_ch(d):
    with open("chiusure.json", "w") as f:
        json.dump(d, f)

def chiusa(g):
    ch = carica_ch()
    info = ch.get(str(g))
    if not info:
        return None
    if info.get("until"):
        u = datetime.fromisoformat(info["until"])
        if datetime.now(ITALIA) >= u:
            del ch[str(g)]
            salva_ch(ch)
            return None
        return info
    return info

def ora_it():
    return datetime.now(ITALIA)

def giorno_now():
    o = ora_it()
    if o < INIZIO:
        return 0
    return min((o - INIZIO).days + 1, 25)

def sblocco(g):
    return INIZIO + timedelta(days=g-1)

CASELLE = {
    1: "Giorno 1! Aria frizzante a Castrezzato e prime luci!",
    2: "Primi fiocchi di neve sui tetti, copritevi bene!",
    3: "Pausa al bar con cioccolata calda!",
    4: "Prima candela accesa, brilla una scintilla!",
    5: "Tracce misteriose fuori citta, sono le renne?",
    6: "Preparate gli inventari, i folletti osservano!",
    7: "Campanelle in piazza, radunate la fazione!",
    8: "Buona Immacolata! Addobbate case e negozi!",
    9: "Profumo di biscotti allo zenzero!",
    10: "Chi fa il pupazzo di neve piu epico?",
    11: "La piazza si illumina! Giro al Mercatino!",
    12: "Le renne si allenano per la grande notte!",
    13: "Serata film di Natale, chi porta i popcorn?",
    14: "Babbo Natale e passato, ha lasciato qualcosa!",
    15: "Giornata di regali, scambiate un pensiero!",
    16: "Neve, luci e musica, Castrezzato e magica!",
    17: "Preparate i costumi, arriva la grande festa!",
    18: "Ultimi giorni per le compere al Mercatino!",
    19: "Camino acceso e cioccolata pronta!",
    20: "Vigilia vicina! Chi e il piu buono?",
    21: "Fate un desiderio sotto l'albero di piazza!",
    22: "Le campane suonano, e quasi Natale!",
    23: "Ultima notte prima della Vigilia!",
    24: "VIGILIA DI NATALE! Buon Natale Castrezzato RP!",
    25: "NATALE! Buon Natale a tutta Castrezzato RP!",
}

class SelectCaselle(discord.ui.Select):
    def __init__(self):
        opts = []
        for g in range(1, 26):
            ch = chiusa(g)
            em = "🎁"
            if ch:
                em = "⛔"
            elif g > giorno_now():
                em = "🔒"
            if ch and ch.get("until"):
                d = datetime.fromisoformat(ch["until"])
                desc = "CHIUSA fino " + d.strftime("%d/%m %H:%M")
            elif ch:
                desc = "CHIUSA PERMANENTE"
            elif g <= giorno_now():
                desc = "Apri Casella " + str(g)
            else:
                desc = "Si sblocca " + sblocco(g).strftime("%d/%m %H:%M")
            opts.append(discord.SelectOption(label=str(g) + " - Casella", description=desc, emoji=em, value=str(g)))
        super().__init__(placeholder="Select an option", min_values=1, max_values=1, options=opts)

    async def callback(self, interaction: discord.Interaction):
        g = int(self.values[0])
        o = ora_it()
        ch = chiusa(g)
        if ch:
            if ch.get("until"):
                u = datetime.fromisoformat(ch["until"])
                m = "CASELLA " + str(g) + " CHIUSA!\nFino al " + u.strftime("%d/%m %H:%M")
            else:
                m = "CASELLA " + str(g) + " CHIUSA PERMANENTE!"
            await interaction.response.send_message(m, ephemeral=True)
            return
        if o < INIZIO:
            await interaction.response.send_message("Non ancora iniziato!", ephemeral=True)
            return
        if g > giorno_now():
            m = "Non si puo! Oggi e " + str(giorno_now())
            await interaction.response.send_message(m, ephemeral=True)
            return
        db = carica_db()
        k = str(interaction.user.id) + "_" + str(g)
        gia = k in db
        if not gia:
            db[k] = True
            salva_db(db)
        e = discord.Embed(title="Casella " + str(g) + " APERTA!", description=CASELLE[g], color=0xFF0000)
        await interaction.response.send_message(embed=e, ephemeral=True)
        if not gia:
            t = "Utente: " + interaction.user.mention + "\nCasella: " + str(g)
            es = discord.Embed(title="Aperta Casella " + str(g), description=t, color=0xFF0000)
            for sid in STAFF:
                try:
                    m2 = await bot.fetch_user(sid)
                    await m2.send(embed=es)
                except:
                    pass

class ViewSelect(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelectCaselle())

class PannelloView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="APRI CALENDARIO")
    async def apri(self, interaction: discord.Interaction, button: discord.ui.Button):
        t = "Oggi e Casella " + str(giorno_now())
        e = discord.Embed(title="Calendario Avvento", description=t, color=0x8B00FF)
        await interaction.response.send_message(embed=e, view=ViewSelect(), ephemeral=True)

@bot.tree.command(name="pannello", description="Manda pannello Natale")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Solo admin!", ephemeral=True)
        return
    e = discord.Embed(title="🎄 CALENDARIO DELL'AVVENTO - CASTREZZATO RP 🎄", description="**BENVENUTI A CASTREZZATO!**\n\nE finalmente arrivato il momento piu magico dell'anno! La neve ha iniziato a cadere su Castrezzato, le luci si sono accese in piazza, il profumo di cioccolata calda e biscotti allo zenzero invade ogni strada, e il Mercatino di Natale ha aperto le sue porte a tutti!\n\nDa oggi, **29 NOVEMBRE alle ore 21:50**, fino al **25 DICEMBRE**, ogni singolo giorno potrai aprire una casella magica del nostro Calendario dell'Avvento!\n\n**COME FUNZIONA?**\nPremi il bottone viola **APRI CALENDARIO** qui sotto, scegli la casella del giorno e scopri cosa ti aspetta! Ogni casella nasconde una sorpresa, una storia, un evento speciale o un piccolo regalo per tutta la fazione!\n\n**REGOLE IMPORTANTI:**\n- Si puo aprire SOLO la casella del giorno corrente!\n- Le caselle future sono BLOCCATE con il lucchetto, non provare a forzarle!\n- Ogni casella si sblocca alle 21:50, proprio come la prima!\n- Se una casella viene chiusa dallo Staff, apparira con la X rossa e non potra essere aperta fino allo sblocco!\n- Ogni apertura viene registrata e lo Staff viene avvisato in DM!\n- Non spammare il bottone, aprila con calma e goditi il momento!\n\n**COSA TROVERAI DENTRO?**\nGiorno dopo giorno scoprirai: la prima neve, le luci della piazza, la cioccolata calda al bar, le renne che si allenano, i folletti che osservano, il Mercatino, i film di Natale, i pupazzi di neve, le campane, i desideri sotto l'albero e tantissime altre sorprese fino alla VIGILIA e al NATALE!\n\n**IL 24 DICEMBRE - VIGILIA DI NATALE** sara una serata speciale per tutti!\n**IL 25 DICEMBRE - NATALE** sara il giorno piu grande, con la casella finale piu importante di tutte!\n\nPreparatevi, vestitevi pesanti, prendete la cioccolata calda e radunate tutta la vostra fazione in piazza!\n\nCastrezzato vi aspetta... e Babbo Natale sta gia guardando chi e stato buono e chi no!\n\n**BUON AVVENTO A TUTTI!**", color=0x8B00FF)
    await interaction.channel.send(embed=e, view=PannelloView())
    await interaction.response.send_message("Mandato!", ephemeral=True)

@bot.tree.command(name="ora", description="Ora Italia")
async def ora_cmd(interaction: discord.Interaction):
    m = "Ora Italia: " + ora_it().strftime("%d/%m %H:%M")
    m += "\nCasella: " + str(giorno_now())
    await interaction.response.send_message(m, ephemeral=True)

class ModalRegalo(discord.ui.Modal, title="Scrivi Regalo"):
    def __init__(self, v):
        super().__init__()
        self.v = v
        self.r = discord.ui.TextInput(label="Regalo", style=discord.TextStyle.paragraph, required=True, max_length=500)
        self.add_item(self.r)
        self.f = discord.ui.TextInput(label="Firma", placeholder="Zayan Venox Pablo o vuoto", required=False, max_length=20)
        self.add_item(self.f)

    async def on_submit(self, interaction: discord.Interaction):
        u = self.v.utente
        reg = self.r.value.strip()
        fr = self.f.value.strip()
        if fr == "":
            firma = "Senza firma"
        elif fr in FIRME:
            firma = fr
        else:
            await interaction.response.send_message("FIRMA RIFIUTATA! Solo Zayan Venox Pablo o vuoto!", ephemeral=True)
            return
        if u is None:
            await interaction.response.send_message("Scegli utente!", ephemeral=True)
            return
        t = "A: " + u.mention + "\nRegalo: " + reg + "\nFirma: " + firma
        e = discord.Embed(title="Regalo Inviato!", description=t, color=0x00FF00)
        try:
            c = bot.get_channel(CANALE) or await bot.fetch_channel(CANALE)
            await c.send(embed=e)
        except:
            pass
        e2 = discord.Embed(title="Hai ricevuto un Regalo!", description="Regalo: " + reg + "\nFirma: " + firma, color=0xFF0000)
        try:
            await u.send(embed=e2)
            dm = "DM inviato!"
        except:
            dm = "DM non inviato"
        await interaction.response.send_message("Inviato! " + dm, ephemeral=True)

class ViewRegalo(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.utente = None

    @discord.ui.select(cls=discord.ui.UserSelect, placeholder="Cerca utente...", min_values=1, max_values=1)
    async def sel(self, interaction: discord.Interaction, select: discord.ui.UserSelect):
        self.utente = select.values[0]
        await interaction.response.send_message("Scelto: " + self.utente.mention, ephemeral=True)

    @discord.ui.button(label="Scrivi Regalo")
    async def scrivi(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.utente is None:
            await interaction.response.send_message("Prima scegli utente!", ephemeral=True)
            return
        await interaction.response.send_modal(ModalRegalo(self))

@bot.tree.command(name="regalo", description="Pannello regalo")
async def regalo_cmd(interaction: discord.Interaction):
    is_admin = interaction.user.guild_permissions.administrator
    is_staff = interaction.user.id in STAFF
    if not is_admin and not is_staff:
        await interaction.response.send_message("Solo Staff!", ephemeral=True)
        return
    e = discord.Embed(title="Pannello Regalo", description="1 Cerca utente 2 Scrivi Regalo 3 Firma Zayan Venox Pablo o vuoto", color=0xFF0000)
    await interaction.response.send_message(embed=e, view=ViewRegalo(), ephemeral=True)

class ViewDM(discord.ui.View):
    def __init__(self, g):
        super().__init__(timeout=None)
        self.g = g

    @discord.ui.button(label="Sblocca")
    async def sbl(self, interaction: discord.Interaction, button: discord.ui.Button):
        ch = carica_ch()
        if str(self.g) in ch:
            del ch[str(self.g)]
            salva_ch(ch)
        await interaction.response.send_message("Casella " + str(self.g) + " SBLOCCATA!", ephemeral=True)

    @discord.ui.button(label="Aggiungi Tempo")
    async def agg(self, interaction: discord.Interaction, button: discord.ui.Button):
        e = discord.Embed(title="Aggiungi Tempo Casella " + str(self.g), description="Scegli quanto aggiungere", color=0xFFAA00)
        await interaction.response.send_message(embed=e, view=ViewAgg(self.g), ephemeral=True)

class ViewAgg(discord.ui.View):
    def __init__(self, g):
        super().__init__(timeout=300)
        self.g = g

    @discord.ui.button(label="+24h")
    async def p24(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.add(interaction, 24)

    @discord.ui.button(label="+60h")
    async def p60(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.add(interaction, 60)

    @discord.ui.button(label="Permanente")
    async def perm(self, interaction: discord.Interaction, button: discord.ui.Button):
        ch = carica_ch()
        d = {}
        d["until"] = None
        d["by"] = interaction.user.id
        d["motivo"] = "Permanente"
        ch[str(self.g)] = d
        salva_ch(ch)
        await interaction.response.send_message("Ora PERMANENTE!", ephemeral=True)

    async def add(self, interaction, ore):
        ch = carica_ch()
        info = ch.get(str(self.g))
        o = ora_it()
        if info and info.get("until"):
            base = datetime.fromisoformat(info["until"])
            if base < o:
                base = o
            nuovo = base + timedelta(hours=ore)
        else:
            nuovo = o + timedelta(hours=ore)
        d = {}
        d["until"] = nuovo.isoformat()
        d["by"] = interaction.user.id
        d["motivo"] = "+" + str(ore) + "h"
        ch[str(self.g)] = d
        salva_ch(ch)
        m = "Aggiunto +" + str(ore) + "h fino al " + nuovo.strftime("%d/%m %H:%M")
        await interaction.response.send_message(m, ephemeral=True)

async def manda_dm(autore, g, tipo, fino):
    t = "Hai chiuso Casella " + str(g) + "\nTipo: " + tipo + "\nFino: " + fino
    e = discord.Embed(title="Casella " + str(g) + " CHIUSA", description=t, color=0xFF0000)
    try:
        await autore.send(embed=e, view=ViewDM(g))
    except:
        pass

def reset_cas(g):
    db = carica_db()
    ks = [k for k in list(db.keys()) if k.endswith("_" + str(g))]
    for k in ks:
        del db[k]
    salva_db(db)
    return len(ks)

class ViewScelta(discord.ui.View):
    def __init__(self, g):
        super().__init__(timeout=300)
        self.g = g

    @discord.ui.button(label="Chiusura 24h")
    async def c24(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.chiudi(interaction, 24, "24h")

    @discord.ui.button(label="Chiusura 60h")
    async def c60(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.chiudi(interaction, 60, "60h")

    @discord.ui.button(label="Chiusura Permanente")
    async def cperm(self, interaction: discord.Interaction, button: discord.ui.Button):
        ch = carica_ch()
        d = {}
        d["until"] = None
        d["by"] = interaction.user.id
        d["motivo"] = "Permanente"
        ch[str(self.g)] = d
        salva_ch(ch)
        q = reset_cas(self.g)
        m = "Casella " + str(self.g) + " CHIUSA PERMANENTE! Reset " + str(q)
        await interaction.response.send_message(m, ephemeral=True)
        await manda_dm(interaction.user, self.g, "PERMANENTE", "Per sempre")

    async def chiudi(self, interaction, ore, testo):
        fino = ora_it() + timedelta(hours=ore)
        ch = carica_ch()
        d = {}
        d["until"] = fino.isoformat()
        d["by"] = interaction.user.id
        d["motivo"] = testo
        ch[str(self.g)] = d
        salva_ch(ch)
        q = reset_cas(self.g)
        m = "Casella " + str(self.g) + " CHIUSA " + testo + "! Reset " + str(q)
        await interaction.response.send_message(m, ephemeral=True)
        await manda_dm(interaction.user, self.g, testo, fino.strftime("%d/%m %H:%M"))

class SelectCh(discord.ui.Select):
    def __init__(self):
        opts = []
        for g in range(1, 26):
            ch = chiusa(g)
            em = "⛔" if ch else "🎁"
            desc = "CHIUSA" if ch else "Clicca per chiudere"
            opts.append(discord.SelectOption(label=str(g) + " - Casella", description=desc, emoji=em, value=str(g)))
        super().__init__(placeholder="Select an option", min_values=1, max_values=1, options=opts)

    async def callback(self, interaction: discord.Interaction):
        g = int(self.values[0])
        e = discord.Embed(title="Chiudere Casella " + str(g) + "?", description="Scegli 24h, 60h o Permanente", color=0xFF0000)
        await interaction.response.send_message(embed=e, view=ViewScelta(g), ephemeral=True)

class ViewChSel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.add_item(SelectCh())

class ViewPannCh(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="GESTISCI CHIUSURE")
    async def apri(self, interaction: discord.Interaction, button: discord.ui.Button):
        e = discord.Embed(title="Gestione Chiusure", description="Scegli casella da chiudere", color=0xFF0000)
        await interaction.response.send_message(embed=e, view=ViewChSel(), ephemeral=True)

@bot.tree.command(name="chiusura", description="Pannello chiusura")
async def chiusura_cmd(interaction: discord.Interaction):
    is_admin = interaction.user.guild_permissions.administrator
    is_staff = interaction.user.id in STAFF
    if not is_admin and not is_staff:
        await interaction.response.send_message("Solo Staff!", ephemeral=True)
        return
    e = discord.Embed(title="Pannello Chiusura", description="Solo tu vedi questo!", color=0xFF0000)
    await interaction.response.send_message(embed=e, view=ViewPannCh(), ephemeral=True)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print("Bot online!")

bot.run(TOKEN)
