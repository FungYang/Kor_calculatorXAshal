#!/usr/bin/env python3
"""
KOR CONFIG WINDOW
==================
Finestra standalone (Toplevel) per configurare i parametri KOR
(tutto ciò che NON viene letto da Ashal).

Pensata per essere aperta da:
- ashal_kor_calculator.py (già lo fa tramite il tab "Parametri KOR")
- optimizer.py (NUOVO: pulsante "⚙️ Configura KOR")

La finestra:
1. Carica kor_config.json all'apertura
2. Ad ogni modifica di un campo, salva su file E aggiorna IN PLACE
   il dict `shared_config` passato dal chiamante (se fornito), così
   chi tiene un riferimento a quello stesso dict (es. common.KOR_CONFIG
   usato da calculate_kor_power) vede subito i nuovi valori.

IMPORTANTE: l'aggiornamento è IN PLACE (clear + update), MAI una
riassegnazione (shared_config = {...}), altrimenti chi ha importato
il dict con `from common import *` continuerebbe a vedere la vecchia
versione.
"""

import json
import tkinter as tk
from tkinter import ttk
from pathlib import Path


# ============================================================
# CONFIG FILE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "kor_config.json"


# ============================================================
# LISTE VALORI DISPONIBILI (identiche a ashal_kor_calculator.py)
# ============================================================

TITOLI_PRINCIPALI = [
    "Natural Flow", "Dogma", "Attack of Steel Machines",
    "Black and White", "The Setting Sun", "Night Parade of the White-Ghost",
    "Dark Gaze", "Converse with Fists", "Happy Train Ride",
    "Survival of the Cold", "Pierce the Heavens", "Shadow's Descent",
    "Guardian of Secret Closed Space", "Berserker", "Sacrifice",
    "Start of a New Adventure", "A returned adventurer", "N/A"
]

TITOLI_BUFF = ["Guardian of Elrianode", "Freed Shadow", "Concerto", "N/A"]

ATMA_LIST = [
    "Atma of Fire", "Atma of Darkness", "Atma of the Earth",
    "Atma of Forest", "Atma of the Stream", "Atma of Wind", "N/A"
]

ATMA_RARITA = ["Unique", "Elite", "Rare", "Common", "N/A"]

COLORI = ["Blue", "Yellow", "Green", "Orange", "Red"]
PEZZI = ["1 Piece or Not Equipped", "2 Piece", "3 Piece", "4 Piece", "5 Piece"]

CAMPIONI_CAMPO = [
    "Default\n(2026-01-16)", "Orchestra Hall\n(Doom Aporia)",
    "CBerthe Raid (15)", "CRosso Raid (12-2)", "Abyss Raid (18-4)",
    "Abyss Raid (18-2,3)", "Abyss Raid (18-1)", "Berthe Raid (15)",
    "Rosso Raid (12)", "Elrianode (=Enviornment Debuff x)",
    "Monaterra, Tirnog", "Custom : Enviornment Debuff 95% (=The Great Steel Wall)",
    "Custom : Enviornment Debuff 90%", "Custom : Enviornment Debuff 80%",
    "Custom : Enviornment Debuff 70%", "Custom : Enviornment Debuff 60%",
    "Custom : Enviornment Debuff 50%", "Custom : Enviornment Debuff 40%",
    "Custom : Enviornment Debuff 30%", "Custom : Enviornment Debuff 20%",
    "Custom : Enviornment Debuff 10%"
]

PET_INCORAGGIAMENTO = ["N/A", "In Use"]
PET_UPGRADE = ["Above", "Below"]
PET_BONUS_TIPO = ["N/A", "Encourage Duration Increase", "Encourage Cooldown Decrease"]

ARMA_TIPO = [
    "N/A", "Flames of Judgement - Demonic Weapon",
    "Vestige of Soul - Weapon of Requiem",
    "Submergence of Abyss - Phantom Weapon",
    "Undead Dragon's Will - Mortal Weapon"
]

LIVELLI = list(range(0, 14))

