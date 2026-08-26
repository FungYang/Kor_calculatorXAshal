#!/usr/bin/env python3
"""
ASHAL KOR CALCULATOR - Ad Hoc

Collega Ashal e il sistema di calcolo KOR.
- Legge i dati da Ashal via URL
- Configura i parametri non Ashal
- Calcola il Total Power KOR
- Salva in JSON per l'ottimizzatore
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright
from kor_calculator_1to1 import CharacterInput, KorCalculator


# ============================================================
# CONFIG
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "kor_config.json"
DEFAULT_URL = "https://www.ashal.eu/calcs/equip?$41&slmaw2ww2ow2ow2ow2ow2iw2E1wU!3w102080gxk!jgwxx424448ggwx1224488ggww12I5j1g!2g0w10204x1E!i1i2y54agkwExh2y54a8kgExh2y55oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w01020401046as!i98igAx8yh4y94i8Ah8yh4y94i8AlwGj33gEg0w0wg0w2E!410204080g0w10204080g0w10204080g0wc0o0M1w3060c0o0M080w102x222AsSwa8v24k_69JYAgU!3ew!214!36Qw!2866!2_!3aEggcpw!212oCi2g20k4x0w08!317EM04080g0w107!2w108!2c08!bc!dc!4M!8c0801!9c!31!818Gz4zkh6j3xwg!41BAOO0Opcw!45E0E0J0Qc!5k&2wa58kaMEmxma0Im1FI0vE52M8fw910946iceB8uC0dG0rl0SO0zI0i!2zM0r022!2A08Q4hM27w45y8c4gs8wQg4M07gj_yHj0bc6&--------------------ciEkwyL&zmsEpaEcyw&0&&"


# ============================================================
# FUNZIONI ASHAL
# ============================================================

def get_value(page, element_id):
    locator = page.locator(f"[id='{element_id}']")
    if locator.count() == 0:
        return None
    value = locator.first.text_content()
    if value is None:
        return None
    return value.strip()


def get_selected_class(page):
    char_locator = page.locator("input[name='accs_char']:checked")
    if char_locator.count() == 0:
        raise RuntimeError("Nessun personaggio selezionato in Ashal.")
    
    char_value = char_locator.first.get_attribute("value")
    if not char_value:
        raise RuntimeError("Impossibile leggere il personaggio selezionato.")
    
    class_locator = page.locator(f"input[name='accs_class_{char_value}']:checked")
    if class_locator.count() == 0:
        raise RuntimeError(f"Nessuna classe selezionata per '{char_value}'.")
    
    class_value = class_locator.first.get_attribute("value")
    if not class_value:
        raise RuntimeError(f"Impossibile leggere la classe di '{char_value}'.")
    
    class_name = class_value.replace("_", " ")
    
    class_name_map = {
        "code ultimate": "Code: Ultimate",
        "code essencia": "Code: Esencia",
        "code sariel": "Code: Sariel",
        "code antithese": "Code: Antithese",
    }
    
    return class_name_map.get(class_name, class_name.title())


def parse_number(value):
    if value is None:
        return None
    
    cleaned = str(value).strip()
    cleaned = cleaned.replace("%", "")
    cleaned = cleaned.replace(" ", "")
    cleaned = cleaned.replace("\xa0", "")
    
    if "," in cleaned and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    else:
        cleaned = cleaned.replace(",", "")
    
    try:
        return float(cleaned)
    except ValueError:
        return None


def read_ashal_data(page):
    """Legge TUTTI i dati da Ashal."""
    
    # Attack Range
    matk_min = get_value(page, "accs_total_norm_matk_min_maxi")
    patk_min = get_value(page, "accs_total_norm_patk_min_maxi")
    matk_max = get_value(page, "accs_total_norm_matk_max_maxi")
    patk_max = get_value(page, "accs_total_norm_patk_max_maxi")
    
    matk_min_number = parse_number(matk_min)
    patk_min_number = parse_number(patk_min)
    matk_max_number = parse_number(matk_max)
    patk_max_number = parse_number(patk_max)
    
    if matk_min_number is not None and patk_min_number is not None:
        min_attack = max(matk_min_number, patk_min_number)
    else:
        min_attack = None
    
    if matk_max_number is not None and patk_max_number is not None:
        max_attack = max(matk_max_number, patk_max_number)
    else:
        max_attack = None
    
    # Tutti i dati
    ashal_data = {
        "class_name": None,  # verrà impostato dopo
        "min_attack": min_attack,
        "max_attack": max_attack,
        "adapt": parse_number(get_value(page, "accs_total_adapt")),
        "polarize": parse_number(get_value(page, "accs_total_aadmg")),
        "dmg50": parse_number(get_value(page, "accs_total_dmg50")),
        "dmg50plus": parse_number(get_value(page, "accs_total_dmg50+")),
        "dmg100": parse_number(get_value(page, "accs_total_dmg100")),
        "continuous_dmg": parse_number(get_value(page, "accs_total_acdmg")),
        "boss_dmg": parse_number(get_value(page, "accs_total_bossdmg")),
        "crit_chance": parse_number(get_value(page, "accs_total_norm_crit")),
        "maximize": parse_number(get_value(page, "accs_total_norm_maxi")),
        "all_skill_dmg": parse_number(get_value(page, "accs_total_norm_alldmg")),
        "strength_dmg": parse_number(get_value(page, "accs_total_norm_strength")),
        "bravery_dmg": parse_number(get_value(page, "accs_total_norm_brave")),
        "crit_dmg": parse_number(get_value(page, "accs_total_norm_critdmg")),
        "strength_cdr": parse_number(get_value(page, "accs_total_norm_strengthcdr")),
        "bravery_cdr": parse_number(get_value(page, "accs_total_norm_bravecdr")),
        "action_speed": parse_number(get_value(page, "accs_total_norm_as")),
    }
    
    # Total Power Ashal
    ashal_total_power_text = get_value(page, "skilldmg_breakdown_total3")
    ashal_total_power = parse_number(ashal_total_power_text)
    
    return ashal_data, ashal_total_power


# ============================================================
# LISTE VALORI DISPONIBILI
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

BUFF_EQUIP = [
    "N/A", "Activated 1 (Party Crit, ASD 10%)",
    "Activated 2 (Party Crit, Phys, Mag. Atk 10%)",
    "Activated 3 (Party Crit 10%)"
]

GOD_BUFF = ["Activated", "N/A"]

ACCESSORI_VOLTO = ["N/A", "Demonic Vine Crown", "Soul Crown", "Maestro Halo", "Corno Spinato Eroso"]
ACCESSORI_IMPERO = ["N/A", "Equipped"]
ORECCHINO = ["N/A", "Equipped"]
# === BUFF AMBIENTE ===
FURNITURE_BUFFS = [
    "N/A",
    "Furniture Blessing (Enhanced)",   # +5% crit, +5% max, +2% boss
    "Denifs Blessing",                  # +5% crit
    "Raid Party's Resolve",             # +2% boss, +2% crit
    "Coexistence buff",                 # +3% boss, +3% max
]

ELIXIR_BUFFS = [
    "N/A",
    "Heavenly Dessert Party",           # 5% crit, 5% max
    "Adaptation Elixir",                # +3% adapt
    "Adaptation Giant Elixir",          # +15% adapt
    "Blessed Giant Elixir",             # +15% attack
]

EVENT_BUFFS = [
    "N/A",
    "Powerful Punch Master (Adapt 20%)", # +20% adapt, +5% crit
    "Halloween Buff(Adapt 3%, Atk 3%)",  # +3% adapt, +3% attack
]

SUPPORT_BUFFS = [
    "N/A",
    "Activated 1 (Party Crit, ASD 10%)",
    "Activated 2 (Party Crit, Phys, Mag. Atk 10%)",
    "Activated 3 (Party Crit 10%)",
]

POTION_BUFFS = ["N/A", "Fighter Potion", "Expedition Potion"]
MARKS = ["N/A", "Mark"]


# ============================================================
# DEFAULT CONFIG
# ============================================================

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
    "guanti_livello_potenziamento": 0,        # <-- AGGIUNTO
    "set_effect": "N/A",
    "buff_equip_supporto": "N/A",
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
     # === BUFF AMBIENTE / EVENTO (aggiunti) ===
    "furniture_buff": "N/A",
    "elixir_buff": "N/A",
    "event_buff": "N/A",
    "support_buff": "N/A",
    "potion_buff": "N/A",
    "mark": "N/A",
    "adattamento_iper": 0.0,
    "accessorio_viso_basso": "N/A",   # NEW - buff_face_bottom
    "anello": "N/A",                  # NEW - buff_ring
}
# === ACCESSORI VISO BASSO (Face Bottom) - <Main>!G29 ===
FACE_BOTTOM_LIST = [
    "N/A",
    "Baryon's Fur Ornament",
    "Elite Glitter Face Guard"
]

# === ANELLO (Ring) - <Main>!G30 ===
RING_LIST = [
    "N/A",
    "Complete Energy Conversion Device",
    "mirror world ring"
]


# ============================================================
# LOAD / SAVE
# ============================================================

def load_config():
    """Carica la configurazione da kor_config.json, o crea default."""
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Se esiste "kor_config", usa QUELLO
            if "kor_config" in data:
                config = data["kor_config"]
                return config
            else:
                print("⚠️ Chiave 'kor_config' non trovata, uso data")
                return data
            
        except Exception as e:
            print(f"❌ ERRORE caricamento: {e}")
            return DEFAULT_CONFIG.copy()
    
    print("❌ File non trovato, uso default")
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """Salva la configurazione su kor_config.json."""
    # Leggi il file esistente per non perdere ashal_data
    data = {}
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except:
            pass
    
    # Aggiorna SOLO la parte kor_config
    data["kor_config"] = config
    
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)



# ============================================================
# MAIN GUI
# ============================================================

class AshalKorCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        # FLAG: siamo in fase di caricamento
        self._loading = True
        
        self.title("Ashal KOR Calculator - Ad Hoc")
        self.geometry("1000x750")
        self.minsize(900, 650)
        
        # Dati
        self.ashal_data = None
        self.ashal_total_power = None
        self.class_name = None
        self.kor_total_power = None
        
        # Config
        self.config = load_config()
        
        # Build UI
        self.build_ui()
        # CARICA LA CONFIG NELLA UI DOPO CHE LA UI È COMPLETAMENTE COSTRUITA
        # Usa after per essere sicuri che tutto sia renderizzato
        self.load_config_to_ui()
        # FINITO IL CARICAMENTO
        self._loading = False
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def build_ui(self):
        # === TOP: URL + Read Ashal ===
        top_frame = ttk.Frame(self, padding=10)
        top_frame.pack(fill="x")
        
        ttk.Label(top_frame, text="Ashal URL:").pack(side="left")
        
        self.url_var = tk.StringVar(value=DEFAULT_URL)
        url_entry = ttk.Entry(top_frame, textvariable=self.url_var)
        url_entry.pack(side="left", fill="x", expand=True, padx=8)
        
        self.read_button = ttk.Button(
            top_frame,
            text="📖 Read Ashal",
            command=self.read_ashal
        )
        self.read_button.pack(side="right")
        
        # === STATUS ===
        status_frame = ttk.Frame(self, padding=(10, 0, 10, 5))
        status_frame.pack(fill="x")
        
        self.status_var = tk.StringVar(value="Pronto")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side="left")
        
        # === MAIN PANEL con NOTEPAD ===
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Tab 1: Statistiche Ashal
        self.tab_ashal = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_ashal, text="📊 Statistiche Ashal")
        self.build_ashal_tab()
        
        # Tab 2: Parametri KOR
        self.tab_kor = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_kor, text="⚙️ Parametri KOR")
        self.build_kor_tab()
        
        # Tab 3: Result
        self.tab_result = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_result, text="📈 Result")
        self.build_result_tab()
        
        # === BOTTOM BAR ===
        bottom = ttk.Frame(self, padding=10)
        bottom.pack(fill="x")
        
        self.calculate_button = ttk.Button(
            bottom,
            text="🧮 Calculate KOR Total Power",
            command=self.calculate_kor,
            state="disabled"
        )
        self.calculate_button.pack(side="left")
        
        # ttk.Button(
        #     bottom,
        #     text="💾 Save JSON",
        #     command=self.save_json
        # ).pack(side="left", padx=8)
        
        ttk.Button(
            bottom,
            text="📋 Copy Result",
            command=self.copy_result
        ).pack(side="left")

        
        
        # === LOG ===
        log_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        log_frame.pack(fill="x")
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=5, state="disabled", font=("Consolas", 8))
        self.log_text.pack(fill="x")
    
    def build_ashal_tab(self):
        """Tab: Statistiche lette da Ashal - SCROLLABILE"""
        # Container con scroll
        canvas = tk.Canvas(self.tab_ashal, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_ashal, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Classe
        ttk.Label(inner, text="Classe:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.class_label = ttk.Label(inner, text="—", font=("TkDefaultFont", 10, "bold"))
        self.class_label.grid(row=0, column=1, sticky="w", padx=5, pady=2)
        
        # Separatore
        ttk.Separator(inner, orient="horizontal").grid(row=1, column=0, columnspan=4, sticky="ew", pady=5)
        
        # Statistiche (divise in due colonne)
        self.stats_labels = {}
        stats_left = [
            ("min_attack", "Min Attack:"),
            ("max_attack", "Max Attack:"),
            ("crit_chance", "Crit Chance (%):"),
            ("crit_dmg", "Crit Damage (%):"),
            ("maximize", "Maximize (%):"),
            ("polarize", "Polarize (%):"),
            ("adapt", "Adaptation (%):"),
        ]
        
        stats_right = [
            ("boss_dmg", "Boss Damage (%):"),
            ("all_skill_dmg", "All Skill Dmg (%):"),
            ("strength_dmg", "Strength Dmg (%):"),
            ("bravery_dmg", "Bravery Dmg (%):"),
            ("strength_cdr", "Strength CDR (%):"),
            ("bravery_cdr", "Bravery CDR (%):"),
        ]
        
        row = 2
        for i, (key, label) in enumerate(stats_left):
            ttk.Label(inner, text=label).grid(row=row+i, column=0, sticky="w", padx=5, pady=1)
            self.stats_labels[key] = ttk.Label(inner, text="—")
            self.stats_labels[key].grid(row=row+i, column=1, sticky="w", padx=5, pady=1)
        
        for i, (key, label) in enumerate(stats_right):
            ttk.Label(inner, text=label).grid(row=row+i, column=2, sticky="w", padx=5, pady=1)
            self.stats_labels[key] = ttk.Label(inner, text="—")
            self.stats_labels[key].grid(row=row+i, column=3, sticky="w", padx=5, pady=1)
        
        # Altre stats
        row += len(stats_left)
        ttk.Separator(inner, orient="horizontal").grid(row=row, column=0, columnspan=4, sticky="ew", pady=5)
        row += 1
        
        other_stats = [
            ("dmg50", "DMG below 50% HP:"),
            ("dmg50plus", "DMG above 50% HP:"),
            ("dmg100", "DMG below 100% HP:"),
            ("continuous_dmg", "Continuous DMG:"),
            ("action_speed", "Action Speed (%):"),
        ]
        
        for i, (key, label) in enumerate(other_stats):
            ttk.Label(inner, text=label).grid(row=row+i, column=0, sticky="w", padx=5, pady=1)
            self.stats_labels[key] = ttk.Label(inner, text="—")
            self.stats_labels[key].grid(row=row+i, column=1, sticky="w", padx=5, pady=1)
        
        # Total Power Ashal
        row += len(other_stats)
        ttk.Separator(inner, orient="horizontal").grid(row=row, column=0, columnspan=4, sticky="ew", pady=5)
        row += 1
        
        ttk.Label(inner, text="Ashal Total Power:", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        self.ashal_power_label = ttk.Label(inner, text="—", font=("TkDefaultFont", 10, "bold"))
        self.ashal_power_label.grid(row=row, column=1, sticky="w", padx=5, pady=2)
    
    def build_kor_tab(self):
        """Tab: Parametri KOR configurabili - SCROLLABILE"""
        # Container con scroll
        canvas = tk.Canvas(self.tab_kor, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_kor, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        # Rotella mouse
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta/120), "units"))
        inner.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta/120), "units"))
        scrollbar.pack(side="right", fill="y")
        
        self.kor_vars = {}
        row = 0
        
        def create_field(label, var, options=None, width=30):
            nonlocal row
            ttk.Label(inner, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=2)
            if options:
                widget = ttk.Combobox(inner, textvariable=var, values=options, width=width, state="readonly")
            else:
                widget = ttk.Entry(inner, textvariable=var, width=width)
            widget.grid(row=row, column=1, sticky="w", padx=5, pady=2)
            row += 1
            return widget
        # Incisioni Oro
        ttk.Label(inner, text="RESET CHANCE", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1

        self.kor_vars["reset_chance"] = tk.DoubleVar()
        create_field("Reset chance %:", self.kor_vars["reset_chance"])

        # Titoli
        ttk.Label(inner, text="TITOLI", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["titolo_principale"] = tk.StringVar()
        create_field("Titolo Principale:", self.kor_vars["titolo_principale"], TITOLI_PRINCIPALI)
        
        self.kor_vars["titolo_buff"] = tk.StringVar()
        create_field("Titolo Buff:", self.kor_vars["titolo_buff"], TITOLI_BUFF)
        
        # Atma
        ttk.Label(inner, text="ATMA", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["atma"] = tk.StringVar()
        create_field("Atma:", self.kor_vars["atma"], ATMA_LIST)
        
        self.kor_vars["atma_rarita"] = tk.StringVar()
        create_field("Rarità Atma:", self.kor_vars["atma_rarita"], ATMA_RARITA)
        
        # Artefatti
        ttk.Label(inner, text="ARTEFATTI", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["artefatto_slot1_colore"] = tk.StringVar()
        create_field("Slot 1 - Colore:", self.kor_vars["artefatto_slot1_colore"], COLORI)
        
        self.kor_vars["artefatto_slot1_pezzi"] = tk.StringVar()
        create_field("Slot 1 - Pezzi:", self.kor_vars["artefatto_slot1_pezzi"], PEZZI)
        
        self.kor_vars["artefatto_slot2_colore"] = tk.StringVar()
        create_field("Slot 2 - Colore:", self.kor_vars["artefatto_slot2_colore"], COLORI)
        
        self.kor_vars["artefatto_slot2_pezzi"] = tk.StringVar()
        create_field("Slot 2 - Pezzi:", self.kor_vars["artefatto_slot2_pezzi"], PEZZI)
        
        # Campo
        ttk.Label(inner, text="CAMPO RIFERIMENTO", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["campo_riferimento"] = tk.StringVar()
        create_field("Campo:", self.kor_vars["campo_riferimento"], CAMPIONI_CAMPO, 40)
        
        # Pet
        ttk.Label(inner, text="PET", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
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
        
        # Arma/Armor
        ttk.Label(inner, text="ARMA & ARMOR", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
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
        
        self.kor_vars["guanti_livello_potenziamento"] = tk.IntVar()   # <-- AGGIUNTO
        create_field("Guanti Livello:", self.kor_vars["guanti_livello_potenziamento"], LIVELLI)
        
        # Set Effect
        ttk.Label(inner, text="SET EFFECT", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["set_effect"] = tk.StringVar()
        create_field("Set Effect:", self.kor_vars["set_effect"], SET_EFFECTS)
        
        # Buffs
        ttk.Label(inner, text="BUFF", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["buff_equip_supporto"] = tk.StringVar()
        create_field("Buff Equip Supporto:", self.kor_vars["buff_equip_supporto"], BUFF_EQUIP)
        
        self.kor_vars["god_buff"] = tk.StringVar()
        create_field("God Buff:", self.kor_vars["god_buff"], GOD_BUFF)
        
        # Accessori
        ttk.Label(inner, text="ACCESSORI", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1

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
        
        # Buff Party
        ttk.Label(inner, text="BUFF PARTY", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["buff_party_danno_critico"] = tk.DoubleVar()
        create_field("Danno Critico:", self.kor_vars["buff_party_danno_critico"])
        
        self.kor_vars["buff_party_danno_abilita"] = tk.DoubleVar()
        create_field("Danno Abilità:", self.kor_vars["buff_party_danno_abilita"])
        
        self.kor_vars["buff_party_attacco_fisico"] = tk.DoubleVar()
        create_field("Attacco Fisico:", self.kor_vars["buff_party_attacco_fisico"])
        
        self.kor_vars["buff_party_attacco_magico"] = tk.DoubleVar()
        create_field("Attacco Magico:", self.kor_vars["buff_party_attacco_magico"])
        
        # Incisioni Oro
        ttk.Label(inner, text="INCISIONI ORO", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        self.kor_vars["incisione_oro_attacco_magico"] = tk.DoubleVar()
        create_field("Attacco %:", self.kor_vars["incisione_oro_attacco_magico"])
        
        self.kor_vars["incisione_oro_danno_abilita"] = tk.DoubleVar()
        create_field("Danno Abilità %:", self.kor_vars["incisione_oro_danno_abilita"])
        
        self.kor_vars["incisione_oro_danno_critico"] = tk.DoubleVar()
        create_field("Danno Critico %:", self.kor_vars["incisione_oro_danno_critico"])
        
        # Strength/Bravery Share
        ttk.Label(inner, text="DISTRIBUZIONE DANNO (SHARE)", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
        ttk.Label(inner, text="⚠️ La somma deve essere 100%", foreground="orange").grid(row=row, column=0, columnspan=2, sticky="w", padx=5)
        row += 1
        
        self.kor_vars["strength_share"] = tk.DoubleVar()
        create_field("Strength Share (%):", self.kor_vars["strength_share"])
        
        self.kor_vars["bravery_share"] = tk.DoubleVar()
        create_field("Bravery Share (%):", self.kor_vars["bravery_share"])

                # === BUFF AMBIENTE ===
        ttk.Label(inner, text="BUFF AMBIENTE", font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10,5))
        row += 1
        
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

        # Nella sezione "STATISTICHE ASHAL" o "PARAMETRI KOR", aggiungi:
        self.kor_vars["adattamento_iper"] = tk.DoubleVar()
        create_field("Hyper Adaptation (%):", self.kor_vars["adattamento_iper"])
        
        # Lega i cambiamenti delle variabili per salvare automaticamente
        for var in self.kor_vars.values():
            var.trace_add("write", self.on_kor_config_changed)
    
    def build_result_tab(self):
        """Tab: Risultato del calcolo - SCROLLABILE"""
        frame = ttk.Frame(self.tab_result, padding=10)
        frame.pack(fill="both", expand=True)
        
        # Container con scroll
        canvas = tk.Canvas(frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)
        
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Risultato principale
        result_frame = ttk.LabelFrame(inner, text="Total Power KOR", padding=20)
        result_frame.pack(fill="x", pady=10)
        
        self.kor_result_label = ttk.Label(
            result_frame,
            text="—",
            font=("TkDefaultFont", 24, "bold")
        )
        self.kor_result_label.pack()
        
        # Dettagli
        details_frame = ttk.LabelFrame(inner, text="Dettagli", padding=10)
        details_frame.pack(fill="both", expand=True, pady=10)
        
        self.details_text = scrolledtext.ScrolledText(details_frame, height=15, font=("Consolas", 9))
        self.details_text.pack(fill="both", expand=True)
    
    def load_config_to_ui(self):
        """Carica la config nei campi UI."""
        print("📋 Carico config nella UI...")
        for key, var in self.kor_vars.items():
            if key in self.config:
                value = self.config[key]
                try:
                    var.set(value)
                except Exception as e:
                    print(f"  ❌ {key} ERRORE: {e}")
        
        # Forza il refresh della UI
        self.update_idletasks()
    
    def on_kor_config_changed(self, *args):
        """Salva automaticamente quando un campo KOR cambia"""
        # NON salvare durante il caricamento iniziale
        if self._loading:
            return
        
        for key, var in self.kor_vars.items():
            try:
                self.config[key] = var.get()
            except Exception:
                pass
        save_config(self.config)
    
    def log(self, message):
        def update():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", message + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.after(0, update)
    
    def set_status(self, text):
        self.after(0, lambda: self.status_var.set(text))
    
    def read_ashal(self):
        """Legge i dati da Ashal"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("URL mancante", "Inserisci l'URL Ashal.")
            return
        
        self.read_button.configure(state="disabled")
        self.set_status("Lettura Ashal in corso...")
        self.log(f"📖 Lettura Ashal: {url[:80]}...")
        
        def worker():
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=False)
                    page = browser.new_page()
                    
                    self.log("Apro Ashal...")
                    page.goto(url, wait_until="domcontentloaded", timeout=120000)
                    page.wait_for_timeout(5000)
                    
                    self.class_name = get_selected_class(page)
                    self.log(f"Classe rilevata: {self.class_name}")
                    
                    # Leggi Attack Range
                    page.wait_for_timeout(2000)
                    
                    ashal_data, ashal_total_power = read_ashal_data(page)
                    ashal_data["class_name"] = self.class_name
                    
                    self.ashal_data = ashal_data
                    self.ashal_total_power = ashal_total_power
                    
                    browser.close()
                
                self.after(0, self.update_ashal_ui)
                self.set_status("✅ Ashal letto correttamente")
                self.log("✅ Lettura Ashal completata")
                
            except Exception as e:
                self.after(0, lambda: self.log(f"❌ ERRORE: {e}"))
                self.set_status("❌ Errore")
                messagebox.showerror("Errore", str(e))
            
            self.after(0, lambda: self.read_button.configure(state="normal"))
        
        threading.Thread(target=worker, daemon=True).start()
    
    def update_ashal_ui(self):
        """Aggiorna l'UI con i dati di Ashal"""
        if not self.ashal_data:
            return
        
        data = self.ashal_data
        
        # Classe
        self.class_label.configure(text=self.class_name)
        
        # Statistiche
        for key, label in self.stats_labels.items():
            value = data.get(key)
            if value is not None:
                label.configure(text=f"{value:,.2f}")
            else:
                label.configure(text="—")
        
        # Total Power Ashal
        if self.ashal_total_power is not None:
            self.ashal_power_label.configure(text=f"{self.ashal_total_power:,.0f}")
        else:
            self.ashal_power_label.configure(text="—")
        
        # Abilita il pulsante Calculate
        self.calculate_button.configure(state="normal")
        self.log("✅ Dati Ashal aggiornati nella UI")
    
    def calculate_kor(self):
        """Calcola il Total Power KOR"""
        if not self.ashal_data:
            messagebox.showwarning("Dati mancanti", "Leggi prima i dati da Ashal.")
            return
        
        self.calculate_button.configure(state="disabled")
        self.set_status("Calcolo in corso...")
        self.log("🧮 Calcolo Total Power KOR...")
        
        try:
            # Costruisci CharacterInput
            data = self.ashal_data
            config = self.config
            
            char = CharacterInput(
                # Da Ashal
                classe=data["class_name"],
                attacco_magico=data["min_attack"],
                attacco_magico_con_maximize=data["max_attack"],
                probabilita_critico=(data["crit_chance"] or 0) / 100.0,
                danno_critico=(data["crit_dmg"] or 0) / 100.0,
                maximize=(data["maximize"] or 0) / 100.0,
                polarize=(data["polarize"] or 0) / 100.0,
                danno_boss=(data["boss_dmg"] or 0) / 100.0,
                adattamento=(data["adapt"] or 0) / 100.0,
                danno_sopra_50pct_hp=(data["dmg50plus"] or 0) / 100.0,
                danno_sotto_50pct_hp=(data["dmg50"] or 0) / 100.0,
                danno_sotto_100pct_hp=(data["dmg100"] or 0) / 100.0,
                danno_continuo_3s=(data["continuous_dmg"] or 0) / 100.0,
                danno_abilita_forza=(data["strength_dmg"] or 0) / 100.0,
                danno_abilita_coraggio=(data["bravery_dmg"] or 0) / 100.0,
                riduzione_ricarica_abilita_forza=(data["strength_cdr"] or 0) / 100.0,
                riduzione_ricarica_abilita_coraggio=(data["bravery_cdr"] or 0) / 100.0,
                aumento_danno_tutte_abilita=(data["all_skill_dmg"] or 0) / 100.0,
                
                # Dalla config KOR
                reset_chance = config.get("reset_chance","RESET_CHANCE")/100,
                titolo_principale=config.get("titolo_principale", "Dogma"),
                titolo_buff=config.get("titolo_buff", "Concerto"),
                atma=config.get("atma", "Atma of the Stream"),
                atma_rarita=config.get("atma_rarita", "Unique"),
                artefatto_slot1_colore=config.get("artefatto_slot1_colore", "Yellow"),
                artefatto_slot1_pezzi=config.get("artefatto_slot1_pezzi", "5 Piece"),
                artefatto_slot2_colore=config.get("artefatto_slot2_colore", "Yellow"),
                artefatto_slot2_pezzi=config.get("artefatto_slot2_pezzi", "1 Piece or Not Equipped"),
                campo_riferimento=config.get("campo_riferimento", "Default\n(2026-01-16)"),
                pet_incoraggiamento=config.get("pet_incoraggiamento", "N/A"),
                pet_upgrade_soglia=config.get("pet_upgrade_soglia", "Above"),
                pet_bonus1_tipo=config.get("pet_bonus1_tipo", "N/A"),
                pet_bonus1_valore=config.get("pet_bonus1_valore", 0.0),
                pet_bonus2_tipo=config.get("pet_bonus2_tipo", "N/A"),
                pet_bonus2_valore=config.get("pet_bonus2_valore", 0.0),
                incisione_oro_attacco_magico=config.get("incisione_oro_attacco_magico", 0.0),
                incisione_oro_danno_abilita=config.get("incisione_oro_danno_abilita", 0.0),
                incisione_oro_danno_critico=config.get("incisione_oro_danno_critico", 0.0),
                arma_tipo=config.get("arma_tipo", "N/A"),
                arma_livello_potenziamento=config.get("arma_livello_potenziamento", 0),
                top_livello_potenziamento=config.get("top_livello_potenziamento", 0),
                bottom_livello_potenziamento=config.get("bottom_livello_potenziamento", 0),
                scarpe_livello_potenziamento=config.get("scarpe_livello_potenziamento", 0),
                guanti_livello_potenziamento=config.get("guanti_livello_potenziamento", 0),  # <-- AGGIUNTO
                set_effect=config.get("set_effect", "N/A"),
                buff_equip_supporto=config.get("buff_equip_supporto", "N/A"),
                god_buff=config.get("god_buff", "N/A"),
                accessorio_volto=config.get("accessorio_volto", "N/A"),
                accessori_impero_3pezzi=config.get("accessori_impero_3pezzi", "N/A"),
                orecchino_antenna=config.get("orecchino_antenna", "N/A"),
                buff_party_danno_critico=config.get("buff_party_danno_critico", 0.0),
                buff_party_danno_abilita=config.get("buff_party_danno_abilita", 0.0),
                buff_party_attacco_fisico=config.get("buff_party_attacco_fisico", 0.0),
                buff_party_attacco_magico=config.get("buff_party_attacco_magico", 0.0),
                strength_share=config.get("strength_share", 50.0) / 100.0,
                bravery_share=config.get("bravery_share", 50.0) / 100.0,
                attacco_magico_arma=0.0,
                adattamento_iper=config.get("adattamento_iper", 0.0) / 100,
                danno_condizionale_hp_bonus=0.0,
                furniture_buff=config.get("furniture_buff", "N/A"),           # <-- AGGIUNTO
                elixir_buff=config.get("elixir_buff", "N/A"),                 # <-- AGGIUNTO
                event_buff=config.get("event_buff", "N/A"),                   # <-- AGGIUNTO
                support_buff=config.get("support_buff", "N/A"),               # <-- AGGIUNTO
                potion_buff=config.get("potion_buff", "N/A"),                 # <-- AGGIUNTO
                accessorio_viso_basso=config.get("accessorio_viso_basso", "N/A"),
                anello=config.get("anello", "N/A"),
            )
            
            # Calcola
            
            calculator = KorCalculator()
            self.kor_total_power = calculator.calculate(char)
            
            # Aggiorna UI
            self.after(0, self.update_result_ui)
            self.set_status(f"✅ Calcolato: {self.kor_total_power:,.6f}")
            self.log(f"✅ Total Power KOR: {self.kor_total_power:.6f}")
            
        except Exception as e:
            self.log(f"❌ ERRORE calcolo: {e}")
            self.set_status("❌ Errore calcolo")
            messagebox.showerror("Errore calcolo", str(e))
        
        self.after(0, lambda: self.calculate_button.configure(state="normal"))
    
    def update_result_ui(self):
        """Aggiorna il tab Result"""
        if self.kor_total_power is None:
            return
        
        self.kor_result_label.configure(text=f"{self.kor_total_power:,.6f}")
        
        # Dettagli
        self.details_text.configure(state="normal")
        self.details_text.delete(1.0, "end")
        
        details = []
        details.append("=" * 60)
        details.append("TOTAL POWER KOR")
        details.append("=" * 60)
        details.append(f"KOR Total Power: {self.kor_total_power:,.6f}")
        details.append("")
        
        if self.ashal_total_power is not None:
            details.append("-" * 60)
            details.append("CONFRONTO ASHAL / KOR")
            details.append("-" * 60)
            details.append(f"Ashal Total Power: {self.ashal_total_power:,.0f}")
            
            diff = self.kor_total_power - self.ashal_total_power
            ratio = self.kor_total_power / self.ashal_total_power if self.ashal_total_power else 0
            diff_pct = (ratio - 1) * 100
            
            details.append(f"Differenza: {diff:+,.6f}")
            details.append(f"Rapporto: {ratio:.8f}x")
            details.append(f"Variazione %: {diff_pct:+.6f}%")
        
        details.append("")
        details.append("=" * 60)
        details.append("PARAMETRI KOR")
        details.append("=" * 60)
        
        for key, value in self.config.items():
            if key in ["strength_share", "bravery_share"]:
                details.append(f"{key}: {value}%")
            else:
                details.append(f"{key}: {value}")
        
        self.details_text.insert(1.0, "\n".join(details))
        self.details_text.configure(state="disabled")
    
    def save_json(self):
        """Salva i dati in un JSON"""
        if not self.ashal_data:
            messagebox.showwarning("Nessun dato", "Leggi prima i dati da Ashal.")
            return
        
        output = {
            "ashal_data": self.ashal_data,
            "ashal_total_power": self.ashal_total_power,
            "kor_config": self.config,
            "kor_total_power": self.kor_total_power,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        
        filename = f"ashal_kor_data_{time.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = BASE_DIR / filename
        
        try:
            with filepath.open("w", encoding="utf-8") as f:
                json.dump(output, f, indent=4, ensure_ascii=False)
            self.log(f"💾 JSON salvato: {filename}")
            self.set_status(f"✅ Salvato: {filename}")
            messagebox.showinfo("Salvato", f"File salvato:\n{filepath}")
        except Exception as e:
            self.log(f"❌ Errore salvataggio: {e}")
            messagebox.showerror("Errore", str(e))
    
    def copy_result(self):
        """Copia il risultato negli appunti"""
        if self.kor_total_power is None:
            messagebox.showwarning("Nessun risultato", "Calcola prima il Total Power KOR.")
            return
        
        text = f"KOR Total Power: {self.kor_total_power:,.6f}"
        if self.ashal_total_power:
            text += f"\nAshal Total Power: {self.ashal_total_power:,.0f}"
            diff = self.kor_total_power - self.ashal_total_power
            ratio = self.kor_total_power / self.ashal_total_power if self.ashal_total_power else 0
            text += f"\nDifferenza: {diff:+,.6f}"
            text += f"\nRapporto: {ratio:.8f}x"
        
        self.clipboard_clear()
        self.clipboard_append(text)
        self.set_status("📋 Copiato negli appunti")
        self.log("📋 Risultato copiato negli appunti")
    
    def on_close(self):
        self.destroy()


# ============================================================
# MAIN
# ============================================================

def main():
    app = AshalKorCalculator()
    app.mainloop()


if __name__ == "__main__":
    main()