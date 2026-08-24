#!/usr/bin/env python3
"""
GUI per calculator_crak_old()
- Inserisci URL Ashal
- Pulsante "Write on Excel"
- Legge dati da Ashal, scrive su Excel, calcola Total Power KOR
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright
from openpyxl import load_workbook
from elaborate import CharacterInput, KorCalculator


# ================================================================
# CONFIG
# ================================================================

BASE_DIR = Path(__file__).resolve().parent
EXCEL_FILE = BASE_DIR / "Kor_Calculator.xlsx"
SHEET_NAME = "<Main>"

DEFAULT_URL = (
    "https://www.ashal.eu/calcs/equip?$41&85maw2Cw2uw2uw2ww2uw2o!31wU!210102040gxk!jgwxx424448ggwx12244888g0w12I5j1g!2g0w10204N1E!i1x3264c8ogMxx3264c8ogMxx3265oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w!2A20401044as!i94i8Ah8yh4y94i8Ah8yh4y94i8AlwGi0w0880g0wK1s2M!5w10204080g0w10204080g0w10204080gbwn0K1s2U5Mbwn0K040o0Mw!66wa9v14i_60BYAgU!3ew!214!36Ii045w!3_!3awwgEpw!210Yqb2bg!24x0w0a!317EM04080g0w108!2w1080Ew4!41B5aucc0w4080g1Fdi2sk0w!4M513g!2A0w!31!9w!31!819p95FUqmF7A0U!41BAOO0Opcw!45E0E0J0Qc!5k&1g52Aa5okbgH50mb0QS0fQ23U2gg5c0rk0SG1xU11oy314728d41c01Q8-E2QM2P1Au0T01&--------------------ciD4Ar4&z6sEpaE1Ww&8&!-!-!D&"
)


# ================================================================
# FUNZIONI ASHAL
# ================================================================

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
        "Adaptation (%)": parse_number(get_value(page, "accs_total_adapt")),
        "Polarize (%)": parse_number(get_value(page, "accs_total_aadmg")),
        "DMG below 50% HP": parse_number(get_value(page, "accs_total_dmg50")),
        "DMG above 50% HP": parse_number(get_value(page, "accs_total_dmg50+")),
        "DMG below 100% HP": parse_number(get_value(page, "accs_total_dmg100")),
        "Continuous DMG": parse_number(get_value(page, "accs_total_acdmg")),
        "Boss Damage (%)": parse_number(get_value(page, "accs_total_bossdmg")),
        "Critical Chance (%)": parse_number(get_value(page, "accs_total_norm_crit")),
        "Maximize (%)": parse_number(get_value(page, "accs_total_norm_maxi")),
        "All Skill Dmg Increase (%)": parse_number(get_value(page, "accs_total_norm_alldmg")),
        "Strength Skill Dmg (%)": parse_number(get_value(page, "accs_total_norm_strength")),
        "Bravery Skill Dmg (%)": parse_number(get_value(page, "accs_total_norm_brave")),
        "Min Attack w/ Maximize": min_attack,
        "Mag. Atk w/ Maximize": max_attack,
        "Critical Damage (%)": parse_number(get_value(page, "accs_total_norm_critdmg")),
        "Strength Skill CDR (%)": parse_number(get_value(page, "accs_total_norm_strengthcdr")),
        "Bravery Skill CDR (%)": parse_number(get_value(page, "accs_total_norm_bravecdr")),
        "Action Speed (%)": parse_number(get_value(page, "accs_total_norm_as")),
    }

    # Total Power Ashal
    ashal_total_power_text = get_value(page, "skilldmg_breakdown_total3")
    ashal_total_power = parse_number(ashal_total_power_text)

    return ashal_data, ashal_total_power, min_attack, max_attack


# ================================================================
# SCRITTURA EXCEL
# ================================================================

CELL_MAPPING = [
    {"name": "Min Attack w/ Maximize", "cell": "C11", "percentage": False},
    {"name": "Mag. Atk w/ Maximize", "cell": "C12", "percentage": False},
    {"name": "Adaptation (%)", "cell": "C14", "percentage": True},
    {"name": "Polarize (%)", "cell": "C20", "percentage": True},
    {"name": "DMG below 50% HP", "cell": "C25", "percentage": True},
    {"name": "DMG above 50% HP", "cell": "C24", "percentage": True},
    {"name": "DMG below 100% HP", "cell": "C26", "percentage": True},
    {"name": "Continuous DMG", "cell": "C22", "percentage": True},
    {"name": "Boss Damage (%)", "cell": "C21", "percentage": True},
    {"name": "Critical Chance (%)", "cell": "C17", "percentage": True},
    {"name": "Maximize (%)", "cell": "C19", "percentage": True},
    {"name": "All Skill Dmg Increase (%)", "cell": "C33", "percentage": True},
    {"name": "Strength Skill Dmg (%)", "cell": "C29", "percentage": True},
    {"name": "Bravery Skill Dmg (%)", "cell": "C30", "percentage": True},
    {"name": "Critical Damage (%)", "cell": "C18", "percentage": True},
    {"name": "Strength Skill CDR (%)", "cell": "C31", "percentage": True},
    {"name": "Bravery Skill CDR (%)", "cell": "C32", "percentage": True},
    {"name": "Action Speed (%)", "cell": "C35", "percentage": True},
]


def write_excel_values(ashal_data, log_callback=None):
    """Scrive i dati su Excel."""
    
    if not EXCEL_FILE.exists():
        raise FileNotFoundError(f"File Excel non trovato:\n{EXCEL_FILE}")

    def log(msg):
        if log_callback:
            log_callback(msg)
        else:
            print(msg)

    log("\n" + "=" * 60)
    log("          SCRITTURA DATI EXCEL")
    log("=" * 60 + "\n")

    workbook = load_workbook(filename=EXCEL_FILE)

    try:
        if SHEET_NAME not in workbook.sheetnames:
            raise RuntimeError(f"Foglio '{SHEET_NAME}' non trovato.")

        sheet = workbook[SHEET_NAME]

        for item in CELL_MAPPING:
            name = item["name"]
            cell_name = item["cell"]
            is_percentage = item["percentage"]

            value = ashal_data.get(name)

            if value is None:
                log(f"ATTENZIONE: {name} = None")
                continue

            numeric_value = float(value)

            if is_percentage:
                numeric_value /= 100.0

            sheet[cell_name] = numeric_value

            log(f"SCRITTA {cell_name} = {numeric_value}" + (" (percentuale)" if is_percentage else ""))

        workbook.save(EXCEL_FILE)
        log("\n✅ Dati salvati nel file XLSX.")

    finally:
        workbook.close()


# ================================================================
# CALCOLA TOTAL POWER KOR
# ================================================================

def calculate_kor_power(ashal_data, class_name):
    """Calcola Total Power KOR."""
    
    character = CharacterInput(
        classe=class_name,
        titolo_principale="Dogma",
        titolo_buff="Concerto",
        atma="Atma of the Stream",
        artefatto_slot1_colore="Yellow",
        artefatto_slot1_pezzi="5 Piece",
        artefatto_slot2_colore="Yellow",
        artefatto_slot2_pezzi="1 Piece or Not Equipped",

        attacco_magico=ashal_data["Min Attack w/ Maximize"],
        attacco_magico_con_maximize=ashal_data["Mag. Atk w/ Maximize"],
        probabilita_critico=ashal_data["Critical Chance (%)"] / 100.0 if ashal_data["Critical Chance (%)"] else 0,
        danno_critico=ashal_data["Critical Damage (%)"] / 100.0 if ashal_data["Critical Damage (%)"] else 0,
        maximize=ashal_data["Maximize (%)"] / 100.0 if ashal_data["Maximize (%)"] else 0,
        polarize=ashal_data["Polarize (%)"] / 100.0 if ashal_data["Polarize (%)"] else 0,
        danno_boss=ashal_data["Boss Damage (%)"] / 100.0 if ashal_data["Boss Damage (%)"] else 0,
        adattamento=ashal_data["Adaptation (%)"] / 100.0 if ashal_data["Adaptation (%)"] else 0,
        danno_sopra_50pct_hp=ashal_data["DMG above 50% HP"] / 100.0 if ashal_data["DMG above 50% HP"] else 0,
        danno_sotto_50pct_hp=ashal_data["DMG below 50% HP"] / 100.0 if ashal_data["DMG below 50% HP"] else 0,
        danno_sotto_100pct_hp=ashal_data["DMG below 100% HP"] / 100.0 if ashal_data["DMG below 100% HP"] else 0,
        danno_continuo_3s=ashal_data["Continuous DMG"] / 100.0 if ashal_data["Continuous DMG"] else 0,
        danno_abilita_forza=ashal_data["Strength Skill Dmg (%)"] / 100.0 if ashal_data["Strength Skill Dmg (%)"] else 0,
        danno_abilita_coraggio=ashal_data["Bravery Skill Dmg (%)"] / 100.0 if ashal_data["Bravery Skill Dmg (%)"] else 0,
        riduzione_ricarica_abilita_forza=ashal_data["Strength Skill CDR (%)"] / 100.0 if ashal_data["Strength Skill CDR (%)"] else 0,
        riduzione_ricarica_abilita_coraggio=ashal_data["Bravery Skill CDR (%)"] / 100.0 if ashal_data["Bravery Skill CDR (%)"] else 0,
        aumento_danno_tutte_abilita=ashal_data["All Skill Dmg Increase (%)"] / 100.0 if ashal_data["All Skill Dmg Increase (%)"] else 0,
    )

    return KorCalculator.calculate(character)


# ================================================================
# GUI
# ================================================================

class KorExcelWriterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KOR Excel Writer")
        self.root.geometry("900x750")
        self.root.minsize(800, 600)

        self.running = False
        self.browser = None

        self.build_ui()

    def build_ui(self):
        # Frame superiore
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text="Ashal URL:").pack(side="left")

        self.url_var = tk.StringVar(value=DEFAULT_URL)
        self.url_entry = ttk.Entry(top_frame, textvariable=self.url_var)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=8)

        self.write_button = ttk.Button(
            top_frame,
            text="📝 Write on Excel",
            command=self.start_write
        )
        self.write_button.pack(side="right")

        # Frame log
        log_frame = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        log_frame.pack(fill="both", expand=True)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=20,
            font=("Consolas", 9),
            state="disabled"
        )
        self.log_text.pack(fill="both", expand=True)

        # Footer
        footer = ttk.Frame(self.root, padding=(10, 5, 10, 10))
        footer.pack(fill="x")

        self.status_var = tk.StringVar(value="Pronto")
        ttk.Label(footer, textvariable=self.status_var).pack(side="left")

        ttk.Button(
            footer,
            text="🗑️ Clear Log",
            command=self.clear_log
        ).pack(side="right")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def log(self, message):
        def update():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", message + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.root.after(0, update)

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete(1.0, "end")
        self.log_text.configure(state="disabled")

    def set_status(self, text):
        self.root.after(0, lambda: self.status_var.set(text))

    def start_write(self):
        if self.running:
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("URL mancante", "Inserisci l'URL Ashal.")
            return

        self.running = True
        self.write_button.configure(state="disabled")
        self.set_status("In esecuzione...")

        thread = threading.Thread(target=self.worker, args=(url,), daemon=True)
        thread.start()

    def worker(self, url):
        try:
            self.log("")
            self.log("=" * 70)
            self.log("       ASHAL -> KOR CALCULATOR")
            self.log("=" * 70)
            self.log("")

            self.log(f"URL: {url[:80]}...")

            with sync_playwright() as p:
                self.log("Apro Ashal...")
                browser = p.chromium.launch(headless=False)
                self.browser = browser

                page = browser.new_page()
                page.goto(url, wait_until="domcontentloaded")
                self.log("Attendo caricamento Ashal...")
                page.wait_for_timeout(5000)
                self.log("Ashal caricato.\n")

                # Leggi classe
                class_name = get_selected_class(page)
                self.log(f"Classe selezionata in Ashal: {class_name}")

                # Leggi Attack Range
                self.log("\nLeggo Attack Range dopo Maximize...")
                page.wait_for_timeout(2000)

                # Leggi tutti i dati
                ashal_data, ashal_total_power, min_attack, max_attack = read_ashal_data(page)

                # Stampa dati
                self.log("\n" + "=" * 70)
                self.log("              DATI ASHAL")
                self.log("=" * 70 + "\n")

                for name, value in ashal_data.items():
                    self.log(f"{name:<40} {value}")

                self.log("\n" + "-" * 70)
                self.log(f"Min Attack              : {min_attack}")
                self.log(f"Max Attack              : {max_attack}")
                self.log(f"Ashal Total Power      : {ashal_total_power}")

                # Chiudi browser
                self.log("\nChiudo browser Ashal...")
                browser.close()
                self.browser = None

            # Scrittura Excel
            self.log("")
            write_excel_values(ashal_data, self.log)

            # Calcola Total Power KOR
            self.log("\n" + "=" * 70)
            self.log("              TOTAL POWER KOR")
            self.log("=" * 70 + "\n")

            python_total_power = calculate_kor_power(ashal_data, class_name)

            self.log(f"Classe             : {class_name}")
            self.log(f"Ashal Total Power  : {ashal_total_power}")
            self.log(f"KOR Total Power    : {python_total_power:,.6f}")

            # Confronto
            if ashal_total_power is not None and ashal_total_power != 0:
                ratio = python_total_power / ashal_total_power
                diff_pct = (ratio - 1) * 100
                diff_abs = python_total_power - ashal_total_power

                self.log("\n" + "-" * 70)
                self.log("CONFRONTO ASHAL / KOR")
                self.log("-" * 70)
                self.log(f"Differenza assoluta    : {diff_abs:,.6f}")
                self.log(f"Rapporto KOR / Ashal   : {ratio:.8f}x")
                self.log(f"Differenza percentuale : {diff_pct:+.6f}%")

            self.log("\n" + "=" * 70)
            self.log("        OPERAZIONE COMPLETATA")
            self.log("=" * 70)
            self.log(f"\nTotal Power KOR finale: {python_total_power:,.6f}")

            self.set_status("✅ Completato")

        except Exception as error:
            self.log("")
            self.log("❌ ERRORE:")
            self.log(str(error))
            self.set_status("❌ Errore")
            messagebox.showerror("Errore", str(error))

        finally:
            self.running = False
            self.root.after(0, lambda: self.write_button.configure(state="normal"))
            if self.browser:
                try:
                    self.browser.close()
                except:
                    pass
                self.browser = None

    def on_close(self):
        if self.running:
            if not messagebox.askyesno("Chiusura", "Operazione in corso. Chiudere comunque?"):
                return

        if self.browser:
            try:
                self.browser.close()
            except:
                pass

        self.root.destroy()


# ================================================================
# MAIN
# ================================================================

def main():
    root = tk.Tk()
    app = KorExcelWriterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()