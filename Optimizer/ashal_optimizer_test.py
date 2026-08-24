#!/usr/bin/env python3

import json
import re
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from itertools import combinations
from functools import lru_cache
from collections import defaultdict

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


# ============================================================
# CONFIG
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

JSON_FILE = BASE_DIR / "ashal_accessory_filtered.json"

OUTPUT_FILE = BASE_DIR / "ashal_tk_optimizer_new_results.json"

HEADLESS = False

# Timeout massimo (secondi) per l'attesa/lettura del power dentro al browser.
POWER_TIMEOUT = 5.0

# Questi due delay non sono quasi piu' necessari con apply_combination_fast,
# perche' l'attesa "vera" avviene dentro l'evaluate JS. Li lasciamo a 0
# di default; puoi alzarli se la pagina Ashal ha bisogno di piu' respiro
# prima di iniziare a leggere il power.
SELECT_DELAY = 0.0
FINAL_SETTLE_DELAY = 0.0

# Quanto tempo (ms) il valore del power deve rimanere stabile, dentro il
# browser, prima di essere considerato definitivo.
POWER_STABLE_MS = 60

# Intervallo di polling (ms) usato dentro il browser per rileggere il power.
POWER_POLL_MS = 25

# Attesa fissa (ms) dopo il caricamento della pagina, prima di leggere il
# power iniziale. Serve solo a dare un margine al sito per finire eventuali
# calcoli iniziali; non e' legata alla velocita' dei tentativi durante la
# ricerca (quella non cambia).
INITIAL_LOAD_EXTRA_WAIT_MS = 1500

SAVE_EVERY = 100


# ============================================================
# NO SET PRUNING
# ============================================================

# Il pruning è volutamente conservativo.
PRUNING_ENABLED = True

# Non prendiamo decisioni prima di aver osservato abbastanza
# combinazioni nella tripletta corrente.
PRUNING_MIN_TRIALS = 20

# Dopo quante combinazioni rivalutiamo i pezzi deboli.
PRUNING_RECHECK_EVERY = 20

# Un NO SET deve avere almeno questo numero di osservazioni
# per poter essere candidato al pruning.
PRUNING_MIN_PIECE_TRIALS = 6

# Il pezzo viene considerato debole se la sua media relativa
# è sotto questa soglia rispetto alla media globale della
# tripletta.
#
# 0.90 = almeno circa 10% sotto la media.
PRUNING_AVG_RATIO = 0.995

# Anche il best del pezzo deve essere sufficientemente basso
# rispetto al best globale prima di poterlo eliminare.
PRUNING_BEST_RATIO = 0.99

# Numero massimo di NO SET che possiamo eliminare
# contemporaneamente.
#
# Non vogliamo mai svuotare aggressivamente il pool.
PRUNING_MAX_REMOVED = 8

# Mantiene sempre protetti i NO SET che sono comparsi
# nella configurazione BEST della tripletta.
PRUNING_PROTECT_BEST = True

# Numero minimo di NO SET attivi che vogliamo mantenere.
PRUNING_MIN_ACTIVE_NO_SET = 4

# Le stampe [DEBUG PRUNE] / [DEBUG NO SET] sono utili in fase di
# sviluppo ma girano molto spesso (should_recheck veniva chiamato
# ad OGNI singola prova). Su migliaia di prove, scrivere su console
# ad ogni ciclo ha un costo misurabile - le lasciamo disattivate di
# default. Metti True se ti serve rivedere il dettaglio del pruning.
PRUNING_DEBUG = False


# ============================================================
# SELECT ASHAL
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
# SET CONOSCIUTI
# ============================================================

SET_NAMES = [
    "Vita Fontana",
    "Erebus Elegy",
    "Tiger's Tale",
    "Crest Drain",
    "Grandiflora",
    "Aries Aethra",
    "Ballad of Hwarang",
    "Veritas Persona",
    "Aether Nobilitas",
    "Tourbillon Assemble",
]


# ============================================================
# UTILITA'
# ============================================================

def normalize_text(text):
    text = str(text or "").strip()
    text = re.sub(r"\s+", " ", text)
    return text


def is_no_set_text(text):
    return "[NO SET]" in normalize_text(text).upper()


def get_set_name(text):
    text = normalize_text(text)

    if is_no_set_text(text):
        return None

    for set_name in sorted(
        SET_NAMES,
        key=len,
        reverse=True,
    ):
        if set_name.lower() in text.lower():
            return set_name

    return None


