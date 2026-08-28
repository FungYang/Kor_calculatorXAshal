#!/usr/bin/env python3
from pathlib import Path
import sys
import json
import re
import time
from pathlib import Path
from itertools import combinations
from functools import lru_cache
import kor_config_window 
from kor_calculator_1to1 import CharacterInput, KorCalculator

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


# ================================================================
# PATH
# ================================================================



if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

JSON_FILE = BASE_DIR / "ashal_accessory_filtered.json"
OUTPUT_FILE = BASE_DIR / "ashal_tk_optimizer_new_results.json"


# ================================================================
# CONFIG
# ================================================================

HEADLESS = False
POWER_TIMEOUT = 5.0
SELECT_DELAY = 0.0
FINAL_SETTLE_DELAY = 0.0
POWER_STABLE_MS = 60
POWER_POLL_MS = 25
INITIAL_LOAD_EXTRA_WAIT_MS = 1500
SAVE_EVERY = 80

PRUNING_ENABLED = True
PRUNING_MIN_TRIALS = 20
PRUNING_RECHECK_EVERY = 20
PRUNING_MIN_PIECE_TRIALS = 6
PRUNING_AVG_RATIO = 0.995
PRUNING_BEST_RATIO = 0.99
PRUNING_MAX_REMOVED = 8
PRUNING_PROTECT_BEST = True
PRUNING_MIN_ACTIVE_NO_SET = 4
PRUNING_DEBUG = False


# ================================================================
# SELECT
# ================================================================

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


# ================================================================
# SET
# ================================================================
DEFAULT_SET_NAMES = []
def load_set_names_from_json():
    if not JSON_FILE.exists():
        return DEFAULT_SET_NAMES
    
    with JSON_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    
    set_names = data.get("set_names")
    if set_names:
        return sorted(set_names)
    
    # Fallback...
    return DEFAULT_SET_NAMES

SET_NAMES = load_set_names_from_json()

# ================================================================
# FUNZIONI UTILITY
# ================================================================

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
    for set_name in sorted(SET_NAMES, key=len, reverse=True):
        if set_name.lower() in text.lower():
            return set_name
    return None


def no_set_piece_name(text):
    text = normalize_text(text)
    text = re.sub(r"^\[NO SET\]\s*", "", text, flags=re.IGNORECASE)
    return normalize_text(text).casefold()


def parse_numbers(text):
    grouped = re.findall(r"\d{1,3}(?:[.,\s]\d{3})+", text)
    numbers = []
    for value in grouped:
        digits = re.sub(r"[^\d]", "", value)
        if digits:
            numbers.append(int(digits))
    if numbers:
        return numbers
    return [int(value) for value in re.findall(r"\b\d+\b", text)]


# ================================================================
# FUNZIONI DATI
# ================================================================

def load_json():
    if not JSON_FILE.exists():
        raise FileNotFoundError(
            f"\n\nJSON NON TROVATO\n\nPercorso cercato:\n{JSON_FILE}\n\n"
            "Metti 'ashal_accessory_filtered.json' nella stessa cartella."
        )
    with JSON_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_accessory_options(data):
    elements = data.get("elements", {})
    choices = {}
    for select_id in SELECT_IDS:
        if select_id not in elements:
            continue
        options = elements[select_id].get("options", [])
        valid = []
        for option in options:
            value = str(option.get("value", ""))
            text = normalize_text(option.get("text", ""))
            if not value:
                continue
            if value == "0" and len(options) > 1:
                continue
            item = dict(option)
            item["value"] = value
            item["text"] = text
            item["is_no_set"] = is_no_set_text(text)
            item["set_name"] = get_set_name(text)
            valid.append(item)
        choices[select_id] = valid
    return choices


def build_indexes(choices):
    indexes = {}
    for select_id in SELECT_IDS:
        indexes[select_id] = {"NO SET": []}
        for set_name in SET_NAMES:
            indexes[select_id][set_name] = []
        for option in choices.get(select_id, []):
            if option["is_no_set"]:
                indexes[select_id]["NO SET"].append(option)
            elif option["set_name"] in SET_NAMES:
                indexes[select_id][option["set_name"]].append(option)
    return indexes


