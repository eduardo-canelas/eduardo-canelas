import subprocess,base64,pathlib,tempfile
from mark import mark,CLIP
R=pathlib.Path(__file__).parent; T=R/'tex'; T.mkdir(exist_ok=True)
mono=base64.b64encode((R/'fonts/JBMono-600.ttf').read_bytes()).decode()
FONT=f'<style>@font-face{{font-family:M;src:url(data:font/ttf;base64,{mono})}}html,body{{margin:0;background:transparent}}svg{{display:block}}</style>'
def shot(name,w,h,svg):
    out=T/(name+'.png'); out.unlink(missing_ok=True); p=T/(name+'.html'); p.write_text(FONT+svg)
    subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new',f'--user-data-dir={tempfile.mkdtemp()}','--disable-gpu','--hide-scrollbars','--default-background-color=00000000','--allow-file-access-from-files',f'--window-size={w},{h}',f'--screenshot={T/(name+".png")}',p.as_uri()],capture_output=True)
    # Chrome can exit 2 in teardown when the GPU is busy, after the picture is saved: judge the file
    assert out.exists() and out.stat().st_size > 2000, name
    p.unlink(); print(name)
def stamp(name,ink,bar):
    # mark plus the play number 7, square canvas: the mark spans 0.35 of the ball diameter
    shot(name,2048,2048,f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="-34 -210 520 520"><defs>{CLIP}</defs>{mark(ink,bar)}<path transform="translate(207.4 122) scale(.62)" d="M0 0h60v18L28 100h-22l31-82H0Z" fill="{ink}"/></svg>')
def line(name,ink):
    shot(name,2048,2048,f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048"><text x="1024" y="1024" dominant-baseline="central" text-anchor="middle" font-family="M" font-weight="600" font-size="67" letter-spacing="9.4" fill="{ink}">EDUARDO CANELAS ETEROVIC</text><g fill="{ink}"><rect x="40" y="1013" width="250" height="21"/><rect x="1758" y="1013" width="250" height="21"/></g></svg>')
if __name__=='__main__':
    stamp('stamp','#141614','#9ED41E'); line('line','#141614')
