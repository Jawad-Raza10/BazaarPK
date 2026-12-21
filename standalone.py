"""Produce the self-contained UI from the project files, no network required."""
import base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent
A=ROOT/'app'
def html():
    def uri(name,mime):
        return 'data:'+mime+';base64,'+base64.b64encode((A/name).read_bytes()).decode()
    css=(A/'style.css').read_text(encoding='utf8')
    for f in A.glob('*.ttf'):css=css.replace(f.name,uri(f.name,'font/ttf'))
    page=(A/'index.html').read_text(encoding='utf8').replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
    for f in ['data.js','predict.js','ui.js']:
        code=(A/f).read_text(encoding='utf8').replace('bazaar.png',uri('bazaar.png','image/png'))
        page=page.replace(f'<script src="{f}"></script>','<script>'+code+'</script>')
    return page.replace('</head>','<!-- '+(A/'OFL.txt').read_text(encoding='utf8')+' --></head>')
if __name__=='__main__':(ROOT/'BazaarPK.html').write_text(html(),encoding='utf8')
