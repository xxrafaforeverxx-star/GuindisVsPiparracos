from pathlib import Path
import re, math, wave, struct
p=Path("public/app.js")
s=p.read_text()
s=re.sub(r'names.length<8', 'names.length<20', s)
s=s.replace('names.length>4','names.length>2').replace('4–8 jugadores','2–20 jugadores').replace('2–8 jugadores','2–20 jugadores').replace('V1.1','V1.2').replace('V1.0','V1.2')
if 'const bgm=' not in s:
    s=s.replace('sound=true;', 'sound=true,music=true;').replace('sound=s.sound!==false','sound=s.sound!==false;music=s.music!==false').replace('{names,game,sound}', '{names,game,sound,music}')
    s=s.replace('function draw(){', """const bgm=new Audio('assets/music.wav');bgm.loop=true;bgm.volume=.25;function syncMusic(){if(music&&!document.hidden)bgm.play().catch(()=>{});else bgm.pause()}document.addEventListener('visibilitychange',syncMusic);document.addEventListener('pointerdown',syncMusic,{passive:true});function draw(){""")
    s=s.replace("head('Ajustes')+", "head('Ajustes')+btn('Música: '+(music?'Activada':'Desactivada'),'music')+")
    s=s.replace('let a=b.dataset.act;', "let a=b.dataset.act;if(a==='music'){music=!music;save();syncMusic();render();return}syncMusic();")
    rate=22050
    notes=[60,64,67,69,67,64,62,65,57,60,64,67,65,64,62,67]
    out=bytearray()
    for i in range(rate*8):
        t=i/rate; beat=int(t*2); u=t%0.5
        f=440*2**((notes[beat]-69)/12)
        env=min(1,u*100)*math.exp(-5*u)
        v=.23*env*(math.sin(2*math.pi*f*t)+.25*math.sin(4*math.pi*f*t))
        v+=.16*math.sin(2*math.pi*55*u)*math.exp(-18*u)
        out.extend(struct.pack('<h',int(v*24000)))
    with wave.open('public/assets/music.wav','wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(out)
p.write_text(s)
sw=Path('public/sw.js')
s=sw.read_text()
s=re.sub(r'guindis-v1(?:\.\d+)?', 'guindis-v1.2-20', s)
if Path('public/assets/music.wav').exists() and 'assets/music.wav' not in s:
    s=s.replace('const FILES=[','const FILES=["assets/music.wav",')
sw.write_text(s)
assert 'names.length<20' in p.read_text()
assert len(list(Path('public/assets').glob('card-*.webp')))==99

html=Path('public/index.html')
html.write_text(html.read_text().replace('src="app.js"','src="app.js?v=1220"'))
import subprocess
subprocess.run(['node','--check',str(p)],check=True)
assert 'names.length>2' in p.read_text()