def no_set_piece_name(text):
    text = normalize_text(text)

    text = re.sub(
        r"^\[NO SET\]\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    return normalize_text(text).casefold()


# ============================================================
# JSON
# ============================================================

def load_json():

    if not JSON_FILE.exists():

        raise FileNotFoundError(
            "\n\nJSON NON TROVATO\n\n"
            f"Percorso cercato:\n{JSON_FILE}\n\n"
            "Metti 'ashal_accessory_filtered.json' "
            "nella stessa cartella dello script."
        )

    with JSON_FILE.open(
        "r",
        encoding="utf-8",
    ) as f:

        return json.load(f)


# ============================================================
# CARICA OPTIONS
# ============================================================

def load_accessory_options(data):

    elements = data.get(
        "elements",
        {},
    )

    choices = {}

    for select_id in SELECT_IDS:

        if select_id not in elements:
            continue

        options = elements[
            select_id
        ].get(
            "options",
            [],
        )

        valid = []

        for option in options:

            value = str(
                option.get(
                    "value",
                    "",
                )
            )

            text = normalize_text(
                option.get(
                    "text",
                    "",
                )
            )

            if not value:
                continue

            if value == "0" and len(options) > 1:
                continue

            item = dict(option)

            item["value"] = value
            item["text"] = text

            item["is_no_set"] = (
                is_no_set_text(text)
            )

            item["set_name"] = (
                get_set_name(text)
            )

            valid.append(item)

        choices[select_id] = valid

    return choices


# ============================================================
# CLASSIFICAZIONE
# ============================================================

def build_indexes(choices):

    indexes = {}

    for select_id in SELECT_IDS:

        indexes[select_id] = {
            "NO SET": [],
        }

        for set_name in SET_NAMES:
            indexes[
                select_id
            ][set_name] = []

        for option in choices.get(
            select_id,
            [],
        ):

            if option["is_no_set"]:

                indexes[
                    select_id
                ]["NO SET"].append(option)

            elif option["set_name"] in SET_NAMES:

                indexes[
                    select_id
                ][option["set_name"]].append(
                    option
                )

    return indexes


# ============================================================
# PREPARA NO SET
# ============================================================

def build_no_set_catalog(choices):

    catalog = {}

    for select_id in SELECT_IDS:

        for option in choices.get(
            select_id,
            [],
        ):

            if not option["is_no_set"]:
                continue

            key = no_set_piece_name(
                option["text"]
            )

            if key not in catalog:

                clean_name = re.sub(
                    r"^\[NO SET\]\s*",
                    "",
                    option["text"],
                    flags=re.IGNORECASE,
                )

                catalog[key] = {
                    "key": key,
                    "text": clean_name,
                    "slots": [],
                }

            catalog[key]["slots"].append(
                select_id
            )

    return dict(
        sorted(
            catalog.items(),
            key=lambda item:
                item[1]["text"].casefold(),
        )
    )


# ============================================================
# PRUNING CONFIG
#
# Prima questi valori erano costanti hardcoded (PRUNING_ENABLED,
# PRUNING_MIN_TRIALS, ecc.) usate direttamente dentro NoSetPruner.
# Ora sono raggruppate in un oggetto che la GUI puo' costruire a
# runtime a partire dai controlli sullo schermo, cosi' puoi
# attivare/disattivare il pruning e cambiarne i valori senza
# modificare il codice. Le costanti PRUNING_* restano solo come
# valori di default con cui popolare i controlli della GUI al
# primo avvio.
# ============================================================

class PruningConfig:

    def __init__(
        self,
        enabled=PRUNING_ENABLED,
        min_trials=PRUNING_MIN_TRIALS,
        recheck_every=PRUNING_RECHECK_EVERY,
        min_piece_trials=PRUNING_MIN_PIECE_TRIALS,
        avg_ratio=PRUNING_AVG_RATIO,
        best_ratio=PRUNING_BEST_RATIO,
        max_removed=PRUNING_MAX_REMOVED,
        min_active_no_set=PRUNING_MIN_ACTIVE_NO_SET,
        protect_best=PRUNING_PROTECT_BEST,
    ):

        self.enabled = enabled
        self.min_trials = min_trials
        self.recheck_every = recheck_every
        self.min_piece_trials = min_piece_trials
        self.avg_ratio = avg_ratio
        self.best_ratio = best_ratio
        self.max_removed = max_removed
        self.min_active_no_set = min_active_no_set
        self.protect_best = protect_best

    def as_dict(self):

        return {
            "enabled": self.enabled,
            "min_trials": self.min_trials,
            "recheck_every": self.recheck_every,
            "min_piece_trials": self.min_piece_trials,
            "avg_ratio": self.avg_ratio,
            "best_ratio": self.best_ratio,
            "max_removed": self.max_removed,
            "min_active_no_set": self.min_active_no_set,
            "protect_best": self.protect_best,
        }


# ============================================================
# PRUNING ENGINE
# ============================================================

class NoSetPruner:

    def __init__(
        self,
        all_no_set_keys,
        config,
    ):

        self.all_keys = set(
            all_no_set_keys
        )

        self.config = config

        self.reset()

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    def reset(self):

        self.stats = {
            key: {
                "trials": 0,
                "sum_power": 0.0,
                "best_power": None,
                "last_power": None,
            }
            for key in self.all_keys
        }

        self.active_keys = set(
            self.all_keys
        )

        self.removed_keys = set()

        self.protected_keys = set()

        self.total_trials = 0

        self.global_sum = 0.0

        self.global_trials = 0

        self.global_best = None

        self.removal_events = []

    # --------------------------------------------------------
    # START TRIPLA
    # --------------------------------------------------------

    def reset_for_triple(self):

        self.stats = {
            key: {
                "trials": 0,
                "sum_power": 0.0,
                "best_power": None,
                "last_power": None,
            }
            for key in self.all_keys
        }

        self.active_keys = set(
            self.all_keys
        )

        self.removed_keys = set()

        self.protected_keys = set()

        self.total_trials = 0

        self.global_sum = 0.0

        self.global_trials = 0

        self.global_best = None

        self.removal_events = []

    # --------------------------------------------------------
    # RECORD
    # --------------------------------------------------------

    def record(
        self,
        combination,
        power,
    ):

        if power is None:
            return

        self.total_trials += 1

        self.global_trials += 1

        self.global_sum += power

        if (
            self.global_best is None
            or power > self.global_best
        ):
            self.global_best = power

        used_keys = set()

        for option in combination.values():

            if not option.get(
                "is_no_set",
                False,
            ):
                continue

            key = no_set_piece_name(
                option["text"]
            )

            used_keys.add(key)

        for key in used_keys:

            if key not in self.stats:
                self.stats[key] = {
                    "trials": 0,
                    "sum_power": 0.0,
                    "best_power": None,
                    "last_power": None,
                }

            stat = self.stats[key]

            stat["trials"] += 1

            stat["sum_power"] += power

            stat["last_power"] = power

            if (
                stat["best_power"] is None
                or power > stat["best_power"]
            ):
                stat["best_power"] = power

    # --------------------------------------------------------
    # PROTECT BEST
    # --------------------------------------------------------

    def protect_combination(
        self,
        combination,
    ):

        if not self.config.protect_best:
            return

        for option in combination.values():

            if not option.get(
                "is_no_set",
                False,
            ):
                continue

            key = no_set_piece_name(
                option["text"]
            )

            self.protected_keys.add(
                key
            )

            self.active_keys.add(
                key
            )

            self.removed_keys.discard(
                key
            )

    # --------------------------------------------------------
    # SHOULD RECHECK
    # --------------------------------------------------------

    def should_recheck(self):

        if not self.config.enabled:
            return False

        if PRUNING_DEBUG:
            print(
                f"[DEBUG PRUNE] chiamato: "
                f"trials={self.global_trials}"
            )

        if (
            self.total_trials
            < self.config.min_trials
        ):
            return False

        return (
            self.total_trials
            % self.config.recheck_every
            == 0
        )

    # --------------------------------------------------------
    # PRUNE
    # --------------------------------------------------------

    def prune(self):

        if not self.config.enabled:
            return []

        if self.global_trials < self.config.min_trials:
            return []

        if self.global_trials <= 0:
            return []

        global_average = (
            self.global_sum
            / self.global_trials
        )

        if global_average <= 0:
            return []

        candidates = []

        for key, stat in self.stats.items():

            if key in self.protected_keys:
                continue

            if key not in self.active_keys:
                continue

            if stat["trials"] < self.config.min_piece_trials:
                continue

            average = (
                stat["sum_power"]
                / stat["trials"]
            )

            best = stat["best_power"]

            if best is None:
                continue

            average_ratio = (
                average
                / global_average
            )

            best_ratio = (
                best
                / self.global_best
                if self.global_best
                else 1.0
            )

            if PRUNING_DEBUG:
                print(
                    f"[DEBUG NO SET] {key} | "
                    f"trials={stat['trials']} | "
                    f"avg_ratio={average_ratio:.3f} | "
                    f"best_ratio={best_ratio:.3f}"
                )

            if (
                average_ratio <= self.config.avg_ratio
                and best_ratio <= self.config.best_ratio
            ):

                candidates.append(
                    (
                        average_ratio,
                        best_ratio,
                        key,
                    )
                )

        if PRUNING_DEBUG:
            print(
                f"[DEBUG PRUNE] candidates={len(candidates)} "
                f"global_avg={global_average:.2f} "
                f"global_best={self.global_best}"
            )
        if not candidates:
            return []

        candidates.sort(
            key=lambda item: (
                item[0],
                item[1],
            )
        )

        max_possible_removals = max(
            0,
            len(self.active_keys)
            - self.config.min_active_no_set,
        )

        amount = min(
            self.config.max_removed,
            max_possible_removals,
            len(candidates),
        )

        removed = []

        for (
            average_ratio,
            best_ratio,
            key,
        ) in candidates[:amount]:

            self.active_keys.discard(
                key
            )

            self.removed_keys.add(
                key
            )

            event = {
                "key": key,
                "average_ratio":
                    average_ratio,
                "best_ratio":
                    best_ratio,
                "trials":
                    self.stats[key][
                        "trials"
                    ],
                "average_power": (
                    self.stats[key][
                        "sum_power"
                    ]
                    /
                    self.stats[key][
                        "trials"
                    ]
                ),
                "best_power":
                    self.stats[key][
                        "best_power"
                    ],
            }

            self.removal_events.append(
                event
            )

            removed.append(
                event
            )

        return removed

    # --------------------------------------------------------
    # GET STATS
    # --------------------------------------------------------

    def get_stats(self):

        result = {}

        for key, stat in self.stats.items():

            trials = stat["trials"]

            average = (
                stat["sum_power"] / trials
                if trials
                else None
            )

            result[key] = {
                "trials": trials,
                "average_power": average,
                "best_power":
                    stat["best_power"],
                "last_power":
                    stat["last_power"],
                "active":
                    key in self.active_keys,
                "protected":
                    key in self.protected_keys,
                "removed":
                    key in self.removed_keys,
            }

        return result


# ============================================================
# CONTA COMBINAZIONI
# ============================================================

def count_for_set_triple(
    indexes,
    choices,
    chosen_sets,
    enabled_no_set,
):

    categories = list(chosen_sets) + [
        "NO SET"
    ]

    candidates = {}

    for select_id in SELECT_IDS:

        candidates[select_id] = {}

        for set_name in chosen_sets:

            candidates[
                select_id
            ][set_name] = list(
                indexes[
                    select_id
                ][set_name]
            )

        candidates[
            select_id
        ]["NO SET"] = [
            option
            for option in indexes[
                select_id
            ]["NO SET"]
            if (
                no_set_piece_name(
                    option["text"]
                )
                in enabled_no_set
            )
        ]

    @lru_cache(None)
    def dp(
        position,
        counts,
    ):

        if position == len(
            SELECT_IDS
        ):

            if all(
                count == 3
                for count in counts
            ):
                return 1

            return 0

        select_id = SELECT_IDS[
            position
        ]

        total = 0

        for category_index, category in enumerate(
            categories
        ):

            current_count = counts[
                category_index
            ]

            if current_count >= 3:
                continue

            options = candidates[
                select_id
            ][category]

            if not options:
                continue

            new_counts = list(
                counts
            )

            new_counts[
                category_index
            ] += 1

            possible = True

            for check_index, check_category in enumerate(
                categories
            ):

                missing = (
                    3
                    - new_counts[
                        check_index
                    ]
                )

                if missing <= 0:
                    continue

                available_slots = 0

                for future_sid in SELECT_IDS[
                    position + 1:
                ]:

                    if candidates[
                        future_sid
                    ][check_category]:

                        available_slots += 1

                        if (
                            available_slots
                            >= missing
                        ):
                            break

                if (
                    available_slots
                    < missing
                ):

                    possible = False
                    break

            if not possible:
                continue

            total += (
                len(options)
                * dp(
                    position + 1,
                    tuple(new_counts),
                )
            )

        return total

    return dp(
        0,
        (
            0,
            0,
            0,
            0,
        ),
    )


# ============================================================
# GENERATORE
# ============================================================

def generate_combinations(
    indexes,
    chosen_sets,
    enabled_no_set,
    active_no_set=None,
):

    categories = list(
        chosen_sets
    ) + [
        "NO SET"
    ]

    if active_no_set is None:

        active_no_set = set(
            enabled_no_set
        )

    else:

        active_no_set = (
            set(enabled_no_set)
            & set(active_no_set)
        )

    candidates = {}

    for select_id in SELECT_IDS:

        candidates[
            select_id
        ] = {}

        for set_name in chosen_sets:

            candidates[
                select_id
            ][set_name] = indexes[
                select_id
            ][set_name]

        candidates[
            select_id
        ]["NO SET"] = [
            option
            for option in indexes[
                select_id
            ]["NO SET"]
            if (
                no_set_piece_name(
                    option["text"]
                )
                in active_no_set
            )
        ]

    targets = {
        category: 3
        for category in categories
    }

    counts = {
        category: 0
        for category in categories
    }

    combination = {}

    def state_possible(position):

        remaining = SELECT_IDS[
            position + 1:
        ]

        for category in categories:

            missing = (
                3
                - counts[category]
            )

            if missing <= 0:
                continue

            available = 0

            for select_id in remaining:

                if candidates[
                    select_id
                ][category]:

                    available += 1

                    if available >= missing:
                        break

            if available < missing:
                return False

        return True

    def dfs(position):

        if position == len(
            SELECT_IDS
        ):

            if all(
                counts[c] == 3
                for c in categories
            ):

                yield (
                    combination.copy()
                )

            return

        select_id = SELECT_IDS[
            position
        ]

        for category in categories:

            if (
                counts[category]
                >= targets[category]
            ):
                continue

            options = candidates[
                select_id
            ][category]

            if not options:
                continue

            counts[category] += 1

            for option in options:

                combination[
                    select_id
                ] = option

                if state_possible(
                    position
                ):

                    yield from dfs(
                        position + 1
                    )

            counts[category] -= 1

            combination.pop(
                select_id,
                None,
            )

    yield from dfs(0)


# ============================================================
# POWER (versione lenta, mantenuta per compatibilita' / debug)
# ============================================================

def parse_numbers(text):

    grouped = re.findall(
        r"\d{1,3}(?:[.,\s]\d{3})+",
        text,
    )

    numbers = []

    for value in grouped:

        digits = re.sub(
            r"[^\d]",
            "",
            value,
        )

        if digits:
            numbers.append(
                int(digits)
            )

    if numbers:
        return numbers

    return [
        int(value)
        for value in re.findall(
            r"\b\d+\b",
            text,
        )
    ]


def find_total_power(page):

    try:

        locator = page.get_by_text(
            re.compile(
                r"Total\s*Power",
                re.IGNORECASE,
            )
        )

        count = locator.count()

        for i in range(count):

            element = locator.nth(i)

            for level in range(1, 5):

                try:

                    parent = element

                    for _ in range(level):

                        parent = parent.locator(
                            "xpath=.."
                        )

                    text = parent.inner_text(
                        timeout=300
                    )

                    if not text:
                        continue

                    if not re.search(
                        r"Total\s*Power",
                        text,
                        re.IGNORECASE,
                    ):
                        continue

                    values = parse_numbers(
                        text
                    )

                    if values:
                        return max(
                            values
                        )

                except Exception:
                    pass

    except Exception:
        pass

    try:

        body = page.locator(
            "body"
        ).inner_text()

        matches = list(
            re.finditer(
                r"Total\s*Power",
                body,
                re.IGNORECASE,
            )
        )

        for match in matches:

            fragment = body[
                match.start():
                match.start() + 300
            ]

            values = parse_numbers(
                fragment
            )

            if values:
                return max(
                    values
                )

    except Exception:
        pass

    return None


def wait_for_power_change(
    page,
    old_power=None,
):

    deadline = (
        time.monotonic()
        + POWER_TIMEOUT
    )

    last_power = None
    stable_count = 0

    while (
        time.monotonic()
        < deadline
    ):

        power = find_total_power(
            page
        )

        if power is not None:

            if old_power is None:

                if last_power == power:
                    stable_count += 1
                else:
                    stable_count = 0

                last_power = power

                if stable_count >= 1:
                    return power

            else:

                if power != old_power:

                    if last_power == power:
                        stable_count += 1
                    else:
                        stable_count = 0

                    last_power = power

                    if stable_count >= 1:
                        return power

        page.wait_for_timeout(100)

    return last_power


# ============================================================
# SET SELECT (versione singola, mantenuta per compatibilita')
# ============================================================

def set_select(
    page,
    select_id,
    value,
):

    result = page.evaluate(
        """
        ({id, value}) => {

            const el =
                document.getElementById(id);

            if (!el) {

                return {
                    ok: false,
                    error:
                        `#${id} non trovato`
                };
            }

            const option =
                Array.from(
                    el.options
                ).find(
                    o =>
                        String(o.value)
                        === String(value)
                );

            if (!option) {

                return {
                    ok: false,
                    error:
                        `Valore ${value} non presente in #${id}`
                };
            }

            el.value =
                String(value);

            el.dispatchEvent(
                new Event(
                    "change",
                    {
                        bubbles: true
                    }
                )
            );

            if (window.jQuery) {

                window.jQuery(el)
                    .trigger("change");
            }

            return {
                ok: true
            };
        }
        """,
        {
            "id": select_id,
            "value": str(value),
        },
    )

    if not result["ok"]:

        raise RuntimeError(
            result["error"]
        )


# ============================================================
# APPLY COMBINATION (versione lenta originale, mantenuta come
# riferimento / fallback - NON piu' usata dal worker)
# ============================================================

def apply_combination_slow(
    page,
    combination,
    previous_combination=None,
    previous_power=None,
):

    changed = 0

    for select_id in SELECT_IDS:

        option = combination[
            select_id
        ]

        new_value = option[
            "value"
        ]

        old_value = None

        if previous_combination:

            old_value = previous_combination[
                select_id
            ]["value"]

        if old_value == new_value:
            continue

        set_select(
            page,
            select_id,
            new_value,
        )

        changed += 1

        if SELECT_DELAY:

            page.wait_for_timeout(
                int(
                    SELECT_DELAY
                    * 1000
                )
            )

    if FINAL_SETTLE_DELAY:

        page.wait_for_timeout(
            int(
                FINAL_SETTLE_DELAY
                * 1000
            )
        )

    power = wait_for_power_change(
        page,
        previous_power,
    )

    return power, changed


# ============================================================
# APPLY COMBINATION FAST
#
# Tutta la logica di:
#   1) impostazione di tutti i select cambiati
#   2) attesa che il Total Power si stabilizzi
#
# viene eseguita con SOLO due chiamate a page.evaluate (invece
# di una chiamata per ogni select + molte chiamate ripetute per
# leggere il power con locator/xpath). Questo elimina il grosso
# dell'overhead di round-trip Python <-> browser che rendeva
# ogni prova lenta circa 1 secondo.
# ============================================================

_SET_SELECTS_JS = """
(updates) => {
    // A differenza della prima versione, qui NON saltiamo in
    // silenzio i casi problematici: raccogliamo ogni fallimento
    // e lo restituiamo a Python, cosi' come faceva l'originale
    // set_select() che lanciava un'eccezione. Un fallimento
    // silenzioso e' pericoloso: il select resta al valore
    // precedente ma il resto del programma crede che la nuova
    // combinazione sia stata applicata per intero.
    const failures = [];

    for (const [id, value] of Object.entries(updates)) {
        const el = document.getElementById(id);

        if (!el) {
            failures.push({ id, value, reason: 'elemento non trovato' });
            continue;
        }

        const option = Array.from(el.options).find(
            o => String(o.value) === String(value)
        );

        if (!option) {
            failures.push({ id, value, reason: 'valore non presente tra le opzioni' });
            continue;
        }

        el.value = String(value);
        el.dispatchEvent(new Event('change', { bubbles: true }));

        if (window.jQuery) {
            window.jQuery(el).trigger('change');
        }

        // Verifica che l'assegnazione sia effettivamente andata a buon
        // fine (alcuni siti intercettano il change event e possono
        // resettare/validare il valore).
        if (String(el.value) !== String(value)) {
            failures.push({
                id,
                value,
                reason: `valore non applicato, attuale: ${el.value}`,
            });
        }
    }

    return failures;
}
"""

_WAIT_POWER_JS = """
async ({oldPower, timeoutMs, stableMs, pollMs}) => {

    function parseNumbers(text) {
        const grouped = text.match(/\\d{1,3}(?:[.,\\s]\\d{3})+/g);
        if (grouped) {
            return grouped
                .map(v => parseInt(v.replace(/[^\\d]/g, ''), 10))
                .filter(n => !Number.isNaN(n));
        }
        const plain = text.match(/\\b\\d+\\b/g);
        return plain ? plain.map(Number) : [];
    }

    function readPower() {
        // Replica il comportamento dell'originale find_total_power():
        // si ferma alla PRIMA occorrenza di "Total Power" che produce
        // numeri validi, invece di scansionare tutta la pagina e
        // prendere il massimo su tutte le occorrenze. Prendere il
        // massimo globale poteva agganciare per errore altri blocchi
        // di testo (tooltip, confronti, valori ipotetici) che
        // contengono a loro volta la stringa "Total Power", gonfiando
        // il valore letto.
        const body = document.body.innerText || '';
        const re = /Total\\s*Power/ig;
        let match;

        while ((match = re.exec(body)) !== null) {
            const fragment = body.slice(match.index, match.index + 300);
            const nums = parseNumbers(fragment);
            if (nums.length) {
                return Math.max(...nums);
            }
        }

        return null;
    }

    const start = performance.now();
    let last = null;
    let stableSince = null;

    while (performance.now() - start < timeoutMs) {

        const value = readPower();

        if (value !== null) {

            const isNew = (oldPower === null || oldPower === undefined)
                ? true
                : (value !== oldPower);

            if (isNew) {

                if (value === last) {

                    if (stableSince === null) {
                        stableSince = performance.now();
                    } else if (performance.now() - stableSince >= stableMs) {
                        return value;
                    }

                } else {

                    last = value;
                    stableSince = performance.now();
                }
            }
        }

        await new Promise(r => setTimeout(r, pollMs));
    }

    return last;
}
"""


_READ_SELECTS_JS = """
(ids) => {
    const result = {};
    for (const id of ids) {
        const el = document.getElementById(id);
        result[id] = el ? String(el.value) : null;
    }
    return result;
}
"""


# ============================================================
# Versione combinata: imposta i select E attende la
# stabilizzazione del power in UNA SOLA chiamata evaluate,
# invece di due round-trip separati verso il browser. Ogni
# round-trip ha un costo fisso (protocollo CDP) indipendente
# dal calcolo vero e proprio della pagina: su migliaia di prove
# dimezzare le chiamate ha un impatto misurabile.
# ============================================================

_APPLY_AND_WAIT_JS = """
async ({updates, oldPower, timeoutMs, stableMs, pollMs}) => {

    // ---- 1) Applica i select, raccogliendo eventuali fallimenti ----

    const failures = [];

    for (const [id, value] of Object.entries(updates)) {
        const el = document.getElementById(id);

        if (!el) {
            failures.push({ id, value, reason: 'elemento non trovato' });
            continue;
        }

        const option = Array.from(el.options).find(
            o => String(o.value) === String(value)
        );

        if (!option) {
            failures.push({ id, value, reason: 'valore non presente tra le opzioni' });
            continue;
        }

        el.value = String(value);
        el.dispatchEvent(new Event('change', { bubbles: true }));

        if (window.jQuery) {
            window.jQuery(el).trigger('change');
        }

        if (String(el.value) !== String(value)) {
            failures.push({
                id,
                value,
                reason: `valore non applicato, attuale: ${el.value}`,
            });
        }
    }

    if (failures.length) {
        return { power: null, failures };
    }

    // ---- 2) Attende che il Total Power si stabilizzi ----

    function parseNumbers(text) {
        const grouped = text.match(/\\d{1,3}(?:[.,\\s]\\d{3})+/g);
        if (grouped) {
            return grouped
                .map(v => parseInt(v.replace(/[^\\d]/g, ''), 10))
                .filter(n => !Number.isNaN(n));
        }
        const plain = text.match(/\\b\\d+\\b/g);
        return plain ? plain.map(Number) : [];
    }

    function readPower() {
        const body = document.body.innerText || '';
        const re = /Total\\s*Power/ig;
        let match;

        while ((match = re.exec(body)) !== null) {
            const fragment = body.slice(match.index, match.index + 300);
            const nums = parseNumbers(fragment);
            if (nums.length) {
                return Math.max(...nums);
            }
        }

        return null;
    }

    const start = performance.now();
    let last = null;
    let stableSince = null;

    while (performance.now() - start < timeoutMs) {

        const value = readPower();

        if (value !== null) {

            const isNew = (oldPower === null || oldPower === undefined)
                ? true
                : (value !== oldPower);

            if (isNew) {

                if (value === last) {

                    if (stableSince === null) {
                        stableSince = performance.now();
                    } else if (performance.now() - stableSince >= stableMs) {
                        return { power: value, failures: [] };
                    }

                } else {

                    last = value;
                    stableSince = performance.now();
                }
            }
        }

        await new Promise(r => setTimeout(r, pollMs));
    }

    return { power: last, failures: [] };
}
"""


def read_current_selects(page):
    """Rilegge dal DOM il valore attuale di tutti i 12 select.

    Usata solo come verifica extra (es. dopo il ripristino del BEST)
    per confermare che quello che vediamo sulla pagina corrisponda
    davvero a quello che crediamo di aver applicato.
    """

    return page.evaluate(
        _READ_SELECTS_JS,
        SELECT_IDS,
    )


def verify_combination_applied(page, combination):
    """Confronta i valori attualmente sui select con quelli attesi.

    Ritorna la lista di mismatch trovati (vuota se tutto ok).
    """

    current = read_current_selects(page)

    mismatches = []

    for select_id in SELECT_IDS:

        expected = combination[select_id]["value"]
        actual = current.get(select_id)

        if str(actual) != str(expected):

            mismatches.append(
                {
                    "select_id": select_id,
                    "expected": expected,
                    "actual": actual,
                }
            )

    return mismatches


def apply_combination_fast(
    page,
    combination,
    previous_combination=None,
    previous_power=None,
    stable_ms=None,
):

    updates = {}

    for select_id in SELECT_IDS:

        option = combination[
            select_id
        ]

        new_value = option[
            "value"
        ]

        old_value = None

        if previous_combination:

            old_value = previous_combination[
                select_id
            ]["value"]

        if old_value == new_value:
            continue

        updates[select_id] = new_value

    changed = len(updates)

    # NOTA: SELECT_DELAY non ha piu' senso con l'impostazione in
    # batch di tutti i select (non c'e' piu' un "tra un select e
    # l'altro" dato che partono tutti nella stessa chiamata). Resta
    # supportato solo FINAL_SETTLE_DELAY, come margine prima di
    # iniziare a leggere il power, se mai ti servisse.
    if FINAL_SETTLE_DELAY:

        page.wait_for_timeout(
            int(FINAL_SETTLE_DELAY * 1000)
        )

    if updates:

        # Un'unica chiamata evaluate che imposta i select E aspetta
        # la stabilizzazione del power, invece di due round-trip
        # separati verso il browser.
        result = page.evaluate(
            _APPLY_AND_WAIT_JS,
            {
                "updates": updates,
                "oldPower": previous_power,
                "timeoutMs": POWER_TIMEOUT * 1000,
                "stableMs": (
                    stable_ms
                    if stable_ms is not None
                    else POWER_STABLE_MS
                ),
                "pollMs": POWER_POLL_MS,
            },
        )

        failures = result.get("failures") or []

        if failures:

            details = "; ".join(
                f"{item['id']}={item['value']} ({item['reason']})"
                for item in failures
            )

            raise RuntimeError(
                "Impostazione select fallita per "
                f"{len(failures)} campo/i: {details}"
            )

        power = result.get("power")

    else:

        # Nessun select e' cambiato rispetto alla combinazione
        # precedente: non serve toccare nulla, basta rileggere il
        # power attuale (che dovrebbe gia' essere quello giusto).
        power = read_stable_power(
            page,
            stable_ms=(
                stable_ms
                if stable_ms is not None
                else POWER_STABLE_MS
            ),
        )

    return power, changed


def read_stable_power(
    page,
    stable_ms=300,
):
    """Legge il Total Power attuale attendendo che si stabilizzi,
    senza modificare nessun select.

    Usata per il Power iniziale al posto della vecchia lettura
    "a scatto singolo" (find_total_power), che poteva catturare
    un valore non ancora calcolato dalla pagina (es. 0 come
    placeholder prima che il sito finisca i suoi calcoli).
    """

    return page.evaluate(
        _WAIT_POWER_JS,
        {
            "oldPower": None,
            "timeoutMs": POWER_TIMEOUT * 1000,
            "stableMs": stable_ms,
            "pollMs": POWER_POLL_MS,
        },
    )


# Alias usato dal resto del programma: cosi', se in futuro vuoi
# tornare alla versione lenta, ti basta ripuntare questo nome a
# apply_combination_slow.
apply_combination = apply_combination_fast


# ============================================================
# SERIALIZE
# ============================================================

def serialize_combination(
    combination
):

    return {
        select_id: {
            "value": option[
                "value"
            ],
            "text": option[
                "text"
            ],
            "is_no_set": option[
                "is_no_set"
            ],
            "set_name": option[
                "set_name"
            ],
        }
        for select_id, option
        in combination.items()
    }


# ============================================================
# GUI
# ============================================================

class OptimizerGUI:

    def __init__(
        self,
        root,
    ):

        self.root = root

        self.root.title(
            "Ashal Accessory Optimizer NEW"
        )

        self.root.geometry(
            "1250x850"
        )

        self.root.minsize(
            1000,
            700,
        )

        self.choices = {}
        self.indexes = {}
        self.no_set_catalog = {}

        self.set_vars = {}
        self.no_set_vars = {}

        self.stop_event = (
            threading.Event()
        )

        self.close_browser_event = (
            threading.Event()
        )

        self.running = False
        self.browser_running = False
        self.browser = None

        self.url_var = tk.StringVar()

        self.status_var = tk.StringVar(
            value="Caricamento JSON..."
        )

        self.count_var = tk.StringVar(
            value="Combinazioni: —"
        )

        # --------------------------------------------------
        # PRUNING - variabili GUI
        #
        # Inizializzate dai valori PRUNING_* di default (in cima
        # al file), ma modificabili a runtime dai controlli nella
        # GUI senza dover toccare il codice.
        # --------------------------------------------------

        self.pruning_enabled_var = tk.BooleanVar(
            value=PRUNING_ENABLED
        )

        self.pruning_protect_best_var = tk.BooleanVar(
            value=PRUNING_PROTECT_BEST
        )

        self.pruning_min_trials_var = tk.StringVar(
            value=str(PRUNING_MIN_TRIALS)
        )

        self.pruning_recheck_every_var = tk.StringVar(
            value=str(PRUNING_RECHECK_EVERY)
        )

        self.pruning_min_piece_trials_var = tk.StringVar(
            value=str(PRUNING_MIN_PIECE_TRIALS)
        )

        self.pruning_avg_ratio_var = tk.StringVar(
            value=str(PRUNING_AVG_RATIO)
        )

        self.pruning_best_ratio_var = tk.StringVar(
            value=str(PRUNING_BEST_RATIO)
        )

        self.pruning_max_removed_var = tk.StringVar(
            value=str(PRUNING_MAX_REMOVED)
        )

        self.pruning_min_active_no_set_var = tk.StringVar(
            value=str(PRUNING_MIN_ACTIVE_NO_SET)
        )

        self.build_ui()

        self.load_data()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close,
        )

    # ========================================================
    # UI
    # ========================================================

    def build_ui(self):

        top = ttk.Frame(
            self.root,
            padding=10,
        )

        top.pack(fill="x")

        ttk.Label(
            top,
            text="Ashal URL:",
        ).pack(side="left")

        self.url_entry = ttk.Entry(
            top,
            textvariable=self.url_var,
        )

        self.url_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=8,
        )

        self.optimize_button = ttk.Button(
            top,
            text="OPTIMIZE",
            command=self.start_optimize,
        )

        self.optimize_button.pack(
            side="right"
        )

        status = ttk.Frame(
            self.root,
            padding=(10, 0, 10, 8),
        )

        status.pack(fill="x")

        ttk.Label(
            status,
            textvariable=self.status_var,
        ).pack(side="left")

        ttk.Label(
            status,
            textvariable=self.count_var,
            font=("TkDefaultFont", 10, "bold"),
        ).pack(side="right")

        self.build_pruning_panel()

        main = ttk.Panedwindow(
            self.root,
            orient="horizontal",
        )

        main.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10),
        )

        set_frame = ttk.Labelframe(
            main,
            text="SET principali",
            padding=8,
        )

        no_set_frame = ttk.Labelframe(
            main,
            text="Pezzi disponibili NO SET",
            padding=8,
        )

        main.add(set_frame, weight=1)
        main.add(no_set_frame, weight=2)

        self.set_canvas = tk.Canvas(
            set_frame,
            highlightthickness=0,
        )

        self.set_scrollbar = ttk.Scrollbar(
            set_frame,
            orient="vertical",
            command=self.set_canvas.yview,
        )

        self.set_inner = ttk.Frame(
            self.set_canvas
        )

        self.set_inner.bind(
            "<Configure>",
            lambda event:
            self.set_canvas.configure(
                scrollregion=
                self.set_canvas.bbox("all")
            ),
        )

        self.set_canvas.create_window(
            (0, 0),
            window=self.set_inner,
            anchor="nw",
        )

        self.set_canvas.configure(
            yscrollcommand=
            self.set_scrollbar.set
        )

        self.set_canvas.pack(
            side="left",
            fill="both",
            expand=True,
        )

        self.set_scrollbar.pack(
            side="right",
            fill="y",
        )

        self.no_canvas = tk.Canvas(
            no_set_frame,
            highlightthickness=0,
        )

        self.no_scrollbar = ttk.Scrollbar(
            no_set_frame,
            orient="vertical",
            command=self.no_canvas.yview,
        )

        self.no_inner = ttk.Frame(
            self.no_canvas
        )

        self.no_inner.bind(
            "<Configure>",
            lambda event:
            self.no_canvas.configure(
                scrollregion=
                self.no_canvas.bbox("all")
            ),
        )

        self.no_canvas.create_window(
            (0, 0),
            window=self.no_inner,
            anchor="nw",
        )

        self.no_canvas.configure(
            yscrollcommand=
            self.no_scrollbar.set
        )

        self.no_canvas.pack(
            side="left",
            fill="both",
            expand=True,
        )

        self.no_scrollbar.pack(
            side="right",
            fill="y",
        )
                # Rotella mouse sui due pannelli
        self.set_canvas.bind(
            "<MouseWheel>",
            lambda event:
            self.set_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            ),
        )

        self.no_canvas.bind(
            "<MouseWheel>",
            lambda event:
            self.no_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            ),
        )

        self.set_inner.bind(
            "<MouseWheel>",
            lambda event:
            self.set_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            ),
        )

        self.no_inner.bind(
            "<MouseWheel>",
            lambda event:
            self.no_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            ),
        )

        progress_frame = ttk.Frame(
            self.root,
            padding=(10, 0, 10, 5),
        )

        progress_frame.pack(fill="x")

        self.progress = ttk.Progressbar(
            progress_frame,
            mode="determinate",
        )

        self.progress.pack(fill="x")

        buttons = ttk.Frame(
            self.root,
            padding=(10, 0, 10, 5),
        )

        buttons.pack(fill="x")

        self.reload_button = ttk.Button(
            buttons,
            text="RICARICA JSON",
            command=self.load_data,
        )

        self.reload_button.pack(
            side="left"
        )

        self.close_browser_button = ttk.Button(
            buttons,
            text="CHIUDI ASHAL",
            command=self.close_browser,
            state="disabled",
        )

        self.close_browser_button.pack(
            side="right"
        )

        self.log = tk.Text(
            self.root,
            height=10,
            state="disabled",
        )

        self.log.pack(
            fill="both",
            expand=False,
            padx=10,
            pady=(0, 10),
        )

    # ========================================================
    # PRUNING PANEL
    # ========================================================

    def build_pruning_panel(self):

        frame = ttk.Labelframe(
            self.root,
            text="Pruning NO SET",
            padding=8,
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(0, 8),
        )

        # -- riga 0: checkbox principali --

        ttk.Checkbutton(
            frame,
            text="Pruning attivo",
            variable=self.pruning_enabled_var,
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=(0, 20),
            pady=(0, 6),
        )

        ttk.Checkbutton(
            frame,
            text="Proteggi pezzi del BEST",
            variable=self.pruning_protect_best_var,
        ).grid(
            row=0,
            column=2,
            columnspan=2,
            sticky="w",
            pady=(0, 6),
        )

        ttk.Button(
            frame,
            text="Ripristina default",
            command=self.reset_pruning_defaults,
        ).grid(
            row=0,
            column=4,
            sticky="e",
            padx=(20, 0),
            pady=(0, 6),
        )

        # -- righe successive: campi numerici --

        fields = [
            (
                "Min prove iniziali:",
                self.pruning_min_trials_var,
            ),
            (
                "Ricontrolla ogni:",
                self.pruning_recheck_every_var,
            ),
            (
                "Min prove per pezzo:",
                self.pruning_min_piece_trials_var,
            ),
            (
                "Max rimossi per volta:",
                self.pruning_max_removed_var,
            ),
            (
                "Average ratio:",
                self.pruning_avg_ratio_var,
            ),
            (
                "Best ratio:",
                self.pruning_best_ratio_var,
            ),
            (
                "Min NO SET attivi:",
                self.pruning_min_active_no_set_var,
            ),
        ]

        columns_per_row = 3

        for index, (label_text, variable) in enumerate(
            fields
        ):

            row = 1 + (index // columns_per_row)

            col = (index % columns_per_row) * 2

            ttk.Label(
                frame,
                text=label_text,
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=(0, 4),
                pady=2,
            )

            entry = ttk.Entry(
                frame,
                textvariable=variable,
                width=10,
            )

            entry.grid(
                row=row,
                column=col + 1,
                sticky="w",
                padx=(0, 16),
                pady=2,
            )

    def reset_pruning_defaults(self):

        self.pruning_enabled_var.set(
            PRUNING_ENABLED
        )

        self.pruning_protect_best_var.set(
            PRUNING_PROTECT_BEST
        )

        self.pruning_min_trials_var.set(
            str(PRUNING_MIN_TRIALS)
        )

        self.pruning_recheck_every_var.set(
            str(PRUNING_RECHECK_EVERY)
        )

        self.pruning_min_piece_trials_var.set(
            str(PRUNING_MIN_PIECE_TRIALS)
        )

        self.pruning_avg_ratio_var.set(
            str(PRUNING_AVG_RATIO)
        )

        self.pruning_best_ratio_var.set(
            str(PRUNING_BEST_RATIO)
        )

        self.pruning_max_removed_var.set(
            str(PRUNING_MAX_REMOVED)
        )

        self.pruning_min_active_no_set_var.set(
            str(PRUNING_MIN_ACTIVE_NO_SET)
        )

    def get_pruning_config(self):
        """Legge e valida i controlli pruning della GUI, ritornando
        un PruningConfig pronto per essere usato dal worker.

        Solleva ValueError con un messaggio leggibile se qualche
        campo non e' valido.
        """

        try:

            min_trials = int(
                self.pruning_min_trials_var.get()
            )

            recheck_every = int(
                self.pruning_recheck_every_var.get()
            )

            min_piece_trials = int(
                self.pruning_min_piece_trials_var.get()
            )

            max_removed = int(
                self.pruning_max_removed_var.get()
            )

            min_active_no_set = int(
                self.pruning_min_active_no_set_var.get()
            )

            avg_ratio = float(
                self.pruning_avg_ratio_var.get()
                .replace(",", ".")
            )

            best_ratio = float(
                self.pruning_best_ratio_var.get()
                .replace(",", ".")
            )

        except ValueError as error:

            raise ValueError(
                "Uno o piu' campi pruning non contengono un "
                f"numero valido ({error})."
            )

        if min_trials < 0:
            raise ValueError(
                "'Min prove iniziali' non puo' essere negativo."
            )

        if recheck_every <= 0:
            raise ValueError(
                "'Ricontrolla ogni' deve essere maggiore di 0."
            )

        if min_piece_trials < 0:
            raise ValueError(
                "'Min prove per pezzo' non puo' essere negativo."
            )

        if max_removed < 0:
            raise ValueError(
                "'Max rimossi per volta' non puo' essere negativo."
            )

        if min_active_no_set < 0:
            raise ValueError(
                "'Min NO SET attivi' non puo' essere negativo."
            )

        return PruningConfig(
            enabled=self.pruning_enabled_var.get(),
            min_trials=min_trials,
            recheck_every=recheck_every,
            min_piece_trials=min_piece_trials,
            avg_ratio=avg_ratio,
            best_ratio=best_ratio,
            max_removed=max_removed,
            min_active_no_set=min_active_no_set,
            protect_best=self.pruning_protect_best_var.get(),
        )

    # ========================================================
    # LOG
    # ========================================================

    def log_message(
        self,
        message,
    ):

        def update():

            self.log.configure(
                state="normal"
            )

            self.log.insert(
                "end",
                message + "\n",
            )

            self.log.see("end")

            self.log.configure(
                state="disabled"
            )

        self.root.after(
            0,
            update,
        )

    # ========================================================
    # LOAD
    # ========================================================

    def load_data(self):

        try:

            data = load_json()

            self.choices = (
                load_accessory_options(
                    data
                )
            )

            self.indexes = (
                build_indexes(
                    self.choices
                )
            )

            self.no_set_catalog = (
                build_no_set_catalog(
                    self.choices
                )
            )

            for widget in (
                self.set_inner.winfo_children()
            ):
                widget.destroy()

            self.set_vars.clear()

            for set_name in SET_NAMES:

                count = sum(
                    len(
                        self.indexes[
                            select_id
                        ][set_name]
                    )
                    for select_id
                    in SELECT_IDS
                )

                default = count >= 3

                variable = tk.BooleanVar(
                    value=default
                )

                self.set_vars[
                    set_name
                ] = variable

                checkbox = ttk.Checkbutton(
                    self.set_inner,
                    text=(
                        f"{set_name} "
                        f"({count} pezzi)"
                    ),
                    variable=variable,
                    command=lambda s=set_name:
                    self.on_set_toggle(s),
                )

                checkbox.pack(
                    anchor="w",
                    pady=3,
                )

            for widget in (
                self.no_inner.winfo_children()
            ):
                widget.destroy()

            self.no_set_vars.clear()

            for key, info in (
                self.no_set_catalog.items()
            ):

                variable = tk.BooleanVar(
                    value=True
                )

                self.no_set_vars[
                    key
                ] = variable

                checkbox = ttk.Checkbutton(
                    self.no_inner,
                    text=(
                        f"{info['text']} "
                        f"({len(info['slots'])} slot)"
                    ),
                    variable=variable,
                    command=self.update_count,
                )

                checkbox.pack(
                    anchor="w",
                    pady=1,
                )

            total_options = sum(
                len(options)
                for options
                in self.choices.values()
            )

            self.status_var.set(
                "JSON caricato: "
                f"{len(self.choices)}/"
                f"{len(SELECT_IDS)} select | "
                f"{total_options} opzioni"
            )

            self.log_message("=" * 70)
            self.log_message("JSON CARICATO")
            self.log_message(str(JSON_FILE))

            self.log_message(
                f"Select trovate: "
                f"{len(self.choices)}/"
                f"{len(SELECT_IDS)}"
            )

            self.log_message(
                f"Opzioni totali: "
                f"{total_options}"
            )

            self.log_message(
                f"NO SET distinti: "
                f"{len(self.no_set_catalog)}"
            )

            missing = [
                select_id
                for select_id in SELECT_IDS
                if select_id not in self.choices
            ]

            if missing:

                self.log_message(
                    "SELECT MANCANTI:"
                )

                for select_id in missing:

                    self.log_message(
                        f"  - {select_id}"
                    )

            self.log_message("=" * 70)

            self.update_count()

        except Exception as error:

            self.status_var.set(
                "Errore caricamento JSON"
            )

            self.log_message(
                "ERRORE JSON:"
            )

            self.log_message(
                str(error)
            )

            messagebox.showerror(
                "Errore caricamento JSON",
                str(error),
            )

    # ========================================================
    # FILTERS
    # ========================================================

    def selected_sets(self):

        return [
            set_name
            for set_name, variable
            in self.set_vars.items()
            if variable.get()
        ]

    def enabled_no_set(self):

        return {
            key
            for key, variable
            in self.no_set_vars.items()
            if variable.get()
        }

    def on_set_toggle(
        self,
        set_name,
    ):

        enabled = self.set_vars[
            set_name
        ].get()

        for key, info in (
            self.no_set_catalog.items()
        ):

            no_set_set_name = get_set_name(
                info["text"]
            )

            if no_set_set_name == set_name:

                self.no_set_vars[
                    key
                ].set(enabled)

        self.update_count()

    # ========================================================
    # COUNT
    # ========================================================

    def calculate_total(self):

        selected_sets = (
            self.selected_sets()
        )

        enabled_no_set = (
            self.enabled_no_set()
        )

        if len(selected_sets) < 3:
            return 0, 0

        total = 0
        valid_triples = 0

        for triple in combinations(
            selected_sets,
            3,
        ):

            count = count_for_set_triple(
                indexes=self.indexes,
                choices=self.choices,
                chosen_sets=triple,
                enabled_no_set=enabled_no_set,
            )

            if count > 0:

                valid_triples += 1
                total += count

        return total, valid_triples

    def update_count(self):

        if not self.choices:
            return

        try:

            total, triples = (
                self.calculate_total()
            )

            selected = len(
                self.selected_sets()
            )

            if selected < 3:

                self.count_var.set(
                    "Combinazioni: "
                    "seleziona almeno 3 set"
                )

                return

            self.count_var.set(
                f"Combinazioni: "
                f"{total:,}   |   "
                f"Triple valide: "
                f"{triples}"
            )

        except Exception as error:

            self.count_var.set(
                "Errore calcolo combinazioni"
            )

            self.log_message(
                "Errore conteggio: "
                + str(error)
            )

    # ========================================================
    # START
    # ========================================================

    def start_optimize(self):

        if self.running:

            self.stop_event.set()

            self.optimize_button.configure(
                text="ARRESTO..."
            )

            self.status_var.set(
                "Arresto richiesto..."
            )

            return

        if sync_playwright is None:

            messagebox.showerror(
                "Playwright mancante",
                "Playwright non è installato.\n\n"
                "Esegui:\n\n"
                "pip install playwright\n\n"
                "e poi:\n\n"
                "playwright install chromium",
            )

            return

        url = self.url_var.get().strip()

        if not url:

            messagebox.showwarning(
                "URL mancante",
                "Inserisci l'URL Ashal.",
            )

            return

        selected_sets = (
            self.selected_sets()
        )

        if len(selected_sets) < 3:

            messagebox.showwarning(
                "Set insufficienti",
                "Devi selezionare almeno "
                "3 set principali.",
            )

            return

        enabled_no_set = (
            self.enabled_no_set()
        )

        total, triples = (
            self.calculate_total()
        )

        if total <= 0:

            messagebox.showwarning(
                "Nessuna combinazione",
                "Con i filtri selezionati "
                "non esiste nessuna combinazione valida.",
            )

            return

        try:

            pruning_config = (
                self.get_pruning_config()
            )

        except ValueError as error:

            messagebox.showerror(
                "Parametri pruning non validi",
                str(error),
            )

            return

        pruning_text = (
            "ATTIVO"
            if pruning_config.enabled
            else "DISATTIVATO"
        )

        answer = messagebox.askyesno(
            "Conferma ricerca",
            (
                f"Combinazioni teoriche:\n\n"
                f"{total:,}\n\n"
                f"Triple valide: {triples}\n\n"
                f"NO SET pruning: {pruning_text}\n\n"
                f"La ricerca verrà eseguita realmente "
                f"su Ashal.\n\n"
                f"Continuare?"
            ),
        )

        if not answer:
            return

        self.running = True

        self.stop_event.clear()
        self.close_browser_event.clear()
        self.browser_running = False

        self.optimize_button.configure(
            text="STOP"
        )

        self.reload_button.configure(
            state="disabled"
        )

        self.close_browser_button.configure(
            state="disabled"
        )

        self.progress.configure(
            maximum=total,
            value=0,
        )

        self.status_var.set(
            "Ricerca in corso..."
        )

        thread = threading.Thread(
            target=self.optimizer_worker,
            args=(
                url,
                selected_sets,
                enabled_no_set,
                total,
                pruning_config,
            ),
            daemon=True,
        )

        thread.start()

    # ========================================================
    # WORKER
    # ========================================================

    def optimizer_worker(
        self,
        url,
        selected_sets,
        enabled_no_set,
        total,
        pruning_config,
    ):

        tested = 0
        best = None

        initial_power = None

        previous_combination = None
        previous_power = None

        started_at = time.perf_counter()

        all_pruning_stats = {}

        try:

            self.log_message("")
            self.log_message("=" * 80)
            self.log_message("RICERCA NEW INIZIATA")
            self.log_message(
                f"Combinazioni teoriche: {total:,}"
            )

            self.log_message(
                "PRUNING NO SET: "
                + (
                    "ATTIVO"
                    if pruning_config.enabled
                    else "DISATTIVATO"
                )
            )

            self.log_message(
                f"Min prove iniziali: "
                f"{pruning_config.min_trials}"
            )

            self.log_message(
                f"Ricontrolla ogni: "
                f"{pruning_config.recheck_every}"
            )

            self.log_message(
                f"Min prove per pezzo: "
                f"{pruning_config.min_piece_trials}"
            )

            self.log_message(
                f"Average ratio: "
                f"{pruning_config.avg_ratio}"
            )

            self.log_message(
                f"Best ratio: "
                f"{pruning_config.best_ratio}"
            )

            self.log_message(
                f"Max rimossi per volta: "
                f"{pruning_config.max_removed}"
            )

            self.log_message(
                f"Min NO SET attivi: "
                f"{pruning_config.min_active_no_set}"
            )

            self.log_message(
                "Proteggi pezzi del BEST: "
                + (
                    "SI"
                    if pruning_config.protect_best
                    else "NO"
                )
            )

            self.log_message("=" * 80)

            with sync_playwright() as p:

                browser = p.chromium.launch(
                    headless=HEADLESS
                )

                self.browser = browser
                self.browser_running = True

                self.root.after(
                    0,
                    lambda:
                    self.close_browser_button.configure(
                        state="normal"
                    ),
                )

                page = browser.new_page(
                    viewport={
                        "width": 1600,
                        "height": 1000,
                    }
                )

                try:

                    self.log_message(
                        "Apro Ashal..."
                    )

                    page.goto(
                        url,
                        wait_until="domcontentloaded",
                        timeout=120000,
                    )

                    self.log_message(
                        "Ashal caricato."
                    )

                    # "domcontentloaded" scatta presto: il sito puo'
                    # avere ancora script/chiamate asincrone in corso
                    # (calcolo del Total Power incluso). Diamo un
                    # margine fisso breve prima di leggere il power
                    # iniziale "vero" - non usiamo piu' networkidle:
                    # se il sito fa polling continuo in background
                    # (ads, animazioni, websocket) non lo raggiunge
                    # mai, facendoci aspettare inutilmente fino al
                    # timeout ad OGNI avvio.
                    page.wait_for_timeout(
                        INITIAL_LOAD_EXTRA_WAIT_MS
                    )

                    missing = []

                    for select_id in SELECT_IDS:

                        if (
                            page.locator(
                                f"#{select_id}"
                            ).count()
                            == 0
                        ):

                            missing.append(
                                select_id
                            )

                    if missing:

                        raise RuntimeError(
                            "Select mancanti nella pagina:\n"
                            + "\n".join(
                                missing
                            )
                        )

                    self.log_message(
                        "Tutti i 12 select sono presenti."
                    )

                    # Lettura robusta (con attesa di stabilita') del
                    # power iniziale, invece della vecchia lettura
                    # singola che poteva catturare un valore non
                    # ancora calcolato dalla pagina (es. 0 come
                    # placeholder). Qui usiamo una finestra di
                    # stabilita' e un timeout piu' ampi rispetto alle
                    # letture durante la ricerca vera e propria,
                    # perche' e' un'unica lettura fatta una tantum e
                    # la precisione conta piu' della velocita'.
                    previous_power = read_stable_power(
                        page,
                        stable_ms=500,
                    )

                    initial_power = previous_power

                    if initial_power is not None:
                        self.log_message(
                            f"Power iniziale: {initial_power:,}"
                        )
                    else:
                        self.log_message(
                            "Power iniziale: non rilevato"
                        )


                    # ------------------------------------------------
                    # TRIPLE
                    # ------------------------------------------------

                    for chosen_sets in combinations(
                        selected_sets,
                        3,
                    ):

                        if self.stop_event.is_set():
                            break

                        triple_count = (
                            count_for_set_triple(
                                self.indexes,
                                self.choices,
                                chosen_sets,
                                enabled_no_set,
                            )
                        )

                        if triple_count <= 0:
                            continue

                        pruner = NoSetPruner(
                            enabled_no_set,
                            pruning_config,
                        )

                        pruner.reset_for_triple()

                        self.log_message("")
                        self.log_message(
                            "TRIPLA:"
                        )

                        self.log_message(
                            " + ".join(
                                chosen_sets
                            )
                        )

                        self.log_message(
                            f"Combinazioni teoriche: "
                            f"{triple_count:,}"
                        )

                        if pruning_config.enabled:

                            self.log_message(
                                "Pruning NO SET "
                                "inizialmente disattivo "
                                "durante la fase esplorativa."
                            )

                        generator = (
                            generate_combinations(
                                self.indexes,
                                chosen_sets,
                                enabled_no_set,
                            )
                        )

                        # ------------------------------------------------
                        # IMPORTANT:
                        #
                        # Quando facciamo pruning cambiamo il pool.
                        # Il generatore corrente però ha già costruito
                        # il proprio DFS.
                        #
                        # Per questo ricreiamo il generatore dopo ogni
                        # pruning e usiamo un set di combinazioni già
                        # viste per evitare duplicati.
                        # ------------------------------------------------

                        seen_signatures = set()

                        while True:

                            restarted_generator = False

                            for combination in generator:

                                if self.stop_event.is_set():

                                    self.log_message(
                                        "STOP ricevuto."
                                    )

                                    break

                                signature = tuple(
                                    (
                                        sid,
                                        combination[
                                            sid
                                        ]["value"],
                                    )
                                    for sid
                                    in SELECT_IDS
                                )

                                if signature in seen_signatures:
                                    continue

                                seen_signatures.add(
                                    signature
                                )

                                tested += 1

                                combination_start = (
                                    time.perf_counter()
                                )

                                try:

                                    power, changed = (
                                        apply_combination(
                                            page,
                                            combination,
                                            previous_combination,
                                            previous_power,
                                        )
                                    )

                                except Exception as error:

                                    self.log_message(
                                        f"[ERRORE #{tested:,}] "
                                        f"{error}"
                                    )

                                    continue

                                elapsed = (
                                    time.perf_counter()
                                    - combination_start
                                )

                                # ------------------------------------------------
                                # BEST
                                # ------------------------------------------------

                                new_best = (
                                    power is not None
                                    and (
                                        best is None
                                        or power
                                        > best["power"]
                                    )
                                )

                                if new_best:

                                    best = {
                                        "number": tested,
                                        "power": power,
                                        "elapsed":
                                            elapsed,
                                        "sets":
                                            chosen_sets,
                                        "combination":
                                            combination.copy(),
                                    }

                                    self.log_message("")
                                    self.log_message(
                                        "******** NUOVO BEST ********"
                                    )

                                    self.log_message(
                                        f"#{tested:,}"
                                    )

                                    self.log_message(
                                        f"Power: {power:,}"
                                    )

                                    self.log_message(
                                        "Set: "
                                        + " + ".join(
                                            chosen_sets
                                        )
                                    )

                                    self.log_message(
                                        "******************************"
                                    )

                                # ------------------------------------------------
                                # UPDATE PRUNER
                                # ------------------------------------------------

                                pruner.record(
                                    combination,
                                    power,
                                )

                                if new_best:

                                    pruner.protect_combination(
                                        combination
                                    )

                                # ------------------------------------------------
                                # PREVIOUS
                                # ------------------------------------------------

                                previous_combination = (
                                    combination.copy()
                                )

                                if power is not None:

                                    previous_power = power

                                # ------------------------------------------------
                                # PRUNING
                                # ------------------------------------------------

                                if (
                                    pruner.should_recheck()
                                ):

                                    removed = (
                                        pruner.prune()
                                    )

                                    if removed:

                                        self.log_message(
                                            ""
                                        )

                                        self.log_message(
                                            ">>> PRUNING NO SET <<<"
                                        )

                                        for event in removed:

                                            key = event[
                                                "key"
                                            ]

                                            text = (
                                                self.no_set_catalog
                                                .get(
                                                    key,
                                                    {}
                                                )
                                                .get(
                                                    "text",
                                                    key
                                                )
                                            )

                                            self.log_message(
                                                f"SCARTATO: {text}"
                                            )

                                            self.log_message(
                                                "  prove: "
                                                f"{event['trials']}"
                                            )

                                            self.log_message(
                                                "  media ratio: "
                                                f"{event['average_ratio']:.3f}"
                                            )

                                            self.log_message(
                                                "  best ratio: "
                                                f"{event['best_ratio']:.3f}"
                                            )

                                        self.log_message(
                                            "NO SET attivi: "
                                            f"{len(pruner.active_keys)}"
                                        )

                                        # ------------------------------------------------
                                        # Ricominciamo il generatore con il pool
                                        # ridotto.
                                        # ------------------------------------------------

                                        generator = (
                                            generate_combinations(
                                                self.indexes,
                                                chosen_sets,
                                                enabled_no_set,
                                                pruner.active_keys,
                                            )
                                        )

                                        restarted_generator = True

                                        break

                                # ------------------------------------------------
                                # GUI
                                # ------------------------------------------------

                                self.root.after(
                                    0,
                                    lambda
                                    value=tested:
                                    self.progress.configure(
                                        value=value
                                    ),
                                )

                                if tested % SAVE_EVERY == 0:

                                    all_pruning_stats[
                                        "+".join(
                                            chosen_sets
                                        )
                                    ] = {
                                        "active_no_set":
                                            sorted(
                                                pruner.active_keys
                                            ),
                                        "removed_no_set":
                                            sorted(
                                                pruner.removed_keys
                                            ),
                                        "protected_no_set":
                                            sorted(
                                                pruner.protected_keys
                                            ),
                                        "stats":
                                            pruner.get_stats(),
                                        "removal_events":
                                            pruner.removal_events,
                                    }

                                    self.save_results(
                                        tested,
                                        total,
                                        best,
                                        started_at,
                                        self.stop_event.is_set(),
                                        all_pruning_stats,
                                        pruning_config,
                                    )

                            if self.stop_event.is_set():
                                break

                            if not restarted_generator:
                                break

                        # ------------------------------------------------
                        # FINAL TRIPLE STATS
                        # ------------------------------------------------

                        all_pruning_stats[
                            "+".join(
                                chosen_sets
                            )
                        ] = {
                            "active_no_set":
                                sorted(
                                    pruner.active_keys
                                ),
                            "removed_no_set":
                                sorted(
                                    pruner.removed_keys
                                ),
                            "protected_no_set":
                                sorted(
                                    pruner.protected_keys
                                ),
                            "stats":
                                pruner.get_stats(),
                            "removal_events":
                                pruner.removal_events,
                        }

                        if pruner.removed_keys:

                            self.log_message(
                                ""
                            )

                            self.log_message(
                                "RIEPILOGO PRUNING TRIPLA:"
                            )

                            self.log_message(
                                " + ".join(
                                    chosen_sets
                                )
                            )

                            self.log_message(
                                "Pezzi rimossi: "
                                f"{len(pruner.removed_keys)}"
                            )

                            for key in sorted(
                                pruner.removed_keys
                            ):

                                text = (
                                    self.no_set_catalog
                                    .get(
                                        key,
                                        {}
                                    )
                                    .get(
                                        "text",
                                        key
                                    )
                                )

                                self.log_message(
                                    f"  - {text}"
                                )

                        if self.stop_event.is_set():
                            break

                    # ------------------------------------------------
                    # FINISH
                    # ------------------------------------------------

                    stopped = (
                        self.stop_event.is_set()
                    )

                    elapsed_total = (
                        time.perf_counter()
                        - started_at
                    )

                    self.log_message("")
                    self.log_message("=" * 80)

                    if stopped:
                        self.log_message(
                            "RICERCA INTERROTTA"
                        )

                    else:
                        self.log_message(
                            "RICERCA COMPLETATA"
                        )

                    self.log_message("=" * 80)

                    self.log_message(
                        f"PROVE REALI ESEGUITE: {tested:,}"
                    )

                    self.log_message(
                        f"Combinazioni teoriche possibili: {total:,}"
                    )

                    if total:
                        self.log_message(
                            f"Combinazioni non provate: "
                            f"{max(0, total - tested):,}"
                        )

                        self.log_message(
                            f"Copertura teorica: "
                            f"{(tested / total * 100):.2f}%"
                        )

                    self.log_message(
                        f"Riduzione teorica: "
                        f"{(
                            100
                            * (
                                1
                                -
                                (
                                    tested
                                    / total
                                )
                            )
                        ):.2f}%"
                        if total
                        else
                        "Riduzione teorica: —"
                    )

                    self.log_message(
                        f"Tempo: "
                        f"{elapsed_total:.1f} s"
                    )

                    # ------------------------------------------------
                    # BEST
                    # ------------------------------------------------

                    if best is not None:

                        self.log_message("")
                        if (
                            initial_power is not None
                            and best["power"] is not None
                        ):

                            improvement = (
                                best["power"]
                                - initial_power
                            )

                            self.log_message(
                                f"Power iniziale: "
                                f"{initial_power:,}"
                            )

                            self.log_message(
                                f"Power BEST: "
                                f"{best['power']:,}"
                            )

                            self.log_message(
                                f"Miglioramento: "
                                f"{improvement:+,}"
                            )

                            if initial_power:

                                improvement_percent = (
                                    improvement
                                    / initial_power
                                    * 100
                                )

                                self.log_message(
                                    f"Miglioramento percentuale: "
                                    f"{improvement_percent:+.2f}%"
                                )

                            else:

                                # Con power iniziale a 0, la
                                # percentuale non e' matematicamente
                                # definita (divisione per zero):
                                # mostriamo un messaggio esplicito
                                # invece di uno 0.00% fuorviante.
                                self.log_message(
                                    "Miglioramento percentuale: "
                                    "N/D (power iniziale era 0)"
                                )
                        self.log_message(
                            "MIGLIOR RISULTATO:"
                        )

                        self.log_message(
                            f"Power: "
                            f"{best['power']:,}"
                        )

                        self.log_message(
                            f"Combinazione: "
                            f"#{best['number']:,}"
                        )

                        self.log_message(
                            "Set: "
                            + " + ".join(
                                best["sets"]
                            )
                        )

                        self.log_message("")
                        self.log_message(
                            "Ripristino BEST su Ashal..."
                        )

                        try:

                            # Per il ripristino finale usiamo una
                            # stabilita' maggiore (meno rischio di
                            # leggere un valore transitorio) dato che
                            # qui viene eseguita una sola volta e la
                            # precisione conta piu' della velocita'.
                            restore_power, _ = (
                                apply_combination(
                                    page,
                                    best[
                                        "combination"
                                    ],
                                    None,
                                    None,
                                    stable_ms=300,
                                )
                            )

                            # Verifica extra: rileggiamo dal DOM il
                            # valore effettivo di tutti i 12 select e
                            # lo confrontiamo con quello atteso, per
                            # essere sicuri che il ripristino sia
                            # riuscito davvero e non solo "in teoria".
                            mismatches = (
                                verify_combination_applied(
                                    page,
                                    best["combination"],
                                )
                            )

                            if mismatches:

                                self.log_message(
                                    "ATTENZIONE: alcuni select NON "
                                    "corrispondono al BEST atteso "
                                    "dopo il ripristino:"
                                )

                                for item in mismatches:

                                    self.log_message(
                                        f"  - {item['select_id']}: "
                                        f"atteso={item['expected']} "
                                        f"attuale={item['actual']}"
                                    )

                            else:

                                self.log_message(
                                    "Verifica OK: tutti i 12 select "
                                    "corrispondono al BEST atteso."
                                )

                            if restore_power is not None:

                                self.log_message(
                                    f"BEST ripristinato. "
                                    f"Power attuale: "
                                    f"{restore_power:,}"
                                )

                                if (
                                    best["power"] is not None
                                    and restore_power
                                    != best["power"]
                                ):

                                    self.log_message(
                                        "ATTENZIONE: il Power "
                                        "ripristinato "
                                        f"({restore_power:,}) "
                                        "e' diverso da quello "
                                        "registrato come BEST "
                                        f"durante la ricerca "
                                        f"({best['power']:,}). "
                                        "Se i 12 select sopra "
                                        "risultano corretti, il "
                                        "valore registrato durante "
                                        "la ricerca era probabilmente "
                                        "una lettura errata/transitoria "
                                        "del Total Power."
                                    )

                            else:

                                self.log_message(
                                    "BEST applicato "
                                    "(Power non rilevato)."
                                )

                        except Exception as error:

                            self.log_message(
                                "ERRORE ripristino BEST: "
                                + str(error)
                            )

                    else:

                        self.log_message(
                            "Nessun Power valido trovato."
                        )

                    # ------------------------------------------------
                    # SAVE
                    # ------------------------------------------------

                    self.save_results(
                        tested,
                        total,
                        best,
                        started_at,
                        stopped,
                        all_pruning_stats,
                        pruning_config,
                    )

                    self.log_message("")
                    self.log_message(
                        "Risultati salvati in:"
                    )

                    self.log_message(
                        str(OUTPUT_FILE)
                    )

                    self.log_message("")
                    self.log_message(
                        "Ashal rimane aperto "
                        "sulla miglior configurazione."
                    )

                    self.log_message(
                        "Puoi chiuderlo con "
                        "'CHIUDI ASHAL'."
                    )

                    while not (
                        self.close_browser_event.is_set()
                    ):

                        try:

                            page.wait_for_timeout(
                                500
                            )

                        except Exception:

                            break

                finally:

                    try:
                        browser.close()
                    except Exception:
                        pass

                    self.browser = None
                    self.browser_running = False

        except Exception as error:

            self.log_message("")
            self.log_message(
                "ERRORE FATALE:"
            )

            self.log_message(
                str(error)
            )

            self.root.after(
                0,
                lambda:
                messagebox.showerror(
                    "Optimizer",
                    str(error),
                ),
            )

        finally:

            self.running = False
            self.browser_running = False

            self.root.after(
                0,
                self.optimizer_finished,
            )

    # ========================================================
    # SAVE
    # ========================================================

    def save_results(
        self,
        tested,
        total,
        best,
        started_at,
        stopped,
        pruning_stats=None,
        pruning_config=None,
    ):

        if pruning_config is None:

            # Fallback difensivo, non dovrebbe mai servire dato che
            # il worker passa sempre la config effettivamente usata
            # per la ricerca.
            pruning_config = PruningConfig()

        output = {
            "optimizer_version": "NEW",
            "pruning_enabled":
                pruning_config.enabled,

            "pruning_config":
                pruning_config.as_dict(),

            "tested_combinations":
                tested,

            "total_combinations":
                total,

            "completed_exhaustive_search": (
                not stopped
                and tested >= total
            ),

            "stopped_by_user":
                stopped,

            "elapsed_total_seconds":
                (
                    time.perf_counter()
                    - started_at
                ),

            "best": None,

            "pruning": (
                pruning_stats
                if pruning_stats
                is not None
                else {}
            ),
        }

        if best is not None:

            output["best"] = {
                "number":
                    best["number"],

                "power":
                    best["power"],

                "elapsed_seconds":
                    best["elapsed"],

                "sets":
                    list(best["sets"]),

                "combination":
                    serialize_combination(
                        best[
                            "combination"
                        ]
                    ),
            }

        try:

            OUTPUT_FILE.write_text(
                json.dumps(
                    output,
                    indent=4,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

        except Exception as error:

            self.log_message(
                "Errore salvataggio: "
                + str(error)
            )

    # ========================================================
    # FINISHED
    # ========================================================

    def optimizer_finished(self):

        self.running = False

        self.optimize_button.configure(
            text="OPTIMIZE"
        )

        self.reload_button.configure(
            state="normal"
        )

        if self.browser_running:

            self.close_browser_button.configure(
                state="normal"
            )

        self.status_var.set(
            "Ricerca terminata"
        )

    # ========================================================
    # CLOSE BROWSER
    # ========================================================

    def close_browser(self):

        self.close_browser_event.set()

        self.close_browser_button.configure(
            state="disabled"
        )

    # ========================================================
    # CLOSE APP
    # ========================================================

    def on_close(self):

        if self.running:

            answer = messagebox.askyesno(
                "Ricerca in corso",
                (
                    "La ricerca è ancora in corso.\n\n"
                    "Vuoi fermarla e chiudere?"
                ),
            )

            if not answer:
                return

            self.stop_event.set()

        self.close_browser_event.set()

        try:

            if self.browser is not None:
                self.browser.close()

        except Exception:
            pass

        self.root.destroy()


# ============================================================
# MAIN
# ============================================================

def main():

    root = tk.Tk()

    app = OptimizerGUI(
        root
    )

    root.mainloop()


if __name__ == "__main__":

    main()