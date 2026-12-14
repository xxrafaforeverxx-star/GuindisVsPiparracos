from pathlib import Path
import math, wave, struct, random, re, subprocess
p=Path('public/app.js')
s=p.read_text()
s=s.replace('names.length<8','names.length<20').replace('names.length>4','names.length>2').replace('4–8 jugadores','2–20 jugadores').replace('2–8 jugadores','2–20 jugadores')
s=re.sub(r'V1\.[012]', 'V1.3',s)
s=s.replace('sound=true;', 'sound=true,music=true;').replace('sound=s.sound!==false}', 'sound=s.sound!==false;music=s.music!==false}').replace('{names,game,sound}', '{names,game,sound,music}')
if 'const bgm=' not in s:
    s=s.replace('function draw(){', """const bgm=new Audio('assets/casino.wav');bgm.loop=true;bgm.volume=.28;function syncMusic(){if(music&&!document.hidden)bgm.play().catch(()=>{});else bgm.pause()}document.addEventListener('visibilitychange',syncMusic);document.addEventListener('pointerdown',syncMusic);function draw(){""")
    s=s.replace("head('Ajustes')+", "head('Ajustes')+btn('Música: '+(music?'Activada':'Desactivada'),'music')+")
    s=s.replace('let a=b.dataset.act;', "let a=b.dataset.act;if(a==='music'){music=!music;save();syncMusic();render();return}syncMusic();")
s=re.sub(r"new Audio\('assets/music\.(?:mp3|wav)'\)", "new Audio('assets/casino.wav')",s)
s=s.replace('function draw(){', """const fxCard=new Audio('assets/card-swipe.wav'),fxGold=new Audio('assets/legendary.wav');function playFX(a){a.currentTime=0;a.play().catch(()=>{})}function draw(){""")
s=s.replace('game.current=game.deck.pop();','game.current=game.deck.pop();if(sound){playFX(fxCard);if(game.current>=96)playFX(fxGold);}')
s=s.replace('Vibración: ','Efectos y vibración: ')
s=s.replace('if(game.current<=30)game.rules.push(game.current);','if(game.current<=30)game.rules.push({id:game.current,player:game.turn});')
s=s.replace('game.rules.map((id,i)=>', 'game.rules.map((rule,i)=>').replace('src="${img(id)}" alt="${cat(id)}"><span>${cat(id)}</span>', 'src="${img(rule.id??rule)}" alt="${cat(rule.id??rule)}"><span>${esc(rule.player==null?"Sin asignar":game.players[rule.player])} · ${cat(rule.id??rule)}</span>')
s=s.replace('Las prohibiciones y cambios de reglas se añaden al panel; el grupo decide cuándo retirarlos.', 'Las prohibiciones y cambios de reglas se asignan al jugador del turno y permanecen activos hasta que el grupo los retire.')
s=s.replace('if(sound){playFX(fxCard);if(game.current>=96)playFX(fxGold);}', 'if(sound){if(game.current>=96)legendSound();else playFX(fxCard);}')
s=s.replace('function syncMusic(){if(music&&!document.hidden)', 'function syncMusic(){if(music&&!document.hidden&&!legendPlaying)')
s=s.replace('function playFX(a){', """let legendPlaying=false,legendTimer;function legendSound(){legendPlaying=true;bgm.pause();clearTimeout(legendTimer);const resume=()=>{clearTimeout(legendTimer);legendPlaying=false;syncMusic()};fxGold.onended=resume;fxGold.onerror=resume;fxGold.currentTime=0;fxGold.volume=.85;fxGold.play().catch(resume);legendTimer=setTimeout(resume,4500)}function playFX(a){""")
s=s.replace('V1.3','V1.4')
assert 'game.rules.push({id:game.current,player:game.turn})' in s
assert 'legendSound();else' in s
assert 'game.players[rule.player]' in s
p.write_text(s)
rate=22050
random.seed(31)
def write(name,data):
    with wave.open('public/assets/'+name,'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        w.writeframes(b''.join(struct.pack('<h',int(max(-.98,min(.98,x))*32767)) for x in data))
beat=60/110
chords=[(48,52,55,59),(45,48,52,55),(50,53,57,60),(43,47,50,53),(48,52,55,59),(45,48,52,55),(50,53,57,60),(43,47,50,53)]
def tone(n,t):
    return math.sin(2*math.pi*440*2**((n-69)/12)*t)
data=[]
for i in range(round(rate*32*beat)):
    t=i/rate; b=int(t/beat); u=t%beat; c=chords[b//4%8]; k=b%4
    bass=[c[0]-12,c[2]-12,c[0]-12,c[1]-12][k]
    v=.25*(tone(bass,u)+.2*tone(bass+12,u))*min(1,u*90)*math.exp(-4*u)
    q=u if k in (0,2) else u-beat*.66
    if q>=0:
        v+=.075*sum(tone(n+12,q)+.15*tone(n+24,q) for n in c)*min(1,q*150)*math.exp(-8*q)
    v+=.045*(random.random()*2-1)*math.exp(-30*u)
    if k in (1,3): v+=.035*(random.random()*2-1)*math.exp(-12*u)
    if k in (0,2): v+=.06*math.sin(2*math.pi*65*u)*math.exp(-20*u)
    data.append(v)
write('casino.wav',data)
write('card-swipe.wav',[(random.random()*2-1)*.35*math.sin(math.pi*i/(rate*.24))**2 for i in range(int(rate*.24))])
data=[]
for i in range(int(rate*3.2)):
    t=i/rate; v=0
    for j,n in enumerate([60,67,72,76,79,84,88,91,96]):
        u=t-j*.13
        if u>=0:v+=.10*(tone(n,u)+.25*tone(n+12,u))*min(1,u*120)*math.exp(-3.8*u)
    v+=.30*math.sin(2*math.pi*65*t)*math.exp(-5*t)
    u=t-1.15
    if u>=0:v+=.12*sum(tone(n,u)+.3*tone(n+12,u) for n in [60,67,72,76,84])*min(1,u*80)*math.exp(-1.7*u)
    v+=.08*(random.random()*2-1)*math.exp(-3*t)
    data.append(v)
write('legendary.wav',data)
sw=Path('public/sw.js')
s=sw.read_text()
s=re.sub(r'guindis-v1[\w.\-]*','guindis-v1.4-rules',s)
s=s.replace('const FILES=[','const FILES=["assets/casino.wav","assets/card-swipe.wav","assets/legendary.wav",')
sw.write_text(s)
html=Path('public/index.html')
html.write_text(re.sub(r'src="app.js[^"]*"','src="app.js?v=1400"',html.read_text()))
subprocess.run(['node','--check',str(p)],check=True)
assert 'names.length<20' in p.read_text()
assert 'names.length>2' in p.read_text()
assert len(list(Path('public/assets').glob('card-*.webp')))==99
