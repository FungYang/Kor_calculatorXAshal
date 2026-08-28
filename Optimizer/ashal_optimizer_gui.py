#!/usr/bin/env python3

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from itertools import combinations

# ================================================================
# IMPORTA TUTTO DAL MAIN
# ================================================================

from common import *
from kor_config_window import KorConfigWindow


class OptimizerGUI:

    def __init__(
        self,
        root,
        optimizer,
        select_ids,
        set_names,
    ):

        self.root = root

        self.optimizer = optimizer

        self.select_ids = list(select_ids)
        self.set_names = list(set_names)

        # I dati verranno caricati dall'optimizer
        self.choices = optimizer.choices
        self.indexes = optimizer.indexes
        self.no_set_catalog = optimizer.no_set_catalog

        self.set_vars = {}
        self.no_set_vars = {}

        self.stop_event = threading.Event()
        self.close_browser_event = threading.Event()

        self.running = False
        self.browser_running = False
        self.browser = None

        # Riferimento alla finestra di configurazione KOR (se aperta)
        self._kor_config_window = None

        self.url_var = tk.StringVar()

        self.status_var = tk.StringVar(
            value="Caricamento JSON..."
        )

        self.count_var = tk.StringVar(
            value="Combinazioni: —"
        )

        self.build_ui()
        self.load_data_from_optimizer()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close,
        )

    # ================================================================
    # BUILD UI
    # ================================================================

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

        self.config_kor_button = ttk.Button(
            top,
            text="⚙️ Configura KOR",
            command=self.open_kor_config,
        )

        self.config_kor_button.pack(
            side="right",
            padx=(0, 8),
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
            command=self.load_data_from_optimizer,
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

    # ================================================================
    # KOR CONFIG WINDOW
    # ================================================================

    def open_kor_config(self):
        """
        Apre la finestra di configurazione KOR (Toplevel).

        La finestra riceve direttamente il dict KOR_CONFIG importato da
        common.py (tramite `from common import *`) e lo aggiorna IN PLACE
        ad ogni modifica (clear + update, mai riassegnazione), cosi'
        l'optimizer_worker vede subito i nuovi valori ad ogni chiamata
        di calculate_kor_power(), senza bisogno di riavviare nulla.
        """

        if self._kor_config_window is not None:
            try:
                self._kor_config_window.lift()
                self._kor_config_window.focus_force()
                return
            except tk.TclError:
                self._kor_config_window = None

        self._kor_config_window = KorConfigWindow(
            self.root,
            shared_config=KOR_CONFIG,
            on_change=lambda: self.log_message("⚙️ Config KOR aggiornata."),
        )

        # Quando la finestra viene chiusa, dimentica il riferimento
        # cosi' un click successivo ne apre una nuova invece di fallire.
        self._kor_config_window.protocol(
            "WM_DELETE_WINDOW",
            self._on_kor_config_closed,
        )

    def _on_kor_config_closed(self):
        if self._kor_config_window is not None:
            self._kor_config_window.destroy()
        self._kor_config_window = None

    # ================================================================
    # LOG
    # ================================================================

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

    # ================================================================
    # DATA LOAD
    # ================================================================

    def load_data_from_optimizer(self):
        """Carica i dati dall'optimizer."""
        try:
            if not self.choices:
                self.optimizer.load_data()
                self.choices = self.optimizer.choices
                self.indexes = self.optimizer.indexes
                self.no_set_catalog = self.optimizer.no_set_catalog

            self._populate_ui_from_data()
            self.update_count()

        except Exception as error:
            self.status_var.set("Errore caricamento JSON")
            self.log_message("ERRORE JSON:")
            self.log_message(str(error))
            messagebox.showerror("Errore caricamento JSON", str(error))

    def _populate_ui_from_data(self):
        """Popola l'UI con i dati caricati."""
        for widget in self.set_inner.winfo_children():
            widget.destroy()
        self.set_vars.clear()

        for set_name in self.set_names:
            count = sum(
                len(self.indexes[select_id][set_name])
                for select_id in self.select_ids
            )

            default = count >= 3

            variable = tk.BooleanVar(value=default)
            self.set_vars[set_name] = variable

            checkbox = ttk.Checkbutton(
                self.set_inner,
                text=f"{set_name} ({count} pezzi)",
                variable=variable,
                command=lambda s=set_name: self.on_set_toggle(s),
            )
            checkbox.pack(anchor="w", pady=3)

        for widget in self.no_inner.winfo_children():
            widget.destroy()
        self.no_set_vars.clear()

        for key, info in self.no_set_catalog.items():
            variable = tk.BooleanVar(value=True)
            self.no_set_vars[key] = variable

            checkbox = ttk.Checkbutton(
                self.no_inner,
                text=f"{info['text']} ({len(info['slots'])} slot)",
                variable=variable,
                command=self.update_count,
            )
            checkbox.pack(anchor="w", pady=1)

        total_options = sum(len(options) for options in self.choices.values())

        self.status_var.set(
            f"JSON caricato: {len(self.choices)}/{len(self.select_ids)} select | "
            f"{total_options} opzioni"
        )

        self.log_message("=" * 70)
        self.log_message("JSON CARICATO")
        self.log_message(str(JSON_FILE))
        self.log_message(f"Select trovate: {len(self.choices)}/{len(self.select_ids)}")
        self.log_message(f"Opzioni totali: {total_options}")
        self.log_message(f"NO SET distinti: {len(self.no_set_catalog)}")

    # ================================================================
    # FILTERS
    # ================================================================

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

    # ================================================================
    # COUNT
    # ================================================================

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

    # ================================================================
    # START
    # ================================================================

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

        pruning_text = (
            "ATTIVO"
            if PRUNING_ENABLED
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
            ),
            daemon=True,
        )

        thread.start()

    # ================================================================
    # WORKER - PARTE 1: INIZIALIZZAZIONE E SETUP
    # ================================================================

    def optimizer_worker(
        self,
        url,
        selected_sets,
        enabled_no_set,
        total,
    ):

        tested = 0

        # DUE BEST TRACKER SEPARATI
        best_ashal = None   # Migliore per Total Power Ashal
        best_kor = None     # Migliore per Total Power KOR

        initial_power = None
        class_name = None

        previous_combination = None
        previous_power = None

        started_at = time.perf_counter()

        all_pruning_stats = {}

        try:

            self.log_message("")
            self.log_message("=" * 80)
            self.log_message("RICERCA NEW INIZIATA (con KOR)")
            self.log_message(f"Combinazioni teoriche: {total:,}")
            self.log_message("PRUNING NO SET: " + ("ATTIVO" if PRUNING_ENABLED else "DISATTIVATO"))
            self.log_message(f"Min prove iniziali: {PRUNING_MIN_TRIALS}")
            self.log_message(f"Min prove per pezzo: {PRUNING_MIN_PIECE_TRIALS}")
            self.log_message(f"Average ratio: {PRUNING_AVG_RATIO}")
            self.log_message(f"Best ratio: {PRUNING_BEST_RATIO}")
            self.log_message("=" * 80)

            with sync_playwright() as p:

                browser = p.chromium.launch(headless=HEADLESS)
                self.browser = browser
                self.browser_running = True

                self.root.after(0, lambda: self.close_browser_button.configure(state="normal"))

                # TAB PRINCIPALE PER LA RICERCA
                page = browser.new_page(viewport={"width": 1600, "height": 1000})

                try:

                    self.log_message("Apro Ashal...")
                    page.goto(url, wait_until="domcontentloaded", timeout=120000)
                    self.log_message("Ashal caricato.")
                    page.wait_for_timeout(INITIAL_LOAD_EXTRA_WAIT_MS)

                    # Verifica select
                    missing = []
                    for select_id in SELECT_IDS:
                        if page.locator(f"#{select_id}").count() == 0:
                            missing.append(select_id)

                    if missing:
                        raise RuntimeError("Select mancanti nella pagina:\n" + "\n".join(missing))

                    self.log_message("Tutti i 12 select sono presenti.")

                    # LEGGI CLASSE PER KOR
                    try:
                        class_name = get_selected_class(page)
                        self.log_message(f"Classe rilevata: {class_name}")
                    except Exception as e:
                        self.log_message(f"ATTENZIONE: Impossibile rilevare classe: {e}")
                        class_name = None

                    # POWER INIZIALE
                    previous_power = read_stable_power(page, stable_ms=500)
                    initial_power = previous_power

                    if initial_power is not None:
                        self.log_message(f"Power iniziale: {initial_power:,}")
                    else:
                        self.log_message("Power iniziale: non rilevato")

                    # ============================================================
                    # LOOP TRIPLE
                    # ============================================================

                    for chosen_sets in combinations(selected_sets, 3):

                        if self.stop_event.is_set():
                            break

                        triple_count = count_for_set_triple(
                            self.indexes,
                            self.choices,
                            chosen_sets,
                            enabled_no_set,
                        )

                        if triple_count <= 0:
                            continue

                        pruner = NoSetPruner(enabled_no_set)
                        pruner.reset_for_triple()

                        self.log_message("")
                        self.log_message("TRIPLA:")
                        self.log_message(" + ".join(chosen_sets))
                        self.log_message(f"Combinazioni teoriche: {triple_count:,}")

                        if PRUNING_ENABLED:
                            self.log_message("Pruning NO SET inizialmente disattivo durante la fase esplorativa.")

                        generator = generate_combinations(
                            self.indexes,
                            chosen_sets,
                            enabled_no_set,
                        )

                        seen_signatures = set()

                        while True:

                            restarted_generator = False

                            for combination in generator:

                                if self.stop_event.is_set():
                                    self.log_message("STOP ricevuto.")
                                    break

                                signature = tuple(
                                    (sid, combination[sid]["value"])
                                    for sid in SELECT_IDS
                                )

                                if signature in seen_signatures:
                                    continue

                                seen_signatures.add(signature)
                                tested += 1
                                combination_start = time.perf_counter()

                                # ============================================================
                                # APPLICA COMBINAZIONE E LEGGI STATS
                                # ============================================================

                                try:
                                    power, stats, changed = apply_combination(
                                        page,
                                        combination,
                                        previous_combination,
                                        previous_power,
                                        read_stats=True,
                                    )
                                except Exception as error:
                                    self.log_message(f"[ERRORE #{tested:,}] {error}")
                                    continue

                                elapsed = time.perf_counter() - combination_start

                                # ============================================================
                                # CALCOLA TOTAL POWER KOR
                                # ============================================================

                                power_kor = None
                                if stats and class_name:
                                    try:
                                        power_kor = calculate_kor_power(stats, class_name)
                                    except Exception:
                                        pass

                                # ============================================================
                                # BEST ASHAL
                                # ============================================================

                                new_best_ashal = (
                                    power is not None and
                                    (best_ashal is None or power > best_ashal["power"])
                                )

                                if new_best_ashal:
                                    best_ashal = {
                                        "number": tested,
                                        "power": power,
                                        "power_kor": power_kor,
                                        "elapsed": elapsed,
                                        "sets": chosen_sets,
                                        "combination": combination.copy(),
                                        "stats": stats,
                                    }

                                    self.log_message("")
                                    self.log_message("******** NUOVO BEST ASHAL ********")
                                    self.log_message(f"#{tested:,}")
                                    self.log_message(f"Power: {power:,}")
                                    self.log_message("Set: " + " + ".join(chosen_sets))
                                    if power_kor is not None:
                                        self.log_message(f"KOR associato: {power_kor:,.6f}")
                                    self.log_message("******************************")

                                # ============================================================
                                # BEST KOR
                                # ============================================================

                                new_best_kor = (
                                    power_kor is not None and
                                    (best_kor is None or power_kor > best_kor["power_kor"])
                                )

                                if new_best_kor:
                                    best_kor = {
                                        "number": tested,
                                        "power": power,
                                        "power_kor": power_kor,
                                        "elapsed": elapsed,
                                        "sets": chosen_sets,
                                        "combination": combination.copy(),
                                        "stats": stats,
                                    }

                                    self.log_message("")
                                    self.log_message("******** NUOVO BEST KOR ********")
                                    self.log_message(f"#{tested:,}")
                                    self.log_message(f"Power KOR: {power_kor:,.6f}")
                                    self.log_message("Set: " + " + ".join(chosen_sets))
                                    if power is not None:
                                        self.log_message(f"Ashal associato: {power:,}")
                                    self.log_message("******************************")

                                # ============================================================
                                # PRUNING (basato su Ashal)
                                # ============================================================

                                pruner.record(combination, power)

                                if new_best_ashal:
                                    pruner.protect_combination(combination)

                                previous_combination = combination.copy()

                                if power is not None:
                                    previous_power = power

                                if pruner.should_recheck():
                                    removed = pruner.prune()

                                    if removed:
                                        self.log_message("")
                                        self.log_message(">>> PRUNING NO SET <<<")

                                        for event in removed:
                                            key = event["key"]
                                            text = self.no_set_catalog.get(key, {}).get("text", key)

                                            self.log_message(f"SCARTATO: {text}")
                                            self.log_message(f"  prove: {event['trials']}")
                                            self.log_message(f"  media ratio: {event['average_ratio']:.3f}")
                                            self.log_message(f"  best ratio: {event['best_ratio']:.3f}")

                                        self.log_message(f"NO SET attivi: {len(pruner.active_keys)}")

                                        generator = generate_combinations(
                                            self.indexes,
                                            chosen_sets,
                                            enabled_no_set,
                                            pruner.active_keys,
                                        )

                                        restarted_generator = True
                                        break

                                # ============================================================
                                # GUI UPDATE E SAVE PERIODICO
                                # ============================================================

                                self.root.after(0, lambda v=tested: self.progress.configure(value=v))

                                if tested % SAVE_EVERY == 0:
                                    all_pruning_stats["+".join(chosen_sets)] = {
                                        "active_no_set": sorted(pruner.active_keys),
                                        "removed_no_set": sorted(pruner.removed_keys),
                                        "protected_no_set": sorted(pruner.protected_keys),
                                        "stats": pruner.get_stats(),
                                        "removal_events": pruner.removal_events,
                                    }

                                    self.save_results(
                                        tested,
                                        total,
                                        best_ashal,
                                        best_kor,
                                        started_at,
                                        self.stop_event.is_set(),
                                        all_pruning_stats,
                                    )

                            if self.stop_event.is_set():
                                break

                            if not restarted_generator:
                                break

                        # SALVA STATS TRIPLA
                        all_pruning_stats["+".join(chosen_sets)] = {
                            "active_no_set": sorted(pruner.active_keys),
                            "removed_no_set": sorted(pruner.removed_keys),
                            "protected_no_set": sorted(pruner.protected_keys),
                            "stats": pruner.get_stats(),
                            "removal_events": pruner.removal_events,
                        }

                        if pruner.removed_keys:
                            self.log_message("")
                            self.log_message("RIEPILOGO PRUNING TRIPLA:")
                            self.log_message(" + ".join(chosen_sets))
                            self.log_message(f"Pezzi rimossi: {len(pruner.removed_keys)}")

                            for key in sorted(pruner.removed_keys):
                                text = self.no_set_catalog.get(key, {}).get("text", key)
                                self.log_message(f"  - {text}")

                        if self.stop_event.is_set():
                            break

                    # ============================================================
                    # FINE RICERCA - STATISTICHE
                    # ============================================================

                    stopped = self.stop_event.is_set()
                    elapsed_total = time.perf_counter() - started_at

                    self.log_message("")
                    self.log_message("=" * 80)
                    self.log_message("RICERCA COMPLETATA" if not stopped else "RICERCA INTERROTTA")
                    self.log_message("=" * 80)

                    self.log_message(f"PROVE REALI ESEGUITE: {tested:,}")
                    self.log_message(f"Combinazioni teoriche possibili: {total:,}")

                    if total:
                        self.log_message(f"Combinazioni non provate: {max(0, total - tested):,}")
                        self.log_message(f"Copertura teorica: {(tested / total * 100):.2f}%")
                        self.log_message(f"Riduzione teorica: {(100 * (1 - (tested / total))):.2f}%")

                    self.log_message(f"Tempo: {elapsed_total:.1f} s")

                    # ============================================================
                    # RIPRISTINO BEST ASHAL (Tab 1)
                    # ============================================================

                    if best_ashal is not None:

                        self.log_message("")
                        self.log_message("=" * 80)
                        self.log_message("TAB 1: RIPRISTINO BEST ASHAL")
                        self.log_message("=" * 80)

                        self.log_message(f"Power: {best_ashal['power']:,}")

                        if best_ashal.get("power_kor") is not None:
                            self.log_message(f"KOR associato: {best_ashal['power_kor']:,.6f}")

                        self.log_message("Set: " + " + ".join(best_ashal["sets"]))
                        self.log_message("Ripristino BEST ASHAL nel tab corrente...")

                        try:
                            restore_power, _, _ = apply_combination(
                                page,
                                best_ashal["combination"],
                                None,
                                None,
                                stable_ms=300,
                                read_stats=False,
                            )

                            mismatches = verify_combination_applied(page, best_ashal["combination"])

                            if mismatches:
                                self.log_message("ATTENZIONE: mismatch nei select:")
                                for item in mismatches:
                                    self.log_message(
                                        f"  - {item['select_id']}: "
                                        f"atteso={item['expected']} "
                                        f"attuale={item['actual']}"
                                    )
                            else:
                                self.log_message("Verifica OK: tutti i select corrispondono.")

                            if restore_power is not None:
                                self.log_message(f"BEST ASHAL ripristinato. Power: {restore_power:,}")
                                if restore_power != best_ashal["power"]:
                                    self.log_message(
                                        f"ATTENZIONE: Power diverso dal BEST registrato "
                                        f"({best_ashal['power']:,})"
                                    )
                            else:
                                self.log_message("BEST ASHAL applicato (Power non rilevato).")

                        except Exception as error:
                            self.log_message(f"ERRORE ripristino BEST ASHAL: {error}")

                    else:
                        self.log_message("Nessun BEST ASHAL trovato.")

                    # ============================================================
                    # APRI NUOVO TAB PER BEST KOR (Tab 2)
                    # ============================================================

                    if best_kor is not None:

                        self.log_message("")
                        self.log_message("=" * 80)
                        self.log_message("TAB 2: APERTURA BEST KOR")
                        self.log_message("=" * 80)

                        self.log_message(f"Power KOR: {best_kor['power_kor']:,.6f}")

                        if best_kor.get("power") is not None:
                            self.log_message(f"Ashal associato: {best_kor['power']:,}")

                        self.log_message("Set: " + " + ".join(best_kor["sets"]))
                        self.log_message("Apro nuovo tab per BEST KOR...")

                        try:
                            # Crea un nuovo tab nello stesso browser
                            kor_page = browser.new_page(viewport={"width": 1600, "height": 1000})

                            self.log_message("Caricamento Ashal nel nuovo tab...")
                            kor_page.goto(url, wait_until="domcontentloaded", timeout=120000)
                            kor_page.wait_for_timeout(INITIAL_LOAD_EXTRA_WAIT_MS)

                            self.log_message("Applico BEST KOR...")
                            kor_power, _, _ = apply_combination(
                                kor_page,
                                best_kor["combination"],
                                None,
                                None,
                                stable_ms=300,
                                read_stats=False,
                            )

                            mismatches = verify_combination_applied(kor_page, best_kor["combination"])

                            if mismatches:
                                self.log_message("ATTENZIONE: mismatch nei select:")
                                for item in mismatches:
                                    self.log_message(
                                        f"  - {item['select_id']}: "
                                        f"atteso={item['expected']} "
                                        f"attuale={item['actual']}"
                                    )
                            else:
                                self.log_message("Verifica OK: tutti i select corrispondono.")

                            if kor_power is not None:
                                self.log_message(f"BEST KOR applicato. Ashal Power: {kor_power:,}")
                            else:
                                self.log_message("BEST KOR applicato (Power non rilevato).")

                            self.log_message(f"Power KOR calcolato: {best_kor['power_kor']:,.6f}")

                            # Salva il riferimento al nuovo tab
                            self.kor_page = kor_page

                        except Exception as error:
                            self.log_message(f"ERRORE apertura BEST KOR: {error}")

                    else:
                        self.log_message("Nessun BEST KOR trovato.")

                    # ============================================================
                    # RIEPILOGO FINALE
                    # ============================================================

                    self.log_message("")
                    self.log_message("=" * 80)
                    self.log_message("RIEPILOGO FINALE")
                    self.log_message("=" * 80)

                    if best_ashal:
                        self.log_message(f"TAB 1 - BEST ASHAL: {best_ashal['power']:,}")
                        if best_ashal.get("power_kor") is not None:
                            self.log_message(f"         KOR associato: {best_ashal['power_kor']:,.6f}")

                    if best_kor:
                        self.log_message(f"TAB 2 - BEST KOR: {best_kor['power_kor']:,.6f}")
                        if best_kor.get("power") is not None:
                            self.log_message(f"         Ashal associato: {best_kor['power']:,}")

                    self.log_message("")
                    self.log_message("Ashal rimane aperto con due tab:")
                    self.log_message("  - Tab 1: BEST ASHAL")
                    self.log_message("  - Tab 2: BEST KOR")
                    self.log_message("")
                    self.log_message("Puoi chiuderlo con 'CHIUDI ASHAL'.")

                    # ============================================================
                    # SALVATAGGIO FINALE
                    # ============================================================

                    self.save_results(
                        tested,
                        total,
                        best_ashal,
                        best_kor,
                        started_at,
                        stopped,
                        all_pruning_stats,
                    )

                    self.log_message("")
                    self.log_message("Risultati salvati in:")
                    self.log_message(str(OUTPUT_FILE))

                    # ============================================================
                    # ATTESA CHIUSURA
                    # ============================================================

                    while not self.close_browser_event.is_set():
                        try:
                            page.wait_for_timeout(500)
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
            self.log_message("ERRORE FATALE:")
            self.log_message(str(error))

            self.root.after(0, lambda: messagebox.showerror("Optimizer", str(error)))

        finally:

            self.running = False
            self.browser_running = False

            self.root.after(0, self.optimizer_finished)

    # ================================================================
    # SAVE RESULTS
    # ================================================================

    def save_results(
        self,
        tested,
        total,
        best_ashal,
        best_kor,
        started_at,
        stopped,
        pruning_stats=None,
    ):

        output = {
            "optimizer_version": "NEW_WITH_KOR",
            "pruning_enabled": PRUNING_ENABLED,

            "pruning_config": {
                "min_trials": PRUNING_MIN_TRIALS,
                "recheck_every": PRUNING_RECHECK_EVERY,
                "min_piece_trials": PRUNING_MIN_PIECE_TRIALS,
                "avg_ratio": PRUNING_AVG_RATIO,
                "best_ratio": PRUNING_BEST_RATIO,
                "max_removed": PRUNING_MAX_REMOVED,
                "min_active_no_set": PRUNING_MIN_ACTIVE_NO_SET,
                "protect_best": PRUNING_PROTECT_BEST,
            },

            "tested_combinations": tested,
            "total_combinations": total,
            "completed_exhaustive_search": not stopped and tested >= total,
            "stopped_by_user": stopped,
            "elapsed_total_seconds": time.perf_counter() - started_at,

            "best_ashal": None,
            "best_kor": None,
            "kor_config": KOR_CONFIG,
            "pruning": pruning_stats or {},
        }

        if best_ashal is not None:
            output["best_ashal"] = {
                "number": best_ashal["number"],
                "power": best_ashal["power"],
                "power_kor": best_ashal.get("power_kor"),
                "elapsed_seconds": best_ashal["elapsed"],
                "sets": list(best_ashal["sets"]),
                "combination": serialize_combination(best_ashal["combination"]),
            }

        if best_kor is not None:
            output["best_kor"] = {
                "number": best_kor["number"],
                "power": best_kor.get("power"),
                "power_kor": best_kor["power_kor"],
                "elapsed_seconds": best_kor["elapsed"],
                "sets": list(best_kor["sets"]),
                "combination": serialize_combination(best_kor["combination"]),
            }

        try:
            OUTPUT_FILE.write_text(
                json.dumps(output, indent=4, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception as error:
            self.log_message("Errore salvataggio: " + str(error))

    # ================================================================
    # FINISHED
    # ================================================================

    def optimizer_finished(self):

        self.running = False

        self.optimize_button.configure(text="OPTIMIZE")
        self.reload_button.configure(state="normal")

        if self.browser_running:
            self.close_browser_button.configure(state="normal")

        self.status_var.set("Ricerca terminata")

    # ================================================================
    # CLOSE BROWSER
    # ================================================================

    def close_browser(self):

        self.close_browser_event.set()
        self.close_browser_button.configure(state="disabled")

    # ================================================================
    # CLOSE APP
    # ================================================================

    def on_close(self):

        if self.running:
            answer = messagebox.askyesno(
                "Ricerca in corso",
                "La ricerca è ancora in corso.\n\nVuoi fermarla e chiudere?"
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