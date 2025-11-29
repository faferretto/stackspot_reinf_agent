import csv
import json
from pathlib import Path

# Ajuste estes caminhos conforme necessário
INPUT_CSV = Path("tabela_regras.csv")
OUTPUT_CSV = Path("saida_regras_tratada.csv")
OUTPUT_JSON = Path("saida_regras.json")

def tratar_csv(input_path: Path, output_path: Path):
    linhas_tratadas = []
    
    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        for row in reader:
            # Garante que a linha tenha pelo menos 1 coluna
            if not row:
                continue

            primeira_coluna = (row[0] or "").strip()
            ultima_coluna_atual = (row[-1] or "").strip()

            # Linha "principal" (tem Id)
            if primeira_coluna:
                linhas_tratadas.append(row)
            else:
                # Linha de continuação (sem Id)
                # Se não tiver nada na última coluna, ignora
                if not ultima_coluna_atual:
                    continue

                if not linhas_tratadas:
                    # Não existe linha anterior para anexar -> descarta ou loga
                    continue

                linha_anterior = linhas_tratadas[-1]
                texto_existente = linha_anterior[-1].rstrip()

                if texto_existente:
                    linha_anterior[-1] = texto_existente + " " + ultima_coluna_atual
                else:
                    linha_anterior[-1] = ultima_coluna_atual

    # Grava o CSV tratado
    with output_path.open("w", encoding="utf-8", newline="") as f_out:
        writer = csv.writer(f_out, delimiter=";", lineterminator="\n")
        writer.writerows(linhas_tratadas)

def csv_para_json(input_csv: Path, output_json: Path):
    data = []
    with input_csv.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            cleaned_row = {}
            for key, value in row.items():
                if key is None: continue
                
                # Limpa a chave
                clean_key = key.strip()
                
                # Renomeia chave específica
                if clean_key == "#":
                    clean_key = "id_campo"
                
                # Limpa o valor
                if value:
                    clean_value = value.strip()
                    # Se ficar vazio após strip, vira None (null no JSON)
                    if not clean_value:
                        clean_value = None
                else:
                    clean_value = None
                
                cleaned_row[clean_key] = clean_value
            
            data.append(cleaned_row)
    
    with output_json.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    tratar_csv(INPUT_CSV, OUTPUT_CSV)
    csv_para_json(OUTPUT_CSV, OUTPUT_JSON)
    print(f"Arquivo CSV gerado: {OUTPUT_CSV}")
    print(f"Arquivo JSON gerado: {OUTPUT_JSON}")