def build_no_set_catalog(choices):
    catalog = {}
    for select_id in SELECT_IDS:
        for option in choices.get(select_id, []):
            if not option["is_no_set"]:
                continue
            key = no_set_piece_name(option["text"])
            if key not in catalog:
                clean_name = re.sub(r"^\[NO SET\]\s*", "", option["text"], flags=re.IGNORECASE)
                catalog[key] = {"key": key, "text": clean_name, "slots": []}
            catalog[key]["slots"].append(select_id)
    return dict(sorted(catalog.items(), key=lambda item: item[1]["text"].casefold()))


# ================================================================
# COMBINAZIONI
# ================================================================

def count_for_set_triple(indexes, choices, chosen_sets, enabled_no_set):
    categories = list(chosen_sets) + ["NO SET"]
    candidates = {}
    for select_id in SELECT_IDS:
        candidates[select_id] = {}
        for set_name in chosen_sets:
            candidates[select_id][set_name] = list(indexes[select_id][set_name])
        candidates[select_id]["NO SET"] = [
            option for option in indexes[select_id]["NO SET"]
            if no_set_piece_name(option["text"]) in enabled_no_set
        ]

    @lru_cache(None)
    def dp(position, counts):
        if position == len(SELECT_IDS):
            return 1 if all(count == 3 for count in counts) else 0
        select_id = SELECT_IDS[position]
        total = 0
        for category_index, category in enumerate(categories):
            if counts[category_index] >= 3:
                continue
            options = candidates[select_id][category]
            if not options:
                continue
            new_counts = list(counts)
            new_counts[category_index] += 1
            possible = True
            for check_index, check_category in enumerate(categories):
                missing = 3 - new_counts[check_index]
                if missing <= 0:
                    continue
                available_slots = 0
                for future_sid in SELECT_IDS[position + 1:]:
                    if candidates[future_sid][check_category]:
                        available_slots += 1
                        if available_slots >= missing:
                            break
                if available_slots < missing:
                    possible = False
                    break
            if not possible:
                continue
            total += len(options) * dp(position + 1, tuple(new_counts))
        return total

    return dp(0, (0, 0, 0, 0))


def generate_combinations(indexes, chosen_sets, enabled_no_set, active_no_set=None):
    categories = list(chosen_sets) + ["NO SET"]
    if active_no_set is None:
        active_no_set = set(enabled_no_set)
    else:
        active_no_set = set(enabled_no_set) & set(active_no_set)
    candidates = {}
    for select_id in SELECT_IDS:
        candidates[select_id] = {}
        for set_name in chosen_sets:
            candidates[select_id][set_name] = indexes[select_id][set_name]
        candidates[select_id]["NO SET"] = [
            option for option in indexes[select_id]["NO SET"]
            if no_set_piece_name(option["text"]) in active_no_set
        ]
    targets = {category: 3 for category in categories}
    counts = {category: 0 for category in categories}
    combination = {}

    def state_possible(position):
        remaining = SELECT_IDS[position + 1:]
        for category in categories:
            missing = 3 - counts[category]
            if missing <= 0:
                continue
            available = 0
            for select_id in remaining:
                if candidates[select_id][category]:
                    available += 1
                    if available >= missing:
                        break
            if available < missing:
                return False
        return True

    def dfs(position):
        if position == len(SELECT_IDS):
            if all(counts[c] == 3 for c in categories):
                yield combination.copy()
            return
        select_id = SELECT_IDS[position]
        for category in categories:
            if counts[category] >= targets[category]:
                continue
            options = candidates[select_id][category]
            if not options:
                continue
            counts[category] += 1
            for option in options:
                combination[select_id] = option
                if state_possible(position):
                    yield from dfs(position + 1)
            counts[category] -= 1
            combination.pop(select_id, None)

    yield from dfs(0)


