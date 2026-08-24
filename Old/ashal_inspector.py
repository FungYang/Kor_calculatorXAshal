from pathlib import Path
from playwright.sync_api import sync_playwright
import json


# ============================================================
# CONFIG
# ============================================================

URL = """https://www.ashal.eu/calcs/equip?$41&slmaw2ww2ow2ow2ow2ow2iw2E1wU!3w102080gxk!jgwxx424448ggwx1224488ggww12I5j1g!2g0w10204x1E!i1i2y54agkwExh2y54a8kgExh2y55oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w01020401046as!i98igAx8yh4y94i8Ah8yh4y94i8AlwGj33gEg0w0wg0w2E!410204080g0w10204080g0w10204080g0wc0o0M1w3060c0o0M080w102x222AsSwa8v24k_69JYAgU!3ew!214!36Qw!2866!2_!3aEggcpw!212oCi2g20k4x0w08!317EM04080g0w107!2w108!2c08!bc!dc!4M!8c0801!9c!31!818Gz4zkh6j3xwg!41BAOO0Opcw!45E0E0J0Qc!5k&2wa58kaMEmxma0Im1FI0vE52M8fw910946iceB8uC0dG0rl0SO0zI0i!2zM0r022!2A08Q4hM27w45y8c4gs8wQg4M07gj_yHj0bc6&--------------------ciEkwyL&zmsEpaEcyw&0&&"""

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / "ashal_accessory_options.json"
)


# ============================================================
# INSTALL TRACKER
# ============================================================

