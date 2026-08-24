#!/usr/bin/env python3

"""
ashal_accessory_manager.py

Gestore grafico per gli accessori di Ashal.

FUNZIONAMENTO
-------------

1. Apre Ashal con Playwright.
2. Estrae automaticamente le categorie accessori.
3. Corregge i duplicati anomali di Ashal:
       valore più piccolo -> versione normale
       valore successivo  -> [NO SET]

4. Costruisce una GUI Tkinter.

5. A SINISTRA:
       checkbox dei set
       -> selezionano/deselezionano tutti gli accessori del set

6. A DESTRA:
       checkbox dei singoli accessori
       -> possono essere modificati individualmente
       -> NON modificano il checkbox del set

7. FILTER:
       crea "ashal_accessory_filtered.json"
       mantenendo solamente gli accessori selezionati.

8. DALLA SECONDA ESECUZIONE:
       se esistono sia:
           ashal_accessory_options.json
           ashal_accessory_filtered.json

       allora:

       - gli accessori già esistenti mantengono il loro stato;
       - gli accessori nuovi vengono attivati automaticamente;
       - i set già esistenti mantengono il loro stato;
       - i set nuovi vengono attivati automaticamente;
       - lo stato dei singoli accessori rimane indipendente
         dallo stato del checkbox del set.

IMPORTANTE
----------

Il programma NON usa una lista hardcoded di set da mantenere.

I set vengono ricavati automaticamente dal JSON di Ashal.
"""

import json
import re
import tkinter as tk

from pathlib import Path
from tkinter import ttk, messagebox
from playwright.sync_api import sync_playwright


# ============================================================
# CONFIG
# ============================================================

URL = """https://www.ashal.eu/calcs/equip?$41&slmaw2ww2ow2ow2ow2ow2iw2E1wU!3w102080gxk!jgwxx424448ggwx1224488ggww12I5j1g!2g0w10204x1E!i1i2y54agkwExh2y54a8kgExh2y55oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w01020401046as!i98igAx8yh4y94i8Ah8yh4y94i8AlwGj33gEg0w0wg0w2E!410204080g0w10204080g0w10204080g0wc0o0M1w3060c0o0M080w102x222AsSwa8v24k_69JYAgU!3ew!214!36Qw!2866!2_!3aEggcpw!212oCi2g20k4x0w08!317EM04080g0w107!2w108!2c08!bc!dc!4M!8c0801!9c!31!818Gz4zkh6j3xwg!41BAOO0Opcw!45E0E0J0Qc!5k&2wa58kaMEmxma0Im1FI0vE52M8fw910946iceB8uC0dG0rl0SO0zI0i!2zM0r022!2A08Q4hM27w45y8c4gs8wQg4M07gj_yHj0bc6&--------------------ciEkwyL&zmsEpaEcyw&0&&"""

SCRIPT_DIR = Path(__file__).resolve().parent

RAW_FILE = SCRIPT_DIR / "ashal_accessory_options.json"
FILTERED_FILE = SCRIPT_DIR / "ashal_accessory_filtered.json"


# ============================================================
# CATEGORIE DA ESTRARRE
# ============================================================

SELECT_IDS = [
    "accs_wepcos_select",
    "accs_wepacc_ib_select",
    "accs_support_ib_select",
    "accs_facetop_ib_select",
    "accs_topacc_ib_select",
    "accs_botacc_ib_select",
    "accs_facemid_ib_select",
    "accs_facebot_ib_select",
    "accs_faceear_ib_select",
    "accs_arm_ib_select",
    "accs_neck_ib_select",
    "accs_ring_ib_select",
]


# ============================================================
# NOMI DEGLI SLOT
# ============================================================

SLOT_NAMES = {
    "accs_wepcos_select": "Weapon Costume",
    "accs_wepacc_ib_select": "Weapon",
    "accs_support_ib_select": "Support Unit",
    "accs_facetop_ib_select": "Face Top",
    "accs_topacc_ib_select": "Top Accessory",
    "accs_botacc_ib_select": "Bottom Accessory",
    "accs_facemid_ib_select": "Face Middle",
    "accs_facebot_ib_select": "Face Bottom",
    "accs_faceear_ib_select": "Earring",
    "accs_arm_ib_select": "Arm",
    "accs_neck_ib_select": "Necklace",
    "accs_ring_ib_select": "Ring",
}


# ============================================================
# ESTRAZIONE
# ============================================================

def extract_select_data(page, select_id):
    """
    Legge direttamente il <select> nativo di Ashal.
    """

    return page.evaluate(
        """(id) => {
            const select = document.getElementById(id);

            if (!select)
                return null;

            const options = Array.from(select.options)
                .filter(o => !o.disabled)
                .map(o => ({
                    value: o.value,
                    text: o.text.trim()
                }));

            const selected = select.selectedOptions.length
                ? select.selectedOptions[0]
                : null;

            const selectedData = selected
                ? {
                    value: selected.value,
                    text: selected.text.trim()
                }
                : null;

            return {
                id: id,
                selected: selectedData,
                options: options,
                selectedHistory:
                    selectedData ? [selectedData] : []
            };
        }""",
        select_id,
    )