SET_EFFECTS = ["Exascale Compute (Red)", "Exascale Cycle (Blue)", "Exascale Restore (Green)", "N/A"]

GOD_BUFF = ["Activated", "N/A"]

ACCESSORI_VOLTO = ["N/A", "Demonic Vine Crown", "Soul Crown", "Maestro Halo", "Corno Spinato Eroso"]
ACCESSORI_IMPERO = ["N/A", "Equipped"]
ORECCHINO = ["N/A", "Equipped"]

FURNITURE_BUFFS = [
    "N/A",
    "Furniture Blessing (Enhanced)",
    "Denifs Blessing",
    "Raid Party's Resolve",
    "Coexistence buff",
]

ELIXIR_BUFFS = [
    "N/A",
    "Heavenly Dessert Party",
    "Adaptation Elixir",
    "Adaptation Giant Elixir",
    "Blessed Giant Elixir",
]

EVENT_BUFFS = [
    "N/A",
    "Powerful Punch Master (Adapt 20%)",
    "Halloween Buff(Adapt 3%, Atk 3%)",
]

SUPPORT_BUFFS = [
    "N/A",
    "Activated 1 (Party Crit, ASD 10%)",
    "Activated 2 (Party Crit, Phys, Mag. Atk 10%)",
    "Activated 3 (Party Crit 10%)",
]

POTION_BUFFS = ["N/A", "Fighter Potion", "Expedition Potion"]
MARKS = ["N/A", "Mark"]

FACE_BOTTOM_LIST = [
    "N/A",
    "Baryon's Fur Ornament",
    "Elite Glitter Face Guard"
]

RING_LIST = [
    "N/A",
    "Complete Energy Conversion Device",
    "mirror world ring"
]

DEFAULT_CONFIG = {
    "reset_chance": 0.0,
    "titolo_principale": "Dogma",
    "titolo_buff": "Concerto",
    "atma": "Atma of the Stream",
    "atma_rarita": "Unique",
    "artefatto_slot1_colore": "Yellow",
    "artefatto_slot1_pezzi": "5 Piece",
    "artefatto_slot2_colore": "Yellow",
    "artefatto_slot2_pezzi": "1 Piece or Not Equipped",
    "campo_riferimento": "Default\n(2026-01-16)",
    "pet_incoraggiamento": "N/A",
    "pet_upgrade_soglia": "Above",
    "pet_bonus1_tipo": "N/A",
    "pet_bonus1_valore": 0.0,
    "pet_bonus2_tipo": "N/A",
    "pet_bonus2_valore": 0.0,
    "incisione_oro_attacco_magico": 0.0,
    "incisione_oro_danno_abilita": 0.0,
    "incisione_oro_danno_critico": 0.0,
    "arma_tipo": "N/A",
    "arma_livello_potenziamento": 0,
    "top_livello_potenziamento": 0,
    "bottom_livello_potenziamento": 0,
    "scarpe_livello_potenziamento": 0,
    "guanti_livello_potenziamento": 0,
    "set_effect": "N/A",
    "god_buff": "N/A",
    "accessorio_volto": "N/A",
    "accessori_impero_3pezzi": "N/A",
    "orecchino_antenna": "N/A",
    "buff_party_danno_critico": 0.0,
    "buff_party_danno_abilita": 0.0,
    "buff_party_attacco_fisico": 0.0,
    "buff_party_attacco_magico": 0.0,
    "strength_share": 50.0,
    "bravery_share": 50.0,
    "furniture_buff": "N/A",
    "elixir_buff": "N/A",
    "event_buff": "N/A",
    "support_buff": "N/A",
    "potion_buff": "N/A",
    "mark": "N/A",
    "adattamento_iper": 0.0,
    "accessorio_viso_basso": "N/A",
    "anello": "N/A",
}


# ============================================================
# LOAD / SAVE (identica logica del calcolatore standalone)
# ============================================================

def load_config():
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if "kor_config" in data:
                return data["kor_config"]
            return data
        except Exception as e:
            print(f"❌ ERRORE caricamento kor_config: {e}")
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(config):
    data = {}
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass
    data["kor_config"] = config
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# ============================================================
# FINESTRA DI CONFIGURAZIONE
# ============================================================

