import os, zipfile
exd = {'__pycache__','.git','venv','.streamlit','node_modules'}
exf = {'.DS_Store','Thumbs.db','build_archive.py'}
with zipfile.ZipFile('coursework.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r,d,f in os.walk('.'):
        d[:] = [x for x in d if x not in exd]
        for x in f:
            if x in exf or x=='coursework.zip': continue
            z.write(os.path.join(r,x), os.path.relpath(os.path.join(r,x),'.'))
print(f"Готово: {os.path.getsize('coursework.zip')/1024/1024:.2f} МБ")