def extract_from_ashal():
    """
    Apre Ashal e restituisce il JSON completo.
    """

    print()
    print("=" * 70)
    print("APERTURA ASHAL")
    print("=" * 70)
    print()

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        context = browser.new_context()
        page = context.new_page()

        print("Apro Ashal...")

        page.goto(
            URL,
            wait_until="networkidle",
            timeout=120000,
        )

        print("Ashal caricato.")
        print()

        elements = {}

        for select_id in SELECT_IDS:

            data = extract_select_data(
                page,
                select_id,
            )

            if data is None:

                print(
                    f"[MANCA] {select_id}"
                )

                continue

            elements[select_id] = data

            selected_text = (
                data["selected"]["text"]
                if data["selected"]
                else "(nessuna selezione)"
            )

            print(
                f"[OK] {select_id:28} "
                f"{len(data['options']):3} opzioni | "
                f"{selected_text}"
            )

        browser.close()

    return {
        "elements": elements
    }


# ============================================================
# CORREZIONE DUPLICATI ASHAL
# ============================================================

def fix_duplicate_options(data):
    """
    Corregge le anomalie in cui Ashal presenta due volte
    lo stesso accessorio.

    Esempio:

        value 41 -> Ballad of Hwarang Arm Accessory
        value 42 -> Ballad of Hwarang Arm Accessory

    diventa:

        value 41 -> Ballad of Hwarang Arm Accessory
        value 42 -> [NO SET] Ballad of Hwarang Arm Accessory

    Il VALUE originale viene sempre conservato.
    """

    for select_id, select_data in data["elements"].items():

        options = select_data.get(
            "options",
            []
        )

        seen = set()

        for option in options:

            text = option.get(
                "text",
                ""
            ).strip()

            if not text:
                continue

            if text.startswith("[NO SET]"):
                continue

            normalized = re.sub(
                r"^\[NO SET\]\s*",
                "",
                text,
                flags=re.IGNORECASE,
            ).strip()

            if normalized not in seen:

                seen.add(normalized)

                continue

            option["text"] = (
                "[NO SET] "
                + normalized
            )

    return data


# ============================================================
# SALVATAGGIO RAW
# ============================================================

def save_raw(data):

    RAW_FILE.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


# ============================================================
# IDENTIFICAZIONE SET
# ============================================================

def clean_accessory_name(text):
    """
    Rimuove [NO SET].
    """

    return re.sub(
        r"^\[NO SET\]\s*",
        "",
        text.strip(),
        flags=re.IGNORECASE,
    )


def detect_set_name(text):
    """
    Ricava automaticamente il nome del set.

    Gestisce:

        Radiant Flower: Dance
            -> Radiant Flower

        Radiant Flower: Spirit
            -> Radiant Flower

        Eligos: Evil Eye
            -> Eligos

        Eligos: Devil's Ear
            -> Eligos

        Crest Drain Arm Accessory
            -> Crest Drain

        Ballad of Hwarang Arm Accessory
            -> Ballad of Hwarang

        Grandiflora Necklace
            -> Grandiflora
    """

    text = clean_accessory_name(text).strip()

    if not text:
        return text

    # --------------------------------------------------------
    # FORMATO CON :
    # --------------------------------------------------------

    if ":" in text:

        base = text.split(
            ":",
            1
        )[0].strip()

        if base:
            return base

    # --------------------------------------------------------
    # SUFFISSI STANDARD
    # --------------------------------------------------------

    suffixes = [
        "Support Unit Accessory",
        "Weapon Accessory",
        "Face Middle Accessory",
        "Face Bottom Accessory",
        "Face Top Accessory",
        "Bottom Accessory",
        "Top Accessory",
        "Arm Accessory",
        "Necklace Accessory",
        "Ring Accessory",
        "Earring Accessory",
        "Support Unit",
        "Weapon",
        "Necklace",
        "Earring",
        "Ring",
        "Arm",
        "Bottom",
        "Top",
    ]

    suffixes.sort(
        key=len,
        reverse=True,
    )

    text_lower = text.lower()

    for suffix in suffixes:

        if text_lower.endswith(
            suffix.lower()
        ):

            name = text[
                :-len(suffix)
            ].strip()

            if name:
                return name

    return text


# ============================================================
# NORMALIZZAZIONE SET
# ============================================================

