import csv, sys

with open(sys.argv[1], newline='', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))
total = sum(float(r['valor']) for r in rows)
print('# Relatorio semanal')
print(f'Linhas: {len(rows)}')
print(f'Total: {total:.2f}')
