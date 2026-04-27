import pandas as pd
import json

def load_stages_data(path="data/stages.csv"):
    df = pd.read_csv(path)
    # Remplacer les NaN par des chaînes vides
    df = df.fillna("")
    return df.to_dict(orient="records")

if __name__ == "__main__":
    data = load_stages_data()
    with open("data/stages.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ {len(data)} étudiants chargés dans stages.json")