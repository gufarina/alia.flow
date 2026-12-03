import sys

expr = sys.argv[1]
print(eval(expr))
exec(open('extra.txt').read())