def normalize_set_names(sets):
    """
    Raggruppamento automatico dei set.

    Esempi:

        Masquerade Mask
        Masquerade Wings
        Masquerade Crown
        ...

        -> Masquerade

        Radiant Flower: Dance
        Radiant Flower: Spirit

        -> Radiant Flower

        Velder Imperial Arm
        Velder Imperial Guard Cloack
        Velder Imperial Guard Royal

        -> Velder Imperial

    Non usa una lista hardcoded.
    """

    if not sets:
        return {}

    # ========================================================
    # UTILITIES
    # ========================================================

    def clean(text):

        return re.sub(
            r"\s+",
            " ",
            text.strip(),
        )

    def words(text):

        return re.findall(
            r"[A-Za-zÀ-ÖØ-öø-ÿ0-9']+",
            text,
        )

    def normalized_words(text):

        return [
            x.lower()
            for x in words(text)
        ]

    # ========================================================
    # NORMALIZZA NOMI
    # ========================================================

    clean_sets = {}

    for original_name, accessories in sets.items():

        name = clean(
            original_name
        )

        clean_sets.setdefault(
            name,
            []
        ).extend(
            accessories
        )

    names = list(
        clean_sets.keys()
    )

    # ========================================================
    # CONTA PEZZI
    # ========================================================

    def item_count(name):

        return len(
            clean_sets.get(
                name,
                []
            )
        )

    # ========================================================
    # CANDIDATO ESPLICITO
    # ========================================================

    def explicit_base(name):

        if ":" in name:

            base = name.split(
                ":",
                1
            )[0].strip()

            if base:
                return base

        if " - " in name:

            base = name.split(
                " - ",
                1
            )[0].strip()

            if base:
                return base

        return None

    # ========================================================
    # GRUPPI ESPLICITI
    # ========================================================

    explicit_groups = {}

    for name in names:

        base = explicit_base(
            name
        )

        if not base:
            continue

        key = base.lower()

        explicit_groups.setdefault(
            key,
            {
                "name": base,
                "members": [],
            },
        )

        explicit_groups[key][
            "members"
        ].append(name)

    assigned = {}

    # ========================================================
    # APPLICA GRUPPI ESPLICITI
    # ========================================================

    for group in explicit_groups.values():

        members = group["members"]

        if len(members) < 2:
            continue

        base = group["name"]

        for member in members:

            assigned[member] = base

    # ========================================================
    # PREFISSI
    # ========================================================

    prefix_candidates = {}

    for name in names:

        w = words(name)

        if len(w) < 2:
            continue

        for length in range(
            1,
            len(w),
        ):

            prefix = " ".join(
                w[:length]
            )

            key = prefix.lower()

            prefix_candidates.setdefault(
                key,
                {
                    "name": prefix,
                    "members": [],
                },
            )

            prefix_candidates[key][
                "members"
            ].append(name)

    # ========================================================
    # INFORMAZIONI CANDIDATI
    # ========================================================

    candidates = []

    for candidate in prefix_candidates.values():

        base = candidate["name"]

        members = list(
            dict.fromkeys(
                candidate["members"]
            )
        )

        if len(members) < 2:
            continue

        total_items = sum(
            item_count(member)
            for member in members
        )

        name_count = len(
            members
        )

        word_count = len(
            words(base)
        )

        candidates.append(
            {
                "name": base,
                "members": members,
                "total_items": total_items,
                "name_count": name_count,
                "word_count": word_count,
            }
        )

    # ========================================================
    # TROVA MIGLIOR CANDIDATO
    # ========================================================

    for name in names:

        if name in assigned:
            continue

        best = None
        best_score = None

        for candidate in candidates:

            base = candidate["name"]

            base_words = normalized_words(
                base
            )

            name_words = normalized_words(
                name
            )

            if len(base_words) >= len(
                name_words
            ):
                continue

            if name_words[
                :len(base_words)
            ] != base_words:
                continue

            score = 0

            # Molti pezzi = forte indicazione
            # di un vero set.

            score += (
                candidate["total_items"]
                * 10
            )

            # Molti nomi diversi
            # = maggiore probabilità.

            score += (
                candidate["name_count"]
                * 20
            )

            # Penalizza candidati troppo lunghi.

            score -= (
                candidate["word_count"]
                * 8
            )

            # Almeno 4 elementi.

            if candidate["total_items"] >= 4:
                score += 100

            # Formato esplicito:
            #
            # Archpriest - Blessing
            # -> Archpriest

            explicit = explicit_base(
                name
            )

            if explicit:

                if (
                    base.lower()
                    == explicit.lower()
                ):
                    score += 500

            if (
                best_score is None
                or score > best_score
            ):

                best_score = score
                best = candidate

        if best is not None:

            assigned[name] = best["name"]

    # ========================================================
    # COLLASSA GRUPPI GERARCHICI
    # ========================================================

    changed = True

    while changed:

        changed = False

        group_names = list(
            set(
                assigned.values()
            )
        )

        for long_name in group_names:

            long_words = normalized_words(
                long_name
            )

            for short_name in group_names:

                if (
                    short_name.lower()
                    == long_name.lower()
                ):
                    continue

                short_words = normalized_words(
                    short_name
                )

                if len(short_words) >= len(
                    long_words
                ):
                    continue

                if long_words[
                    :len(short_words)
                ] != short_words:
                    continue

                long_members = [
                    name
                    for name, target
                    in assigned.items()
                    if target.lower()
                    == long_name.lower()
                ]

                if not long_members:
                    continue

                for member in long_members:

                    assigned[member] = short_name

                changed = True

    # ========================================================
    # NON ASSEGNATI
    # ========================================================

    for name in names:

        if name not in assigned:

            assigned[name] = name

    # ========================================================
    # RISULTATO
    # ========================================================

    normalized = {}

    for original_name, accessories in clean_sets.items():

        target = assigned.get(
            original_name,
            original_name,
        )

        normalized.setdefault(
            target,
            []
        ).extend(
            accessories
        )

    return normalized


