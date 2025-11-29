import json
import math
from pathlib import Path

INPUT_JSON = Path("Layout_R4010.json")

def split_json():
    with INPUT_JSON.open("r", encoding="utf-8") as f:
        data = json.load(f)
    
    total_items = len(data)
    chunk_size = math.ceil(total_items / 8)
    
    print(f"Total items: {total_items}")
    print(f"Chunk size: {chunk_size}")
    
    for i in range(8):
        start = i * chunk_size
        end = start + chunk_size
        chunk = data[start:end]
        
        output_file = Path(f"Layout_R4010_part_{i+1}.json")
        with output_file.open("w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False, indent=4)
        
        print(f"Created {output_file} with {len(chunk)} items")

if __name__ == "__main__":
    split_json()
