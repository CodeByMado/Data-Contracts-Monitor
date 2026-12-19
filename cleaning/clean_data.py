
import json
import re
import html
from pathlib import Path


def load_data(file_path):
    """Read records from a JSONL file."""
    records = []

    with open(file_path, "r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"Invalid JSON at line {line_number}")

    return records



def clean_text(text):
    """Remove HTML tags and unnecessary spaces."""
    if not isinstance(text, str):
        return ""

    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def remove_duplicates(records):
    """Keep only the first occurrence of each record."""
    unique_records = []
    seen = set()

    for record in records:
        identifier = record.get("id") or record.get("url")

        if not identifier or identifier in seen:
            continue

        seen.add(identifier)
        unique_records.append(record)

    return unique_records

def clean_records(records):
    """Clean record text and remove unusable records."""
    cleaned = []

    for record in records:
        if not isinstance(record, dict):
            continue

        if not record.get("id") or not record.get("url"):
            continue

        title = clean_text(record.get("title", ""))
        text = clean_text(record.get("text", ""))

        if not title:
            continue

        item = record.copy()
        item["title"] = title
        item["text"] = text

        cleaned.append(item)

    return cleaned


def save_cleaned_data(records, output_path):
    """Save cleaned records in JSONL format."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

def main():
    project_dir = Path(__file__).resolve().parent.parent
    raw_dir = project_dir / "data" / "raw"
    sample_dir = project_dir / "data" / "sample"

    if raw_dir.exists() and list(raw_dir.glob("*.jsonl")):
        input_dir = raw_dir
        print("Using collected raw data.")
    else:
        input_dir = sample_dir
        print("Using sample data.")

    input_files = sorted(input_dir.glob("*.jsonl"))

    all_records = []

    for file_path in input_files:
        records = load_data(file_path)
        all_records.extend(records)
        print(f"{file_path.name}: {len(records)} records loaded")

    cleaned_records = clean_records(all_records)
    unique_records = remove_duplicates(cleaned_records)

    output_path = project_dir / "data" / "cleaned" / "cleaned_items.jsonl"
    save_cleaned_data(unique_records, output_path)

    print("\nCleaning completed!")
    print(f"Records before cleaning: {len(all_records)}")
    print(f"Records after cleaning: {len(unique_records)}")
    print(f"Duplicates and unusable records removed: {len(all_records) - len(unique_records)}")
    print(f"Output saved to: {output_path}")
if __name__ == "__main__":
    main()