class KorConfigWindow(tk.Toplevel):
    """
    Finestra Toplevel per configurare i parametri KOR.

    Parametri:
        parent: la finestra root/Toplevel da cui viene aperta
        shared_config: dict opzionale (es. common.KOR_CONFIG) da
                       aggiornare IN PLACE ad ogni modifica, in modo
                       che l'optimizer veda subito i nuovi valori
                       senza bisogno di ricaricare nulla.
        on_change: callback opzionale, chiamata (senza argomenti)
                   dopo ogni salvataggio, utile se vuoi es.
                   ricalcolare qualcosa nella UI dell'optimizer.
    """

    def __init__(self, parent, shared_config=None, on_change=None):
        super().__init__(parent)
        self.title("⚙️ Configurazione KOR")
        self.geometry("560x720")
        self.minsize(480, 500)

        self.shared_config = shared_config
        self.on_change = on_change

        self._loading = True
        self.config_data = load_config()

        # Se ci hanno passato un dict condiviso già popolato altrove,
        # allineiamolo subito ai valori letti da file.
        if self.shared_config is not None:
            self.shared_config.clear()
            self.shared_config.update(self.config_data)

        self.kor_vars = {}
        self._build_ui()
        self._load_config_to_ui()
        self._loading = False

        # Rende la finestra modale-leggera (non blocca, ma resta sopra)
        self.transient(parent)

    # ------------------------------------------------------------------
    def _build_ui(self):
        canvas = tk.Canvas(self, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)

        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
        inner.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))

        self._row = 0

        def create_field(label, var, options=None, width=30):
            ttk.Label(inner, text=label).grid(row=self._row, column=0, sticky="w", padx=5, pady=2)
            if options:
                widget = ttk.Combobox(inner, textvariable=var, values=options, width=width, state="readonly")
            else:
                widget = ttk.Entry(inner, textvariable=var, width=width)
            widget.grid(row=self._row, column=1, sticky="w", padx=5, pady=2)
            self._row += 1
            return widget

        def section(title):
            ttk.Label(inner, text=title, font=("TkDefaultFont", 10, "bold")).grid(
                row=self._row, column=0, columnspan=2, sticky="w", pady=(10, 5)
            )
            self._row += 1

        # RESET CHANCE
        section("RESET CHANCE")
        self.kor_vars["reset_chance"] = tk.DoubleVar()
        create_field("Reset chance %:", self.kor_vars["reset_chance"])

        # TITOLI
        section("TITOLI")
        self.kor_vars["titolo_principale"] = tk.StringVar()
        create_field("Titolo Principale:", self.kor_vars["titolo_principale"], TITOLI_PRINCIPALI)
        self.kor_vars["titolo_buff"] = tk.StringVar()
        create_field("Titolo Buff:", self.kor_vars["titolo_buff"], TITOLI_BUFF)

        # ATMA
        section("ATMA")
        self.kor_vars["atma"] = tk.StringVar()
        create_field("Atma:", self.kor_vars["atma"], ATMA_LIST)
        self.kor_vars["atma_rarita"] = tk.StringVar()
        create_field("Rarità Atma:", self.kor_vars["atma_rarita"], ATMA_RARITA)

        # ARTEFATTI
        section("ARTEFATTI")
        self.kor_vars["artefatto_slot1_colore"] = tk.StringVar()
        create_field("Slot 1 - Colore:", self.kor_vars["artefatto_slot1_colore"], COLORI)
        self.kor_vars["artefatto_slot1_pezzi"] = tk.StringVar()
        create_field("Slot 1 - Pezzi:", self.kor_vars["artefatto_slot1_pezzi"], PEZZI)
        self.kor_vars["artefatto_slot2_colore"] = tk.StringVar()
        create_field("Slot 2 - Colore:", self.kor_vars["artefatto_slot2_colore"], COLORI)
        self.kor_vars["artefatto_slot2_pezzi"] = tk.StringVar()
        create_field("Slot 2 - Pezzi:", self.kor_vars["artefatto_slot2_pezzi"], PEZZI)

        # CAMPO RIFERIMENTO
        section("CAMPO RIFERIMENTO")
        self.kor_vars["campo_riferimento"] = tk.StringVar()
        create_field("Campo:", self.kor_vars["campo_riferimento"], CAMPIONI_CAMPO, 40)

        # PET
        section("PET")
        self.kor_vars["pet_incoraggiamento"] = tk.StringVar()
        create_field("Incoraggiamento:", self.kor_vars["pet_incoraggiamento"], PET_INCORAGGIAMENTO)
        self.kor_vars["pet_upgrade_soglia"] = tk.StringVar()
        create_field("Upgrade Soglia:", self.kor_vars["pet_upgrade_soglia"], PET_UPGRADE)
        self.kor_vars["pet_bonus1_tipo"] = tk.StringVar()
        create_field("Bonus 1 - Tipo:", self.kor_vars["pet_bonus1_tipo"], PET_BONUS_TIPO)
        self.kor_vars["pet_bonus1_valore"] = tk.DoubleVar()
        create_field("Bonus 1 - Valore:", self.kor_vars["pet_bonus1_valore"])
        self.kor_vars["pet_bonus2_tipo"] = tk.StringVar()
        create_field("Bonus 2 - Tipo:", self.kor_vars["pet_bonus2_tipo"], PET_BONUS_TIPO)
        self.kor_vars["pet_bonus2_valore"] = tk.DoubleVar()
        create_field("Bonus 2 - Valore:", self.kor_vars["pet_bonus2_valore"])

        # ARMA & ARMOR
        section("ARMA & ARMOR")
        self.kor_vars["arma_tipo"] = tk.StringVar()
        create_field("Arma Tipo:", self.kor_vars["arma_tipo"], ARMA_TIPO)
        self.kor_vars["arma_livello_potenziamento"] = tk.IntVar()
        create_field("Arma Livello:", self.kor_vars["arma_livello_potenziamento"], LIVELLI)
        self.kor_vars["top_livello_potenziamento"] = tk.IntVar()
        create_field("Top Livello:", self.kor_vars["top_livello_potenziamento"], LIVELLI)
        self.kor_vars["bottom_livello_potenziamento"] = tk.IntVar()
        create_field("Bottom Livello:", self.kor_vars["bottom_livello_potenziamento"], LIVELLI)
        self.kor_vars["scarpe_livello_potenziamento"] = tk.IntVar()
        create_field("Scarpe Livello:", self.kor_vars["scarpe_livello_potenziamento"], LIVELLI)
        self.kor_vars["guanti_livello_potenziamento"] = tk.IntVar()
        create_field("Guanti Livello:", self.kor_vars["guanti_livello_potenziamento"], LIVELLI)

        # SET EFFECT
        section("SET EFFECT")
        self.kor_vars["set_effect"] = tk.StringVar()
        create_field("Set Effect:", self.kor_vars["set_effect"], SET_EFFECTS)

        # ACCESSORI
        section("ACCESSORI")
        self.kor_vars["accessorio_viso_basso"] = tk.StringVar()
        create_field("Accessorio Viso Basso (Face Bottom):", self.kor_vars["accessorio_viso_basso"], FACE_BOTTOM_LIST)
        self.kor_vars["anello"] = tk.StringVar()
        create_field("Anello (Ring):", self.kor_vars["anello"], RING_LIST)
        self.kor_vars["accessorio_volto"] = tk.StringVar()
        create_field("Accessorio Volto:", self.kor_vars["accessorio_volto"], ACCESSORI_VOLTO)
        self.kor_vars["accessori_impero_3pezzi"] = tk.StringVar()
        create_field("Impero 3 Pezzi:", self.kor_vars["accessori_impero_3pezzi"], ACCESSORI_IMPERO)
        self.kor_vars["orecchino_antenna"] = tk.StringVar()
        create_field("Orecchino Antenna:", self.kor_vars["orecchino_antenna"], ORECCHINO)

        # INCISIONI ORO
        section("INCISIONI ORO")
        self.kor_vars["incisione_oro_attacco_magico"] = tk.DoubleVar()
        create_field("Attacco %:", self.kor_vars["incisione_oro_attacco_magico"])
        self.kor_vars["incisione_oro_danno_abilita"] = tk.DoubleVar()
        create_field("Danno Abilità %:", self.kor_vars["incisione_oro_danno_abilita"])
        self.kor_vars["incisione_oro_danno_critico"] = tk.DoubleVar()
        create_field("Danno Critico %:", self.kor_vars["incisione_oro_danno_critico"])

        # DISTRIBUZIONE DANNO
        section("DISTRIBUZIONE DANNO (SHARE)")
        ttk.Label(inner, text="⚠️ La somma deve essere 100%", foreground="orange").grid(
            row=self._row, column=0, columnspan=2, sticky="w", padx=5
        )
        self._row += 1
        self.kor_vars["strength_share"] = tk.DoubleVar()
        create_field("Strength Share (%):", self.kor_vars["strength_share"])
        self.kor_vars["bravery_share"] = tk.DoubleVar()
        create_field("Bravery Share (%):", self.kor_vars["bravery_share"])

        # BUFF AMBIENTE
        section("BUFF AMBIENTE")
        self.kor_vars["god_buff"] = tk.StringVar()
        create_field("God Buff:", self.kor_vars["god_buff"], GOD_BUFF)
        self.kor_vars["furniture_buff"] = tk.StringVar()
        create_field("Furniture Buff:", self.kor_vars["furniture_buff"], FURNITURE_BUFFS)
        self.kor_vars["elixir_buff"] = tk.StringVar()
        create_field("Elixir Buff:", self.kor_vars["elixir_buff"], ELIXIR_BUFFS)
        self.kor_vars["event_buff"] = tk.StringVar()
        create_field("Event Buff:", self.kor_vars["event_buff"], EVENT_BUFFS)
        self.kor_vars["support_buff"] = tk.StringVar()
        create_field("Support Buff:", self.kor_vars["support_buff"], SUPPORT_BUFFS)
        self.kor_vars["potion_buff"] = tk.StringVar()
        create_field("Potion Buff:", self.kor_vars["potion_buff"], POTION_BUFFS)
        self.kor_vars["mark"] = tk.StringVar()
        create_field("Mark:", self.kor_vars["mark"], MARKS)

        self.kor_vars["adattamento_iper"] = tk.DoubleVar()
        create_field("Hyper Adaptation (%):", self.kor_vars["adattamento_iper"])

        # Bottone chiudi
        bottom = ttk.Frame(self, padding=10)
        # nota: non pack-ato su inner ma sulla finestra stessa, fuori dallo scroll
        ttk.Button(self, text="Chiudi", command=self.destroy).pack(side="bottom", pady=8)

        # Collega ogni variabile al salvataggio automatico
        for var in self.kor_vars.values():
            var.trace_add("write", self._on_field_changed)

    # ------------------------------------------------------------------
    def _load_config_to_ui(self):
        for key, var in self.kor_vars.items():
            if key in self.config_data:
                try:
                    var.set(self.config_data[key])
                except Exception as e:
                    print(f"  ❌ {key} ERRORE: {e}")

    # ------------------------------------------------------------------
    def _on_field_changed(self, *args):
        if self._loading:
            return

        for key, var in self.kor_vars.items():
            try:
                self.config_data[key] = var.get()
            except Exception:
                pass

        save_config(self.config_data)

        # Aggiorna IN PLACE il dict condiviso (es. common.KOR_CONFIG)
        # cosi' chi lo importa con `from common import *` vede subito
        # i nuovi valori, senza bisogno di ricaricare/riavviare nulla.
        if self.shared_config is not None:
            self.shared_config.clear()
            self.shared_config.update(self.config_data)

        if self.on_change is not None:
            try:
                self.on_change()
            except Exception:
                pass