def build_set_map(data):
    """
    Costruisce:

        set_name -> lista di accessori

    dove ogni accessorio è identificato da:

        (select_id, value)
    """

    sets = {}

    for select_id, select_data in (
        data["elements"].items()
    ):

        for option in select_data.get(
            "options",
            []
        ):

            value = str(
                option.get(
                    "value",
                    ""
                )
            )

            text = option.get(
                "text",
                ""
            ).strip()

            if value == "0":
                continue

            if not text:
                continue

            set_name = detect_set_name(
                text
            )

            sets.setdefault(
                set_name,
                []
            ).append(
                (
                    select_id,
                    value,
                )
            )

    return normalize_set_names(
        sets
    )


# ============================================================
# STATO PRECEDENTE
# ============================================================

def load_previous_state():
    """
    Legge il precedente filtered JSON.

    Restituisce:

        {
            "options": {
                (select_id, value),
                ...
            },

            "sets": {
                "Nome Set": True/False,
                ...
            }
        }

    Se il file non esiste:

        None
    """

    # --------------------------------------------------------
    # Per la logica della seconda esecuzione devono esistere
    # entrambi i file.
    # --------------------------------------------------------

    if not RAW_FILE.exists():
        return None

    if not FILTERED_FILE.exists():
        return None

    try:

        data = json.loads(
            FILTERED_FILE.read_text(
                encoding="utf-8"
            )
        )

    except Exception as e:

        print(
            f"[ATTENZIONE] Impossibile leggere "
            f"{FILTERED_FILE}: {e}"
        )

        return None

    enabled_options = set()

    for select_id, select_data in (
        data.get(
            "elements",
            {}
        ).items()
    ):

        for option in select_data.get(
            "options",
            []
        ):

            value = str(
                option.get(
                    "value",
                    ""
                )
            )

            if value == "0":
                continue

            enabled_options.add(
                (
                    select_id,
                    value,
                )
            )

    saved_sets = (
        data.get(
            "selectionState",
            {}
        ).get(
            "sets",
            {}
        )
    )

    return {
        "options": enabled_options,

        "sets": {
            str(name): bool(value)
            for name, value in saved_sets.items()
        }
    }


# ============================================================
# GUI
# ============================================================

