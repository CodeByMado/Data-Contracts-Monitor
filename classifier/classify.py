import json
import re
from collections import Counter
from pathlib import Path

# Catégories de thème : à valider avec l'équipe
CATEGORIES = {
"CI/CD": ["ci/cd", "continuous integration", "pipeline",
"breaking change", "github actions", "deployment"],
"Data Mesh": ["data mesh", "data product", "domain ownership"],
"Schema & Validation": ["json schema", "protobuf", "schema registry",
"schema evolution", "validation"],
"Data Quality": ["data quality", "observability", "anomaly"],
"Standards": ["opendatacontract", "open data contract", "odcs",
"specification", "standard"],
}

# Les 6 outils surveillés
TOOLS = {
"JSON Schema": ["json schema", "jsonschema"],
"Protobuf": ["protobuf", "protocol buffers"],
"OpenDataContract": ["opendatacontract", "open data contract", "odcs"],
"Gable": ["gable"],
"Data Mesh Manager": ["data mesh manager", "datamesh manager"],
"Schemathesis": ["schemathesis"],
}


def count_matches(text, keywords):
    """Compte combien de fois les mots-clés apparaissent dans le texte."""
    total = 0
    for kw in keywords:
       pattern = r"(?<!\w)" + re.escape(kw) + r"(?!\w)"
       total += len(re.findall(pattern, text))
    return total


def best_match(text, rules):
    """Renvoie (nom, score) du groupe qui a le plus de mots-clés."""
    best_name, best_score = None, 0
    for name, keywords in rules.items():
        score = count_matches(text, keywords)
        if score > best_score:
           best_name, best_score = name, score
    return best_name, best_score


def classify(item):
    title = (item.get("title") or "").lower()
    text = (item.get("text") or "").lower()
    # Le titre compte 3 fois plus que le texte
    full = (title + " ") * 3 + text

    result = item.copy()

    category, _ = best_match(full, CATEGORIES)

    # Si aucun mot-clé ne correspond, on regarde la source
    if category is None:
        source = item.get("source_type")
        if source == "github_release":
            category = "Nouvelles versions"
        elif source == "arxiv":
            category = "Recherche"
        elif source == "hackernews":
            category = "Hors sujet"
        else:
            category = "Autre"
    result["category"] = category

    if not result.get("tool"):
        tool= best_match(full, TOOLS)[0]
        result["tool"] = tool

    return result


def main():
    project_dir = Path(__file__).resolve().parent.parent
    input_path = project_dir / "data" / "cleaned" / "cleaned_items.jsonl"
    output_path = project_dir / "data" / "classified" / "classified_items.jsonl"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    items = []
    with open(input_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            if line.strip():
               items.append(json.loads(line))

    classified = [classify(item) for item in items]

    with open(output_path, "w", encoding="utf-8") as f:
         for item in classified:
             f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"{len(classified)} articles classés")
    print("Par catégorie :", dict(Counter(i["category"] for i in classified)))
    print("Par outil :", dict(Counter(i["tool"] for i in classified)))
    print(f"Résultat : {output_path}")


if __name__ == "__main__":
     main()