import subprocess, sys
term = sys.argv[1]
subprocess.run('grep -rn ' + term + ' ./logs', shell=True)
