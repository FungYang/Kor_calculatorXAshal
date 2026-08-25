import openpyxl
import re

def genera_tracciamento_completo(file_excel, foglio_inizio, cella_inizio, file_output_txt):
    print("Caricamento del workbook in corso...")
    wb = openpyxl.load_workbook(file_excel, data_only=False)
    visited = set()
    
    # Mappatura della Data Validation per ciascun foglio
    validazioni_per_foglio = {}
    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        validazioni_per_foglio[sheet_name] = []
        for dv in sheet.data_validations.dataValidation:
            if dv.type == 'list':
                validazioni_per_foglio[sheet_name].append(dv)
                
    def get_opzioni_tendina(sheet_name, cell_coord):
        opzioni = []
        for dv in validazioni_per_foglio.get(sheet_name, []):
            if cell_coord in dv.sqref:
                formula = dv.formula1
                # Se l'opzione è un intervallo (es. '<목록>'!$D$9:$D$69)
                if formula and formula.startswith('='):
                    opzioni.append(f"[MENU A TENDINA: {formula}]")
                # Se è una lista fissa di valori separati da virgola
                elif formula:
                    opzioni.append(f"[MENU A TENDINA: {formula}]")
        return " ".join(opzioni) if opzioni else ""

    with open(file_output_txt, 'w', encoding='utf-8') as out_file:
        out_file.write(f"=== TRACCIAMENTO GREZZO CON MENU A TENDINA DA {foglio_inizio}!{cella_inizio} ===\n\n")
        
        def traccia_nodo(sheet_name, cell_coord, depth=0):
            key = (sheet_name, cell_coord)
            indent = "  " * depth
            
            if key in visited:
                out_file.write(f"{indent}-> {sheet_name}!{cell_coord} [GIA VISITATO / LOOP]\n")
                return
            visited.add(key)
            
            if sheet_name not in wb.sheetnames:
                out_file.write(f"{indent}-> {sheet_name}!{cell_coord} [FOGLIO NON TROVATO]\n")
                return
                
            cell_val = wb[sheet_name][cell_coord].value
            info_tendina = get_opzioni_tendina(sheet_name, cell_coord)
            stringa_tendina = f" {info_tendina}" if info_tendina else ""
            
            if isinstance(cell_val, str) and cell_val.startswith('='):
                out_file.write(f"{indent}[FORMULA] {sheet_name}!{cell_coord} = {cell_val}{stringa_tendina}\n")
                
                pattern = r"(?:'([^']+)'!)?\$?([A-Za-z]+)\$?([0-9]+)"
                matches = re.findall(pattern, cell_val)
                
                for ref_sheet, col, row in matches:
                    target_sheet = ref_sheet if ref_sheet else sheet_name
                    target_cell = f"{col.upper()}{row}"
                    traccia_nodo(target_sheet, target_cell, depth + 1)
            else:
                out_file.write(f"{indent}[RAW/INPUT] {sheet_name}!{cell_coord} = {cell_val}{stringa_tendina}\n")

        print("Generazione dell'albero con opzioni a tendina...")
        traccia_nodo(foglio_inizio, cella_inizio)
        
    print(f"Completato! Il file è stato salvato in: {file_output_txt}")

if __name__ == '__main__':
    genera_tracciamento_completo('Kor_Calculator.xlsx', '<계산기>', 'E44', 'tracciamento_con_opzioni_E44.txt')