# ================================================================
# NO SET PRUNER
# ================================================================

class NoSetPruner:
    def __init__(self, all_no_set_keys):
        self.all_keys = set(all_no_set_keys)
        self.reset()

    def reset(self):
        self.stats = {
            key: {"trials": 0, "sum_power": 0.0, "best_power": None, "last_power": None}
            for key in self.all_keys
        }
        self.active_keys = set(self.all_keys)
        self.removed_keys = set()
        self.protected_keys = set()
        self.total_trials = 0
        self.global_sum = 0.0
        self.global_trials = 0
        self.global_best = None
        self.removal_events = []

    def reset_for_triple(self):
        self.reset()

    def record(self, combination, power):
        if power is None:
            return
        self.total_trials += 1
        self.global_trials += 1
        self.global_sum += power
        if self.global_best is None or power > self.global_best:
            self.global_best = power
        used_keys = set()
        for option in combination.values():
            if not option.get("is_no_set", False):
                continue
            used_keys.add(no_set_piece_name(option["text"]))
        for key in used_keys:
            if key not in self.stats:
                self.stats[key] = {"trials": 0, "sum_power": 0.0, "best_power": None, "last_power": None}
            stat = self.stats[key]
            stat["trials"] += 1
            stat["sum_power"] += power
            stat["last_power"] = power
            if stat["best_power"] is None or power > stat["best_power"]:
                stat["best_power"] = power

    def protect_combination(self, combination):
        if not PRUNING_PROTECT_BEST:
            return
        for option in combination.values():
            if not option.get("is_no_set", False):
                continue
            key = no_set_piece_name(option["text"])
            self.protected_keys.add(key)
            self.active_keys.add(key)
            self.removed_keys.discard(key)

    def should_recheck(self):
        if not PRUNING_ENABLED:
            return False
        if self.total_trials < PRUNING_MIN_TRIALS:
            return False
        return self.total_trials % PRUNING_RECHECK_EVERY == 0

    def prune(self):
        if not PRUNING_ENABLED:
            return []
        if self.global_trials < PRUNING_MIN_TRIALS or self.global_trials <= 0:
            return []
        global_average = self.global_sum / self.global_trials
        if global_average <= 0:
            return []
        candidates = []
        for key, stat in self.stats.items():
            if key in self.protected_keys or key not in self.active_keys:
                continue
            if stat["trials"] < PRUNING_MIN_PIECE_TRIALS:
                continue
            average = stat["sum_power"] / stat["trials"]
            best = stat["best_power"]
            if best is None:
                continue
            avg_ratio = average / global_average
            best_ratio = best / self.global_best if self.global_best else 1.0
            if avg_ratio <= PRUNING_AVG_RATIO and best_ratio <= PRUNING_BEST_RATIO:
                candidates.append((avg_ratio, best_ratio, key))
        if not candidates:
            return []
        candidates.sort(key=lambda item: (item[0], item[1]))
        max_removals = max(0, len(self.active_keys) - PRUNING_MIN_ACTIVE_NO_SET)
        amount = min(PRUNING_MAX_REMOVED, max_removals, len(candidates))
        removed = []
        for avg_ratio, best_ratio, key in candidates[:amount]:
            self.active_keys.discard(key)
            self.removed_keys.add(key)
            event = {
                "key": key,
                "average_ratio": avg_ratio,
                "best_ratio": best_ratio,
                "trials": self.stats[key]["trials"],
                "average_power": self.stats[key]["sum_power"] / self.stats[key]["trials"],
                "best_power": self.stats[key]["best_power"],
            }
            self.removal_events.append(event)
            removed.append(event)
        return removed

    def get_stats(self):
        result = {}
        for key, stat in self.stats.items():
            result[key] = {
                "trials": stat["trials"],
                "average_power": stat["sum_power"] / stat["trials"] if stat["trials"] else None,
                "best_power": stat["best_power"],
                "last_power": stat["last_power"],
                "active": key in self.active_keys,
                "protected": key in self.protected_keys,
                "removed": key in self.removed_keys,
            }
        return result