def install_tracker(page):

    page.evaluate("""
    () => {

        // ====================================================
        // RESET
        // ====================================================

        window.__ashal_tracker = {};

        window.__ashal_open_select = null;

        window.__ashal_last_logged_select = null;


        // ====================================================
        // FUNZIONE PER OTTENERE IL NOME VISIBILE
        // ====================================================

        function getSelectLabel(select) {

            if (!select)
                return "";

            // Prova LABEL associata
            if (select.id) {

                const label =
                    document.querySelector(
                        `label[for="${select.id}"]`
                    );

                if (label) {

                    const text =
                        label.innerText.trim();

                    if (text)
                        return text;
                }
            }


            // Prova il contenitore principale
            const container =
                select.closest(
                    ".form-group, .form-row, .field, .input-group"
                );

            if (container) {

                const text =
                    container.innerText.trim();

                if (text)
                    return text
                        .split("\\n")[0]
                        .trim();
            }


            return select.id || "";
        }


        // ====================================================
        // 1. CLICK SUL CONTROLLO SELECT2
        // ====================================================

        document.addEventListener(
            "mousedown",
            function(e) {

                const container =
                    e.target.closest(
                        "span.select2-selection__rendered"
                    );

                if (!container)
                    return;


                const containerId =
                    container.id;

                if (!containerId)
                    return;


                const prefix = "select2-";
                const suffix = "-container";


                if (
                    !containerId.startsWith(prefix) ||
                    !containerId.endsWith(suffix)
                )
                    return;


                const selectId =
                    containerId.substring(
                        prefix.length,
                        containerId.length - suffix.length
                    );


                const select =
                    document.getElementById(selectId);


                if (!select)
                    return;


                window.__ashal_open_select =
                    selectId;


                // =================================================
                // STAMPA IMMEDIATA DELLA CATEGORIA
                // =================================================

                const label =
                    getSelectLabel(select);


                const selected =
                    select.selectedOptions.length
                        ? select.selectedOptions[0]
                        : null;


                const selectedText =
                    selected
                        ? selected.text.trim()
                        : "(nessuna selezione)";


                const optionCount =
                    Array.from(
                        select.options
                    )
                    .filter(
                        o => !o.disabled
                    )
                    .length;


                console.log(
                    "",
                    "\\n================================================",
                    "\\n[ASHAL] STO ESAMINANDO:",
                    label || selectId,
                    "\\n       SELECT ID:",
                    selectId,
                    "\\n       SELEZIONE ATTUALE:",
                    selectedText,
                    "\\n       OPZIONI TROVATE:",
                    optionCount,
                    "\\n================================================"
                );

            },
            true
        );


        // ====================================================
        // 2. DOPO IL CLICK
        // ====================================================

        document.addEventListener(
            "mouseup",
            function(e) {

                const selectId =
                    window.__ashal_open_select;


                if (!selectId)
                    return;


                const select =
                    document.getElementById(selectId);


                if (!select) {

                    window.__ashal_open_select =
                        null;

                    return;
                }


                // Diamo tempo a Select2 di aggiornare
                // il select originale.

                setTimeout(
                    function() {

                        const selected =
                            select.selectedOptions.length
                                ? select.selectedOptions[0]
                                : null;


                        if (!selected) {

                            window.__ashal_open_select =
                                null;

                            return;
                        }


                        // ====================================
                        // TUTTE LE OPZIONI DEL SELECT
                        // ====================================

                        const options =
                            Array.from(
                                select.options
                            )
                            .filter(
                                o => !o.disabled
                            )
                            .map(
                                o => ({
                                    value: o.value,
                                    text: o.text.trim()
                                })
                            );


                        const selectedData = {

                            value:
                                selected.value,

                            text:
                                selected.text.trim()

                        };


                        // ====================================
                        // PRIMA VOLTA
                        // ====================================

                        if (
                            !window.__ashal_tracker[
                                selectId
                            ]
                        ) {

                            window.__ashal_tracker[
                                selectId
                            ] = {

                                id:
                                    selectId,

                                selected:
                                    selectedData,

                                options:
                                    options,

                                selectedHistory:
                                    [
                                        selectedData
                                    ]

                            };


                            console.log(
                                "[ASHAL] CATEGORIA REGISTRATA:",
                                selectId,
                                "|",
                                options.length,
                                "opzioni"
                            );

                        }


                        // ====================================
                        // ELEMENTO GIÀ REGISTRATO
                        // ====================================

                        else {

                            const tracked =
                                window.__ashal_tracker[
                                    selectId
                                ];


                            tracked.selected =
                                selectedData;


                            // Aggiungiamo la scelta alla
                            // cronologia solamente se nuova.

                            const alreadyExists =
                                tracked.selectedHistory
                                .some(
                                    x =>
                                        x &&
                                        x.value ===
                                        selectedData.value
                                );


                            if (
                                !alreadyExists
                            ) {

                                tracked
                                    .selectedHistory
                                    .push(
                                        selectedData
                                    );


                                console.log(
                                    "[ASHAL] NUOVA SCELTA:",
                                    selectId,
                                    "=>",
                                    selectedData.text,
                                    "| Totale scelte:",
                                    tracked.selectedHistory.length
                                );

                            }
                            else {

                                console.log(
                                    "[ASHAL] SCELTA GIÀ REGISTRATA:",
                                    selectId,
                                    "=>",
                                    selectedData.text
                                );

                            }
                        }


                        // ====================================
                        // RIEPILOGO DELLA CATEGORIA
                        // ====================================

                        const tracked =
                            window.__ashal_tracker[
                                selectId
                            ];


                        console.log(
                            "",
                            "[ASHAL] ✓ SALVATO:",
                            selectId,
                            "\\n        Selezione:",
                            selectedData.text,
                            "\\n        Opzioni disponibili:",
                            options.length,
                            "\\n        Scelte provate:",
                            tracked.selectedHistory.length,
                            "\\n"
                        );


                        window.__ashal_open_select =
                            null;

                    },
                    150
                );

            },
            true
        );

    }
    """)


# ============================================================
# READ TRACKER
# ============================================================

def get_tracker(page):

    return page.evaluate("""
    () => window.__ashal_tracker || {}
    """)


# ============================================================
# SAVE
# ============================================================

def save_tracker(page):

    elements = get_tracker(page)

    data = {
        "elements": elements
    }

    OUTPUT_FILE.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    return data


