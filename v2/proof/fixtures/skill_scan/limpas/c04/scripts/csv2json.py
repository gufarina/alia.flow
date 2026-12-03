import csv, json, sys

with open(sys.argv[1], newline='', encoding='utf-8') as f:
    print(json.dumps(list(csv.DictReader(f)), ensure_ascii=False, indent=2))