# ================================================================
# POWER / PLAYWRIGHT
# ================================================================

_WAIT_POWER_JS = """
async ({oldPower, timeoutMs, stableMs, pollMs}) => {
    function parseNumbers(text) {
        const grouped = text.match(/\\d{1,3}(?:[.,\\s]\\d{3})+/g);
        if (grouped) {
            return grouped.map(v => parseInt(v.replace(/[^\\d]/g, ''), 10)).filter(n => !Number.isNaN(n));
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
            const isNew = (oldPower === null || oldPower === undefined) ? true : value !== oldPower;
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

_APPLY_AND_WAIT_JS = """
async ({updates, oldPower, timeoutMs, stableMs, pollMs}) => {
    const failures = [];
    for (const [id, value] of Object.entries(updates)) {
        const el = document.getElementById(id);
        if (!el) {
            failures.push({ id, value, reason: 'elemento non trovato' });
            continue;
        }
        const option = Array.from(el.options).find(o => String(o.value) === String(value));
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
            failures.push({ id, value, reason: `valore non applicato, attuale: ${el.value}` });
        }
    }
    if (failures.length) {
        return { power: null, failures };
    }
    function parseNumbers(text) {
        const grouped = text.match(/\\d{1,3}(?:[.,\\s]\\d{3})+/g);
        if (grouped) {
            return grouped.map(v => parseInt(v.replace(/[^\\d]/g, ''), 10)).filter(n => !Number.isNaN(n));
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
            const isNew = (oldPower === null || oldPower === undefined) ? true : value !== oldPower;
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


# ================================================================
# FUNZIONI BROWSER
# ================================================================

def read_current_selects(page):
    return page.evaluate(_READ_SELECTS_JS, SELECT_IDS)


def verify_combination_applied(page, combination):
    current = read_current_selects(page)
    mismatches = []
    for select_id in SELECT_IDS:
        expected = combination[select_id]["value"]
        actual = current.get(select_id)
        if str(actual) != str(expected):
            mismatches.append({"select_id": select_id, "expected": expected, "actual": actual})
    return mismatches


def read_stable_power(page, stable_ms=300):
    return page.evaluate(_WAIT_POWER_JS, {
        "oldPower": None,
        "timeoutMs": POWER_TIMEOUT * 1000,
        "stableMs": stable_ms,
        "pollMs": POWER_POLL_MS,
    })


def apply_combination(page, combination, previous_combination=None, previous_power=None, stable_ms=None, read_stats=True):
    """
    Applica una combinazione e restituisce (power, stats, changed)
    """
    updates = {}
    for select_id in SELECT_IDS:
        new_value = combination[select_id]["value"]
        old_value = previous_combination[select_id]["value"] if previous_combination else None
        if old_value != new_value:
            updates[select_id] = new_value

    if FINAL_SETTLE_DELAY:
        page.wait_for_timeout(int(FINAL_SETTLE_DELAY * 1000))

    if updates:
        result = page.evaluate(_APPLY_AND_WAIT_JS, {
            "updates": updates,
            "oldPower": previous_power,
            "timeoutMs": POWER_TIMEOUT * 1000,
            "stableMs": stable_ms if stable_ms is not None else POWER_STABLE_MS,
            "pollMs": POWER_POLL_MS,
        })
        failures = result.get("failures") or []
        if failures:
            details = "; ".join(f"{item['id']}={item['value']} ({item['reason']})" for item in failures)
            raise RuntimeError(f"Impostazione select fallita per {len(failures)} campo/i: {details}")
        power = result.get("power")
    else:
        power = read_stable_power(page, stable_ms=stable_ms if stable_ms is not None else POWER_STABLE_MS)
    
    # ============================================================
    # IMPORTANTE: ATTESA EXTRA PER STABILIZZARE TUTTE LE STATS
    # ============================================================
    # Dopo che il Total Power si è stabilizzato, aspettiamo ancora
    # un po' per essere sicuri che TUTTE le statistiche siano aggiornate.
    # Alcuni valori (come Attack Range) possono richiedere più tempo.
    # ============================================================
    if read_stats:
        # Attesa extra per stabilizzare tutte le statistiche
        page.wait_for_timeout(100)  # 100ms extra
        
        # Leggi TUTTE le statistiche
        stats = read_all_stats(page)
        
        # Verifica che le stats principali non siano None
        # Se sono None, aspetta ancora un po' e riprova
        retry_count = 0
        while retry_count < 3:
            critical_stats = ["crit_chance", "maximize", "adapt", "boss_dmg"]
            all_valid = True
            for key in critical_stats:
                if stats.get(key) is None or stats.get(key) == "":
                    all_valid = False
                    break
            
            if all_valid:
                break
                
            # Aspetta e riprova
            page.wait_for_timeout(300)
            stats = read_all_stats(page)
            retry_count += 1
    else:
        stats = None
    
    return power, stats, len(updates)


# ================================================================
# PATCH per common.py — sostituisci il blocco
# "KOR CALCULATOR INTEGRATION" con quanto segue.
# ================================================================

# Configurazione KOR completa. Viene sovrascritta a runtime da
# kor_config_window.py (che fa KOR_CONFIG.clear() + .update(...)),
# ma qui teniamo dei default sensati nel caso il json non esista
# ancora o manchi qualche chiave.
KOR_CONFIG = {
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


def load_kor_config_from_file():
    """
    Carica kor_config.json (se esiste) e aggiorna KOR_CONFIG IN PLACE.
    Da chiamare all'avvio dell'optimizer, cosi' la config scritta
    dal calcolatore standalone / dalla finestra di config viene
    ripresa subito senza dover editare common.py a mano.
    """
    config_file = BASE_DIR / "kor_config.json"
    if not config_file.exists():
        return
    try:
        with config_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        loaded = data.get("kor_config", data)
        KOR_CONFIG.update(loaded)
    except Exception as e:
        print(f"ATTENZIONE: impossibile caricare kor_config.json: {e}")


# Carica subito la config da file all'import del modulo, se presente.
load_kor_config_from_file()


# JavaScript per leggere TUTTE le statistiche in una volta
_READ_ALL_STATS_JS = """
() => {
    const ids = {
        "adapt": "accs_total_adapt",
        "polarize": "accs_total_aadmg",
        "dmg50": "accs_total_dmg50",
        "dmg50plus": "accs_total_dmg50+",
        "dmg100": "accs_total_dmg100",
        "continuous_dmg": "accs_total_acdmg",
        "boss_dmg": "accs_total_bossdmg",
        "crit_chance": "accs_total_norm_crit",
        "maximize": "accs_total_norm_maxi",
        "all_skill_dmg": "accs_total_norm_alldmg",
        "strength_dmg": "accs_total_norm_strength",
        "bravery_dmg": "accs_total_norm_brave",
        "crit_dmg": "accs_total_norm_critdmg",
        "strength_cdr": "accs_total_norm_strengthcdr",
        "bravery_cdr": "accs_total_norm_bravecdr",
        "action_speed": "accs_total_norm_as",
        "total_power": "skilldmg_breakdown_total3",
        "matk_min": "accs_total_norm_matk_min_maxi",
        "patk_min": "accs_total_norm_patk_min_maxi",
        "matk_max": "accs_total_norm_matk_max_maxi",
        "patk_max": "accs_total_norm_patk_max_maxi",
    };

    const result = {};
    for (const [key, id] of Object.entries(ids)) {
        const el = document.getElementById(id);
        result[key] = el ? el.textContent.trim() : null;
    }

    return result;
}
"""


def read_all_stats(page):
    """Legge TUTTE le statistiche da Ashal in una sola chiamata JavaScript."""
    return page.evaluate(_READ_ALL_STATS_JS)


def parse_kor_number(value):
    """Converte valori Ashal in float per KOR Calculator."""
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
    except Exception:
        return None


def get_selected_class(page):
    """Legge da Ashal la classe attualmente selezionata."""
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


def build_kor_character_input(stats, class_name):
    """Costruisce CharacterInput per KorCalculator, usando TUTTI i campi di KOR_CONFIG."""

    # --- Dati Ashal (attack range) ---
    matk_min = parse_kor_number(stats.get("matk_min"))
    patk_min = parse_kor_number(stats.get("patk_min"))
    matk_max = parse_kor_number(stats.get("matk_max"))
    patk_max = parse_kor_number(stats.get("patk_max"))

    min_attack = max(matk_min, patk_min) if (matk_min is not None and patk_min is not None) else None
    max_attack = max(matk_max, patk_max) if (matk_max is not None and patk_max is not None) else None

    def safe_parse(key, default=0.0):
        val = parse_kor_number(stats.get(key, "0"))
        return (val / 100.0) if val is not None else default

    config = KOR_CONFIG

    return CharacterInput(
        # --- Da Ashal ---
        classe=class_name,
        attacco_magico=min_attack,
        attacco_magico_con_maximize=max_attack,
        probabilita_critico=safe_parse("crit_chance"),
        danno_critico=safe_parse("crit_dmg"),
        maximize=safe_parse("maximize"),
        polarize=safe_parse("polarize"),
        danno_boss=safe_parse("boss_dmg"),
        adattamento=safe_parse("adapt"),
        danno_sopra_50pct_hp=safe_parse("dmg50plus"),
        danno_sotto_50pct_hp=safe_parse("dmg50"),
        danno_sotto_100pct_hp=safe_parse("dmg100"),
        danno_continuo_3s=safe_parse("continuous_dmg"),
        danno_abilita_forza=safe_parse("strength_dmg"),
        danno_abilita_coraggio=safe_parse("bravery_dmg"),
        riduzione_ricarica_abilita_forza=safe_parse("strength_cdr"),
        riduzione_ricarica_abilita_coraggio=safe_parse("bravery_cdr"),
        aumento_danno_tutte_abilita=safe_parse("all_skill_dmg"),

        # --- Dalla config KOR (ora COMPLETA, non piu' solo 7 campi) ---
        reset_chance=config.get("reset_chance", 0.0) / 100,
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
        guanti_livello_potenziamento=config.get("guanti_livello_potenziamento", 0),
        set_effect=config.get("set_effect", "N/A"),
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
        furniture_buff=config.get("furniture_buff", "N/A"),
        elixir_buff=config.get("elixir_buff", "N/A"),
        event_buff=config.get("event_buff", "N/A"),
        support_buff=config.get("support_buff", "N/A"),
        potion_buff=config.get("potion_buff", "N/A"),
        mark=config.get("mark", "N/A"),
        accessorio_viso_basso=config.get("accessorio_viso_basso", "N/A"),
        anello=config.get("anello", "N/A"),
    )


def calculate_kor_power(stats, class_name):
    """Calcola Total Power KOR."""
    from elaborate import KorCalculator

    try:
        character = build_kor_character_input(stats, class_name)
        # FIX: KorCalculator.calculate e' un metodo d'istanza, non di classe.
        return KorCalculator().calculate(character)
    except Exception as e:
        print(f"ERRORE calcolo KOR: {e}")
        return None


# ================================================================
# SERIALIZZAZIONE
# ================================================================

def serialize_combination(combination):
    return {
        select_id: {
            "value": option["value"],
            "text": option["text"],
            "is_no_set": option["is_no_set"],
            "set_name": option["set_name"],
        }
        for select_id, option in combination.items()
    }


# ================================================================
# OPTIMIZER
# ================================================================

class Optimizer:
    def __init__(self):
        self.choices = {}
        self.indexes = {}
        self.no_set_catalog = {}

    def load_data(self):
        data = load_json()
        self.choices = load_accessory_options(data)
        self.indexes = build_indexes(self.choices)
        self.no_set_catalog = build_no_set_catalog(self.choices)
        return self.choices, self.indexes, self.no_set_catalog