class AccessoryManager(tk.Tk):

    def __init__(self, data):

        super().__init__()

        self.title(
            "Ashal Accessory Manager"
        )

        self.geometry(
            "1250x750"
        )

        self.minsize(
            1000,
            600,
        )

        self.data = data

        # ----------------------------------------------------
        # STATO PRECEDENTE
        # ----------------------------------------------------

        self.previous_state = (
            load_previous_state()
        )

        if self.previous_state is None:

            self.first_run = True

            print(
                "[INFO] Prima esecuzione: "
                "tutti gli accessori saranno attivati."
            )

        else:

            self.first_run = False

            print(
                "[INFO] Stato precedente trovato: "
                f"{len(self.previous_state['options'])} "
                "accessori attivi."
            )

            print(
                "[INFO] Set memorizzati: "
                f"{len(self.previous_state['sets'])}"
            )

        # ----------------------------------------------------
        # MAPPE
        # ----------------------------------------------------

        self.set_map = build_set_map(
            data
        )

        # set_name -> BooleanVar
        self.set_vars = {}

        # (select_id, value) -> BooleanVar
        self.option_vars = {}

        # ----------------------------------------------------
        # UI
        # ----------------------------------------------------

        self.active_canvas = None

        self.bind_all(
            "<MouseWheel>",
            self.on_mousewheel,
            add="+",
        )

        self.create_ui()

    # ========================================================
    # MOUSE WHEEL
    # ========================================================

    def on_mousewheel(self, event):

        if self.active_canvas is None:
            return

        delta = int(
            -event.delta / 120
        )

        if delta == 0:

            delta = (
                -1
                if event.delta > 0
                else 1
            )

        self.active_canvas.yview_scroll(
            delta,
            "units",
        )

    def on_mousewheel_linux(self, event):

        if self.active_canvas is None:
            return

        if event.num == 4:

            self.active_canvas.yview_scroll(
                -3,
                "units",
            )

        elif event.num == 5:

            self.active_canvas.yview_scroll(
                3,
                "units",
            )

    # ========================================================
    # UI PRINCIPALE
    # ========================================================

    def create_ui(self):

        title = ttk.Label(
            self,
            text="Ashal Accessory Manager",
            font=(
                "TkDefaultFont",
                16,
                "bold",
            ),
        )

        title.pack(
            pady=(12, 4)
        )

        subtitle = ttk.Label(
            self,
            text=(
                "Seleziona i set a sinistra oppure "
                "i singoli accessori a destra."
            ),
        )

        subtitle.pack(
            pady=(0, 10)
        )

        # ----------------------------------------------------
        # PANED WINDOW
        # ----------------------------------------------------

        paned = ttk.PanedWindow(
            self,
            orient=tk.HORIZONTAL,
        )

        paned.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10,
        )

        # ----------------------------------------------------
        # SINISTRA
        # ----------------------------------------------------

        left_frame = ttk.Frame(
            paned
        )

        paned.add(
            left_frame,
            weight=1,
        )

        ttk.Label(
            left_frame,
            text="SET",
            font=(
                "TkDefaultFont",
                12,
                "bold",
            ),
        ).pack(
            pady=(5, 8)
        )

        left_canvas, left_inner = (
            self.create_scrollable_frame(
                left_frame
            )
        )

        # ----------------------------------------------------
        # DESTRA
        # ----------------------------------------------------

        right_frame = ttk.Frame(
            paned
        )

        paned.add(
            right_frame,
            weight=3,
        )

        ttk.Label(
            right_frame,
            text="ACCESSORI",
            font=(
                "TkDefaultFont",
                12,
                "bold",
            ),
        ).pack(
            pady=(5, 8)
        )

        right_canvas, right_inner = (
            self.create_scrollable_frame(
                right_frame
            )
        )

        # ----------------------------------------------------
        # COSTRUZIONE SET
        # ----------------------------------------------------

        for set_name in sorted(
            self.set_map.keys(),
            key=str.lower,
        ):

            # -----------------------------------------------
            # PRIMA ESECUZIONE
            # -----------------------------------------------

            if self.first_run:

                initial_state = True

            # -----------------------------------------------
            # SET GIÀ ESISTENTE
            # -----------------------------------------------

            elif (
                set_name
                in self.previous_state["sets"]
            ):

                initial_state = (
                    self.previous_state[
                        "sets"
                    ][set_name]
                )

            # -----------------------------------------------
            # SET NUOVO
            # -----------------------------------------------

            else:

                initial_state = True

            var = tk.BooleanVar(
                value=initial_state
            )

            self.set_vars[
                set_name
            ] = var

            checkbox = ttk.Checkbutton(
                left_inner,
                text=set_name,
                variable=var,
                command=lambda name=set_name:
                    self.toggle_set(name),
            )

            checkbox.pack(
                anchor="w",
                padx=8,
                pady=2,
            )

        # ----------------------------------------------------
        # COSTRUZIONE ACCESSORI
        # ----------------------------------------------------

        self.create_option_checkboxes(
            right_inner
        )

        # ----------------------------------------------------
        # BOTTOM BAR
        # ----------------------------------------------------

        bottom = ttk.Frame(
            self
        )

        bottom.pack(
            fill=tk.X,
            padx=10,
            pady=(0, 12),
        )

        ttk.Button(
            bottom,
            text="Refresh from Ashal",
            command=self.refresh_from_ashal,
        ).pack(
            side=tk.LEFT,
        )

        ttk.Button(
            bottom,
            text="Seleziona tutto",
            command=self.select_all,
        ).pack(
            side=tk.LEFT,
            padx=8,
        )

        ttk.Button(
            bottom,
            text="Deseleziona tutto",
            command=self.deselect_all,
        ).pack(
            side=tk.LEFT,
        )

        ttk.Button(
            bottom,
            text="FILTER",
            command=self.filter,
        ).pack(
            side=tk.RIGHT,
        )

    # ========================================================
    # SCROLLABLE FRAME
    # ========================================================

    def create_scrollable_frame(
        self,
        parent,
    ):

        container = ttk.Frame(
            parent
        )

        container.pack(
            fill=tk.BOTH,
            expand=True,
        )

        canvas = tk.Canvas(
            container,
            highlightthickness=0,
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient=tk.VERTICAL,
            command=canvas.yview,
        )

        inner = ttk.Frame(
            canvas
        )

        inner.bind(
            "<Configure>",
            lambda e:
                canvas.configure(
                    scrollregion=canvas.bbox(
                        "all"
                    )
                ),
        )

        canvas_window = canvas.create_window(
            (0, 0),
            window=inner,
            anchor="nw",
        )

        def resize_inner(event):

            canvas.itemconfigure(
                canvas_window,
                width=event.width,
            )

        canvas.bind(
            "<Configure>",
            resize_inner,
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
        )

        scrollbar.pack(
            side=tk.RIGHT,
            fill=tk.Y,
        )

        # ----------------------------------------------------
        # MOUSE WHEEL
        # ----------------------------------------------------

        def activate_canvas(event):

            self.active_canvas = canvas

        canvas.bind(
            "<Enter>",
            activate_canvas,
            add="+",
        )

        inner.bind(
            "<Enter>",
            activate_canvas,
            add="+",
        )

        return canvas, inner

    # ========================================================
    # VERIFICA ACCESSORIO PRESENTE NEL RAW PRECEDENTE
    # ========================================================

    def was_option_present_before(
        self,
        select_id,
        value,
    ):
        """
        Determina se un accessorio esisteva già nella
        precedente estrazione di Ashal.

        ATTENZIONE:

        Non guardiamo filtered.json.

        Guardiamo il precedente options.json.

        Questo è fondamentale per distinguere:

            vecchio + disattivato
                -> rimane disattivato

            nuovo
                -> viene attivato
        """

        if self.first_run:
            return False

        try:

            old_data = json.loads(
                RAW_FILE.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return False

        old_select = (
            old_data.get(
                "elements",
                {}
            ).get(
                select_id,
                {}
            )
        )

        for option in old_select.get(
            "options",
            []
        ):

            old_value = str(
                option.get(
                    "value",
                    ""
                )
            )

            if old_value == "0":
                continue

            if old_value == str(value):
                return True

        return False

    # ========================================================
    # CHECKBOX ACCESSORI
    # ========================================================

    def create_option_checkboxes(
        self,
        parent,
    ):

        for select_id, select_data in (
            self.data["elements"].items()
        ):

            slot_name = SLOT_NAMES.get(
                select_id,
                select_id,
            )

            # ------------------------------------------------
            # TITOLO CATEGORIA
            # ------------------------------------------------

            ttk.Label(
                parent,
                text=slot_name,
                font=(
                    "TkDefaultFont",
                    10,
                    "bold",
                ),
            ).pack(
                anchor="w",
                padx=8,
                pady=(10, 3),
            )

            ttk.Separator(
                parent,
                orient=tk.HORIZONTAL,
            ).pack(
                fill=tk.X,
                padx=8,
            )

            for option in select_data.get(
                "options",
                []
            ):

                value = str(
                    option.get(
                        "value",
                        "",
                    )
                )

                text = option.get(
                    "text",
                    "",
                )

                # ------------------------------------------------
                # PLACEHOLDER
                # ------------------------------------------------

                if value == "0":
                    continue

                key = (
                    select_id,
                    value,
                )

                # ------------------------------------------------
                # STATO INIZIALE
                # ------------------------------------------------

                if self.first_run:

                    # Prima esecuzione:
                    # tutto attivo.

                    initial_state = True

                else:

                    previous_options = (
                        self.previous_state[
                            "options"
                        ]
                    )

                    # --------------------------------------------
                    # VECCHIO ACCESSORIO ATTIVO
                    # --------------------------------------------

                    if key in previous_options:

                        initial_state = True

                    # --------------------------------------------
                    # NON ERA ATTIVO.
                    #
                    # Ora dobbiamo distinguere:
                    #
                    # 1. vecchio ma disattivato
                    # 2. nuovo
                    # --------------------------------------------

                    else:

                        if self.was_option_present_before(
                            select_id,
                            value,
                        ):

                            # Vecchio accessorio
                            # precedentemente disattivato.

                            initial_state = False

                        else:

                            # Accessorio nuovo.

                            initial_state = True

                var = tk.BooleanVar(
                    value=initial_state
                )

                self.option_vars[
                    key
                ] = var

                ttk.Checkbutton(
                    parent,
                    text=(
                        f"{text} "
                        f"  [value {value}]"
                    ),
                    variable=var,
                ).pack(
                    anchor="w",
                    padx=16,
                    pady=1,
                )

    # ========================================================
    # SET -> ACCESSORI
    # ========================================================

    def toggle_set(
        self,
        set_name,
    ):

        state = self.set_vars[
            set_name
        ].get()

        for (
            select_id,
            value,
        ) in self.set_map.get(
            set_name,
            [],
        ):

            key = (
                select_id,
                value,
            )

            var = self.option_vars.get(
                key
            )

            if var is not None:

                var.set(
                    state
                )

    # ========================================================
    # SELEZIONA TUTTO
    # ========================================================

    def select_all(self):

        for var in self.option_vars.values():

            var.set(True)

        for var in self.set_vars.values():

            var.set(True)

    # ========================================================
    # DESELEZIONA TUTTO
    # ========================================================

    def deselect_all(self):

        for var in self.option_vars.values():

            var.set(False)

        for var in self.set_vars.values():

            var.set(False)

    # ========================================================
    # FILTER
    # ========================================================

    def filter(self):

        result = {
            "elements": {},
            "selectionState": {
                "sets": {}
            }
        }

        kept = 0
        total = 0

        # ====================================================
        # FILTRO OPTIONS
        # ====================================================

        for select_id, select_data in (
            self.data["elements"].items()
        ):

            new_options = []

            # ------------------------------------------------
            # OPTIONS
            # ------------------------------------------------

            for option in select_data.get(
                "options",
                []
            ):

                value = str(
                    option.get(
                        "value",
                        ""
                    )
                )

                # Placeholder sempre mantenuto.

                if value == "0":

                    new_options.append(
                        option
                    )

                    continue

                total += 1

                key = (
                    select_id,
                    value,
                )

                var = self.option_vars.get(
                    key
                )

                if (
                    var is not None
                    and var.get()
                ):

                    new_options.append(
                        option
                    )

                    kept += 1

            # ------------------------------------------------
            # COPIA STRUTTURA
            # ------------------------------------------------

            new_select = dict(
                select_data
            )

            new_select[
                "options"
            ] = new_options

            # ------------------------------------------------
            # VALUE DISPONIBILI
            # ------------------------------------------------

            valid_values = {
                str(
                    option.get(
                        "value",
                        ""
                    )
                )
                for option in new_options
            }

            # ------------------------------------------------
            # SELECTED
            # ------------------------------------------------

            original_selected = (
                select_data.get(
                    "selected"
                )
            )

            if original_selected is not None:

                selected_value = str(
                    original_selected.get(
                        "value",
                        ""
                    )
                )

                if selected_value in valid_values:

                    new_select[
                        "selected"
                    ] = original_selected

                else:

                    # La selezione originale
                    # non è più presente.

                    replacement = next(
                        (
                            option
                            for option in new_options
                            if str(
                                option.get(
                                    "value",
                                    ""
                                )
                            ) != "0"
                        ),
                        None
                    )

                    new_select[
                        "selected"
                    ] = replacement

            else:

                new_select[
                    "selected"
                ] = None

            # ------------------------------------------------
            # SELECTED HISTORY
            # ------------------------------------------------

            original_history = (
                select_data.get(
                    "selectedHistory",
                    []
                )
            )

            new_history = []

            for item in original_history:

                history_value = str(
                    item.get(
                        "value",
                        ""
                    )
                )

                if history_value in valid_values:

                    new_history.append(
                        item
                    )

            new_select[
                "selectedHistory"
            ] = new_history

            # ------------------------------------------------
            # SALVA SELECT
            # ------------------------------------------------

            result[
                "elements"
            ][select_id] = new_select

        # ====================================================
        # SALVA STATO DEI SET
        # ====================================================

        for set_name, var in (
            self.set_vars.items()
        ):

            result[
                "selectionState"
            ][
                "sets"
            ][set_name] = var.get()
        # ====================================================
        # ESTRAI SET_NAMES DAI SET SELEZIONATI E FILTRATI
        # ====================================================

        # Raccogli i set che sono:
        # 1. Selezionati (checkbox attiva)
        # 2. Hanno almeno un accessorio mantenuto nel risultato
        filtered_set_names = set()

        # Costruisci un set di accessori mantenuti: (select_id, value)
        kept_accessories = set()
        for select_id, select_data in result["elements"].items():
            for option in select_data.get("options", []):
                value = str(option.get("value", ""))
                if value != "0":
                    kept_accessories.add((select_id, value))

        # Ora controlla quali set hanno accessori mantenuti
        for set_name, accessories in self.set_map.items():
            # Se il set è selezionato
            if self.set_vars.get(set_name, tk.BooleanVar(value=False)).get():
                # Controlla se almeno uno dei suoi accessori è stato mantenuto
                for select_id, value in accessories:
                    if (select_id, value) in kept_accessories:
                        filtered_set_names.add(set_name)
                        break

        # Aggiungi al risultato
        result["set_names"] = sorted(list(filtered_set_names))

        # ====================================================
        # SCRITTURA
        # ====================================================

        FILTERED_FILE.write_text(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        # ====================================================
        # RISULTATO
        # ====================================================

        messagebox.showinfo(
            "Filtro completato",
            (
                f"Accessori mantenuti: "
                f"{kept}/{total}\n\n"
                f"File creato:\n"
                f"{FILTERED_FILE}"
            ),
        )

        print()
        print("=" * 70)
        print("FILTRO COMPLETATO")
        print("=" * 70)

        print(
            f"Accessori mantenuti: "
            f"{kept}/{total}"
        )

        print(
            f"Salvato in:\n"
            f"{FILTERED_FILE}"
        )

    # ========================================================
    # REFRESH ASHAL
    # ========================================================

    def refresh_from_ashal(self):

        answer = messagebox.askyesno(
            "Refresh Ashal",
            (
                "Verrà riaperto Ashal e "
                "verranno sostituiti i dati correnti.\n\n"
                "Lo stato precedente verrà mantenuto "
                "e i nuovi accessori verranno attivati "
                "automaticamente.\n\n"
                "Continuare?"
            ),
        )

        if not answer:
            return

        try:

            # ------------------------------------------------
            # IMPORTANTE:
            #
            # Prima del refresh NON cancelliamo RAW_FILE
            # e NON cancelliamo FILTERED_FILE.
            #
            # Servono per confrontare il vecchio stato
            # con il nuovo.
            # ------------------------------------------------

            new_data = extract_from_ashal()

            new_data = fix_duplicate_options(
                new_data
            )

            save_raw(
                new_data
            )

            # ------------------------------------------------
            # Ricrea GUI.
            #
            # A questo punto load_previous_state()
            # leggerebbe il vecchio filtered JSON, ma
            # RAW_FILE è già stato sostituito.
            #
            # Per questo passiamo esplicitamente lo stato
            # precedente alla nuova GUI.
            # ------------------------------------------------

            previous_state = self.previous_state

            self.destroy()

            app = AccessoryManager(
                new_data,
                previous_state_override=previous_state,
            )

            app.mainloop()

        except Exception as e:

            messagebox.showerror(
                "Errore",
                str(e),
            )


# ============================================================
# SUPPORTO STATO OVERRIDE
# ============================================================

# Salviamo la vecchia __init__ logicamente tramite un wrapper
# più semplice: la classe sopra viene modificata qui sotto
# sostituendo il costruttore con quello definitivo.


_original_init = AccessoryManager.__init__


def _accessory_manager_init(
    self,
    data,
    previous_state_override=None,
):

    tk.Tk.__init__(self)

    self.title(
        "Ashal Accessory Manager"
    )

    self.geometry(
        "1250x750"
    )

    self.minsize(
        1000,
        600,
    )

    self.data = data

    # --------------------------------------------------------
    # STATO PRECEDENTE
    # --------------------------------------------------------

    if previous_state_override is not None:

        self.previous_state = (
            previous_state_override
        )

    else:

        self.previous_state = (
            load_previous_state()
        )

    if self.previous_state is None:

        self.first_run = True

        print(
            "[INFO] Prima esecuzione: "
            "tutti gli accessori saranno attivati."
        )

    else:

        self.first_run = False

        print(
            "[INFO] Stato precedente trovato: "
            f"{len(self.previous_state['options'])} "
            "accessori attivi."
        )

        print(
            "[INFO] Set memorizzati: "
            f"{len(self.previous_state['sets'])}"
        )

    # --------------------------------------------------------
    # MAPPE
    # --------------------------------------------------------

    self.set_map = build_set_map(
        data
    )

    self.set_vars = {}
    self.option_vars = {}

    # --------------------------------------------------------
    # UI
    # --------------------------------------------------------

    self.active_canvas = None

    self.bind_all(
        "<MouseWheel>",
        self.on_mousewheel,
        add="+",
    )

    self.create_ui()


AccessoryManager.__init__ = _accessory_manager_init


# ============================================================
# MAIN
# ============================================================

def main():

    try:

        print()
        print("=" * 70)
        print("ASHAL ACCESSORY MANAGER")
        print("=" * 70)

        # ----------------------------------------------------
        # 1. CONTROLLO STATO PRECEDENTE
        # ----------------------------------------------------

        previous_state = (
            load_previous_state()
        )

        if previous_state is None:

            print()
            print(
                "[INFO] Nessuna configurazione precedente "
                "completa trovata."
            )

            print(
                "[INFO] Prima esecuzione: "
                "tutto verrà attivato."
            )

        else:

            print()
            print(
                "[INFO] Configurazione precedente trovata."
            )

            print(
                f"[INFO] Accessori precedentemente attivi: "
                f"{len(previous_state['options'])}"
            )

            print(
                f"[INFO] Set precedentemente memorizzati: "
                f"{len(previous_state['sets'])}"
            )

        # ----------------------------------------------------
        # 2. ESTRAZIONE
        # ----------------------------------------------------

        data = extract_from_ashal()

        # ----------------------------------------------------
        # 3. CORREZIONE DUPLICATI
        # ----------------------------------------------------

        print()
        print(
            "Correggo eventuali "
            "duplicati di Ashal..."
        )

        data = fix_duplicate_options(
            data
        )

        # ----------------------------------------------------
        # 4. SALVATAGGIO RAW
        # ----------------------------------------------------

        save_raw(
            data
        )

        print(
            f"JSON aggiornato:\n"
            f"{RAW_FILE}"
        )

        # ----------------------------------------------------
        # 5. GUI
        # ----------------------------------------------------

        app = AccessoryManager(
            data,
            previous_state_override=previous_state,
        )

        app.mainloop()

    except Exception as e:

        print()
        print("=" * 70)
        print("ERRORE")
        print("=" * 70)
        print(e)

        try:

            messagebox.showerror(
                "Errore",
                str(e),
            )

        except Exception:
            pass


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    main()