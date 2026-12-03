import sys

texto = open(sys.argv[1], encoding='utf-8').read()
print('palavras:', len(texto.split()))
print('caracteres:', len(texto))