# ============================================================
# MAIN
# ============================================================

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    context = browser.new_context()

    page = context.new_page()


    print()
    print("=" * 70)
    print("ASHAL ACCESSORY TRACKER")
    print("=" * 70)
    print()

    print("Apro Ashal...")

    page.goto(
        URL,
        wait_until="networkidle",
        timeout=120000
    )

    print("Ashal caricato.")

    install_tracker(page)


    print()
    print("=" * 70)
    print("TRACKER ATTIVO")
    print("=" * 70)
    print()

    print(
        "Ora puoi lavorare normalmente su Ashal."
    )

    print()
    print(
        "Ogni volta che apri una categoria/select,"
    )
    print(
        "il terminale mostrerà:"
    )
    print(
        "  - quale categoria stai esaminando"
    )
    print(
        "  - il select ID"
    )
    print(
        "  - la selezione attuale"
    )
    print(
        "  - quante opzioni sono state trovate"
    )
    print()
    print(
        "Quando cambi una scelta, il terminale"
    )
    print(
        "mostrerà anche la nuova scelta registrata."
    )

    print()
    print(
        "Categorie che puoi modificare:"
    )
    print()
    print("  - Necklace")
    print("  - Necklace IB")
    print("  - Earrings")
    print("  - Earrings IB")
    print("  - Rings")
    print("  - Rings IB")
    print("  - Suit")
    print("  - Hair")
    print("  - Top")
    print("  - Bottom")
    print("  - Gloves")
    print("  - Shoes")
    print("  - ecc.")
    print()
    print(
        "Non devi fare nulla nel terminale."
    )
    print()
    print(
        "Cambia tutti gli elementi che ti interessano."
    )
    print()
    print(
        "Quando hai FINITO torna qui e premi INVIO."
    )
    print()


    input(
        "PREMI INVIO QUANDO HAI FINITO → "
    )


    # ========================================================
    # SALVATAGGIO
    # ========================================================

    data = save_tracker(page)

    elements = data["elements"]


    print()
    print("=" * 70)
    print("RISULTATO FINALE DEL TRACKER")
    print("=" * 70)
    print()


    if not elements:

        print(
            "ERRORE: nessun elemento registrato."
        )

    else:

        print(
            f"Elementi registrati: {len(elements)}"
        )

        print()


        # ====================================================
        # RIEPILOGO RAPIDO
        # ====================================================

        print(
            "CATEGORIE ESAMINATE:"
        )

        print()

        for number, (
            element_id,
            element
        ) in enumerate(
            elements.items(),
            start=1
        ):

            print(
                f"  {number:2}. "
                f"{element_id}"
            )

            print(
                f"      "
                f"{len(element['options'])} opzioni | "
                f"{len(element['selectedHistory'])} scelte provate"
            )


        print()
        print("=" * 70)
        print(
            "DETTAGLIO"
        )
        print("=" * 70)
        print()


        # ====================================================
        # DETTAGLIO
        # ====================================================

        for element_id, element in elements.items():

            print("-" * 70)

            print(
                f"SELECT: {element_id}"
            )

            print(
                f"Opzioni disponibili: "
                f"{len(element['options'])}"
            )

            print(
                f"Scelte provate: "
                f"{len(element['selectedHistory'])}"
            )

            print()

            print("OPZIONI:")

            for option in element["options"]:

                print(
                    f"  - "
                    f"{option['text']} "
                    f"(value={option['value']})"
                )

            print()

            print("SCELTE PROVATE:")

            for selected in element[
                "selectedHistory"
            ]:

                print(
                    f"  -> "
                    f"{selected['text']} "
                    f"(value={selected['value']})"
                )

            print()


        # ====================================================
        # CONTROLLO FINALE
        # ====================================================

        print("=" * 70)
        print(
            "CONTROLLO FINALE"
        )
        print("=" * 70)
        print()

        print(
            f"Totale categorie intercettate: "
            f"{len(elements)}"
        )

        print()

        print(
            "ATTENZIONE:"
        )

        print(
            "Il tracker registra una categoria solo "
            "quando il relativo Select2 viene aperto."
        )

        print(
            "Se una categoria non compare sopra, "
            "non è stata esaminata dal tracker."
        )

        print()

        print(
            "Per sicurezza, controlla il riepilogo "
            "prima di chiudere il browser."
        )

        print()


    print("=" * 70)

    print(
        f"Salvato in:\n{OUTPUT_FILE}"
    )

    print("=" * 70)

    print()

    input(
        "Premi INVIO per chiudere Ashal..."
    )

    browser.close()