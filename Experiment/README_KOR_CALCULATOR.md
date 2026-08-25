# KOR Calculator 1:1 — clean Python interface

The important architectural change is that `CharacterInput` now matches the payload used by the application.

The caller can keep constructing it exactly like this:

```python
char = CharacterInput(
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
    adattamento_iper=0.0,
    danno_condizionale_hp_bonus=0.0,
    probabilita_reset_ricarica=0.0,
)
```

## Tables

`kor_calculator_tables.py` is now the single home for all lookup tables, including:

- `TABLE1`
- `TABLE2`
- `TABLE3`
- Atma + rarity
- titles
- artifacts
- buffs
- set effects
- power constants

Replace the three empty class-table placeholders with the existing maintained tables.

Then the normal construction is simply:

```python
calculator = KorCalculator()
result = calculator.calculate(char)
```

Explicit table injection is still supported for tests:

```python
calculator = KorCalculator(table1, table2, table3)
```

## Debugging

Use:

```python
trace = calculator.calculate_with_trace(char)
print(trace["calc_E44"])
print(trace["calc_AP45"])
print(trace["calc_Q50"])
```

The trace keeps the named Excel-style intermediate cells so Excel/Python differences can be isolated without turning the public input object into a bag of intermediate variables.
