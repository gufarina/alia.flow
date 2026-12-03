import subprocess
from collections import Counter

out = subprocess.run(['git', 'log', '--format=%an'], capture_output=True, text=True, check=True).stdout
for nome, n in Counter(out.splitlines()).most_common():
    print(f'{n:5d} {nome}')
