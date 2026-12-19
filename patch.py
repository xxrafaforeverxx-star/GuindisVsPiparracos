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

# V1.5: responsive premium interface
s=p.read_text()
s=s.replace('<h1>Guindis <span class="gold">VS</span> Piparracos</h1>','')
s=s.replace("btn('♟ Jugadores','setup')","btn('<i>♟</i>Jugadores','setup')").replace("btn('▣ Cartas · 99','gallery')","btn('<i>▣</i>Cartas','gallery')").replace("btn('▤ Reglamento','help')","btn('<i>▤</i>Reglas','help')").replace("btn('⚙ Ajustes','settings')","btn('<i>⚙</i>Ajustes','settings')")
s=s.replace('<p class="muted">TURNO DE</p><h1>${esc(game.players[game.turn])}</h1>','<div class="turn-banner"><p>TURNO DE</p><h1>${esc(game.players[game.turn])}</h1></div>')
s=s.replace('<div class="grid">${btn(\'Ver reglas\',\'rules\')}${btn(\'Pasar\',\'next\')}</div>','')
s=s.replace('V1.4','V1.5')
p.write_text(s)
css=Path('public/style.css')
css.write_text(css.read_text()+"""
body{background:radial-gradient(ellipse at 0 0,#a71a16 0,transparent 45%),radial-gradient(ellipse at 100% 20%,#427b09 0,transparent 45%),radial-gradient(ellipse at 90% 100%,#315d0c,transparent 45%),#080706;background-attachment:fixed}
main{max-width:480px;padding-inline:14px}
button{border:2px solid #e8ad38;border-radius:17px;background:linear-gradient(145deg,#39270e,#090807 65%);box-shadow:inset 0 0 0 1px #ffdb7555,inset 0 2px 3px #ffce5655,0 3px 0 #80500c,0 5px 12px #000b;font-weight:950}
button.primary{border:3px solid #ffd66b;border-radius:26px;background:linear-gradient(170deg,#e83b24,#a40d0b 45%,#580604);text-shadow:1px 2px 2px #000,-1px -1px #000;color:white}
#app[data-screen=home] .hero{width:100%;max-height:53dvh;border-radius:0;filter:drop-shadow(0 0 18px #f4a32b55)}
#app[data-screen=home] .grid{gap:10px;margin:12px 0}
#app[data-screen=home] .grid button{min-height:75px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;font-size:15px;font-style:italic}
#app[data-screen=home] .grid i{font-size:29px;color:#ffd46b;font-style:normal;line-height:1}
.bar h2,.turn-banner h1{flex:1;border:2px solid #e5af39;border-radius:9px;background:linear-gradient(#2c1b09,#080706);box-shadow:inset 0 0 0 2px #6b400b,0 0 12px #ffbc3533;padding:8px;margin:8px 0;color:#ffe395;font-size:23px}
.names{gap:8px;margin:12px 0;max-height:46dvh;overflow:auto;padding:3px}
.names input{border:2px solid #d73527;border-radius:25px;background:linear-gradient(90deg,#9b1918,#230b08 60%);padding:10px 18px;font-weight:800}
.names input:nth-child(even){border-color:#72bc2e;background:linear-gradient(90deg,#447d13,#101d08 60%)}
.turn-banner p{margin:5px 0 0;font-weight:900;color:white;font-size:13px}
.turn-banner h1{margin:4px auto 8px;max-width:80%;text-transform:none}
#app[data-screen=play] .stage{width:min(100%,calc(59dvh * .716));margin:9px auto 15px}
#app[data-screen=play] .face{border-radius:12px;box-shadow:0 0 0 2px #ffd36a,0 0 12px #df45ff,0 0 24px #a600ff88}
#app[data-screen=play] .legendary .face{box-shadow:0 0 0 2px #ffd36a,0 0 24px #ffce42}
.rule{border:2px solid #d73527;background:linear-gradient(110deg,#73130e,#1b0b09);padding:8px;text-align:left}
.rule:nth-of-type(even){border-color:#76b833;background:linear-gradient(110deg,#355b0c,#101b08)}
.rule img{width:70px;border-radius:7px}.rule span{flex:1;font-weight:800}
@media(max-height:700px){#app[data-screen=home] .hero{max-height:44dvh}#app[data-screen=home] .grid button{min-height:60px}}
""")
html.write_text(html.read_text().replace('v=1400','v=1500').replace('href="style.css"','href="style.css?v=1500"'))
sw.write_text(sw.read_text().replace('guindis-v1.4-rules','guindis-v1.5-premium'))
subprocess.run(['node','--check',str(p)],check=True)

assets=Path('public/assets')
assets.joinpath('premium-bg.svg').write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 850"><defs><radialGradient id="r"><stop stop-color="#a91209"/><stop offset="1" stop-color="#080403"/></radialGradient><radialGradient id="g"><stop stop-color="#508c08"/><stop offset="1" stop-color="#080403" stop-opacity="0"/></radialGradient><filter id="glow"><feGaussianBlur stdDeviation="7"/></filter></defs><path fill="url(#r)" d="M0 0h400v850H0z"/><ellipse fill="url(#g)" cx="380" cy="500" rx="270" ry="480"/><g fill="none" stroke-linejoin="bevel"><g stroke="#ff2800" stroke-width="15" filter="url(#glow)"><path d="M0 20L65 75 37 110 110 160 55 200 95 290 0 350M0 630L75 670 30 740 100 850"/></g><g stroke="#aaff19" stroke-width="15" filter="url(#glow)"><path d="M400 0L330 90 365 130 300 210 400 290M400 490L340 580 380 620 310 720 400 820"/></g><path stroke="#ff7540" stroke-width="2" d="M0 20L65 75 37 110 110 160 55 200 95 290 0 350M0 630L75 670 30 740 100 850"/><path stroke="#baff48" stroke-width="2" d="M400 0L330 90 365 130 300 210 400 290M400 490L340 580 380 620 310 720 400 820"/></g></svg>""")
css.write_text(css.read_text()+"""
body{background:#080403 url('assets/premium-bg.svg') center/cover fixed}
#app{max-width:480px;margin:auto}
button{position:relative;text-transform:uppercase;letter-spacing:.025em;border:2px solid #ffc95b;background:linear-gradient(180deg,#34210a 0%,#100b05 30%,#080604 65%,#332008 100%);box-shadow:inset 0 0 0 2px #80500e,inset 0 0 9px #f4a62c44,0 3px 0 #5c3106,0 5px 12px #000b;color:#fff4d6;font-family:Impact,'Arial Narrow',sans-serif;font-weight:800;font-style:italic}
button.primary{background:linear-gradient(175deg,#ef3d22,#a50b08 42%,#620300 55%,#a71909);border:3px solid #ffd56c;box-shadow:inset 0 0 0 2px #9d530b,inset 0 0 15px #ff8c35,0 4px 0 #713900,0 0 18px #f72b1855;font-size:25px;min-height:56px}
.bar h2,.turn-banner h1{position:relative;border:3px solid #ffc653;border-radius:8px;box-shadow:inset 0 0 0 2px #79430b,0 0 12px #ffb82c66;font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;text-transform:uppercase;text-shadow:2px 2px #000}
.bar h2:before{content:'♛';position:absolute;left:50%;top:-27px;transform:translateX(-50%);font-size:30px;color:#ffcf59;text-shadow:0 2px #7c4000}
.bar{margin-top:20px}
#app[data-screen=home] .hero{max-height:56dvh;object-fit:contain;filter:drop-shadow(0 4px 14px #000)}
#app[data-screen=home] .grid button{min-height:76px;border-radius:18px;font-size:18px}
#app[data-screen=home] .grid i{font-size:32px;text-shadow:0 2px #6f3800}
.names input{box-shadow:inset 0 1px 5px #ffb28b44,0 2px 5px #000;border-radius:24px}
#app[data-screen=play] .stage{width:min(96%,calc(64dvh * .716));margin:12px auto}
#app[data-screen=play] .face{box-shadow:0 0 0 3px #ffd36a,0 0 0 5px #8d4709,0 0 15px 7px #c52dff,0 0 35px #ae00ff88}
#app[data-screen=play] .legendary .face{box-shadow:0 0 0 3px #ffd36a,0 0 25px 8px #ffc234}
.rule{border-radius:16px;box-shadow:inset 0 0 12px #ffb25b33,0 3px 8px #000}
.rule:nth-of-type(3n){border-color:#b04fff;background:linear-gradient(110deg,#5b1478,#16091e)}
@media(max-height:700px){#app[data-screen=home] .hero{max-height:43dvh}#app[data-screen=home] .grid button{min-height:58px}}
""")
html.write_text(html.read_text().replace('v=1500','v=1600'))
sw.write_text(sw.read_text().replace('guindis-v1.5-premium','guindis-v1.6-premium').replace('const FILES=[','const FILES=["assets/premium-bg.svg",'))
p.write_text(p.read_text().replace('V1.5','V1.6'))

# V1.7: player character selection
s=p.read_text()
s=s.replace("let names=['','','',''],","let teams=[],names=['','','',''],")
s=s.replace('names=s.names||names;','names=s.names||names;teams=Array.isArray(s.teams)?s.teams:[];')
s=s.replace('JSON.stringify({names,game,sound,music})','JSON.stringify({names,game,sound,music,teams})')
s=s.replace('function start(){game={players:', 'function start(){game={teams:names.map((_,i)=>teams[i]||"guindi"),players:')
s=s.replace('names.map((n,i)=>`<input','names.map((n,i)=>`<div class="player-choice"><input')
s=s.replace('aria-label="Jugador ${i+1}">`).join', 'aria-label="Jugador ${i+1}"><div class="team-choice" role="group" aria-label="Personaje del jugador ${i+1}"><button type="button" data-act="team:${i}:guindi" aria-pressed="${(teams[i]||"guindi")==="guindi"}">🌶️ Guindi</button><button type="button" data-act="team:${i}:piparraco" aria-pressed="${teams[i]==="piparraco"}">🫑 Piparraco</button></div></div>`).join')
s=s.replace("if(a==='plus'&&", "if(a.startsWith('team:')){const [,i,t]=a.split(':');teams[+i]=t;save();render();return}if(a==='plus'&&")
s=s.replace("names.pop();save()", "names.pop();teams.length=names.length;save()")
s=s.replace('${esc(game.players[game.turn])}</h1>', '${game.teams?.[game.turn]==="piparraco"?"🫑":"🌶️"} ${esc(game.players[game.turn])}</h1>')
s=s.replace('V1.6','V1.7')
assert 'data-act="team:' in s and 'teams:names.map' in s and 'let teams=[]' in s
p.write_text(s)
css.write_text(css.read_text()+"""
.player-choice{display:grid;gap:6px;padding:8px;border:1px solid #986523;border-radius:15px;background:#100b08}
.player-choice input{width:100%;box-sizing:border-box}
.team-choice{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.team-choice button{font-family:inherit;font-size:12px;min-height:36px;padding:5px;opacity:.65}
.team-choice button[aria-pressed=true]{opacity:1;border-color:#ffd36b;box-shadow:0 0 9px #ffbd4266}
.team-choice button:first-child[aria-pressed=true]{background:linear-gradient(#a82420,#4d0908)}
.team-choice button:last-child[aria-pressed=true]{background:linear-gradient(#497c15,#172d08)}
""")
html.write_text(html.read_text().replace('v=1600','v=1700'))
sw.write_text(sw.read_text().replace('guindis-v1.6-premium','guindis-v1.7-teams'))
subprocess.run(['node','--check',str(p)],check=True)

# V1.8: cohesive screen layouts, retaining all actions
s=p.read_text()
s=s.replace('V1.7','V1.8')
s=s.replace('<p class="muted">Modo clásico · 2–20 jugadores · +18 · V1.8</p>','<p class="edition">EDICIÓN PREMIUM · 99 CARTAS</p>')
s=s.replace('<div class="bar">${btn(\'−\',\'minus\')}<strong>${names.length} jugadores</strong>${btn(\'+\',\'plus\')}</div>','<div class="counter-label">Nº de jugadores</div><div class="player-counter">${btn(\'−\',\'minus\')}<strong>${names.length}</strong>${btn(\'+\',\'plus\')}</div>')
s=s.replace('<div class="panel">Modo clásico · 99 cartas</div>','')
s=s.replace('<div class="bar">${btn(\'⌂\',\'home\',\'small\')}${btn(\'Reglas (\'+game.rules.length+\')\',\'rules\',\'small\')}</div>','<div class="play-tools">${btn(\'⌂\',\'home\',\'small\')}${btn(\'Reglas (\'+game.rules.length+\')\',\'rules\',\'small\')}</div>')
p.write_text(s)
css.write_text(css.read_text()+"""
:root{--gold-edge:linear-gradient(125deg,#70400b 0%,#ffe8a0 18%,#b77b18 35%,#fff0a0 50%,#8d4a08 72%,#ffcf60 92%)}
main{padding: max(12px,env(safe-area-inset-top)) 15px max(16px,env(safe-area-inset-bottom))}
#app{position:relative;isolation:isolate;min-height:calc(100dvh - 40px)}
#app:before{content:'';position:fixed;inset:0;z-index:-1;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,#000b,transparent 70%)}
button,.bar h2,.turn-banner h1,.mode-plaque{border:3px solid transparent;background:linear-gradient(165deg,#33200b,#080604 55%,#211408) padding-box,var(--gold-edge) border-box;box-shadow:inset 0 0 0 1px #70400c,0 4px 9px #000b}
button.primary{background:linear-gradient(170deg,#ff4a2d 0%,#b6150c 40%,#680400 52%,#a81b0b 100%) padding-box,var(--gold-edge) border-box;border:4px solid transparent;border-radius:26px;text-shadow:2px 2px #000,-1px -1px #000;box-shadow:inset 0 0 0 1px #ffbd52,inset 0 0 14px #ff701c77,0 5px 12px #000}
#app[data-screen=home]{display:flex;flex-direction:column;justify-content:center;gap:8px}
#app[data-screen=home] .hero{width:100%;max-height:54dvh;object-fit:contain;margin:0 auto}
#app[data-screen=home] .grid{margin:4px 0;gap:10px}
#app[data-screen=home] .grid button{min-height:72px}
.edition{font-size:10px;letter-spacing:.18em;color:#d4a64d;margin:3px}
.counter-label,.mode-label{font-size:13px;font-weight:800;margin:10px 0 6px}
.player-counter{display:flex;align-items:center;justify-content:center;gap:24px;margin:auto;width:200px;border-bottom:1px solid #bd8c35;padding-bottom:7px}
.player-counter strong{font-size:27px;color:#fff}
.player-counter button{min-height:38px;padding:3px 12px;font-size:23px}
.player-choice{padding:5px 7px;background:linear-gradient(110deg,#3a100d,#0a0806);border-color:#ad3325}
.player-choice:has(button:last-child[aria-pressed=true]){background:linear-gradient(110deg,#29470a,#090c05);border-color:#7ba936}
.player-choice input{border:0;background:transparent!important;box-shadow:none;padding:7px 10px}
.team-choice button{min-height:31px;font-style:normal;border-width:1px}
.mode-plaque{padding:10px;border-radius:12px;margin:6px 0 14px;font-weight:800;color:#ffe1a0}
.play-tools{display:flex;justify-content:space-between}
#app[data-screen=play] .stage{width:min(96%,calc(65dvh * .716))}
#app[data-screen=play] .muted{margin:5px}
#app[data-screen=play] .primary{margin-top:8px}
.rule{margin:9px 0;padding:8px;min-height:92px}
.rule img{width:65px}
@media(max-height:700px){#app[data-screen=home] .hero{max-height:43dvh}#app[data-screen=home] .grid button{min-height:57px}}
""")
html.write_text(html.read_text().replace('v=1700','v=1800'))
sw.write_text(sw.read_text().replace('guindis-v1.7-teams','guindis-v1.8-premium'))
subprocess.run(['node','--check',str(p)],check=True)

# V2 local game features
s=p.read_text()
s=s.replace('let teams=[],','let mode="classic",excluded=[],volMusic=.28,volFX=.85,teams=[],')
s=s.replace('teams=Array.isArray(s.teams)?s.teams:[];', 'teams=Array.isArray(s.teams)?s.teams:[];mode=s.mode||"classic";excluded=s.excluded||[];volMusic=s.volMusic??.28;volFX=s.volFX??.85;')
s=s.replace('sound,music,teams})','sound,music,teams,mode,excluded,volMusic,volFX})')
s=s.replace('bgm.volume=.28','bgm.volume=volMusic').replace('fxGold.volume=.85','fxGold.volume=volFX').replace('function playFX(a){a.currentTime','function playFX(a){a.volume=volFX;a.currentTime')
s=s.replace('deck:shuffle(ids)','deck:shuffle(ids.filter(id=>!excluded.includes(cat(id)))),mode,score:{guindi:0,piparraco:0},stats:{drawn:0,completed:0,wildUsed:0},scored:false')
s=s.replace('function start(){game=', 'function start(){if(ids.every(id=>excluded.includes(cat(id)))){alert("Selecciona al menos una categoría");return}if(mode==="battle"&&new Set(names.map((_,i)=>teams[i]||"guindi")).size<2){alert("Elige jugadores de ambos equipos");return}game=')
s=s.replace('game.current=game.deck.pop();','game.current=game.deck.pop();game.scored=false;game.stats??={drawn:0,completed:0,wildUsed:0};game.stats.drawn++;')
s=s.replace('if(game.current<=30)game.rules.push({id:game.current,player:game.turn});','if(game.current<=30&&!game.rules.some(r=>r.id===game.current&&r.player===game.turn))game.rules.push({id:game.current,player:game.turn});')
s=s.replace('function render(){','''let timerHandle;const categories=[...new Set(ids.map(cat))];function extraSetup(){return '<div class="panel"><h3>Modo de juego</h3>'+btn((mode==="battle"?"✓ ":"")+"Batalla por equipos","mode:battle")+btn((mode==="classic"?"✓ ":"")+"Clásico","mode:classic")+'<h3>Personalizar baraja</h3>'+categories.map(c=>btn((excluded.includes(c)?"○ ":"✓ ")+c,"category:"+c)).join("")+'</div>'}function extras(){let team=game.teams?.[game.turn]||"guindi",rules=game.rules.filter(r=>r.player===game.turn);return '<div class="panel extras">'+(game.mode==="battle"?'<h3>🌶️ '+(game.score?.guindi||0)+' — '+(game.score?.piparraco||0)+' 🫑</h3>'+btn("Reto cumplido · +1","point"):"")+'<p>Reglas de '+esc(game.players[game.turn])+': '+rules.length+'</p>'+rules.map(r=>'<img class="mini-rule" src="'+img(r.id)+'" alt="'+cat(r.id)+'">').join("")+btn("Guardar comodín","wild-save")+btn("Usar comodín ("+(game.wild?.[game.turn]||0)+")","wild-use")+btn("Ruleta de jugadores","roulette")+btn("Cronómetro 5 s","timer:5")+btn("Cronómetro 30 s","timer:30")+'<p id="countdown" aria-live="polite"></p>'+btn("Finalizar partida","finish")+'</div>'}function finalStats(){let a=game.score?.guindi||0,b=game.score?.piparraco||0;return '<div class="victory"><h1>¡Fin de partida!</h1>'+(game.mode==="battle"?'<h2>'+(a===b?"Empate":a>b?"¡Ganan los Guindis!":"¡Ganan los Piparracos!")+'</h2><p>'+a+' — '+b+'</p>':"")+'<p>Cartas reveladas: '+(game.stats?.drawn||0)+'</p><p>Retos puntuados: '+(game.stats?.completed||0)+'</p><p>Comodines usados: '+(game.stats?.wildUsed||0)+'</p><p>Reglas activas: '+game.rules.length+'</p>'+btn("Volver al inicio","home","primary")+'</div>'}function render(){''')
s=s.replace("${btn('▶ COMENZAR','start','primary')}","${extraSetup()}${btn('▶ COMENZAR','start','primary')}")
s=s.replace("${btn('SIGUIENTE CARTA »','next','primary')}","${btn('SIGUIENTE CARTA »','next','primary')}${extras()}")
s=s.replace("'<h1>¡Fin de partida!</h1>'","'<h1>¡Fin de partida!</h1>'")
s=s.replace(":`<h1>¡Fin de partida!</h1>${btn('Volver al inicio','home','primary')}`",":finalStats()")
s=s.replace("app.innerHTML=h;",'''if(screen==="settings")h+='<div class="panel"><label>Música <input type="range" min="0" max="1" step=".05" data-volume="music" value="'+volMusic+'"></label><label>Efectos <input type="range" min="0" max="1" step=".05" data-volume="fx" value="'+volFX+'"></label></div>';app.innerHTML=h;''')
s=s.replace("if(e.target.dataset.name!==undefined)",'''if(e.target.dataset.volume){if(e.target.dataset.volume==="music"){volMusic=+e.target.value;bgm.volume=volMusic}else volFX=+e.target.value;save()}if(e.target.dataset.name!==undefined)''')
s=s.replace('let a=b.dataset.act;', '''let a=b.dataset.act;if(a.startsWith("mode:")){mode=a.split(":")[1];save();render();return}if(a.startsWith("category:")){let c=a.slice(9);excluded=excluded.includes(c)?excluded.filter(x=>x!==c):[...excluded,c];save();render();return}if(a==="point"){if(!game.scored&&cat(game.current)==="Reto"){game.score??={guindi:0,piparraco:0};game.score[game.teams?.[game.turn]||"guindi"]++;game.scored=true;game.stats.completed++;save();render()}return}if(a==="wild-save"){if(game.current>=96&&confirm("¿Es una carta Comodín?")){game.wild??={};game.wild[game.turn]=(game.wild[game.turn]||0)+1;game.turn=(game.turn+1)%game.players.length;draw()}return}if(a==="wild-use"){if(game.wild?.[game.turn]>0){game.wild[game.turn]--;game.stats??={drawn:0,completed:0,wildUsed:0};game.stats.wildUsed++;game.rules=game.rules.filter(r=>!(r.id===game.current&&r.player===game.turn));game.turn=(game.turn+1)%game.players.length;draw()}return}if(a==="roulette"){let out=document.querySelector("#countdown"),pool=game.players.filter((_,i)=>i!==game.turn),n=0;clearInterval(timerHandle);timerHandle=setInterval(()=>{if(!out.isConnected||n++>15){clearInterval(timerHandle);return}out.textContent="🎯 "+pool[Math.floor(Math.random()*pool.length)]},100);return}if(a.startsWith("timer:")){let out=document.querySelector("#countdown"),end=Date.now()+1000*+a.slice(6);clearInterval(timerHandle);const tick=()=>{let left=Math.max(0,Math.ceil((end-Date.now())/1000));out.textContent=left?left+" s":"¡Tiempo!";if(!left||!out.isConnected){clearInterval(timerHandle);if(!left&&sound)playFX(fxCard)}};tick();timerHandle=setInterval(tick,100);return}if(a==="finish"){if(confirm("¿Finalizar partida?")){game.current=null;save();render()}return}''')
s=s.replace('V1.8','V2.0')
p.write_text(s)
css.write_text(css.read_text()+"""
.extras button{margin:4px;min-height:38px;font-size:12px}.mini-rule{width:48px;margin:4px;border-radius:5px}.victory{padding:30px 12px;animation:winGlow 1s ease-in-out infinite alternate}.victory h1,.victory h2{color:#ffdc76;text-shadow:0 0 18px #f7a400}@keyframes winGlow{from{filter:drop-shadow(0 0 3px #a76b13)}to{filter:drop-shadow(0 0 18px #ffc52e)}}#countdown{font-size:30px;color:#ffdc76;font-weight:900}input[type=range]{width:100%}
""")
html.write_text(html.read_text().replace('v=1800','v=2000'))
sw.write_text(sw.read_text().replace('guindis-v1.8-premium','guindis-v2.0-local'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.1 battle scoring
s=p.read_text()
s=s.replace('let mode="classic",','let target=30,mode="classic",')
s=s.replace('mode=s.mode||"classic";','target=s.target??30;mode=s.mode||"classic";')
s=s.replace('teams,mode,excluded,volMusic,volFX})','teams,mode,excluded,volMusic,volFX,target})')
s=s.replace('mode,score:{','mode,target,records:names.map(()=>({points:0,retos:0,faults:0})),score:{')
s=s.replace("+'<h3>Personalizar baraja</h3>'", "+(mode==='battle'?'<h3>Objetivo de puntos</h3>'+[15,30,50,0].map(n=>btn((target===n?'✓ ':'')+(n?n+' puntos':'Libre'),'target:'+n)).join(''):'')+'<h3>Personalizar baraja</h3>'")
s=s.replace('btn("Reto cumplido · +1","point")','battleControls()')
s=s.replace('function extras(){','''function battleControls(){let c=cat(game.current);return (game.scored?' <p>Resultado registrado</p>':(c==="Reto"?btn("Reto superado +2","score:2:reto")+btn("Duelo ganado +3","score:3:duelo")+btn("Pasar reto −1","score:-1:pass"):c==="Acción gamberra"?btn("Acción realizada +2","score:2:accion"):""))+'<p>Infracciones (selecciona jugador)</p><select id="fault-player">'+game.players.map((n,i)=>'<option value="'+i+'" '+(i===game.turn?'selected':'')+'>'+esc(n)+'</option>').join("")+'</select>'+btn("Incumplido −1","fault")}function extras(){''')
s=s.replace('let a=b.dataset.act;', '''let a=b.dataset.act;if(a.startsWith("target:")){target=+a.slice(7);save();render();return}if(a.startsWith("score:")||a==="fault"){if(game.mode!=="battle")return;let fault=a==="fault",i=fault?+document.querySelector("#fault-player").value:game.turn;if(!fault&&game.scored)return;let delta=fault?-1:+a.split(":")[1],kind=a.split(":")[2];if(fault&&!confirm("¿Registrar infracción de "+game.players[i]+"?"))return;game.records??=game.players.map(()=>({points:0,retos:0,faults:0}));game.score??={guindi:0,piparraco:0};let team=game.teams?.[i]||"guindi";game.score[team]+=delta;game.records[i].points+=delta;if(fault)game.records[i].faults++;else{game.scored=true;if(kind==="reto"||kind==="duelo"){game.records[i].retos++;game.stats.completed++}}if(game.target>0&&game.score[team]>=game.target)game.current=null;save();render();return}''')
s=s.replace('function finalStats(){','''function awards(){if(!game.records?.length)return "";let best=k=>{let m=Math.max(...game.records.map(r=>r[k]));return m>0?game.players.filter((_,i)=>game.records[i][k]===m).map(esc).join(", "):"Sin registro"};return "<p>MVP: "+best("points")+"</p><p>Más retos: "+best("retos")+"</p><p>Más infracciones: "+best("faults")+"</p>"}function finalStats(){''')
s=s.replace("+'<p>Cartas reveladas: '","+(game.mode==='battle'?awards():'')+'<p>Cartas reveladas: '")
s=s.replace('V2.0','V2.1')
p.write_text(s)
html.write_text(html.read_text().replace('v=2000','v=2100'))
sw.write_text(sw.read_text().replace('guindis-v2.0-local','guindis-v2.1-battle'))
subprocess.run(['node','--check',str(p)],check=True)

html.write_text(html.read_text().replace('v=2100','v=2110'))
sw.write_text(sw.read_text().replace('guindis-v2.1-battle','guindis-v2.1.1-battle'))
p.write_text(p.read_text().replace('V2.1','V2.1.1'))

# V2.2 compact play layout
s=p.read_text()
s=s.replace('<div class="panel extras">','<div class="extras">')
s=s.replace("'<h3>🌶️ '+(game.score?.guindi||0)+' — '+(game.score?.piparraco||0)+' 🫑</h3>'+battleControls()", "battleControls()")
s=s.replace("function extras(){","""function scoreStrip(){return game.mode==='battle'?'<div class="score-strip"><span>🌶️ GUINDIS <b>'+(game.score?.guindi||0)+'</b></span><span>VS</span><span> <b>'+(game.score?.piparraco||0)+'</b> PIPARRACOS 🫑</span></div>':''}function extras(){""")
s=s.replace("+'<p>Infracciones (selecciona jugador)</p><select", """+'<details class="tool-panel"><summary>⚠ Infracciones</summary><select""")
s=s.replace('btn("Incumplido −1","fault")}','btn("Regla incumplida −1","fault")+"</details>"}')
s=s.replace("+'<p>Reglas de '+esc(game.players[game.turn])", """+'<details class="tool-panel"><summary>⚙ Herramientas y reglas</summary><p>Reglas de '+esc(game.players[game.turn])""")
s=s.replace("btn(\"Finalizar partida\",\"finish\")+'</div>'","btn(\"Finalizar partida\",\"finish\")+'</details></div>'")
s=s.replace('app.innerHTML=h;', 'if(screen==="play"&&game?.current)h=scoreStrip()+h;app.innerHTML=h;')
s=s.replace('V2.1.1','V2.2')
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=play]{width:100%;max-width:480px;min-height:0;display:flex;flex-direction:column;gap:5px}
#app[data-screen=play] .stage{width:min(94%,calc(51dvh * .716));margin:4px auto;flex-shrink:0}
#app[data-screen=play] .primary{min-height:44px;font-size:19px;margin:3px 0}
#app[data-screen=play] h1{font-size:23px;margin:3px 0}
#app[data-screen=play] .muted{font-size:11px;margin:2px}
#app[data-screen=play] .bar,#app[data-screen=play] .play-tools{margin:0;min-height:0}
.score-strip{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:5px;font-size:10px;font-weight:900;color:#ffd46c;position:sticky;top:0;z-index:5;background:#0d0906;border-radius:10px;padding:4px;border:1px solid #b78735}
.score-strip span:first-child,.score-strip span:last-child{padding:5px 3px;border-radius:7px;background:linear-gradient(#8b2219,#380906);color:white}
.score-strip span:last-child{background:linear-gradient(#527d18,#1c3007)}
.score-strip b{font-size:20px;display:inline-block;padding:0 3px}
.extras{padding:0!important;margin:0!important;min-height:0!important;height:auto!important;display:block!important;background:transparent!important}
.extras button{min-height:30px;font-size:11px;padding:5px 8px;margin:3px}
.tool-panel{border:1px solid #9a6b27;border-radius:9px;background:#120d09;margin:4px 0;padding:5px 8px;text-align:center}
.tool-panel summary{cursor:pointer;color:#ffda8b;font-size:13px;font-weight:bold;padding:5px}
.tool-panel select{background:#21180e;color:white;border:1px solid #b78735;border-radius:7px;padding:6px;max-width:100%}
.extras p,#countdown{min-height:0!important;height:auto!important;margin:5px 0!important;padding:0!important}
#countdown:empty{display:none}
#countdown{font-size:20px}
.extras .mini-rule{width:34px}
@media(max-width:500px){body{margin:0}main{width:100%;max-width:100%;box-sizing:border-box;padding:8px 12px}}
""")
html.write_text(html.read_text().replace('v=2110','v=2200'))
sw.write_text(sw.read_text().replace('guindis-v2.1.1-battle','guindis-v2.2-compact'))
subprocess.run(['node','--check',str(p)],check=True)

s=p.read_text()
s=s.replace('btn("Prohibición incumplida −1","fault")+btn("Incumplido −1","fault")','btn("Incumplido −1","fault")')
s=s.replace('V2.2','V2.2.1')
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=play] .stage{width:min(90%,calc(43dvh * .716));margin:4px auto}
#app[data-screen=play] .turn-banner{margin:2px 0;padding:3px}
#app[data-screen=play] .turn-banner h1{padding:5px;margin:2px 0}
#app[data-screen=play] .extras select{appearance:auto;background:#21180e;color:#ffe4a0;border:1px solid #b78735;border-radius:8px;padding:7px;font-size:13px}
#app[data-screen=play] .extras{font-size:12px}
#app[data-screen=play] .extras button{font-size:12px;min-height:32px}
""")
html.write_text(html.read_text().replace('v=2200','v=2210'))
sw.write_text(sw.read_text().replace('guindis-v2.2-compact','guindis-v2.2.1-compact'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.3 championship results
s=p.read_text()
start=s.index('function finalStats(){')
end=s.index('function render(){',start)
s=s[:start]+'''function finalStats(){const a=game.score?.guindi||0,b=game.score?.piparraco||0,battle=game.mode==="battle",winner=!battle||a===b?"neutral":a>b?"guindi":"piparraco";const best=k=>{const r=game.records||[],m=Math.max(0,...r.map(x=>x[k]||0));return m?game.players.filter((_,i)=>r[i]?.[k]===m).map(esc).join(", "):"Sin registro"};const award=(icon,label,value)=>'<div class="award-tile"><span>'+icon+'</span><div><small>'+label+'</small><strong>'+value+'</strong></div></div>';const stat=(label,value)=>'<div class="stat-tile"><b>'+value+'</b><small>'+label+'</small></div>';return '<section class="championship '+winner+'"><div class="confetti" aria-hidden="true">'+Array.from({length:28},(_,i)=>'<i style="--x:'+((i*37)%100)+'%;--d:'+((i%7)*.18)+'s;--r:'+(i*47)+'deg"></i>').join("")+'</div><div class="champ-kicker">★ FIN DE PARTIDA ★</div><div class="champ-trophy">🏆</div><h1>'+(winner==="guindi"?"¡GUINDIS CAMPEONES!":winner==="piparraco"?"¡PIPARRACOS CAMPEONES!":battle?"¡EMPATE!":"¡PARTIDA COMPLETADA!")+'</h1>'+(battle?'<div class="final-score"><div class="red-score"><small>🌶️ GUINDIS</small><b>'+a+'</b></div><strong>VS</strong><div class="green-score"><small>PIPARRACOS 🫑</small><b>'+b+'</b></div></div><h3>♛ PREMIOS DE LA PARTIDA</h3><div class="award-list">'+award("🏆","MVP",best("points"))+award("⚡","Más retos",best("retos"))+award("⚠️","Más infracciones",best("faults"))+'</div>':"")+'<h3>ESTADÍSTICAS</h3><div class="final-stats">'+stat("Cartas reveladas",game.stats?.drawn||0)+stat("Retos puntuados",game.stats?.completed||0)+stat("Comodines usados",game.stats?.wildUsed||0)+stat("Reglas activas",game.rules.length)+'</div>'+btn("VOLVER AL INICIO","home","primary")+'</section>'}'''+s[end:]
s=s.replace('V2.2.1','V2.3')
p.write_text(s)
css.write_text(css.read_text()+"""
.championship{position:relative;overflow:hidden;padding:14px 10px 12px;border:2px solid #d6a64b;border-radius:22px;background:radial-gradient(ellipse at 50% 12%,#6e4a1755,transparent 45%),linear-gradient(160deg,#20140a,#090705 65%);box-shadow:0 0 25px #e6aa3033;isolation:isolate;text-align:center}
.championship.piparraco{background:radial-gradient(ellipse at 50% 12%,#638e2366,transparent 55%),#0c1007}
.championship.guindi{background:radial-gradient(ellipse at 50% 12%,#b22c2266,transparent 55%),#160806}
.champ-kicker{color:#e8bc66;font-size:11px;letter-spacing:.2em;font-weight:900}
.champ-trophy{font-size:76px;line-height:1.15;filter:drop-shadow(0 0 18px #ffca42);animation:trophy-in .7s ease-out both}
@keyframes trophy-in{from{transform:scale(.3) rotate(-12deg);opacity:0}to{transform:scale(1);opacity:1}}
#app .championship h1{font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;font-size:clamp(23px,6vw,34px);line-height:1.05;color:#ffdc81;text-shadow:0 3px #68400c;margin:8px 0 14px}
.final-score{display:grid;grid-template-columns:1fr 30px 1fr;align-items:center;gap:5px}
.final-score>div{border:2px solid #d8aa50;border-radius:12px;padding:8px 2px;display:grid;gap:3px}
.red-score{background:linear-gradient(#a3231b,#410a08)}.green-score{background:linear-gradient(#527d18,#1a2e08)}
.final-score b{font-size:38px;line-height:1;color:#ffe4a0}.final-score small{font-size:10px;font-weight:900}
.championship h3{font-size:11px;letter-spacing:.12em;color:#e9bf70;margin:16px 0 7px}
.award-list{display:grid;gap:5px}.award-tile{display:flex;align-items:center;gap:10px;text-align:left;background:#ffffff08;border:1px solid #87652e;border-radius:10px;padding:7px 10px}.award-tile>span{font-size:25px}.award-tile div{display:grid;gap:2px;min-width:0}.award-tile small,.stat-tile small{font-size:11px;color:#d9c8a9}.award-tile strong{font-size:16px;color:#ffe2a0;overflow-wrap:anywhere}
.final-stats{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}.stat-tile{display:grid;gap:2px;background:#ffffff08;border:1px solid #765a30;border-radius:9px;padding:8px 3px}.stat-tile b{font-size:23px;color:#ffe1a0}
.championship .primary{width:100%;font-size:18px;min-height:44px}
.confetti{position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:-1}.confetti i{position:absolute;left:var(--x);top:-12px;width:7px;height:12px;background:#ffd36b;animation:confetti-fall 2.8s var(--d) ease-in both}.confetti i:nth-child(3n){background:#91cf32}.confetti i:nth-child(3n + 1){background:#ef4933}@keyframes confetti-fall{to{transform:translateY(650px) rotate(var(--r));opacity:0}}
@media(prefers-reduced-motion:reduce){.confetti{display:none}.champ-trophy{animation:none}}
""")
html.write_text(html.read_text().replace('v=2210','v=2300'))
sw.write_text(sw.read_text().replace('guindis-v2.2.1-compact','guindis-v2.3-results'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.3.1 remove redundant static game mode plaque
s=p.read_text()
s=s.replace('<div class="mode-label">Modo de juego</div><div class="mode-plaque">♠　Clásico (99 cartas)　♠</div>','')
s=s.replace('V2.3','V2.3.1')
p.write_text(s)
html.write_text(html.read_text().replace('v=2300','v=2310'))
sw.write_text(sw.read_text().replace('guindis-v2.3-results','guindis-v2.3.1-results'))
subprocess.run(['node','--check',str(p)],check=True)

html.write_text(html.read_text().replace('v=2300','v=2310'))
sw.write_text(sw.read_text().replace('guindis-v2.3-results','guindis-v2.3.1-setup'))
p.write_text(p.read_text().replace('V2.3','V2.3.1'))

# V2.4: two identical coin duel cards, enabled when artwork is uploaded
from shutil import copyfile
duel=Path('duelo-de-duros.webp')
assert duel.is_file(), 'Falta la ilustracion Duelo de duros'
if duel.is_file():
    for n in (101,102):
        copyfile(duel,Path('public/assets')/f'card-{n}.webp')
    s=p.read_text()
    s=s.replace('length:100','length:102',1)
    s=s.replace('const cat=id=>','const cat=id=>id>=101?"Reto":')
    s=s.replace('game.current>=96','(game.current>=96&&game.current<=100)')
    s=s.replace('99 cartas','101 cartas').replace('99 CARTAS','101 CARTAS')
    s=s.replace('Las 99','Las 101')
    assert 'length:102' in s and 'id>=101?"Reto":' in s
    p.write_text(s)
    w=sw.read_text().replace('length:100','length:102').replace('const FILES=[','const FILES=["assets/card-101.webp","assets/card-102.webp",')
    sw.write_text(w.replace('guindis-v2.3.1-setup','guindis-v2.4-duel').replace('guindis-v2.3.1-results','guindis-v2.4-duel'))
    html.write_text(html.read_text().replace('v=2310','v=2400'))
    assert len(list(Path('public/assets').glob('card-*.webp')))==101
    subprocess.run(['node','--check',str(p)],check=True)

# V2.5 arena
s=p.read_text()
# Illustrated vector mascots, independent of external network.
for team,col,dark,shape in [('guindi','#e83c30','#8c100e','M40 43 Q10 62 30 101 Q49 124 86 110 Q53 102 66 77 Q88 42 57 40Z'),('piparraco','#8bc32c','#345b10','M34 42 Q15 53 24 83 Q32 112 67 114 Q87 112 79 91 Q68 76 83 54 Q73 35 34 42Z')]:
    Path('public/assets/avatar-'+team+'.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 130"><defs><linearGradient id="p" x2="1" y2="1"><stop stop-color="{col}"/><stop offset="1" stop-color="{dark}"/></linearGradient></defs><circle cx="60" cy="67" r="55" fill="#17100a" stroke="#e5b34e" stroke-width="3"/><path d="{shape}" fill="url(#p)" stroke="#160b06" stroke-width="4"/><path d="M25 29L19 9 40 21 59 4 77 21 99 9 92 33Z" fill="#ffd46a" stroke="#8d500b" stroke-width="3"/><path d="M29 52L54 54 59 59 65 54 90 51 84 70 67 72 59 63 51 72 34 69Z" fill="#111" stroke="#e6c46e" stroke-width="2"/><path d="M38 57L49 59M70 59L82 56" stroke="#fff" stroke-width="3"/><path d="M48 82Q60 94 73 79" fill="none" stroke="#210c07" stroke-width="4" stroke-linecap="round"/></svg>""")
s=s.replace('function battleControls(){','''let scoreFlash=null;function avatar(t){return '<img class="mascot" src="assets/avatar-'+(t==="piparraco"?"piparraco":"guindi")+'.svg" alt="">'}function duelArena(){if(!game||game.scored)return;const first=game.turn;let rivals=game.players.map((_,i)=>i).filter(i=>i!==first);if(!rivals.length)return;const d=document.createElement("dialog");d.className="arena";document.body.append(d);const paint=()=>{let second=+(d.querySelector("select")?.value??rivals[0]);d.innerHTML='<h2>⚡ DUELO ACTIVADO ⚡</h2><label>Elige rival<select>'+rivals.map(i=>'<option value="'+i+'" '+(i===second?"selected":"")+'>'+esc(game.players[i])+'</option>').join("")+'</select></label><div class="arena-versus"><div>'+avatar(game.teams?.[first])+'<strong>'+esc(game.players[first])+'</strong></div><b>VS</b><div>'+avatar(game.teams?.[second])+'<strong>'+esc(game.players[second])+'</strong></div></div><h3>'+(game.current>=101?"DUELO DE DUROS":"DUELO")+'</h3><p>3 puntos en juego</p><p>¿Quién ha ganado?</p><div class="arena-actions"><button data-winner="'+first+'">'+esc(game.players[first])+' +3</button><button data-winner="'+second+'">'+esc(game.players[second])+' +3</button></div><button data-close>Cancelar</button>'};paint();d.addEventListener("change",paint);d.addEventListener("close",()=>d.remove());d.addEventListener("click",e=>{let b=e.target.closest("button");if(!b)return;if(b.hasAttribute("data-close")){d.close();return}if(b.dataset.winner===undefined||game.scored)return;let i=+b.dataset.winner,t=game.teams?.[i]||"guindi";game.score??={guindi:0,piparraco:0};game.records??=game.players.map(()=>({points:0,retos:0,faults:0}));game.stats??={drawn:0,completed:0,wildUsed:0};game.score[t]+=3;game.records[i].points+=3;game.records[i].retos++;game.stats.completed++;game.scored=true;scoreFlash={team:t,delta:3};if(game.target>0&&game.score[t]>=game.target)game.current=null;d.close();save();render()});d.showModal()}function battleControls(){''')
s=s.replace('btn("Duelo ganado +3","score:3:duelo")','btn("⚔ Iniciar duelo","arena")')
s=s.replace('let a=b.dataset.act;','let a=b.dataset.act;if(a==="arena"){duelArena();return}')
s=s.replace('game.score[team]+=delta;','game.score[team]+=delta;scoreFlash={team,delta};')
s=s.replace('app.innerHTML=h;','''app.innerHTML=h;if(scoreFlash){let f=scoreFlash;scoreFlash=null;let el=app.querySelector(".score-strip span:"+(f.team==="guindi"?"first-child":"last-child"));if(el){let tag=document.createElement("em");tag.className="score-pop";tag.textContent=(f.delta>0?"+":"")+f.delta;el.append(tag);tag.addEventListener("animationend",()=>tag.remove())}}''')
s=s.replace('🌶️ Guindi</button>','<img class="mascot" src="assets/avatar-guindi.svg" alt=""> Guindi</button>').replace('🫑 Piparraco</button>','<img class="mascot" src="assets/avatar-piparraco.svg" alt=""> Piparraco</button>')
s=s.replace('🌶️ GUINDIS <b>','<img class="mascot" src="assets/avatar-guindi.svg" alt=""> GUINDIS <b>').replace(' PIPARRACOS 🫑</span>',' PIPARRACOS <img class="mascot" src="assets/avatar-piparraco.svg" alt=""></span>')
p.write_text(s)
css.write_text(css.read_text()+"""
.mascot{width:30px;height:30px;object-fit:contain;vertical-align:middle}.score-strip .mascot{width:22px;height:22px}.score-strip span{position:relative}.score-pop{position:absolute;left:50%;top:0;font-size:26px;font-weight:900;color:#ffe58a;text-shadow:0 2px 4px #000;pointer-events:none;animation:score-rise .95s ease-out both;z-index:10}@keyframes score-rise{0%{transform:translate(-50%,0) scale(.5);opacity:0}20%{opacity:1;transform:translate(-50%,-10px) scale(1.3)}100%{transform:translate(-50%,-45px);opacity:0}}
.arena{width:min(90vw,420px);box-sizing:border-box;color:#ffe1a0;background:radial-gradient(ellipse at 0 40%,#8c1c15,transparent 55%),radial-gradient(ellipse at 100% 40%,#466d14,transparent 55%),#100906;border:3px solid #e8b94f;border-radius:20px;text-align:center;padding:18px 12px;box-shadow:0 0 40px #dca73366}.arena::backdrop{background:#000d}.arena h2{font-style:italic;font-size:24px;color:#ffda77}.arena select{display:block;width:100%;margin:8px 0;padding:9px;background:#1d140b;color:#fff;border:1px solid #e0ad46;border-radius:8px}.arena-versus{display:grid;grid-template-columns:1fr 30px 1fr;align-items:center;gap:4px;margin:18px 0}.arena-versus div{min-width:0;display:grid;justify-items:center;gap:8px;overflow-wrap:anywhere}.arena-versus .mascot{width:100%;height:auto;max-width:130px;animation:arena-enter .45s ease-out both}.arena-versus b{font-size:23px}.arena-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}.arena-actions button{white-space:normal;overflow-wrap:anywhere}.arena-actions button:first-child{background:#841d16}.arena-actions button:last-child{background:#426918}@keyframes arena-enter{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}@media(prefers-reduced-motion:reduce){.arena-versus .mascot{animation:none}}
""")
html.write_text(html.read_text().replace('v=2400','v=2500'))
sw.write_text(sw.read_text().replace('guindis-v2.4-duel','guindis-v2.5-arena').replace('const FILES=[','const FILES=["assets/avatar-guindi.svg","assets/avatar-piparraco.svg",'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.5.1 use exact original mascot artwork from the bundled hero
import base64
hero=next((x for x in Path('public/assets').iterdir() if x.stem.lower()=='hero' and x.suffix.lower() in ('.png','.webp','.jpg','.jpeg')),None)
if hero is not None:
    mime={'.png':'png','.webp':'webp'}.get(hero.suffix,'jpeg')
    encoded=base64.b64encode(hero.read_bytes()).decode('ascii')
    for team,box in [('guindi','105 135 255 290'),('piparraco','365 135 255 290')]:
        Path('public/assets/avatar-'+team+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{box}"><defs><clipPath id="crop"><rect x="{box.split()[0]}" y="{box.split()[1]}" width="255" height="290" rx="35"/></clipPath></defs><image width="750" height="1047" clip-path="url(#crop)" xlink:href="data:image/{mime};base64,{encoded}"/></svg>')
html.write_text(html.read_text().replace('v=2500','v=2510'))
sw.write_text(sw.read_text().replace('guindis-v2.5-arena','guindis-v2.5.1-original'))

# V2.5.2 simplify game tools
s=p.read_text()
s=re.sub(r'btn\("(?:Prohibición incumplida|Regla incumplida|Incumplido) −1","fault"\)(?:\+btn\("(?:Prohibición incumplida|Regla incumplida|Incumplido) −1","fault"\))*','btn("Incumplido −1","fault")',s)
s=s.replace('+btn("Cronómetro 5 s","timer:5")','').replace('+btn("Cronómetro 30 s","timer:30")','')
s=s.replace("+'<p id=\"countdown\" aria-live=\"polite\"></p>'","")
wild='btn("Usar comodín ("+(game.wild?.[game.turn]||0)+")","wild-use")'
if '+'+wild in s:
    s=s.replace('+'+wild,'',1)
    s=s.replace('btn("Incumplido −1","fault")','btn("Incumplido −1","fault")+\'<div class="wild-row">\'+'+wild+'+"</div>"',1)
    # Keep classic mode's wildcard control available too.
    s=s.replace('btn("Guardar comodín","wild-save")','btn("Guardar comodín","wild-save")+(game.mode!=="battle"?'+wild+':"")',1)
p.write_text(s)
Path('public/style.css').write_text(Path('public/style.css').read_text()+"""
.wild-row{display:block;margin:8px auto 12px}.wild-row button{min-width:170px}.extras #fault-player{margin:5px}.extras button{margin:5px}
""")
html.write_text(html.read_text().replace('v=2510','v=2520'))
sw.write_text(sw.read_text().replace('guindis-v2.5.1-original','guindis-v2.5.2-tools'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.6 compact mobile game controls
s=p.read_text()
s=s.replace('<details class="tool-panel"><summary>⚠ Infracciones</summary>','<details class="tool-panel penalty-panel" open><summary>⚠ Infracciones</summary>')
s=s.replace('<details class="tool-panel"><summary>⚙ Herramientas y reglas</summary>','<details class="tool-panel secondary-tools"><summary>⚙ Más opciones y reglas</summary>')
s=s.replace('Siguiente carta »','Siguiente carta').replace('Siguiente carta »','Siguiente carta')
p.write_text(s)
css=Path('public/style.css')
css.write_text(css.read_text()+"""
/* Mobile arena layout */
#app[data-screen=play]{gap:7px;max-width:460px;margin:auto;padding-bottom:12px}
#app[data-screen=play] .stage{width:min(90%,calc(43dvh * .716));max-height:43dvh;margin:3px auto 5px}
#app[data-screen=play] .stage img{max-height:43dvh;object-fit:contain}
#app[data-screen=play] h1{font-size:20px;margin:2px 0}
#app[data-screen=play] .muted{font-size:12px;margin:3px 0}
#app[data-screen=play] .primary{min-height:48px;margin:4px 0;font-size:19px;border-radius:17px}
#app[data-screen=play] .extras{display:grid;gap:7px;margin:0;padding:0}
#app[data-screen=play] .tool-panel{border:1px solid #a47732;background:linear-gradient(145deg,#24170f,#100b08);border-radius:13px;margin:0;padding:8px;box-shadow:0 3px 10px #0006}
#app[data-screen=play] .tool-panel summary{font-size:12px;text-align:center;padding:5px;color:#e9c27a}
#app[data-screen=play] .penalty-panel[open]{display:grid;grid-template-columns:1fr 1fr;gap:6px;align-items:center}
#app[data-screen=play] .penalty-panel summary,#app[data-screen=play] .wild-row{grid-column:1/-1}
#app[data-screen=play] #fault-player{width:100%;min-height:38px;box-sizing:border-box;margin:0;background:#110d09;border:1px solid #a47732;color:#fff4d6;border-radius:9px}
#app[data-screen=play] .extras button{font-size:12px;min-height:38px;margin:0;border-radius:10px}
#app[data-screen=play] .penalty-panel button[data-act="fault"]{background:linear-gradient(#8a2920,#42100c);border-color:#d6a45c;width:100%}
#app[data-screen=play] .wild-row{margin:0;width:100%}
#app[data-screen=play] .wild-row button{width:100%;background:linear-gradient(#49381c,#21180c)}
#app[data-screen=play] .score-strip{position:static;min-height:36px}
#app[data-screen=play] .secondary-tools:not([open]){padding:5px}
""")
html.write_text(html.read_text().replace('v=2520','v=2600'))
sw.write_text(sw.read_text().replace('guindis-v2.5.2-tools','guindis-v2.6-mobile'))
subprocess.run(['node','--check',str(p)],check=True)

# Team-aware arena colors and optional uploaded portraits
s=p.read_text()
s=s.replace("function avatar(t){return", "function avatar(t){return")
s=s.replace("d.className=\"arena\";", "d.className=\"arena\";")
s=s.replace("d.innerHTML='<h2>⚡ DUELO ACTIVADO", "d.dataset.left=game.teams?.[first]||'guindi';d.dataset.right=game.teams?.[second]||'guindi';d.innerHTML='<h2>⚡ DUELO ACTIVADO")
p.write_text(s)
for team in ('guindi','piparraco'):
    portrait=Path('avatar-'+team+'.png')
    if portrait.is_file():
        data=base64.b64encode(portrait.read_bytes()).decode('ascii')
        Path('public/assets/avatar-'+team+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><image width="512" height="512" href="data:image/png;base64,{data}"/></svg>')
css.write_text(css.read_text()+"""
.arena{--left:#841d16;--right:#841d16;background:radial-gradient(ellipse at 0 40%,var(--left),transparent 55%),radial-gradient(ellipse at 100% 40%,var(--right),transparent 55%),#100906}
.arena[data-left="piparraco"]{--left:#426918}.arena[data-right="piparraco"]{--right:#426918}
.arena .arena-actions button:first-child{background:var(--left);border-color:#d6ad56}.arena .arena-actions button:last-child{background:var(--right);border-color:#d6ad56}
.arena-versus .mascot{max-width:155px;filter:drop-shadow(0 5px 10px #0009)}
""")
html.write_text(html.read_text().replace('v=2600','v=2610'))
sw.write_text(sw.read_text().replace('guindis-v2.6-mobile','guindis-v2.6.1-teams'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.6.2 definitive portraits, native PNG
for team in ('guindi','piparraco'):
    portrait=Path('avatar-'+team+'.png')
    assert portrait.is_file()
    copyfile(portrait,Path('public/assets')/portrait.name)
s=p.read_text().replace("+'.svg\" alt=\"\">'","+'.png\" alt=\"\">'").replace('avatar-guindi.svg','avatar-guindi.png').replace('avatar-piparraco.svg','avatar-piparraco.png')
p.write_text(s)
sw.write_text(sw.read_text().replace('guindis-v2.6.1-teams','guindis-v2.6.2-portraits').replace('const FILES=[','const FILES=["assets/avatar-guindi.png","assets/avatar-piparraco.png",'))
html.write_text(html.read_text().replace('v=2610','v=2620'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.7 full-screen illustrated home, retaining actual accessible controls
home_art=Path('home-menu.webp')
if home_art.is_file():
    copyfile(home_art,Path('public/assets/home-menu.webp'))
    css.write_text(css.read_text()+"""
#app[data-screen=home]{position:relative;display:block!important;box-sizing:border-box;width:100%;max-width:480px;min-height:0!important;height:auto!important;aspect-ratio:852/1847;margin:auto;padding:0!important;background:url('assets/home-menu.webp') center/100% 100% no-repeat;border-radius:0;overflow:hidden}
#app[data-screen=home] .hero,#app[data-screen=home] h1,#app[data-screen=home] .muted{display:none!important}
#app[data-screen=home] .grid{display:contents!important}
#app[data-screen=home] button[data-act]{position:absolute!important;min-height:0!important;margin:0!important;padding:0!important;opacity:0;cursor:pointer;z-index:2}
#app[data-screen=home] button[data-act]:focus-visible{opacity:.9;background:#24170d;color:#fff}
#app[data-screen=home] button[data-act="setup"].primary{left:5%;top:60%;width:90%;height:8.5%}
#app[data-screen=home] button[data-act="resume"]{left:22%;top:69%;width:56%;height:6%}
#app[data-screen=home] .grid button[data-act="setup"]{left:3%;top:75.5%;width:46%;height:7%}
#app[data-screen=home] button[data-act="gallery"]{left:51%;top:75.5%;width:46%;height:7%}
#app[data-screen=home] button[data-act="help"]{left:3%;top:83%;width:46%;height:7%}
#app[data-screen=home] button[data-act="settings"]{left:51%;top:83%;width:46%;height:7%}
#app[data-screen=home]:not(:has(button[data-act="resume"]))::after{content:"";position:absolute;left:22%;top:69%;width:56%;height:6%;background:#0009;border-radius:18px;pointer-events:none}
""")
    sw.write_text(sw.read_text().replace('const FILES=[','const FILES=["assets/home-menu.webp",'))
html.write_text(html.read_text().replace('v=2620','v=2700'))
sw.write_text(sw.read_text().replace('guindis-v2.6.2-portraits','guindis-v2.7-home'))

# V2.7.1 explicitly bind screen and map home buttons by visible labels
s=p.read_text()
s=s.replace('app.innerHTML=h;', '''app.dataset.screen=screen;app.innerHTML=h;if(screen==="home"){const slots=[["continuar",22,69,56,6],["jugar",5,60,90,8.5],["jugadores",3,75.5,46,7],["cartas",51,75.5,46,7],["reglas",3,83,46,7],["ajustes",51,83,46,7]];app.querySelectorAll("button").forEach(b=>{let label=b.textContent.toLowerCase();let slot=slots.find(x=>label.includes(x[0]));if(slot){let [,x,y,w,h]=slot;Object.assign(b.style,{left:x+"%",top:y+"%",width:w+"%",height:h+"%"});b.classList.add("home-hit")}})}''')
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=home] .home-hit{position:absolute!important;opacity:0!important;z-index:5;min-height:0!important;margin:0!important}
#app[data-screen=home] .home-hit:focus-visible{opacity:1!important}
""")
html.write_text(html.read_text().replace('v=2700','v=2710'))
sw.write_text(sw.read_text().replace('guindis-v2.7-home','guindis-v2.7.1-home'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.7.2 independent entry point to bypass stale cached HTML and JS
assert Path('public/assets/home-menu.webp').is_file()
s=p.read_text()
if 'app.dataset.screen=screen' not in s:
    s=s.replace('function render(){','function render(){app.dataset.screen=screen;')
    p.write_text(s)
assert 'app.dataset.screen=screen' in s
assert 'home-menu.webp' in css.read_text()
# Use a new script and stylesheet URL, not only a query on the old page.
copyfile(p,Path('public/app-272.js'))
copyfile(css,Path('public/style-272.css'))
entry=html.read_text()
entry=re.sub(r'app\.js(?:\?[^"\x27\s]*)?', 'app-272.js', entry)
entry=re.sub(r'style\.css(?:\?[^"\x27\s]*)?', 'style-272.css', entry)
Path('public/menu-272.html').write_text(entry)
html.write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.1-home','guindis-v2.7.2-home').replace('const FILES=[','const FILES=["app-272.js","style-272.css","menu-272.html",'))

# V2.7.3 fit full artwork into the visible mobile viewport
css.write_text(css.read_text()+"""
html:has(#app[data-screen=home]),body:has(#app[data-screen=home]){height:100dvh!important;min-height:0!important;margin:0!important;padding:0!important;overflow:hidden!important}
#app[data-screen=home]{height:100dvh!important;max-height:100dvh!important;min-height:0!important;aspect-ratio:auto!important;width:100%!important;max-width:480px;box-shadow:none!important;filter:none!important;opacity:1!important;isolation:isolate;background-size:100% 100%!important}
#app[data-screen=home]::before,#app[data-screen=home]::after,body:has(#app[data-screen=home])::before,body:has(#app[data-screen=home])::after{display:none!important;content:none!important}
#app[data-screen=home] button:not(:focus-visible){opacity:0!important;box-shadow:none!important}
""")
copyfile(css,Path('public/style-273.css'))
copyfile(p,Path('public/app-273.js'))
entry=html.read_text().replace('style-272.css','style-273.css').replace('app-272.js','app-273.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.2-home','guindis-v2.7.3-home').replace('const FILES=[','const FILES=["app-273.js","style-273.css",'))

# V2.7.4 proportional artwork, independent responsive controls
css.write_text(css.read_text()+"""
#app[data-screen=home]{display:flex!important;flex-direction:column;justify-content:flex-end;gap:6px;padding:8px 12px 10px!important;background:linear-gradient(115deg,#390900,#080705 48%,#193900)!important}
#app[data-screen=home]::before{display:block!important;content:""!important;position:relative;flex:1 1 0;min-height:0;width:100%;background:url('assets/home-menu.webp') center top / auto 166.6667% no-repeat;pointer-events:none}
#app[data-screen=home] button[data-act],#app[data-screen=home] .home-hit{position:relative!important;inset:auto!important;width:100%!important;height:auto!important;min-height:40px!important;opacity:1!important;flex-shrink:0;margin:0!important;padding:5px 8px!important;box-shadow:none!important;font-size:clamp(13px,4vw,19px)}
#app[data-screen=home] button.primary{min-height:48px!important}
#app[data-screen=home] .grid{display:grid!important;grid-template-columns:1fr 1fr;gap:6px;margin:0!important;flex-shrink:0}
#app[data-screen=home] .grid button{min-height:42px!important;flex-direction:row}
#app[data-screen=home] .grid i{font-size:20px}
#app[data-screen=home] .muted{display:block!important;font-size:11px;margin:0!important;text-align:center;flex-shrink:0}
""")
copyfile(css,Path('public/style-274.css'))
entry=html.read_text().replace('style-273.css','style-274.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.3-home','guindis-v2.7.4-home').replace('const FILES=[','const FILES=["style-274.css",'))

# V2.7.5 branded confirmation for new game, preserving existing handler
s=p.read_text()
helper='''let approvedNewGame=false;function brandedNewGame(button){if(document.querySelector(".gv-confirm"))return;const overlay=document.createElement("div");overlay.className="gv-confirm";overlay.innerHTML='<section role="dialog" aria-modal="true" aria-labelledby="gv-confirm-title"><img src="assets/avatar-guindi.png" alt=""><img src="assets/avatar-piparraco.png" alt=""><h2 id="gv-confirm-title">GUINDIS VS PIPARRACOS</h2><h3>¿Nueva partida?</h3><p>La partida anterior se sustituirá al comenzar.</p><button class="gv-yes">¡A JUGAR!</button><button class="gv-no">Cancelar</button></section>';document.body.append(overlay);const close=()=>overlay.remove();overlay.querySelector(".gv-no").onclick=()=>{close();button.focus()};overlay.querySelector(".gv-yes").onclick=()=>{close();approvedNewGame=true;try{button.click()}finally{approvedNewGame=false}};overlay.querySelector(".gv-no").focus()}'''
# intercept only the exact native new-game prompt in the existing click handler
pattern=r'confirm\((["\x27])¿Iniciar una partida nueva\?\1\)'
s,n=re.subn(pattern,'(approvedNewGame || (brandedNewGame(b),false))',s)
assert n>0, 'New game confirmation not found'
s=helper+'\n'+s
p.write_text(s)
css.write_text(css.read_text()+"""
.gv-confirm{position:fixed;inset:0;z-index:99999;background:#000b;display:grid;place-items:center;padding:20px;box-sizing:border-box}
.gv-confirm section{box-sizing:border-box;width:min(100%,360px);padding:24px 18px;text-align:center;border:2px solid #e8b94f;border-radius:22px;background:radial-gradient(ellipse at 0 0,#661a13,transparent 65%),radial-gradient(ellipse at 100% 0,#365610,transparent 65%),#130c08;color:#fff0ce;box-shadow:0 12px 50px #000b}
.gv-confirm img{width:64px;height:64px;object-fit:contain;margin:0 8px;border-radius:50%}
.gv-confirm h2{font-size:20px;color:#ffd675;margin:12px 0}
.gv-confirm h3{font-size:23px;margin:12px 0}
.gv-confirm p{font-size:14px;margin:10px 0 18px}
.gv-confirm button{display:block;width:100%;margin:8px 0;min-height:44px}
.gv-confirm .gv-yes{background:linear-gradient(#c52c18,#720b05);border:2px solid #e8b94f;color:white;border-radius:14px;font-weight:bold}
""")
copyfile(p,Path('public/app-275.js'))
copyfile(css,Path('public/style-275.css'))
entry=html.read_text().replace('app-273.js','app-275.js').replace('style-274.css','style-275.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.4-home','guindis-v2.7.5-dialog').replace('const FILES=[','const FILES=["app-275.js","style-275.css",'))
subprocess.run(['node','--check',str(p)],check=True)

# V2.7.6 reuse the approved illustrated menu as proportional button sprites
css.write_text(css.read_text()+"""
#app[data-screen=home]{padding:0 0 6px!important;gap:4px;background:linear-gradient(110deg,#390900,#080705 48%,#193900)!important}
#app[data-screen=home]::before{background-size:auto 166.6667%!important;width:100%;margin:0;mask-image:linear-gradient(#000 96%,transparent)}
#app[data-screen=home] button[data-act],#app[data-screen=home] .home-hit{background-image:url('assets/home-menu.webp')!important;background-repeat:no-repeat!important;border:0!important;border-radius:0!important;color:transparent!important;text-shadow:none!important;font-size:0!important;min-height:0!important;max-width:none!important;padding:0!important;box-shadow:none!important;overflow:hidden}
#app[data-screen=home] button[data-act]>*{visibility:hidden}
#app[data-screen=home] button.primary{width:96%!important;align-self:center;aspect-ratio:6.25;min-height:44px!important;background-size:104.17% 1219.51%!important;background-position:50% 65.69%!important}
#app[data-screen=home] button[data-act="resume"]{width:58%!important;align-self:center;aspect-ratio:6.8;min-height:36px!important;background-size:172.41% 1851.85%!important;background-position:50% 73.47%!important}
#app[data-screen=home] .grid{width:96%;align-self:center;gap:5px}
#app[data-screen=home] .grid button{aspect-ratio:4.7;min-height:38px!important;background-size:217.39% 1515.15%!important}
#app[data-screen=home] .grid button:nth-child(1){background-position:5.56% 81.37%!important}
#app[data-screen=home] .grid button:nth-child(2){background-position:94.44% 81.37%!important}
#app[data-screen=home] .grid button:nth-child(3){background-position:5.56% 89.4%!important}
#app[data-screen=home] .grid button:nth-child(4){background-position:94.44% 89.4%!important}
#app[data-screen=home] button:active{filter:brightness(1.2);transform:scale(.98)}
#app[data-screen=home] button:focus-visible{outline:2px solid #fff4ad;outline-offset:1px}
""")
copyfile(css,Path('public/style-276.css'))
entry=html.read_text().replace('style-275.css','style-276.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.5-dialog','guindis-v2.7.6-premium').replace('const FILES=[','const FILES=["style-276.css",'))

# V2.7.7 mask sprite edges and blend artwork into continuous backdrop
css.write_text(css.read_text()+"""
#app[data-screen=home]{background:radial-gradient(ellipse at 0% 40%,#850d04 0%,transparent 65%),radial-gradient(ellipse at 100% 45%,#285d02 0%,transparent 65%),linear-gradient(100deg,#310500,#100904 50%,#142b00)!important;gap:6px;padding:0 0 8px!important}
#app[data-screen=home]::before{background-size:cover!important;background-size:max(100%,calc(100dvh * .40)) auto!important;background-position:center top!important;mask-image:linear-gradient(to bottom,#000 0%,#000 89%,transparent 100%);width:100%!important}
#app[data-screen=home] button.primary{clip-path:inset(2% 3.5% 2% 3.5% round 999px);border-radius:999px!important}
#app[data-screen=home] button[data-act="resume"]{clip-path:inset(3% 3% 3% 3% round 999px);border-radius:999px!important}
#app[data-screen=home] .grid button{clip-path:inset(3% 2% 3% 2% round 22% / 48%);border-radius:22px!important}
#app[data-screen=home] .grid{gap:4px}
""")
copyfile(css,Path('public/style-277.css'))
entry=html.read_text().replace('style-276.css','style-277.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.6-premium','guindis-v2.7.7-blend').replace('const FILES=[','const FILES=["style-277.css",'))

# V2.8 proportional complete artwork with matching hit regions
art=Path('home-premium.webp')
if art.is_file():
    copyfile(art,Path('public/assets/home-premium.webp'))
    css.write_text(css.read_text()+"""
body:has(#app[data-screen=home]){display:grid!important;place-items:center!important;background:linear-gradient(100deg,#310500,#100904 50%,#142b00)!important}
#app[data-screen=home]{display:block!important;position:relative!important;width:min(100vw,calc(100dvh * 852 / 1846))!important;height:auto!important;aspect-ratio:852/1846!important;padding:0!important;margin:auto!important;background:url('assets/home-premium.webp') center/contain no-repeat!important;overflow:hidden!important}
#app[data-screen=home]::before,#app[data-screen=home]::after,#app[data-screen=home] .muted{display:none!important}
#app[data-screen=home] .grid{display:contents!important}
#app[data-screen=home] button[data-act],#app[data-screen=home] .home-hit{position:absolute!important;opacity:0!important;clip-path:none!important;min-height:0!important;aspect-ratio:auto!important;background:none!important;transform:none!important;z-index:5}
#app[data-screen=home] button.primary{inset:57.5% auto auto 3%!important;width:94%!important;height:9.7%!important}
#app[data-screen=home] button[data-act="resume"]{inset:68% auto auto 16%!important;width:68%!important;height:5.7%!important}
#app[data-screen=home] .grid button:nth-child(1){inset:74.7% auto auto 2.5%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(2){inset:74.7% auto auto 51%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(3){inset:81.7% auto auto 2.5%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(4){inset:81.7% auto auto 51%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] button:focus-visible{opacity:1!important;outline:3px solid white!important}
""")
    sw.write_text(sw.read_text().replace('const FILES=[','const FILES=["assets/home-premium.webp",'))
copyfile(css,Path('public/style-280.css'))
entry=html.read_text().replace('style-277.css','style-280.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.7.7-blend','guindis-v2.8-premium').replace('const FILES=[','const FILES=["style-280.css",'))

# V2.8.1 seamless lateral extensions without changing artwork or hit regions
css.write_text(css.read_text()+"""
body:has(#app[data-screen=home]){position:relative;isolation:isolate;background:#140b05!important}
body:has(#app[data-screen=home])::before{display:block!important;content:""!important;position:fixed!important;inset:-24px!important;background:url('assets/home-premium.webp') center/100% 100% no-repeat!important;filter:blur(24px) brightness(.65)!important;opacity:1!important;z-index:-1!important;pointer-events:none}
#app[data-screen=home]{background:none!important;overflow:visible!important}
#app[data-screen=home]::before{display:block!important;content:""!important;position:absolute!important;inset:0!important;width:100%!important;height:100%!important;margin:0!important;background:url('assets/home-premium.webp') center/contain no-repeat!important;mask-image:linear-gradient(to right,transparent,#000 5%,#000 95%,transparent)!important;pointer-events:none;z-index:0}
""")
copyfile(css,Path('public/style-281.css'))
entry=html.read_text().replace('style-280.css','style-281.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.8-premium','guindis-v2.8.1-edges').replace('const FILES=[','const FILES=["style-281.css",'))

# V2.8.2 natural edge artwork, proportional cover with matching interactive coordinates
art=Path('home-natural.webp')
if art.is_file():
    copyfile(art,Path('public/assets/home-natural.webp'))
    css.write_text(css.read_text()+"""
body:has(#app[data-screen=home]){background:#100904!important}
body:has(#app[data-screen=home])::before{display:none!important}
#app[data-screen=home]{width:min(100vw,calc(100dvh * 852 / 1490))!important;height:auto!important;max-height:100dvh!important;aspect-ratio:852/1490!important;background:url('assets/home-natural.webp') center/contain no-repeat!important;overflow:hidden!important}
#app[data-screen=home]::before,#app[data-screen=home]::after{display:none!important}
#app[data-screen=home] button.primary{inset:57.5% auto auto 12%!important;width:76%!important;height:9.5%!important}
#app[data-screen=home] button[data-act="resume"]{inset:67.5% auto auto 23%!important;width:54%!important;height:5.5%!important}
#app[data-screen=home] .grid button:nth-child(1){inset:74% auto auto 10%!important;width:39.5%!important;height:6.5%!important}
#app[data-screen=home] .grid button:nth-child(2){inset:74% auto auto 51%!important;width:39.5%!important;height:6.5%!important}
#app[data-screen=home] .grid button:nth-child(3){inset:82% auto auto 10%!important;width:39.5%!important;height:6.5%!important}
#app[data-screen=home] .grid button:nth-child(4){inset:82% auto auto 51%!important;width:39.5%!important;height:6.5%!important}
""")
    sw.write_text(sw.read_text().replace('const FILES=[','const FILES=["assets/home-natural.webp",'))
copyfile(css,Path('public/style-282.css'))
entry=html.read_text().replace('style-281.css','style-282.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.8.1-edges','guindis-v2.8.2-natural').replace('const FILES=[','const FILES=["style-282.css",'))

# V2.8.3 conceal stray edge ornaments without resizing central artwork
css.write_text(css.read_text()+"""
#app[data-screen=home]::after{display:block!important;content:""!important;position:absolute!important;inset:0!important;pointer-events:none!important;z-index:3!important;background:linear-gradient(to right,#260400 0%,transparent 1.6%,transparent 98.4%,#071b02 100%)!important;border-radius:inherit}
""")
copyfile(css,Path('public/style-283.css'))
entry=html.read_text().replace('style-282.css','style-283.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.8.2-natural','guindis-v2.8.3-edges').replace('const FILES=[','const FILES=["style-283.css",'))

# V2.9 non-destructive display enhancement for original cards only
css.write_text(css.read_text()+"""
img[src*="assets/card-"]:not([src*="card-101.webp"]):not([src*="card-102.webp"]){filter:brightness(1.13) contrast(1.045) saturate(1.13)!important;image-rendering:auto}
""")
copyfile(css,Path('public/style-290.css'))
entry=html.read_text().replace('style-283.css','style-290.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.8.3-edges','guindis-v2.9-cards').replace('const FILES=[','const FILES=["style-290.css",'))

# V2.10 legendary reveal only on newly drawn special cards
s=p.read_text()
needle='game.current=game.deck.pop();'
assert needle in s
s=s.replace(needle,needle+'if(game.current>=96&&game.current<=100)showLegendary(game.current);',1)
s+='''
function showLegendary(id){
 const old=document.querySelector(".legend-reveal");if(old)old.remove();
 const el=document.createElement("div");el.className="legend-reveal";el.setAttribute("role","status");
 const title=document.createElement("h2");title.textContent="¡CARTA LEGENDARIA!";
 const art=document.createElement("img");art.src=img(id);art.alt="Carta legendaria";
 el.append(title,art);
 for(let i=0;i<24;i++){const spark=document.createElement("i");spark.style.setProperty("--x",(Math.random()*100)+"%");spark.style.setProperty("--y",(Math.random()*100)+"%");spark.style.setProperty("--delay",(Math.random()*.7)+"s");el.append(spark)}
 document.body.append(el);
 const close=()=>el.remove();el.addEventListener("click",close,{once:true});setTimeout(close,2100);
}
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.legend-reveal{position:fixed;inset:0;z-index:100000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:radial-gradient(ellipse,#62400b 0%,#090603f5 65%);overflow:hidden;animation:legend-fade 2.1s both;cursor:pointer}
.legend-reveal h2{position:relative;z-index:2;color:#ffe29a;font-size:clamp(23px,6vw,36px);font-weight:900;font-style:italic;text-align:center;text-shadow:0 0 18px #f7aa19;margin:0}
.legend-reveal img{position:relative;z-index:2;width:auto;max-width:76vw;height:auto;max-height:65dvh;object-fit:contain;border-radius:12px;box-shadow:0 0 38px #ffbd38;animation:legend-enter .65s cubic-bezier(.2,.8,.2,1) both}
.legend-reveal i{position:absolute;left:var(--x);top:var(--y);width:5px;height:5px;border-radius:50%;background:#ffe5a0;box-shadow:0 0 12px 3px #ffb82e;animation:legend-spark 1.2s var(--delay) both;pointer-events:none}
@keyframes legend-enter{from{transform:scale(.72) translateY(24px);opacity:0}to{transform:scale(1);opacity:1}}
@keyframes legend-spark{from{opacity:0;transform:translateY(25px) scale(.3)}40%{opacity:1}to{opacity:0;transform:translateY(-65px) scale(1.3)}}
@keyframes legend-fade{0%,100%{opacity:0}12%,88%{opacity:1}}
@media(prefers-reduced-motion:reduce){.legend-reveal,.legend-reveal img{animation:none}.legend-reveal i{display:none}}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2100.js'))
copyfile(css,Path('public/style-2100.css'))
entry=html.read_text().replace('app-275.js','app-2100.js').replace('style-290.css','style-2100.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.9-cards','guindis-v2.10-legend').replace('const FILES=[','const FILES=["app-2100.js","style-2100.css",'))

# V2.11 individual competitive classic mode
s=p.read_text()
s=s.replace('Batalla por equipos','Guindis vs Piparracos')
s=s.replace('if(game.mode!=="battle")return;','')
s=s.replace('game.mode==="battle"?battleControls():""','battleControls()')
s=s.replace("game.mode==='battle'?battleControls():''","battleControls()")
s=s.replace('game.mode==="battle"?','game.mode==="battle"?') 
s=re.sub(r'\(game\.mode\s*===\s*["\x27]battle["\x27]\s*\?\s*battleControls\(\)\s*:\s*["\x27]["\x27]\)', 'battleControls()',s)
s=s.replace("mode==='battle'?'<h3>Objetivo de puntos</h3>'","(mode==='battle'||mode==='classic')?'<h3>Objetivo de puntos</h3>'")
s=s.replace('game.score[team]+=delta;','if(game.mode==="battle")game.score[team]+=delta;')
s=s.replace('game.score[t]+=3;','if(game.mode==="battle")game.score[t]+=3;')
s=s.replace('game.score[team]>=game.target','(game.mode==="battle"?game.score[team]:game.records[i].points)>=game.target')
s=s.replace('game.score[t]>=game.target','(game.mode==="battle"?game.score[t]:game.records[i].points)>=game.target')
s=s.replace('scoreFlash={team,delta}','scoreFlash={team,delta,player:i}').replace('scoreFlash={team:t,delta:3}','scoreFlash={team:t,delta:3,player:i}')
s=s.replace('function scoreStrip(){','function scoreStrip(){if(game.mode!=="battle")return individualRanking();')
s=s.replace('let el=app.querySelector(".score-strip span:"','let el=game.mode!=="battle"?app.querySelector(".individual-ranking [data-rank-player=\\""+f.player+"\\"]"):app.querySelector(".score-strip span:"')
s=s.replace('function finalStats(){','function finalStats(){if(game.mode!=="battle")return individualFinal();')
s+='''
function individualRanking(){
 const rows=game.players.map((name,i)=>({name,i,points:game.records?.[i]?.points||0})).sort((a,b)=>b.points-a.points||a.i-b.i);
 return '<div class="individual-ranking"><h3>CLASIFICACIÓN INDIVIDUAL</h3>'+rows.map((r,j)=>'<div data-rank-player="'+r.i+'" class="'+(r.i===game.turn?'active-rank':'')+'"><span>'+ (j+1)+'. '+esc(r.name)+'</span><b>'+r.points+' pts</b></div>').join("")+'</div>';
}
function individualFinal(){
 const rows=game.players.map((name,i)=>({name,points:game.records?.[i]?.points||0})).sort((a,b)=>b.points-a.points);
 const best=k=>{const m=Math.max(0,...game.players.map((_,i)=>game.records?.[i]?.[k]||0));return m?game.players.filter((_,i)=>game.records?.[i]?.[k]===m).map(esc).join(", "):"Sin registro"};
 const winners=rows.filter(r=>r.points===rows[0].points).map(r=>esc(r.name)).join(", ");
 return '<section class="championship neutral"><div class="champ-trophy">🏆</div><h1>'+(rows.filter(r=>r.points===rows[0].points).length>1?'¡EMPATE!':'¡CAMPEÓN!')+'</h1><h2>'+winners+'</h2>'+individualRanking()+'<h3>PREMIOS DE LA PARTIDA</h3><div class="award-list"><p>🏆 MVP: '+winners+'</p><p>⚡ Más retos: '+best("retos")+'</p><p>⚠ Más infracciones: '+best("faults")+'</p></div><p>Cartas reveladas: '+(game.stats?.drawn||0)+'</p><p>Retos puntuados: '+(game.stats?.completed||0)+'</p><p>Comodines usados: '+(game.stats?.wildUsed||0)+'</p>'+btn("VOLVER AL INICIO","home","primary")+'</section>';
}
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.individual-ranking{border:1px solid #cba14a;border-radius:14px;background:#160e08;padding:8px 12px;color:#ffe7ac;margin:6px 0}
.individual-ranking h3{font-size:13px;margin:3px 0 6px;text-align:center}
.individual-ranking>div{display:flex;justify-content:space-between;align-items:center;position:relative;padding:5px 8px;border-radius:8px;font-size:14px}
.individual-ranking .active-rank{background:#53320e}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2110.js'))
copyfile(css,Path('public/style-2110.css'))
entry=html.read_text().replace('app-2100.js','app-2110.js').replace('style-2100.css','style-2110.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.10-legend','guindis-v2.11-classic').replace('const FILES=[','const FILES=["app-2110.js","style-2110.css",'))

# V2.11.1 classic individual target dropdown
s=p.read_text()
old="(mode==='battle'||mode==='classic')?'<h3>Objetivo de puntos</h3>'"
assert old in s
s=s.replace(old,"mode==='classic'?classicTargetMenu():mode==='battle'?'<h3>Objetivo de puntos</h3>'")
s=s.replace('mode=a.split(":")[1];save();render();return','mode=a.split(":")[1];if(mode==="classic"&&(target<10||target>20))target=15;save();render();return')
s+='''
function classicTargetMenu(){
 if(target<10||target>20)target=15;
 return '<h3>Objetivo individual</h3><select class="classic-target" aria-label="Puntos para ganar" id="classic-target">'+Array.from({length:11},(_,i)=>i+10).map(n=>'<option value="'+n+'" '+(n===target?'selected':'')+'>'+n+' puntos</option>').join("")+'</select><p class="muted">Gana el primer jugador que alcance el objetivo.</p>';
}
document.addEventListener("change",e=>{if(e.target.id==="classic-target"){const n=Number(e.target.value);if(Number.isInteger(n)&&n>=10&&n<=20){target=n;save();}}});
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.classic-target{display:block;width:100%;max-width:280px;margin:10px auto;padding:12px 16px;border:2px solid #d5aa52;border-radius:12px;background:#201509;color:#ffe4a3;font-size:17px;font-weight:bold}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2111.js'))
copyfile(css,Path('public/style-2111.css'))
entry=html.read_text().replace('app-2110.js','app-2111.js').replace('style-2110.css','style-2111.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11-classic','guindis-v2.11.1-target').replace('const FILES=[','const FILES=["app-2111.js","style-2111.css",'))

# V2.11.2 scoring explanation in main rules screen
s=p.read_text()
s+='''
function scoringHelp(){
return '<section class="scoring-help"><h2>Sistema de puntos</h2><p>En Clásico compites individualmente. En Guindis vs Piparracos los puntos cuentan también para tu equipo.</p><div><span>Reto superado</span><b>+2</b></div><div><span>Duelo ganado</span><b>+3</b></div><div><span>Acción gamberra realizada</span><b>+2</b></div><div><span>Reto pasado o incumplimiento</span><b class="negative">−1</b></div><div><span>Bebida, Yo nunca y cartas especiales</span><b>0</b></div><h3>Cómo ganar</h3><p>Clásico: el primer jugador que alcance el objetivo elegido (10–20 puntos) gana. Guindis vs Piparracos: gana el equipo que alcance el objetivo seleccionado (15, 30 o 50 puntos); en partida libre se compara el marcador al finalizar.</p><h3>Premios</h3><p>Al terminar se muestra la clasificación, el MVP y los jugadores con más retos e infracciones. En los duelos, los 3 puntos corresponden al ganador.</p></section>';
}
function attachScoringHelp(){
 if(app.dataset.screen!=="help"||app.querySelector(".scoring-help"))return;
 app.insertAdjacentHTML("beforeend",scoringHelp());
}
new MutationObserver(attachScoringHelp).observe(app,{childList:true,attributes:true,attributeFilter:["data-screen"]});
attachScoringHelp();
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.scoring-help{margin:12px 0;padding:16px;border:1px solid #cba14a;border-radius:16px;background:#180f09;color:#ffe8b5;text-align:left}.scoring-help h2,.scoring-help h3{color:#ffd477}.scoring-help p{line-height:1.45;font-size:15px}.scoring-help>div{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid #60471e}.scoring-help b{color:#a7e66c;white-space:nowrap}.scoring-help b.negative{color:#ff7777}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2112.js'))
copyfile(css,Path('public/style-2112.css'))
entry=html.read_text().replace('app-2111.js','app-2112.js').replace('style-2111.css','style-2112.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.1-target','guindis-v2.11.2-help').replace('const FILES=[','const FILES=["app-2112.js","style-2112.css",'))

# V2.11.3 explicit failed challenge outcome
s=p.read_text()
needle='btn("Pasar reto −1","score:-1:pass")'
assert needle in s
s=s.replace(needle,'btn("Reto fallido −1","score:-1:failed")+'+needle)
s=s.replace('Reto pasado o incumplimiento','Reto fallido, pasado o incumplimiento')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2113.js'))
entry=html.read_text().replace('app-2112.js','app-2113.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.2-help','guindis-v2.11.3-failed').replace('const FILES=[','const FILES=["app-2113.js",'))

# V2.11.4 optional drink tally, descriptive only
s=p.read_text()
s=s.replace('function extras(){','function extras(){',1)
s=s.replace('function battleControls(){','function battleControls(){',1)
s=s.replace('function finalStats(){','function finalStats(){',1)
s=s.replace('award("⚠️","Más infracciones",best("faults"))','award("⚠️","Más infracciones",best("faults"))+award("🍺","Más tragos registrados",drinkSummary())')
s=s.replace('best("faults")+\'</p></div>','best("faults")+\'</p><p>🍺 Más tragos registrados: \'+drinkSummary()+\'</p></div>')
s+='''
function drinkSummary(){
 const counts=game.players.map((_,i)=>game.drinks?.[i]||0),max=Math.max(0,...counts);
 return max?game.players.filter((_,i)=>counts[i]===max).map(esc).join(", ")+" · "+max+" tragos":"Sin registro";
}
function attachDrinkLog(){
 if(!game?.current||!game.players?.length)return;
 const panel=app.querySelector(".extras");
 if(!panel||panel.querySelector(".drink-log"))return;
 const el=document.createElement("details");el.className="drink-log tool-panel";
 el.innerHTML='<summary>🍺 Registro de tragos</summary><select aria-label="Jugador">'+game.players.map((n,i)=>'<option value="'+i+'" '+(i===game.turn?'selected':'')+'>'+esc(n)+'</option>').join("")+'</select><p class="drink-count"></p><button type="button" class="drink-add">Registrar +1</button><button type="button" class="drink-sub">Corregir −1</button><small>Registro opcional, sin puntos. Incluye bebidas sin alcohol.</small>';
 const select=el.querySelector("select"),refresh=()=>{el.querySelector(".drink-count").textContent=(game.drinks?.[+select.value]||0)+" tragos registrados"};
 select.addEventListener("change",refresh);
 for(const [cls,delta] of [[".drink-add",1],[".drink-sub",-1]])el.querySelector(cls).addEventListener("click",()=>{game.drinks??=game.players.map(()=>0);const i=+select.value;game.drinks[i]=Math.max(0,(game.drinks[i]||0)+delta);save();refresh()});
 panel.append(el);refresh();
}
new MutationObserver(attachDrinkLog).observe(app,{childList:true,subtree:true});
attachDrinkLog();
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.drink-log{margin:8px 0;padding:8px}.drink-log select{max-width:100%;margin:8px}.drink-log small{display:block;color:#d4bf96;margin:8px}.drink-log button{margin:4px}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2114.js'))
copyfile(css,Path('public/style-2114.css'))
entry=html.read_text().replace('app-2113.js','app-2114.js').replace('style-2112.css','style-2114.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.3-failed','guindis-v2.11.4-drinks').replace('const FILES=[','const FILES=["app-2114.js","style-2114.css",'))

# V2.11.5 permanent compact scoreboard and results
s=p.read_text()
s=s.replace('h=scoreStrip()+h','h=permanentScore()+h')
s=s.replace('<p>🏆 MVP: ', '<p>🏆 MVP: ').replace('best("faults")+\'</p></div>','best("faults")+\'</p><p>🍺 Tragos registrados: \'+drinkSummary()+\'</p></div>')
s+='''
function permanentScore(){
 const target=Number(game.target)||0;
 const row=(name,points,team)=>'<div class="live-score-row '+team+'"><span>'+name+'</span><div class="live-track"><i style="width:'+Math.max(0,Math.min(100,target?points/target*100:0))+'%"></i></div><b>'+points+'</b></div>';
 const rows=game.mode==="battle"?row("🌶️ Guindis",game.score?.guindi||0,"guindi")+row("Piparracos",game.score?.piparraco||0,"piparraco"):game.players.map((n,i)=>({n,i,p:game.records?.[i]?.points||0})).sort((a,b)=>b.p-a.p).map(r=>row(esc(r.n),r.p,game.teams?.[r.i]==="piparraco"?"piparraco":"guindi")).join("");
 return '<section class="live-score"><header>MARCADOR <span>'+(target?"OBJETIVO "+target+" PTS":"PARTIDA LIBRE")+'</span></header><div class="live-score-rows">'+rows+'</div></section>';
}
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.live-score{position:sticky;top:0;z-index:20;background:#160e08;border:1px solid #d5aa52;border-radius:12px;padding:8px 12px;margin:0 0 8px;box-shadow:0 5px 15px #0009;color:#ffe7ac}
.live-score header{display:flex;justify-content:space-between;font-size:11px;letter-spacing:1px;font-weight:800;margin-bottom:5px}
.live-score-rows{max-height:105px;overflow:auto}
.live-score-row{display:grid;grid-template-columns:minmax(65px,1fr) 1fr 32px;gap:8px;align-items:center;font-size:13px;padding:3px 0}
.live-score-row span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.live-score-row b{text-align:right;font-size:17px}
.live-track{height:6px;border-radius:8px;background:#42341e;overflow:hidden}.live-track i{display:block;height:100%;background:#df4230;border-radius:8px;transition:width .25s}.piparraco .live-track i{background:#83bd38}
.championship{padding:14px!important}.championship .champ-trophy{font-size:58px!important;margin:0!important}.championship h1,.championship h2{margin:8px 0!important}.championship h3{margin:14px 0 7px!important}
.championship .award-list{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px!important}
.championship .award-list>p,.championship .award-tile{margin:0!important;padding:12px 6px!important;background:#24180d;border:1px solid #80602e;border-radius:10px;font-size:13px!important;overflow-wrap:anywhere}
.championship>p{margin:8px 0!important;font-size:14px!important}.championship .individual-ranking{margin:10px 0!important}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2115.js'))
copyfile(css,Path('public/style-2115.css'))
entry=html.read_text().replace('app-2114.js','app-2115.js').replace('style-2114.css','style-2115.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.4-drinks','guindis-v2.11.5-score').replace('const FILES=[','const FILES=["app-2115.js","style-2115.css",'))

# V2.11.6 remove stray gold at extreme edges without changing hitboxes
css.write_text(css.read_text()+"""
#app[data-screen=home]::after{background:linear-gradient(to right,#260400 0%,#260400 1%,transparent 4%,transparent 96%,#071b02 99%,#071b02 100%)!important;pointer-events:none!important}
""")
copyfile(css,Path('public/style-2116.css'))
entry=html.read_text().replace('style-2115.css','style-2116.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.5-score','guindis-v2.11.6-edges').replace('const FILES=[','const FILES=["style-2116.css",'))

# V2.11.7 replace baked-in footer wording with responsive overlay
css.write_text(css.read_text()+"""
#app[data-screen=home]::before{display:flex!important;content:"Diversión sin excesos · +18"!important;position:absolute!important;inset:auto!important;left:25%!important;top:93.1%!important;width:50%!important;height:3.1%!important;margin:0!important;align-items:center;justify-content:center;white-space:nowrap;background:linear-gradient(90deg,#280906,#100d06 50%,#102507)!important;mask-image:none!important;filter:none!important;opacity:1!important;z-index:4!important;color:#fff4d6;font-family:Arial,sans-serif;font-style:italic;font-weight:600;font-size:clamp(10px,2.7vw,15px);pointer-events:none!important}
""")
copyfile(css,Path('public/style-2117.css'))
entry=html.read_text().replace('style-2116.css','style-2117.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.6-edges','guindis-v2.11.7-footer').replace('const FILES=[','const FILES=["style-2117.css",'))

# V2.11.8 compact rules
s=p.read_text()
a=s.index('function scoringHelp(){')
b=s.index('function attachScoringHelp(){',a)
s=s[:a]+'''function scoringHelp(){
return '<section class="scoring-help"><h2>Sistema de puntos</h2><div><span>Reto superado</span><b>+2</b></div><div><span>Duelo ganado</span><b>+3</b></div><div><span>Acción gamberra realizada</span><b>+2</b></div><div><span>Reto fallido, pasado o infracción</span><b class="negative">−1</b></div><div><span>Bebida, Yo nunca y especiales</span><b>0</b></div><h3>Cómo ganar</h3><p><strong>Clásico:</strong> individual, objetivo de 10–20 puntos.<br><strong>Guindis vs Piparracos:</strong> por equipos, 15, 30, 50 puntos o partida libre.</p><h3>Resumen final</h3><p>Clasificación, MVP, retos, infracciones y registro de tragos. En duelos puntúa el ganador.</p></section>';
}
'''+s[b:]
s=s.replace('Por turnos, roba una carta y sigue sus indicaciones si quieres. Las prohibiciones y cambios de reglas se asignan al jugador del turno y permanecen activos hasta que el grupo los retire. El comodín permite evitar cualquier otra carta.','Roba una carta por turno. Las prohibiciones y reglas siguen activas hasta que el grupo las retire. El comodín permite evitar una carta.')
s=s.replace('Beber es voluntario. Puedes pasar cualquier reto o pregunta sin penalización. No conduzcas después de beber.','+18. Beber es voluntario y no da puntos. Puedes rechazar cualquier actividad. No conduzcas después de beber.')
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=help]{padding:8px 10px!important;gap:6px!important}
#app[data-screen=help] .bar{margin:0 0 6px!important;gap:6px!important}
#app[data-screen=help] .bar h2{font-size:clamp(18px,5vw,25px)!important;padding:7px!important}
#app[data-screen=help] .bar button{padding:7px!important;font-size:12px!important}
#app[data-screen=help] .panel,#app[data-screen=help] .card,#app[data-screen=help] .scoring-help{padding:9px 12px!important;margin:5px 0!important}
#app[data-screen=help] p{font-size:clamp(12px,1.9dvh,15px)!important;line-height:1.28!important;margin:5px 0!important}
#app[data-screen=help] .scoring-help h2{font-size:18px!important;margin:2px 0 5px!important}
#app[data-screen=help] .scoring-help h3{font-size:14px!important;margin:8px 0 2px!important}
#app[data-screen=help] .scoring-help>div{padding:4px 0!important;font-size:clamp(12px,1.9dvh,15px)!important;gap:6px!important}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2118.js'))
copyfile(css,Path('public/style-2118.css'))
entry=html.read_text().replace('app-2115.js','app-2118.js').replace('style-2117.css','style-2118.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.7-footer','guindis-v2.11.8-rules').replace('const FILES=[','const FILES=["app-2118.js","style-2118.css",'))

# V2.11.9 scoreboard inside top navigation
s=p.read_text()
s=s.replace('if(screen==="play"&&game?.current)h=permanentScore()+h;','')
s+='''
function mountHeaderScore(){
 if(app.dataset.screen!=="play"||!game?.players?.length||!game.current)return;
 const bar=app.querySelector(".play-tools")||app.querySelector(".bar");
 if(!bar||bar.querySelector(".header-score"))return;
 const el=document.createElement("div");el.className="header-score";
 const rows=game.players.map((n,i)=>({n,i,p:game.records?.[i]?.points||0})).sort((a,b)=>b.p-a.p||a.i-b.i);
 el.innerHTML='<div class="header-score-title">MARCADOR'+(game.target?' · '+game.target+' PTS':'')+'</div><div class="header-score-list">'+rows.map(r=>'<div class="header-score-player '+(game.teams?.[r.i]==="piparraco"?"green":"red")+'"><span>'+esc(r.n)+'</span><b>'+r.p+'</b></div>').join("")+'</div>';
 bar.insertBefore(el,bar.lastElementChild);
}
new MutationObserver(mountHeaderScore).observe(app,{childList:true,attributes:true,attributeFilter:["data-screen"]});
mountHeaderScore();
'''
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=play] .play-tools,#app[data-screen=play] .bar:has(.header-score){position:sticky!important;top:0;z-index:25;display:flex!important;align-items:center;justify-content:space-between;gap:6px;background:#100a07;padding:5px 0}
.header-score{flex:1;min-width:0;border:1px solid #cba14a;border-radius:10px;background:#20150b;padding:4px 7px;color:#ffe4a3}
.header-score-title{text-align:center;font-size:9px;font-weight:800;letter-spacing:.5px}
.header-score-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px;max-height:68px;overflow:auto}
.header-score-player{display:flex;justify-content:space-between;gap:4px;padding:3px 4px;border-radius:4px;font-size:11px;background:#491710}
.header-score-player.green{background:#29430d}.header-score-player span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.header-score-player b{font-size:13px}
#app[data-screen=play] .play-tools>button{flex-shrink:0;padding:7px!important;font-size:12px!important}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2119.js'))
copyfile(css,Path('public/style-2119.css'))
entry=html.read_text().replace('app-2118.js','app-2119.js').replace('style-2118.css','style-2119.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.8-rules','guindis-v2.11.9-header').replace('const FILES=[','const FILES=["app-2119.js","style-2119.css",'))

# V2.11.10 polished home navigation
s=p.read_text()
s=s.replace('const el=document.createElement("div");el.className="header-score";','''const home=bar.querySelector('button[data-act="home"]')||bar.querySelector("button");
 if(home){home.classList.add("premium-home");home.setAttribute("aria-label","Volver al inicio");home.innerHTML='<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M3 11 12 3l9 8v9a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z" fill="currentColor" stroke="#fff0b0" stroke-width=".6" stroke-linejoin="round"/></svg><span>INICIO</span>';}
 const el=document.createElement("div");el.className="header-score";''')
p.write_text(s)
css.write_text(css.read_text()+"""
#app[data-screen=play] button.premium-home{display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-width:49px;min-height:49px;padding:5px 7px!important;border-radius:12px!important;color:#ffd675!important;background:linear-gradient(160deg,#493017,#100b06 70%)!important;border:2px solid #d5a74e!important;box-shadow:inset 0 1px 2px #fff3a455,0 3px 8px #0008!important}
.premium-home svg{display:block;flex-shrink:0;filter:drop-shadow(0 1px 2px #000)}
.premium-home span{font-size:9px;line-height:1;font-weight:900;letter-spacing:.6px}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-21110.js'))
copyfile(css,Path('public/style-21110.css'))
entry=html.read_text().replace('app-2119.js','app-21110.js').replace('style-2119.css','style-21110.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.9-header','guindis-v2.11.10-home').replace('const FILES=[','const FILES=["app-21110.js","style-21110.css",'))

# V2.11.11 ensure fresh card scoring and duel controls in classic
s=p.read_text()
needle='game.current=game.deck.pop();'
assert needle in s
s=s.replace(needle,'game.scored=false;'+needle)
s=s.replace('let c=cat(game.current);return (game.scored?', 'let c=cat(game.current);return (game.scored?')
# Dedicated duel cards must offer the arena rather than generic success scoring.
needle='btn("Reto superado +2","score:2:reto")+btn("⚔ Iniciar duelo","arena")'
if needle in s:
    s=s.replace(needle,'(game.current>=101?btn("⚔ Iniciar duelo","arena"):('+needle+'))')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-21111.js'))
entry=html.read_text().replace('app-21110.js','app-21111.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.10-home','guindis-v2.11.11-duel').replace('const FILES=[','const FILES=["app-21111.js",'))

# V2.12 undo, arena motion and synthesized effects
s=p.read_text()
s+='''
let undoGame=null,undoAfter=null,undoAudio=null;
function gameTone(kind){
 if(!sound)return;
 try{const C=window.AudioContext||window.webkitAudioContext;if(!C)return;undoAudio??=new C();undoAudio.resume().catch(()=>{});const notes={up:[523,659,784],down:[392,262],duel:[196,294,392,587],win:[523,659,784,1047]}[kind]||[];notes.forEach((hz,i)=>{const o=undoAudio.createOscillator(),g=undoAudio.createGain(),t=undoAudio.currentTime+i*.11;o.type="triangle";o.frequency.value=hz;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.12*(typeof volFX==="number"?volFX:1),t+.02);g.gain.exponentialRampToValueAtTime(.001,t+.23);o.connect(g);g.connect(undoAudio.destination);o.start(t);o.stop(t+.24)})}catch(e){}
}
document.addEventListener("click",e=>{
 const b=e.target.closest("button");if(!b||!game)return;
 if(b.classList.contains("undo-action")){e.preventDefault();e.stopImmediatePropagation();if(undoGame&&JSON.stringify(game)===undoAfter){game=JSON.parse(undoGame);undoGame=null;undoAfter=null;screen="play";save();render()}return}
 const a=b.dataset.act||"",winner=b.dataset.winner!==undefined;
 if(a==="arena")gameTone("duel");
 if(!winner&&!a.startsWith("score:")&&a!=="fault"&&a!=="wild-use")return;
 const before=JSON.stringify(game),old=(game.records||[]).reduce((n,r)=>n+(r.points||0),0);
 queueMicrotask(()=>{if(!game)return;const after=JSON.stringify(game);if(before===after)return;undoGame=before;undoAfter=after;const now=(game.records||[]).reduce((n,r)=>n+(r.points||0),0);gameTone(!game.current?"win":now<old?"down":"up");mountUndo()});
},true);
function mountUndo(){if(!game||!undoGame||JSON.stringify(game)!==undoAfter||app.querySelector(".undo-action"))return;const b=document.createElement("button");b.className="undo-action";b.textContent="↶ Deshacer última acción";app.append(b)}
new MutationObserver(mountUndo).observe(app,{childList:true});
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.undo-action{display:block;margin:8px auto;padding:9px 16px!important;font-size:13px!important;border-radius:12px!important}
.arena[open]{animation:arenaEnter .35s ease-out}
.arena[open] .arena-versus>div:first-child{animation:arenaLeft .55s ease-out}
.arena[open] .arena-versus>div:last-child{animation:arenaRight .55s ease-out}
.arena[open] .arena-versus>b{animation:arenaPulse 1s ease-in-out infinite alternate;color:#ffd675;text-shadow:0 0 15px #ff9e00}
@keyframes arenaEnter{from{opacity:0;transform:scale(.88)}to{opacity:1;transform:scale(1)}}
@keyframes arenaLeft{from{opacity:0;transform:translateX(-35px)}to{opacity:1;transform:translateX(0)}}
@keyframes arenaRight{from{opacity:0;transform:translateX(35px)}to{opacity:1;transform:translateX(0)}}
@keyframes arenaPulse{to{transform:scale(1.15);text-shadow:0 0 24px #ffcf44}}
@media(prefers-reduced-motion:reduce){.arena,.arena *{animation:none!important}}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2120.js'))
copyfile(css,Path('public/style-2120.css'))
entry=html.read_text().replace('app-21111.js','app-2120.js').replace('style-21110.css','style-2120.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.11.11-duel','guindis-v2.12.0').replace('const FILES=[','const FILES=["app-2120.js","style-2120.css",'))

# V2.12.1 remove drink tracking entirely
s=p.read_text()
a=s.index('function drinkSummary(){')
b=s.index('attachDrinkLog();',a)+len('attachDrinkLog();')
s=s[:a]+s[b:]
s=s.replace('+award("🍺","Más tragos registrados",drinkSummary())','')
s=s.replace('<p>🍺 Más tragos registrados: \'+drinkSummary()+\'</p>','')
s=s.replace('<p>🍺 Tragos registrados: \'+drinkSummary()+\'</p>','')
s=s.replace('infracciones y registro de tragos','e infracciones')
assert 'drinkSummary()' not in s
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2121.js'))
entry=html.read_text().replace('app-2120.js','app-2121.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.12.0','guindis-v2.12.1').replace('const FILES=[','const FILES=["app-2121.js",'))

# V2.12.2 team target dropdown
s=p.read_text()
old="mode==='battle'?'<h3>Objetivo de puntos</h3>'+[15,30,50,0].map(n=>btn((target===n?'✓ ':'')+(n?n+' puntos':'Libre'),'target:'+n)).join('')"
assert old in s
s=s.replace(old,"mode==='battle'?teamTargetMenu()")
s=s.replace('15, 30, 50 puntos','15, 20, 30 puntos')
s+='''
function teamTargetMenu(){
 if(![15,20,30,0].includes(target))target=15;
 return '<h3>Objetivo por equipos</h3><select class="classic-target" id="team-target" aria-label="Puntos para ganar por equipos">'+[15,20,30,0].map(n=>'<option value="'+n+'" '+(n===target?'selected':'')+'>'+(n?n+' puntos':'Partida libre')+'</option>').join("")+'</select><p class="muted">Gana el primer equipo que alcance el objetivo.</p>';
}
document.addEventListener("change",e=>{if(e.target.id==="team-target"){const n=Number(e.target.value);if([15,20,30,0].includes(n)){target=n;save();}}});
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2122.js'))
entry=html.read_text().replace('app-2121.js','app-2122.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.12.1','guindis-v2.12.2').replace('const FILES=[','const FILES=["app-2122.js",'))

# V2.12.3 team-only header scoreboard
s=p.read_text()
old='const rows=game.players.map((n,i)=>({n,i,p:game.records?.[i]?.points||0})).sort((a,b)=>b.p-a.p||a.i-b.i);'
assert old in s
s=s.replace(old,'''const rows=game.mode==="battle"?[{n:"GUINDIS",i:-1,p:game.players.reduce((sum,_,i)=>sum+((game.teams?.[i]||"guindi")==="guindi"?(game.records?.[i]?.points||0):0),0)},{n:"PIPARRACOS",i:-2,p:game.players.reduce((sum,_,i)=>sum+(game.teams?.[i]==="piparraco"?(game.records?.[i]?.points||0):0),0)}]:game.players.map((n,i)=>({n,i,p:game.records?.[i]?.points||0})).sort((a,b)=>b.p-a.p||a.i-b.i);''')
s=s.replace('game.teams?.[r.i]==="piparraco"?"green":"red"','(r.i===-2||game.teams?.[r.i]==="piparraco")?"green":"red"')
s=s.replace('el.className="header-score";','el.className="header-score"+(game.mode==="battle"?" team-header":"");')
p.write_text(s)
css.write_text(css.read_text()+"""
.team-header .header-score-player{flex-direction:column;align-items:center;padding:5px 2px;font-weight:800;gap:2px}.team-header .header-score-player span{font-size:clamp(9px,2.5vw,13px)}.team-header .header-score-player b{font-size:25px;line-height:1.1}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2123.js'))
copyfile(css,Path('public/style-2123.css'))
entry=html.read_text().replace('app-2122.js','app-2123.js').replace('style-2120.css','style-2123.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.12.2','guindis-v2.12.3').replace('const FILES=[','const FILES=["app-2123.js","style-2123.css",'))

# V2.13 dedicated duel category
s=p.read_text()
assert 'const cat=id=>' in s
s=s.replace('const cat=id=>','const cat=id=>[32,33,43,47,101,102].includes(id)?"Duelo":',1)
a=s.index('function battleControls(){')
b=s.index('function extras(){',a)
part=s[a:b]
start=part.index('c==="Reto"?')
end=part.index(':c==="Acción gamberra"',start)
part=part[:start]+'''c==="Duelo"?btn("⚔ Iniciar duelo","arena")+btn("Pasar duelo −1","score:-1:pass"):c==="Reto"?btn("Reto superado +2","score:2:reto")+btn("Reto fallido −1","score:-1:failed")+btn("Pasar reto −1","score:-1:pass")'''+part[end:]
s=s[:a]+part+s[b:]
s=s.replace('function duelArena(){if(!game||game.scored)return;','function duelArena(){if(!game||game.scored||cat(game.current)!=="Duelo")return;')
s=s.replace('filter(i=>i!==first);if(!rivals.length)return;','filter(i=>i!==first&&(game.mode!=="battle"||game.teams?.[i]!==game.teams?.[first]));if(!rivals.length){alert("No hay rivales disponibles del equipo contrario.");return;}')
s=s.replace('Duelo ganado</span>','Duelo ganado (solo cartas Duelo)</span>')
s+='''
function markDuelCard(){
 if(app.dataset.screen!=="play"||!game?.current||cat(game.current)!=="Duelo")return;
 if(app.querySelector(".duel-category-label"))return;
 const label=document.createElement("div");label.className="duel-category-label";label.textContent="⚔ DUELO";
 const image=app.querySelector('img[src*="card-'+game.current+'."]');
 if(image)image.before(label);
}
new MutationObserver(markDuelCard).observe(app,{childList:true});
'''
p.write_text(s)
css.write_text(css.read_text()+"""
.duel-category-label{background:linear-gradient(120deg,#30134e,#702d96,#30134e);color:#ffe3a0;border:1px solid #d5aa52;border-radius:8px;text-align:center;font-weight:900;letter-spacing:2px;padding:4px 12px;margin:3px auto;width:max-content}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2130.js'))
copyfile(css,Path('public/style-2130.css'))
entry=html.read_text().replace('app-2123.js','app-2130.js').replace('style-2123.css','style-2130.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.12.3','guindis-v2.13.0').replace('const FILES=[','const FILES=["app-2130.js","style-2130.css",'))

# V2.13.1 integrate duel label into card artwork display
s=p.read_text()
a=s.index('function markDuelCard(){')
b=s.index('new MutationObserver(markDuelCard).observe(app,{childList:true});',a)+len('new MutationObserver(markDuelCard).observe(app,{childList:true});')
s=s[:a]+'''function markDuelCard(){
 if(app.dataset.screen!=="play"||!game?.current||cat(game.current)!=="Duelo")return;
 const image=app.querySelector('img[src*="card-'+game.current+'."]');
 if(!image||image.parentElement.classList.contains("duel-art"))return;
 const wrap=document.createElement("div");wrap.className="duel-art";image.before(wrap);wrap.append(image);
 const label=document.createElement("span");label.className="duel-art-title";label.textContent="DUELO";wrap.append(label);
}
new MutationObserver(markDuelCard).observe(app,{childList:true});
markDuelCard();'''+s[b:]
p.write_text(s)
css.write_text(css.read_text()+"""
.duel-art{position:relative;display:table;margin:0 auto;max-width:100%;line-height:0}
.duel-art>img{display:block;margin:0!important}
.duel-art-title{position:absolute;top:2.1%;left:33%;width:34%;height:6.5%;display:flex;align-items:center;justify-content:center;background:linear-gradient(#8c2119,#47110d);color:#fff8df;font-family:Impact,'Arial Narrow',sans-serif;font-weight:900;font-style:italic;font-size:clamp(12px,3.8dvh,26px);line-height:1;text-shadow:1px 2px #24100a;pointer-events:none}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2131.js'))
copyfile(css,Path('public/style-2131.css'))
entry=html.read_text().replace('app-2130.js','app-2131.js').replace('style-2130.css','style-2131.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.13.0','guindis-v2.13.1').replace('const FILES=[','const FILES=["app-2131.js","style-2131.css",'))

# V2.13.2 apply duel artwork in gallery and play
s=p.read_text()
a=s.index('function markDuelCard(){')
b=s.index('markDuelCard();',a)+len('markDuelCard();')
s=s[:a]+'''function markDuelCard(){
 for(const image of app.querySelectorAll('img[src*="card-"]')){
 const match=image.getAttribute("src").match(/card-([0-9]+)[.]/);
 if(!match||cat(Number(match[1]))!=="Duelo"||image.parentElement.classList.contains("duel-art"))continue;
 const wrap=document.createElement("div");wrap.className="duel-art";image.before(wrap);wrap.append(image);
 const label=document.createElement("span");label.className="duel-art-title";label.textContent="DUELO";wrap.append(label);
 }
}
new MutationObserver(markDuelCard).observe(app,{childList:true,subtree:true});
markDuelCard();'''+s[b:]
p.write_text(s)
css.write_text(css.read_text()+"""
.duel-art-title{top:2.2%;left:35%;width:30%;height:6.7%;font-size:clamp(8px,4.7vw,32px);background:linear-gradient(#a5231c,#77100d);text-shadow:2px 2px #17100a,-1px -1px #17100a}
""")
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2132.js'))
copyfile(css,Path('public/style-2132.css'))
entry=html.read_text().replace('app-2131.js','app-2132.js').replace('style-2131.css','style-2132.css')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.13.1','guindis-v2.13.2').replace('const FILES=[','const FILES=["app-2132.js","style-2132.css",'))

# V2.13.3 group duel cards last in gallery
s=p.read_text()
needle='function render(){'
assert needle in s
s=s.replace(needle,'''function render(){ids.sort((a,b)=>Number(cat(a)==="Duelo")-Number(cat(b)==="Duelo")||a-b);''',1)
s=s.replace('const categories=[...new Set(ids.map(cat))];','const categories=[...new Set(ids.map(cat))].sort((a,b)=>Number(a==="Duelo")-Number(b==="Duelo"));')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2133.js'))
entry=html.read_text().replace('app-2132.js','app-2133.js')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.13.2','guindis-v2.13.3').replace('const FILES=[','const FILES=["app-2133.js",'))

# V2.14 add five illustrated duels
import zipfile
with zipfile.ZipFile('Nuevos_Duelos.zip') as z:
    for n in range(103,108):
        matches=[x for x in z.namelist() if Path(x).name==f'card-{n}.webp']
        assert len(matches)==1, (n,z.namelist())
        data=z.read(matches[0])
        assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
        Path(f'public/assets/card-{n}.webp').write_bytes(data)
assert len(list(Path('public/assets').glob('card-*.webp')))==106
s=p.read_text()
assert 'length:102' in s
s=s.replace('length:102','length:107',1)
s=s.replace('[32,33,43,47,101,102].includes(id)','[32,33,43,47,101,102,103,104,105,106,107].includes(id)')
s=s.replace('cat(Number(match[1]))!=="Duelo"','Number(match[1])>=103||cat(Number(match[1]))!=="Duelo"')
s=s.replace('game.current>=101?"DUELO DE DUROS":"DUELO"','[101,102].includes(game.current)?"DUELO DE DUROS":"DUELO"')
s=s.replace('101 cartas','106 cartas').replace('101 CARTAS','106 CARTAS').replace('Las 101','Las 106')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,Path('public/app-2140.js'))
entry=html.read_text().replace('app-2133.js','app-2140.js').replace('101 cartas','106 cartas').replace('101 CARTAS','106 CARTAS')
html.write_text(entry)
Path('public/menu-272.html').write_text(entry)
sw.write_text(sw.read_text().replace('guindis-v2.13.3','guindis-v2.14.0').replace('length:102','length:107').replace('const FILES=[','const FILES=["app-2140.js",'+','.join('"assets/card-%d.webp"'%n for n in range(103,108))+','))

# V2.15 clean generated publication and rebuild offline cache
import json
root=Path('public')
entry=html.read_text().replace('app-2140.js','app-2150.js').replace('style-2132.css','style-2150.css')
s=p.read_text()
# Only the original five legendary cards are legendary.
s=s.replace('game.current>=96','(game.current>=96&&game.current<=100)')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2150.js')
copyfile(css,root/'style-2150.css')
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
# Preserve source archives and assets; remove only superseded generated JS/CSS.
for q in root.iterdir():
    if re.fullmatch(r'(?:app|style)-[0-9]+\.(?:js|css)',q.name) and q.name not in ('app-2150.js','style-2150.css'):
        if q.name not in entry and q.name not in s:
            q.unlink()
cards={int(q.stem.split('-')[-1]) for q in (root/'assets').glob('card-*.webp')}
assert cards==set(range(1,108))-{77},cards
for q in (root/'assets').glob('card-*.webp'):
    data=q.read_bytes()
    assert data[:4]==b'RIFF' and data[8:12]==b'WEBP',q
# Cache actual published files, not accumulated historical references.
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
sw.write_text('const CACHE="guindis-v2.15.0";const FILES='+json.dumps(files)+''';
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("guindis-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{if(e.request.method!=="GET"||new URL(e.request.url).origin!==self.location.origin)return;if(e.request.mode==="navigate"){e.respondWith(fetch(e.request).catch(()=>caches.match("index.html")));return}e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)))});
''')
subprocess.run(['node','--check',str(sw)],check=True)
print("V2.15 validated:",len(cards),"cards;",len(files),"offline resources")


# Restore V2.15 visual design with fresh cache version
sw.write_text(sw.read_text().replace('guindis-v2.15.0','guindis-v2.15.1-restored'))

# V2.16 interactive dice cards
with zipfile.ZipFile('Nuevos_Dados.zip') as z:
    for n in range(108,112):
        matches=[x for x in z.namelist() if Path(x).name==f'card-{n}.webp']
        assert len(matches)==1,(n,z.namelist())
        data=z.read(matches[0])
        assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
        (root/'assets'/f'card-{n}.webp').write_bytes(data)
assert len(list((root/'assets').glob('card-*.webp')))==110
s=p.read_text().replace('length:107','length:111',1).replace('const cat=id=>','const cat=id=>id>=108?"Bebida":',1).replace('106 cartas','110 cartas').replace('106 CARTAS','110 CARTAS')
s=s.replace('game.current=game.deck.pop();','game.current=game.deck.pop();game.diceResult=null;',1)
s+='''
let diceDelay=null,diceKey=null;
function mountDice(){
 const key=app.dataset.screen==="play"&&game&&game.current>=108&&game.current<=111&&!game.diceResult?game.current+":"+game.turn+":"+game.stats?.drawn:null;
 if(key===diceKey)return;
 clearTimeout(diceDelay);diceKey=key;
 if(key!==null)diceDelay=setTimeout(()=>{if(app.dataset.screen==="play"&&game&&key===game.current+":"+game.turn+":"+game.stats?.drawn&&!game.diceResult)openDice()},2000);
}
function openDice(){
 const active=app.dataset.screen==="play"&&game&&game.current>=108&&game.current<=111;
 if(!active)return;
 if(game.diceResult||document.querySelector(".dice-dialog"))return;
 const d=document.createElement("dialog");d.className="dice-dialog";
 d.innerHTML='<h2>🎲 ¡AGITA EL MÓVIL!</h2><div class="dice-face" data-value="5"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><p>Agita el móvil para tirar el dado</p><button class="dice-enable">Activar movimiento</button><button class="dice-roll">Tirar dado</button><button class="dice-close">Pasar carta</button>';
 document.body.append(d);
 let done=false,rolling=false,last=0,timer;
 const face=d.querySelector(".dice-face"),msg=d.querySelector("p");
 function cleanup(){window.removeEventListener("devicemotion",motion);clearInterval(timer)}
 function roll(){if(done||rolling)return;rolling=true;face.classList.add("rolling");cleanup();let n=0;timer=setInterval(()=>{face.dataset.value=1+Math.floor(Math.random()*6);if(++n>=12){clearInterval(timer);const a=new Uint32Array(1);crypto.getRandomValues(a);const result=1+Math.floor(a[0]/4294967296*6);done=true;game.diceResult=result;save();face.dataset.value=result;face.classList.remove("rolling");msg.textContent=(game.current<=109?"Tus tragos: ":"Tragos para repartir: ")+result+" · Puedes pasar o elegir sin alcohol.";d.querySelector(".dice-close").textContent="Continuar";d.querySelector(".dice-roll").disabled=true;d.querySelector(".dice-enable").disabled=true;if(navigator.vibrate)navigator.vibrate(150)}},85)}
 function motion(e){const a=e.acceleration;if(!a)return;const m=Math.hypot(a.x||0,a.y||0,a.z||0);if(m>13&&Date.now()-last>500){last=Date.now();roll()}}
 d.querySelector(".dice-enable").onclick=async()=>{try{if(typeof DeviceMotionEvent==="undefined")throw Error();if(typeof DeviceMotionEvent.requestPermission==="function"&&await DeviceMotionEvent.requestPermission()!=="granted")throw Error();window.addEventListener("devicemotion",motion);msg.textContent="¡Agita el móvil!"}catch{msg.textContent="Movimiento no disponible. Usa Tirar dado."}};
 d.querySelector(".dice-roll").onclick=roll;
 d.querySelector(".dice-close").onclick=()=>d.close();
 d.addEventListener("close",()=>{cleanup();if(!done){game.diceResult=-1;save()}d.remove()});
 d.showModal();if(typeof DeviceMotionEvent!=="undefined"&&typeof DeviceMotionEvent.requestPermission!=="function"){window.addEventListener("devicemotion",motion);d.querySelector(".dice-enable").hidden=true}
}
new MutationObserver(mountDice).observe(app,{childList:true});
mountDice();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2160.js')
css.write_text(css.read_text()+"""
.dice-dialog{width:min(88vw,420px);box-sizing:border-box;text-align:center;background:radial-gradient(ellipse,#572c13,#160b06);color:#fff3ce;border:3px solid #e8b94f;border-radius:20px;padding:20px;box-shadow:0 0 25px #e7ae4555}
.dice-dialog::backdrop{background:#000c}.dice-face{font-size:120px;line-height:1.2;color:#ffe9af;text-shadow:0 4px 12px #000}.dice-dialog button{display:block;width:100%;margin:8px 0;padding:12px;border:1px solid #e8b94f;border-radius:9px;background:#563016;color:white;font-weight:bold}
""")
copyfile(css,root/'style-2160.css')
entry=html.read_text().replace('app-2150.js','app-2160.js').replace('style-2150.css','style-2160.css').replace('106 cartas','110 cartas')
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.15.1-restored','guindis-v2.16.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)

# V2.16.1 premium dice
css.write_text(css.read_text()+"""
.dice-dialog{background:radial-gradient(ellipse at 50% 35%,#81501c,#261208 60%,#100704);box-shadow:inset 0 0 0 3px #58330c,0 0 35px #e7ae4566}
.dice-face{width:136px;height:136px;margin:26px auto 30px;box-sizing:border-box;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(3,1fr);place-items:center;padding:15px;border:3px solid #fff4c9;border-radius:25px;background:linear-gradient(145deg,#fffef2,#f4dca3 65%,#cda45c);box-shadow:inset 0 0 10px #fff,5px 8px 0 #a67b36,8px 13px 0 #66451c,12px 22px 24px #000b;transform:rotate(-8deg)}
.dice-face i{width:21px;height:21px;border-radius:50%;background:radial-gradient(circle at 65% 70%,#604129,#211109 75%);box-shadow:inset 1px 3px 4px #0009,0 1px 1px #fff9;visibility:hidden}
.dice-face[data-value="1"] i:nth-child(5),.dice-face[data-value="2"] i:is(:nth-child(1),:nth-child(9)),.dice-face[data-value="3"] i:is(:nth-child(1),:nth-child(5),:nth-child(9)),.dice-face[data-value="4"] i:is(:nth-child(1),:nth-child(3),:nth-child(7),:nth-child(9)),.dice-face[data-value="5"] i:is(:nth-child(1),:nth-child(3),:nth-child(5),:nth-child(7),:nth-child(9)),.dice-face[data-value="6"] i:is(:nth-child(1),:nth-child(3),:nth-child(4),:nth-child(6),:nth-child(7),:nth-child(9)){visibility:visible}
.dice-face.rolling{animation:diceTumble .25s infinite alternate ease-in-out}@keyframes diceTumble{from{transform:translateY(-12px) rotate(-24deg) scale(.93)}to{transform:translateY(4px) rotate(25deg) scale(1.05)}}
.dice-dialog .dice-roll{background:linear-gradient(#729d25,#274a09);border:2px solid #f6d078}.dice-dialog .dice-close{background:#28160e}.dice-dialog button[hidden]{display:none}
@media(prefers-reduced-motion:reduce){.dice-face.rolling{animation:none}}
""")
copyfile(css,root/'style-2161.css')
copyfile(p,root/'app-2161.js')
entry=html.read_text().replace('app-2160.js','app-2161.js').replace('style-2160.css','style-2161.css')
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.16.0','guindis-v2.16.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)

# V2.16.2 ensure new dice cards are included in collection and grouped with beverages
s=p.read_text()
s=s.replace('ids.sort((a,b)=>Number(cat(a)==="Duelo")-Number(cat(b)==="Duelo")||a-b);','ids.sort((a,b)=>{const order=["Prohibición","Cambio de reglas","Reto","Bebida","Yo nunca","Acción gamberra","Especial","Duelo"];return order.indexOf(cat(a))-order.indexOf(cat(b))||a-b});')
# The collection and game share the same canonical card IDs.
s=s.replace('const categories=[...new Set(ids.map(cat))]','const categories=[...new Set(ids.map(cat))]')
s=s.replace('function render(){','function render(){for(const id of [108,109,110,111])if(!ids.includes(id))ids.push(id);',1)
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2162.js')
entry=html.read_text().replace('app-2161.js','app-2162.js')
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.16.1','guindis-v2.16.2')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)


# V2.16.3 duel loser penalty and rules
s=p.read_text()
needle='game.records[i].points+=3;'
assert needle in s
s=s.replace(needle,needle+'const loser=i===first?Number(d.querySelector("select").value):first;game.records[loser].points-=1;if(game.mode==="battle")game.score[game.teams?.[loser]||"guindi"]-=1;',1)
s=s.replace('<p>3 puntos en juego</p>','<p>Ganador +3 puntos · Perdedor −1 punto</p>')
needle='<b>+3</b></div>'
a=s.index('function scoringHelp(){')
b=s.index('function attachScoringHelp(){',a)
part=s[a:b]
assert needle in part
part=part.replace(needle,needle+'<div><span>Duelo perdido</span><b class="negative">−1</b></div>',1)
part=part.replace('En duelos puntúa el ganador.','En duelos el ganador suma 3 puntos y el perdedor resta 1.')
s=s[:a]+part+s[b:]
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2163.js')
entry=html.read_text().replace('app-2162.js','app-2163.js')
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.16.2','guindis-v2.16.3')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.18: persistent beverage ledger, delayed recipient selection and team totals.
s=p.read_text()
needle='game.current=game.deck.pop();'
assert needle in s
# Every entry is attached to one draw. Undo uses the existing serialized game.
s=s.replace('game.wild[game.turn]--;','delete game.drinkLedger?.[drinkKey()];game.wild[game.turn]--;')
# Hook dice completion, even when resuming an existing game.
s=s.replace('d.remove()});\n d.showModal();','d.remove();mountDrinkLedger()});\n d.showModal();')
# Insert summary inside existing final screens without touching points.
s=s.replace('function finalStats(){','function finalStats(){',1)
s=s.replace('+btn("VOLVER AL INICIO","home","primary")+','+drinkFinal()+btn("VOLVER AL INICIO","home","primary")+')
s+='''
let drinkTimer=null,drinkScheduled=null;
function drinkKey(){return [game?.stats?.drawn||0,game?.turn,game?.current].join(":")}
function drinkLedger(){return game.drinkLedger??={}}
function drinkTotals(){
 const out=game.players.map(()=>0);
 for(const entry of Object.values(game.drinkLedger||{}))for(const [i,n] of Object.entries(entry))if(Number.isInteger(+i)&&+i>=0&&+i<out.length&&Number.isFinite(n))out[+i]+=n;
 return out;
}
function drinkRecord(key,counts){
 if(!game||key!==drinkKey()||Object.hasOwn(drinkLedger(),key))return;
 drinkLedger()[key]=counts;save();mountDrinkLedger();
}
function drinkRule(){
 const id=game.current,t=game.turn,all=game.players.map((_,i)=>i),one=i=>({[i]:1});
 if(id===51)return {auto:one(t)};
 if(id===52)return {amount:2,title:"¿A quién envías los tragos?",pool:all.filter(i=>i!==t)};
 if(id===53)return {amount:1,title:"¿Con quién brindas?",pool:all.filter(i=>i!==t),base:one(t)};
 if(id===54)return {auto:Object.fromEntries(all.map(i=>[i,1]))};
 if(id===55||id===56)return {auto:Object.fromEntries(all.filter(i=>(game.teams?.[i]||"guindi")===(id===55?"guindi":"piparraco")).map(i=>[i,1]))};
 if(id===57||id===58)return {amount:1,title:"¿Quién recibe el trago?",pool:all.filter(i=>i!==t)};
 if(id>=59&&id<=64)return {amount:1,title:({59:"¿Quién está a tu izquierda?",60:"¿Quién está a tu derecha?",61:"¿Quién es el más joven?",62:"¿Quién es el más mayor?",63:"¿Quién llegó el último?",64:"¿Quién cumple años antes?"})[id],pool:all.filter(i=>id>=61||i!==t)};
 if(id===65)return {auto:{}};
 if(id>=108&&id<=111&&game.diceResult>0)return id<=109?{auto:{[t]:game.diceResult}}:{amount:game.diceResult,title:"¿A quién envías los tragos?",pool:all.filter(i=>i!==t)};
 return null;
}
function drinkDialog(rule,key){
 if(!game||key!==drinkKey()||Object.hasOwn(drinkLedger(),key)||document.querySelector("dialog[open]"))return;
 const d=document.createElement("dialog");d.className="dice-dialog drink-assign";const picked={};
 d.innerHTML="<h2></h2><p class='drink-progress'></p><div class='drink-players'></div><p class='drink-note'>Registro de juego, también válido para bebidas sin alcohol.</p><button class='drink-confirm'>Confirmar asignación</button><button class='drink-back'>Volver a la carta</button>";
 d.querySelector("h2").textContent=rule.title;
 const list=d.querySelector(".drink-players"),ok=d.querySelector(".drink-confirm");
 function paint(){
 const total=Object.values(picked).reduce((a,b)=>a+b,0);
 d.querySelector(".drink-progress").textContent=total+" / "+rule.amount+" asignados";
 ok.disabled=total!==rule.amount;
 list.replaceChildren();
 for(const i of rule.pool){
 const row=document.createElement("div");row.className="drink-player";
 const label=document.createElement("span");label.textContent=game.players[i];
 const minus=document.createElement("button"),plus=document.createElement("button"),num=document.createElement("b");
 minus.textContent="−";plus.textContent="+";num.textContent=picked[i]||0;
 minus.disabled=!picked[i];plus.disabled=total>=rule.amount;
 minus.onclick=()=>{picked[i]--;paint()};plus.onclick=()=>{picked[i]=(picked[i]||0)+1;paint()};
 row.append(label,minus,num,plus);list.append(row);
 }
 }
 ok.onclick=()=>{if(key!==drinkKey())return;const counts={...rule.base};for(const [i,n] of Object.entries(picked))counts[i]=(counts[i]||0)+n;drinkRecord(key,counts);d.close()};
 d.querySelector(".drink-back").onclick=()=>d.close();
 d.addEventListener("close",()=>{d.remove();mountDrinkLedger()});
 document.body.append(d);paint();d.showModal();
}
function drinkFinal(){
 if(!game?.players?.length)return "";
 const counts=drinkTotals(),row=(i)=>"<div class='drink-stat-row'><span>"+esc(game.players[i])+"</span><b>"+counts[i]+"</b></div>";
 const group=(team,label)=>{const ix=game.players.map((_,i)=>i).filter(i=>(game.teams?.[i]||"guindi")===team);return "<div class='drink-team "+team+"'><h4>"+label+" · "+ix.reduce((n,i)=>n+counts[i],0)+"</h4>"+ix.map(row).join("")+"</div>"};
 return "<section class='drink-final'><h3>REGISTRO DE TRAGOS</h3><p>Total: "+counts.reduce((a,b)=>a+b,0)+"</p>"+(game.mode==="battle"?group("guindi","GUINDIS")+group("piparraco","PIPARRACOS"):game.players.map((_,i)=>row(i)).join(""))+"<small>Asignaciones de juego; no verifican consumo real ni suman puntos.</small></section>";
}
function mountDrinkLedger(){
 if(!game?.players?.length||app.dataset.screen!=="play"||!game.current){clearTimeout(drinkTimer);drinkScheduled=null;return}
 const key=drinkKey(),rule=drinkRule(),existing=Object.hasOwn(drinkLedger(),key);
 if(rule&&!existing&&rule.auto){drinkRecord(key,rule.auto);return}
 let box=app.querySelector(".drink-live");
 if(!box){box=document.createElement("details");box.className="drink-live tool-panel";box.innerHTML="<summary>Registro de tragos</summary><div class='drink-live-content'></div><button class='drink-reopen' type='button'>Asignar tragos</button>";(app.querySelector(".extras")||app).append(box)}
 const content=box.querySelector(".drink-live-content"),summary=drinkFinal();
 if(content.dataset.summary!==summary){content.dataset.summary=summary;content.innerHTML=summary}
 const reopen=box.querySelector(".drink-reopen");reopen.hidden=!(rule&&!existing&&!rule.auto);
 reopen.onclick=()=>drinkDialog(rule,key);
 if(!rule||existing||rule.auto)return;
 if(drinkScheduled===key)return;
 clearTimeout(drinkTimer);drinkScheduled=key;
 drinkTimer=setTimeout(()=>{if(app.dataset.screen==="play"&&game&&drinkKey()===key&&!Object.hasOwn(drinkLedger(),key))drinkDialog(rule,key)},2000);
}
new MutationObserver(mountDrinkLedger).observe(app,{childList:true});
mountDrinkLedger();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2180.js')
css.write_text(css.read_text()+"""
.drink-assign .drink-player{display:grid;grid-template-columns:1fr 42px 32px 42px;align-items:center;gap:6px;margin:6px 0;padding:5px;border-bottom:1px solid #a87c40}.drink-assign .drink-player span{text-align:left;overflow-wrap:anywhere}.drink-assign .drink-player button{padding:8px;margin:0}.drink-assign .drink-players{max-height:42vh;overflow:auto}.drink-assign button:disabled{opacity:.45}.drink-note,.drink-final small{font-size:12px;color:#d4bf96}.drink-final{margin:12px 0;padding:10px;border:1px solid #b78b40;border-radius:12px;background:#1a110c;color:#ffe7ac}.drink-stat-row{display:flex;justify-content:space-between;padding:5px 8px;gap:10px}.drink-team{margin:8px 0;padding:8px;border-radius:10px}.drink-team.guindi{background:#48191f}.drink-team.piparraco{background:#233b19}.drink-live{margin:8px 0}.drink-live button[hidden]{display:none}
""")
copyfile(css,root/'style-2180.css')
entry=html.read_text().replace('app-2163.js','app-2180.js').replace('style-2162.css','style-2180.css').replace('style-2161.css','style-2180.css')
assert 'app-2180.js' in entry and 'style-2180.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.16.3','guindis-v2.18.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.18.1 use original portraits in the active player's banner
s=p.read_text()
needle="${game.teams?.[game.turn]===\"piparraco\"?\"🫑\":\"🌶️\"}"
assert needle in s, "Active player emoji not found"
s=s.replace(needle,"<img class=\"turn-avatar\" src=\"assets/avatar-${game.teams?.[game.turn]===\"piparraco\"?\"piparraco\":\"guindi\"}.png\" alt=\"\">",1)
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2181.js')
css.write_text(css.read_text()+"""
.turn-banner h1{display:flex;align-items:center;justify-content:center;gap:.22em}
.turn-banner h1 .turn-avatar{display:inline-block;width:1.55em;height:1.55em;object-fit:contain;flex:0 0 auto;margin:0;vertical-align:middle;border:0;box-shadow:none;background:none;border-radius:0}
""")
copyfile(css,root/'style-2181.css')
entry=html.read_text().replace('app-2180.js','app-2181.js').replace('style-2180.css','style-2181.css')
assert 'app-2181.js' in entry and 'style-2181.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.18.0','guindis-v2.18.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.19 Gran Final
s=p.read_text()
needle='game.records[loser].points-=1;'
assert needle in s
s=s.replace(needle,needle+'game.records[i].duelsWon=(game.records[i].duelsWon||0)+1;game.records[loser].duelsLost=(game.records[loser].duelsLost||0)+1;',1)
# Preserve exact settings at game creation for rematches.
needle='game={teams:names.map'
assert needle in s
s=s.replace(needle,'game={rematchExcluded:[...excluded],teams:names.map',1)
s=s.replace('function finalStats(){','function previousFinalStats(){',1)
s=s.replace('gameTone(!game.current?"win":now<old?"down":"up")','if(game.current)gameTone(now<old?"down":"up")',1)
s+='''
let grandFinalGame=null;
function finalStats(){
 const rows=game.players.map((name,i)=>({name,i,team:game.teams?.[i]||"guindi",p:game.records?.[i]?.points||0,w:game.records?.[i]?.duelsWon||0,l:game.records?.[i]?.duelsLost||0,r:Math.max(0,(game.records?.[i]?.retos||0)-(game.records?.[i]?.duelsWon||0))})).sort((a,b)=>b.p-a.p||a.i-b.i);
 const teamMode=game.mode==="battle",a=game.score?.guindi||0,b=game.score?.piparraco||0;
 const tied=teamMode?a===b:rows.filter(x=>x.p===rows[0].p).length>1;
 const winners=rows.filter(x=>x.p===rows[0].p);
 const portrait=(t)=>'<img class="gf-avatar" src="assets/avatar-'+(t==="piparraco"?"piparraco":"guindi")+'.png" alt="">';
 const namesOf=rs=>rs.map(x=>esc(x.name)).join(", ");
 const award=(label,icon,rs)=>'<div class="gf-award"><span class="gf-icon">'+icon+'</span><small>'+label+'</small><div class="gf-award-avatars">'+rs.slice(0,4).map(x=>portrait(x.team)).join("")+'</div><strong>'+(rs.length?namesOf(rs):"Sin registro")+'</strong></div>';
 const best=k=>{const m=Math.max(0,...rows.map(x=>x[k]));return m?rows.filter(x=>x[k]===m):[]};
 const tile=(n,l)=>'<div><b>'+n+'</b><small>'+l+'</small></div>';
 const teamTile=(t,l,n,win)=>'<div class="gf-team '+t+(win?" gf-winning":"")+'">'+portrait(t)+'<small>'+l+'</small><b class="gf-points">'+n+'</b><small>PTS</small></div>';
 const header=teamMode?'<div class="gf-teams">'+teamTile("guindi","GUINDIS",a,a>b)+'<b>VS</b>'+teamTile("piparraco","PIPARRACOS",b,b>a)+'</div>':'<div class="gf-winner-avatars">'+winners.slice(0,4).map(x=>portrait(x.team)).join("")+'</div><h2>'+namesOf(winners)+'</h2><b class="gf-points">'+rows[0].p+'</b><small> PTS</small>';
 const counts=drinkTotals(),total=counts.reduce((x,y)=>x+y,0);
 const drinkRow=x=>'<div class="gf-drink-row">'+portrait(x.team)+'<span>'+esc(x.name)+'</span><b>'+counts[x.i]+'</b></div>';
 const group=(t,l)=>{const rs=rows.filter(x=>x.team===t);return '<div class="gf-drink-team '+t+'"><h4>'+l+' · '+rs.reduce((n,x)=>n+counts[x.i],0)+'</h4>'+rs.map(drinkRow).join("")+'</div>'};
 const drink='<section class="gf-section"><h3>REGISTRO DE TRAGOS</h3><div class="gf-total"><b>'+total+'</b><small> asignaciones registradas</small></div>'+(teamMode?'<div class="gf-drink-teams">'+group("guindi","GUINDIS")+group("piparraco","PIPARRACOS")+'</div>':rows.map(drinkRow).join(""))+'<p class="gf-note">Registro de juego, también válido para bebidas sin alcohol. No suma puntos ni verifica consumo real.</p></section>';
 return '<section class="grand-final"><header class="gf-hero"><div class="gf-confetti" aria-hidden="true">'+Array.from({length:24},(_,i)=>'<i style="--x:'+((i*37)%100)+'%;--delay:'+(i%7)*.12+'s;--rot:'+(i*47)+'deg"></i>').join("")+'</div><small>★ GUINDIS VS PIPARRACOS ★</small><div class="gf-trophy" aria-hidden="true">🏆</div><h1>'+(tied?"¡EMPATE!":teamMode?a>b?"¡GUINDIS CAMPEONES!":"¡PIPARRACOS CAMPEONES!":"¡CAMPEÓN!")+'</h1>'+header+'</header><section class="gf-section"><h3>CLASIFICACIÓN FINAL</h3>'+rows.map((x,j)=>'<div class="gf-rank '+(x.p===rows[0].p?"gf-first":"")+'"><span class="gf-place">'+(rows.findIndex(y=>y.p===x.p)+1)+'</span>'+portrait(x.team)+'<div class="gf-name"><strong>'+esc(x.name)+'</strong><small>Duelos: '+x.w+' G / '+x.l+' P</small></div><b class="gf-points '+(x.p<0?"gf-negative":"")+'">'+x.p+'</b><small>pts</small></div>').join("")+'</section><section class="gf-section"><h3>PREMIOS DE LA PARTIDA</h3><div class="gf-awards">'+award("MVP","🏆",winners)+award("Más retos","⚡",best("r"))+award("Más duelos ganados","⚔",best("w"))+'</div></section><section class="gf-section"><h3>LA PARTIDA EN NÚMEROS</h3><div class="gf-numbers">'+tile(game.stats?.drawn||0,"Cartas")+tile(game.stats?.completed||0,"Retos puntuados")+tile(game.stats?.wildUsed||0,"Comodines")+tile(game.rules?.length||0,"Reglas activas")+'</div></section>'+drink+'<button type="button" class="gf-rematch">⚔ JUGAR REVANCHA</button>'+btn("VOLVER AL INICIO","home","primary")+'</section>';
}
function mountGrandFinal(){
 const el=app.querySelector(".grand-final");if(!el){grandFinalGame=null;return}
 if(grandFinalGame!==game){grandFinalGame=game;gameTone("win");
 if(!window.matchMedia("(prefers-reduced-motion: reduce)").matches)for(const node of el.querySelectorAll(".gf-points")){const end=Number(node.textContent);if(!Number.isFinite(end))continue;const begin=performance.now();const tick=now=>{if(!node.isConnected)return;const f=Math.min(1,(now-begin)/650);node.textContent=Math.round(end*(1-Math.pow(1-f,3)));if(f<1)requestAnimationFrame(tick)};requestAnimationFrame(tick)}
 }
 const button=el.querySelector(".gf-rematch");button.onclick=()=>{
 if(!confirm("¿Jugar otra partida con los mismos jugadores y configuración?"))return;
 names=[...game.players];teams=[...(game.teams||[])];mode=game.mode;target=game.target??target;excluded=[...(game.rematchExcluded??excluded)];grandFinalGame=null;start();
 };
}
new MutationObserver(mountGrandFinal).observe(app,{childList:true});
mountGrandFinal();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2190.js')
css.write_text(css.read_text()+"""
.grand-final{max-width:620px;width:100%;margin:auto;box-sizing:border-box;padding:10px;color:#ffe4a0;text-align:center;background:#130d08;border:1px solid #af853b;border-radius:20px;overflow:hidden}
.gf-hero{position:relative;overflow:hidden;padding:14px 6px;background:radial-gradient(ellipse at 50% 20%,#67431a,#1b1108 70%);border:1px solid #a87b32;border-radius:14px}.gf-hero h1{font-size:clamp(23px,6vw,36px);margin:5px 0;color:#ffdf8a;font-style:italic}.gf-hero h2{margin:4px 0;overflow-wrap:anywhere}.gf-trophy{font-size:58px;line-height:1.2;animation:gfGlow 1.8s ease-in-out infinite alternate}.gf-avatar{width:38px;height:38px;object-fit:contain;flex-shrink:0}.gf-winner-avatars .gf-avatar,.gf-team .gf-avatar{width:65px;height:65px}.gf-winner-avatars{display:flex;justify-content:center;flex-wrap:wrap}.gf-hero .gf-points{font-size:36px;color:#ffdd79}.gf-teams{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:6px}.gf-team{padding:10px 4px;border-radius:12px;display:flex;flex-direction:column;align-items:center;min-width:0}.gf-team small{font-size:clamp(9px,2.7vw,13px)}.gf-team.guindi,.gf-drink-team.guindi{background:#45191c}.gf-team.piparraco,.gf-drink-team.piparraco{background:#253a16}.gf-winning{border:2px solid #e6bf63}.gf-section{margin:12px 0;padding:8px;background:#1f150d;border:1px solid #725327;border-radius:12px}.gf-section h3{margin:3px 0 8px;font-size:14px;letter-spacing:.7px;color:#eac478}.gf-rank{display:flex;align-items:center;gap:6px;padding:5px;margin:4px 0;background:#2c2014;border-radius:8px;text-align:left}.gf-first{background:#493214}.gf-place{min-width:20px;text-align:center;color:#e5bc66;font-weight:bold}.gf-name{flex:1;min-width:0;overflow-wrap:anywhere}.gf-name small,.gf-award small,.gf-numbers small{display:block;color:#d4bf96;font-size:11px}.gf-rank .gf-points{font-size:20px}.gf-negative{color:#ff9186!important}.gf-awards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.gf-award:last-child:nth-child(odd){grid-column:1/-1}.gf-award{padding:9px 5px;background:#302113;border:1px solid #8a6530;border-radius:10px;overflow-wrap:anywhere}.gf-icon{font-size:23px;display:block}.gf-award-avatars{display:flex;justify-content:center;flex-wrap:wrap}.gf-award-avatars .gf-avatar{width:28px;height:28px}.gf-numbers{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}.gf-numbers>div{background:#302113;border-radius:8px;padding:7px 2px}.gf-numbers b,.gf-total b{display:block;font-size:24px}.gf-drink-row{display:flex;align-items:center;text-align:left;gap:6px;padding:4px}.gf-drink-row span{flex:1;min-width:0;overflow-wrap:anywhere}.gf-drink-row .gf-avatar{width:25px;height:25px}.gf-drink-teams{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}.gf-drink-team{padding:5px;border-radius:8px;min-width:0}.gf-drink-team h4{font-size:12px;margin:4px 0}.gf-note{font-size:11px;color:#c5b28a;margin:8px 0 0}.grand-final button{width:100%;margin:5px 0}.grand-final .gf-rematch{background:linear-gradient(#a92c20,#66110b)!important;border:2px solid #e9bd64!important;color:#fff4d1;font-weight:900}.gf-confetti{position:absolute;inset:0;pointer-events:none;overflow:hidden}.gf-confetti i{position:absolute;left:var(--x);top:-12px;width:5px;height:10px;background:#e8bc5c;animation:gfFall 1.6s var(--delay) both ease-in}.gf-section{animation:gfEnter .35s ease-out both}@keyframes gfFall{to{transform:translateY(350px) rotate(var(--rot));opacity:0}}@keyframes gfGlow{to{filter:drop-shadow(0 0 12px #e8b44e)}}@keyframes gfEnter{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}@media(prefers-reduced-motion:reduce){.grand-final *{animation:none!important}}
""")
copyfile(css,root/'style-2190.css')
entry=html.read_text().replace('app-2181.js','app-2190.js').replace('style-2181.css','style-2190.css')
assert 'app-2190.js' in entry and 'style-2190.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.18.1','guindis-v2.19.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.19.1 unified branded confirmations and notices
s=p.read_text()
# Keep synchronous control flow in existing click handlers: replay only after approval.
s=re.sub(r'(?<![\w.])confirm\s*\(', 'gvConfirm(', s)
s=re.sub(r'(?<![\w.])alert\s*\(', 'gvAlert(', s)
s+='''
var gvActiveButton=null,gvApproved=null;
function gvDialog(message,yes,no,options={}){
 if(document.querySelector(".gv-modal"))return;
 const d=document.createElement("dialog");d.className="gv-modal gv-confirm";
 d.innerHTML='<section><div class="gv-portraits"><img src="assets/avatar-guindi.png" alt=""><img src="assets/avatar-piparraco.png" alt=""></div><h2>GUINDIS VS PIPARRACOS TE DICE</h2><h3></h3><button type="button" class="gv-yes"></button><button type="button" class="gv-no">Cancelar</button></section>';
 d.querySelector("h3").textContent=String(message);
 const accept=d.querySelector(".gv-yes"),cancel=d.querySelector(".gv-no");
 accept.textContent=options.accept||"Aceptar";cancel.hidden=!no;
 let settled=false;const finish=ok=>{if(settled)return;settled=true;d.close();d.remove();if(ok)yes?.();else no?.()};
 accept.onclick=()=>finish(true);cancel.onclick=()=>finish(false);
 d.addEventListener("cancel",e=>{e.preventDefault();finish(false)});
 document.body.append(d);d.showModal();(no?cancel:accept).focus();
}
function gvAlert(message){gvDialog(message,()=>{},null,{accept:"Entendido"})}
function gvConfirm(message){
 const button=gvActiveButton,gameAtRequest=game,state=game?JSON.stringify(game):null;
 if(gvApproved&&gvApproved.button===button&&gvApproved.message===String(message)){gvApproved=null;return true}
 if(!button){gvAlert(message);return false}
 gvDialog(message,()=>{if(!button.isConnected||game!==gameAtRequest||(game&&JSON.stringify(game)!==state))return;gvApproved={button,message:String(message)};try{button.click()}finally{gvApproved=null}},()=>button.focus(),{accept:"Confirmar"});
 return false;
}
document.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;gvActiveButton=b;queueMicrotask(()=>{if(gvActiveButton===b)gvActiveButton=null})},true);
'''
# Existing new-game dialog uses the same shared visual language.
s=s.replace('<h2>GUINDIS VS PIPARRACOS</h2><h3>¿Nueva partida?</h3>','<h2>GUINDIS VS PIPARRACOS TE DICE</h2><h3>¿Nueva partida?</h3>')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2191.js')
css.write_text(css.read_text()+"""
dialog.gv-modal.gv-confirm{position:fixed;inset:0;margin:auto;padding:0;width:min(90vw,360px);height:max-content;max-height:88dvh;overflow:auto;background:transparent;border:0;color:#fff0ce;box-shadow:none;display:none}
dialog.gv-modal.gv-confirm[open]{display:block;animation:arenaEnter .25s ease-out}
dialog.gv-modal::backdrop{background:#000c;backdrop-filter:blur(3px)}
dialog.gv-modal.gv-confirm section{width:100%;margin:0;padding:20px 16px}
.gv-modal .gv-portraits{display:flex;justify-content:center;gap:8px}.gv-modal h2{font-size:16px;letter-spacing:1px;line-height:1.3}.gv-modal h3{font-size:20px;line-height:1.35;overflow-wrap:anywhere}.gv-modal .gv-no[hidden]{display:none!important}.gv-modal .gv-no{background:#25180e;color:#ffe5a0;border:1px solid #a87b32;border-radius:12px}
""")
copyfile(css,root/'style-2191.css')
entry=html.read_text().replace('app-2190.js','app-2191.js').replace('style-2190.css','style-2191.css')
assert 'app-2191.js' in entry and 'style-2191.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.19.0','guindis-v2.19.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.19.2 compact final screen and expandable standings
s=p.read_text()
a=s.rindex('function finalStats(){')
b=s.index('function mountGrandFinal(){',a)
part=s[a:b]
needle='<section class="gf-section"><h3>CLASIFICACIÓN FINAL</h3>'+ "'+rows.map"
# Keep the existing ranking renderer, but wrap the rows in native accessible details.
old='class="gf-section"><h3>CLASIFICACIÓN FINAL</h3>'
assert old in part
part=part.replace(old,'class="gf-section gf-ranking"><details '+ "'+(rows.length<=4?'open':'')+'" + '><summary>CLASIFICACIÓN FINAL <small>'+ "'+rows.length+'" +' jugadores</small></summary>',1)
old="+'</section><section class=\"gf-section\"><h3>PREMIOS DE LA PARTIDA"
assert old in part
part=part.replace(old,"+'</details></section><section class=\"gf-section\"><h3>PREMIOS DE LA PARTIDA",1)
old='const drinkRow=x=>'
assert old in part
part=part.replace(old,'const maxDrink=Math.max(0,...counts),most=rows.filter(x=>maxDrink>0&&counts[x.i]===maxDrink);const drinkRows=[...rows].sort((x,y)=>counts[y.i]-counts[x.i]||x.i-y.i);const drinkRow=x=>',1)
old='const rs=rows.filter(x=>x.team===t);'
part=part.replace(old,'const rs=drinkRows.filter(x=>x.team===t);',1)
part=part.replace('rows.map(drinkRow).join("")','drinkRows.map(drinkRow).join("")')
old='asignaciones registradas</small></div>'
assert old in part
part=part.replace(old,'asignaciones registradas</small></div>'+ "'+(most.length?'<div class=\"gf-drink-max\"><small>Mayor número de tragos asignados</small><strong>'+namesOf(most)+' · '+maxDrink+'</strong></div>':'<div class=\"gf-drink-max\"><small>Mayor número de tragos asignados</small><strong>Sin registro</strong></div>')+'",1)
# Collapse the individual drink breakdown as well for larger groups.
old="(teamMode?'<div class=\"gf-drink-teams\">'"
assert old in part
part=part.replace(old,"(rows.length>4?'<details class=\"gf-drink-details\"><summary>Ver desglose por jugador</summary>':'')+"+old,1)
old="+'<p class=\"gf-note\">"
assert old in part
part=part.replace(old,"+(rows.length>4?'</details>':'')+'<p class=\"gf-note\">",1)
s=s[:a]+part+s[b:]
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2192.js')
css.write_text(css.read_text()+"""
.grand-final{padding:7px}.gf-hero{padding:7px 5px}.gf-trophy{font-size:38px}.gf-hero h1{font-size:clamp(20px,5vw,29px);margin:2px 0}.gf-hero h2{font-size:21px;margin:2px 0}.gf-winner-avatars .gf-avatar,.gf-team .gf-avatar{width:44px;height:44px}.gf-hero .gf-points{font-size:28px}.gf-team{padding:5px}.gf-section{margin:6px 0;padding:6px}.gf-section h3{margin:2px 0 5px;font-size:12px}.gf-rank{padding:3px 5px;margin:2px 0}.gf-rank .gf-avatar{width:29px;height:29px}.gf-name small{font-size:10px}.gf-rank .gf-points{font-size:17px}.gf-awards{grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}.gf-award:last-child:nth-child(odd){grid-column:auto}.gf-award{padding:5px 3px;font-size:12px}.gf-icon{font-size:17px}.gf-award small{font-size:10px;line-height:1.2}.gf-award-avatars .gf-avatar{width:21px;height:21px}.gf-numbers>div{padding:4px 2px}.gf-numbers b,.gf-total b{font-size:19px}.gf-numbers small{font-size:10px}.gf-drink-row{padding:2px 4px;font-size:13px}.gf-drink-row .gf-avatar{width:21px;height:21px}.gf-drink-max{padding:5px 7px;margin:4px 0;background:#21190f;border-radius:7px}.gf-drink-max small,.gf-drink-max strong{display:block;font-size:12px}.gf-drink-max small{color:#d4bf96;font-size:10px}.gf-note{font-size:10px;line-height:1.25;margin:4px 0 0}.gf-ranking summary,.gf-drink-details summary{cursor:pointer;list-style:none;padding:7px 4px;font-size:12px;font-weight:bold;color:#eac478;display:flex;align-items:center;justify-content:space-between;gap:4px}.gf-ranking summary::-webkit-details-marker,.gf-drink-details summary::-webkit-details-marker{display:none}.gf-ranking summary::after,.gf-drink-details summary::after{content:"▾";font-size:14px}.gf-ranking details[open] summary::after,.gf-drink-details[open] summary::after{content:"▴"}.gf-ranking summary small{font-weight:normal;color:#d4bf96;margin-left:auto}.grand-final button{margin:3px 0;min-height:40px;padding:8px}
""")
copyfile(css,root/'style-2192.css')
entry=html.read_text().replace('app-2191.js','app-2192.js').replace('style-2191.css','style-2192.css')
assert 'app-2192.js' in entry and 'style-2192.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.19.1','guindis-v2.19.2')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.19.3 comic-style compact results using original character assets
s=p.read_text()
a=s.rindex('function finalStats(){')
b=s.index('function mountGrandFinal(){',a)
part=s[a:b]
part=part.replace('<small>★ GUINDIS VS PIPARRACOS ★</small>','<div class="gf-brand"><img src="assets/avatar-guindi.png" alt="Guindi"><div><strong>GUINDIS</strong><small>VS</small><strong>PIPARRACOS</strong></div><img src="assets/avatar-piparraco.png" alt="Piparraco"></div>',1)
part=part.replace('<button type="button" class="gf-rematch">','<div class="gf-actions"><button type="button" class="gf-rematch">',1)
part=part.replace('+btn("VOLVER AL INICIO","home","primary")+','+btn("VOLVER AL INICIO","home","primary")+\'</div>\'+',1)
part=part.replace('rows.length<=4','rows.length<=2').replace('rows.length>4','rows.length>2')
part=part.replace("<span>'+esc(x.name)+'</span><b>'+counts[x.i]+'</b>","<span>'+esc(x.name)+'</span><div class=\"gf-meter\" aria-hidden=\"true\"><i class=\"'+x.team+'\" style=\"width:'+(maxDrink?100*counts[x.i]/maxDrink:0)+'%\"></i></div><b>'+counts[x.i]+'</b>")
s=s[:a]+part+s[b:]
# On short displays, close expanded summaries before reducing the type size.
s+='''
function fitGrandFinal(){
 const el=app.querySelector(".grand-final");if(!el)return;
 el.classList.remove("gf-tight");
 const limit=window.visualViewport?.height||window.innerHeight;
 if(el.getBoundingClientRect().height>limit-12){
 for(const d of el.querySelectorAll("details[open]"))if(!d.dataset.userExpanded)d.open=false;
 el.classList.add("gf-tight");
 }
}
new MutationObserver(()=>{requestAnimationFrame(fitGrandFinal)}).observe(app,{childList:true});
window.addEventListener("resize",fitGrandFinal);
document.addEventListener("toggle",e=>{if(e.target.closest?.(".grand-final")&&e.target.open)e.target.dataset.userExpanded="1"},true);
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2193.js')
css.write_text(css.read_text()+"""
.grand-final{--gf-gold:linear-gradient(115deg,#86500b,#fff1a0 22%,#c88b19 45%,#fff0a0 65%,#8c540d);background:radial-gradient(ellipse at 0 0,#66100688,transparent 45%),radial-gradient(ellipse at 100% 0,#426b0988,transparent 45%),#100b07;border:2px solid #e8ba54;padding:6px;box-shadow:inset 0 0 12px #f4a82b33}
.gf-brand{display:grid;grid-template-columns:1fr 2fr 1fr;align-items:center;gap:4px;padding:0 0 3px}.gf-brand img{width:100%;max-width:65px;aspect-ratio:1;object-fit:contain;justify-self:center}.gf-brand div{font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;line-height:.95;color:#fff4d8;text-shadow:2px 2px #000,-1px -1px #000,0 3px #a5200e}.gf-brand strong{display:block;font-size:clamp(18px,5.5vw,32px)}.gf-brand small{display:block;color:#ffcf54;font-size:12px}
.gf-hero{background:radial-gradient(ellipse at 50% 35%,#9c641d,#1d1107 68%);padding:4px;border:2px solid #e4b54e}.gf-hero h1,.gf-section h3,.gf-ranking summary,.gf-award strong,.gf-actions button{font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;font-weight:900;text-shadow:1px 2px #000;letter-spacing:.025em}.gf-hero h1{color:#ffe28c;text-shadow:1px 2px #6f3806,2px 3px #000}.gf-hero h2{color:#fff3ce;font-family:Impact,'Arial Narrow',sans-serif;font-style:italic}.gf-trophy{font-size:30px}.gf-winner-avatars .gf-avatar{width:36px;height:36px}
.gf-section{border:2px solid #d5a03b;background:linear-gradient(155deg,#2c1c0b,#110d08 50%,#241808);box-shadow:inset 0 0 0 1px #60400e}.gf-section h3{display:table;margin:-2px auto 5px;padding:3px 10px;background:linear-gradient(#b72815,#640a06);border:1px solid #e5b951;border-radius:4px;color:#ffe299;font-size:12px}.gf-rank{background:linear-gradient(#33291d,#18130e);border:1px solid #745221}.gf-rank.gf-first{background:linear-gradient(100deg,#95600e,#422b0b);border-color:#edc264}.gf-award{background:linear-gradient(145deg,#49300d,#1d140b);border:1px solid #d6a245}.gf-award strong{color:#ffdc81}.gf-numbers>div{background:linear-gradient(#453015,#21160b)}.gf-meter{height:8px;flex:1;max-width:34%;background:#0d0b08;border:1px solid #6f522d;border-radius:3px;overflow:hidden}.gf-meter i{display:block;height:100%;background:#bc3022}.gf-meter i.piparraco{background:#75b82c}.gf-drink-row span{flex:1}.gf-actions{display:grid;grid-template-columns:1fr 1fr;gap:5px}.gf-actions button{font-size:clamp(11px,3.3vw,16px)!important;line-height:1.1;min-height:44px}.gf-actions button:last-child{background:linear-gradient(#487816,#172e08)!important;color:#ffedaf}.gf-tight .gf-brand img{max-width:45px}.gf-tight .gf-trophy{font-size:24px}.gf-tight .gf-section{margin:3px 0;padding:4px}.gf-tight .gf-hero h1{font-size:19px}.gf-tight .gf-hero h2{font-size:17px}.gf-tight .gf-hero .gf-points{font-size:22px}.gf-tight .gf-winner-avatars .gf-avatar{width:28px;height:28px}.gf-tight .gf-award{padding:3px 2px}.gf-tight .gf-note{font-size:9px}
""")
copyfile(css,root/'style-2193.css')
entry=html.read_text().replace('app-2192.js','app-2193.js').replace('style-2192.css','style-2193.css')
assert 'app-2193.js' in entry and 'style-2193.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.19.2','guindis-v2.19.3')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.20 illustrated results template with live data
assert Path('final-premium.webp').is_file()
copyfile(Path('final-premium.webp'),root/'assets/final-premium.webp')
s=p.read_text()
# Keep the existing final screen as a fallback and preserve its rematch settings.
s=s.replace('function finalStats(){','function compactFinalStats(){',1)
s+='''
function finalStats(){
 const rows=game.players.map((name,i)=>({name,i,team:game.teams?.[i]||"guindi",p:game.records?.[i]?.points||0,w:game.records?.[i]?.duelsWon||0,l:game.records?.[i]?.duelsLost||0,r:Math.max(0,(game.records?.[i]?.retos||0)-(game.records?.[i]?.duelsWon||0))})).sort((a,b)=>b.p-a.p||a.i-b.i);
 const battle=game.mode==="battle",a=game.score?.guindi||0,b=game.score?.piparraco||0;
 const winners=rows.filter(x=>x.p===rows[0].p),tie=battle?a===b:winners.length>1;
 const avatar=t=>'<img src="assets/avatar-'+(t==="piparraco"?"piparraco":"guindi")+'.png" alt="">';
 const slot=(cls,x,y,w,h,body)=>'<div class="fp-slot '+cls+'" style="left:'+x+'%;top:'+y+'%;width:'+w+'%;height:'+h+'%">'+body+'</div>';
 const names=rs=>rs.map(x=>esc(x.name)).join(", ");
 const best=k=>{const m=Math.max(0,...rows.map(x=>x[k]));return m?names(rows.filter(x=>x[k]===m)):"Sin registro"};
 const counts=drinkTotals(),total=counts.reduce((x,y)=>x+y,0),max=Math.max(0,...counts);
 const sorted=[...rows].sort((x,y)=>counts[y.i]-counts[x.i]||x.i-y.i);
 let out='<section class="fp-final" aria-label="Resultados de la partida"><img class="fp-art" src="assets/final-premium.webp" alt="">';
 const winnerTeam=battle?(a>b?"guindi":"piparraco"):winners[0].team;
 out+=slot("fp-avatar",9.6,19.1,19.8,11.3,tie?(battle?avatar("guindi")+avatar("piparraco"):winners.slice(0,2).map(x=>avatar(x.team)).join("")):avatar(winnerTeam));
 if(tie)out+=slot("fp-tie",42,16.9,51,5.5,"¡EMPATE!");
 out+=slot("fp-winner",45,22.9,38,3.8,tie?(battle?"GUINDIS / PIPARRACOS":names(winners)):battle?(a>b?"GUINDIS":"PIPARRACOS"):names(winners));
 out+=slot("fp-score",49,27.8,31,3,battle?a+" — "+b:rows[0].p+" PTS");
 for(let j=0;j<2;j++){const x=rows[j];if(x)out+=slot("fp-rank",14,37.1+j*4.8,36,3.6,avatar(x.team)+'<span>'+esc(x.name)+'</span><b>'+x.p+' pts</b>')}
 out+=slot("fp-tap fp-ranking-open",4,32.8,47,3.3,'<button type="button" aria-label="Ver clasificación completa"></button>');
 const stats=[[game.stats?.drawn||0,"Cartas"],[game.stats?.completed||0,"Retos"],[game.stats?.wildUsed||0,"Comodines"]];
 stats.forEach((v,i)=>out+=slot("fp-stat",55+i*14,40.5,12,5,'<b>'+v[0]+'</b><small>'+v[1]+'</small>'));
 [names(winners),best("r"),best("w"),max?names(sorted.filter(x=>counts[x.i]===max))+" · "+max:"Sin registro"].forEach((v,i)=>out+=slot("fp-award",7+i*22.2,59.1,19,3.3,v));
 out+=slot("fp-total",19,75,10,3.4,total);
 const display=battle?[{name:"Guindis",team:"guindi",n:rows.filter(x=>x.team==="guindi").reduce((n,x)=>n+counts[x.i],0)},{name:"Piparracos",team:"piparraco",n:rows.filter(x=>x.team==="piparraco").reduce((n,x)=>n+counts[x.i],0)}]:sorted.slice(0,2).map(x=>({name:x.name,team:x.team,n:counts[x.i]}));
 const scale=Math.max(1,...display.map(x=>x.n));
 display.forEach((x,i)=>{const y=70.5+i*5.8;out+=slot("fp-drink-avatar",33.3,y,7.2,4.2,avatar(x.team))+slot("fp-drink-name",41,y+.5,15,3.1,esc(x.name))+slot("fp-drink-bar",58,y+.7,25,2.5,'<i class="'+x.team+'" style="width:'+100*x.n/scale+'%"></i>')+slot("fp-drink-count",85.5,y+.5,8,3.2,x.n)});
 out+=slot("fp-tap fp-drinks-open",4,65.6,92,3.3,'<button type="button" aria-label="Ver registro completo de tragos asignados"></button>');
 out+=slot("fp-tap fp-rematch",4,85,46,8,'<button type="button" aria-label="Jugar revancha"></button>')+slot("fp-tap fp-home",52,85,44,8,'<button type="button" data-act="home" aria-label="Volver al inicio"></button>');
 return out+'</section>';
}
var fpSeen=null;
function mountPremiumFinal(){
 const el=app.querySelector(".fp-final");if(!el){fpSeen=null;return}
 if(fpSeen!==game){fpSeen=game;gameTone("win")}
 const show=(drinks)=>{
 const d=document.createElement("dialog");d.className="fp-detail dice-dialog";
 const counts=drinkTotals(),rows=game.players.map((name,i)=>({name,i,p:game.records?.[i]?.points||0,n:counts[i],t:game.teams?.[i]||"guindi"})).sort((a,b)=>drinks?b.n-a.n:b.p-a.p);
 d.innerHTML='<h2>'+(drinks?"REGISTRO DE TRAGOS":"CLASIFICACIÓN FINAL")+'</h2>'+rows.map(x=>'<div class="fp-detail-row"><img src="assets/avatar-'+(x.t==="piparraco"?"piparraco":"guindi")+'.png" alt=""><span>'+esc(x.name)+'</span><b>'+(drinks?x.n:x.p+" pts")+'</b></div>').join("")+(drinks?'<p>Asignaciones de juego; no acreditan consumo real ni suman puntos.</p>':'')+'<button type="button">Cerrar</button>';
 document.body.append(d);d.querySelector("button").onclick=()=>d.close();d.addEventListener("close",()=>d.remove());d.showModal();
 };
 el.querySelector(".fp-ranking-open button").onclick=()=>show(false);
 el.querySelector(".fp-drinks-open button").onclick=()=>show(true);
 el.querySelector(".fp-rematch button").onclick=()=>gvDialog("¿Jugar otra partida con los mismos jugadores y configuración?",()=>{names=[...game.players];teams=[...(game.teams||[])];mode=game.mode;target=game.target??target;excluded=[...(game.rematchExcluded??excluded)];fpSeen=null;start()},()=>{},{accept:"¡REVANCHA!"});
}
new MutationObserver(mountPremiumFinal).observe(app,{childList:true});
mountPremiumFinal();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2200.js')
css.write_text(css.read_text()+"""
body:has(.fp-final){margin:0!important;overflow:hidden!important;display:grid!important;place-items:center!important;min-height:100dvh;background:#100805!important}
#app:has(.fp-final){box-sizing:border-box!important;width:100%!important;height:100dvh!important;max-width:none!important;margin:0!important;padding:0!important;display:grid!important;place-items:center!important;overflow:hidden!important}
#app:has(.fp-final)>.undo-action{display:none!important}
.fp-final{position:relative;width:min(100vw,calc(100dvh * 941 / 1672));aspect-ratio:941/1672;max-height:100dvh;container-type:inline-size;overflow:hidden;color:#fff4d6;font-family:Impact,'Arial Narrow',sans-serif;font-weight:900;font-style:italic;line-height:1.05;text-shadow:1px 2px #000}
.fp-art{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;margin:0!important;border:0!important;border-radius:0!important;box-shadow:none!important}
.fp-slot{position:absolute;display:flex;align-items:center;justify-content:center;box-sizing:border-box;font-size:3.2cqw;overflow:hidden;text-align:center;overflow-wrap:anywhere}
.fp-slot img{width:auto;height:100%;object-fit:contain;max-width:100%;border:0;box-shadow:none;margin:0}
.fp-avatar img{max-width:100%;border-radius:50%}.fp-avatar:has(img+img) img{max-width:50%}
.fp-winner{color:#160b03;text-shadow:none;font-size:5cqw;text-transform:uppercase}.fp-score{font-size:4cqw}.fp-tie{background:radial-gradient(#49300d,#1c1007);color:#ffd75a;font-size:7cqw;text-shadow:2px 3px #000}
.fp-rank{gap:1cqw;text-align:left}.fp-rank span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fp-rank b{white-space:nowrap}.fp-rank:nth-of-type(5){color:#fff4d6}
.fp-stat{flex-direction:column;gap:.5cqw}.fp-stat b{font-size:5cqw;color:#ffdf72}.fp-stat small{font-size:2.6cqw}.fp-award{color:#ffe09a;font-size:3.2cqw}.fp-total{font-size:5cqw;color:#211005;text-shadow:none}.fp-drink-name{font-size:2.9cqw}.fp-drink-count{font-size:4cqw}.fp-drink-bar{background:#130e09;border-radius:5px;padding:2px;justify-content:flex-start}.fp-drink-bar i{height:100%;border-radius:3px;background:linear-gradient(#ff5140,#b60d09)}.fp-drink-bar i.piparraco{background:linear-gradient(#b2ed32,#408b08)}
.fp-tap button{width:100%!important;height:100%!important;min-height:0!important;padding:0!important;margin:0!important;opacity:0!important;cursor:pointer}.fp-tap button:focus-visible{opacity:.5!important}.fp-detail{max-height:85dvh;overflow:auto}.fp-detail-row{display:flex;align-items:center;gap:8px;padding:6px;border-bottom:1px solid #7d5520}.fp-detail-row img{width:32px;height:32px;object-fit:contain}.fp-detail-row span{flex:1;text-align:left}
""")
copyfile(css,root/'style-2200.css')
entry=html.read_text().replace('app-2193.js','app-2200.js').replace('style-2193.css','style-2200.css')
assert 'app-2200.js' in entry and 'style-2200.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.19.3','guindis-v2.20.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.20.1: edge-to-edge final background and useful compact statistics.
s=p.read_text()
old='[game.stats?.wildUsed||0,"Comodines"]'
assert old in s
s=s.replace(old,'[rows.reduce((n,x)=>n+x.w,0),"Duelos"]')
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2201.js')
css.write_text(css.read_text()+"""
body:has(.fp-final){background:#100805 url('assets/final-premium.webp') center center / cover no-repeat!important;position:relative;min-height:100dvh!important}
body:has(.fp-final)::before{content:"";position:fixed;inset:0;background:inherit;filter:blur(16px);transform:scale(1.09);pointer-events:none;z-index:0}
#app:has(.fp-final){position:relative;z-index:1;background:transparent!important}
.fp-stat small{white-space:nowrap;font-size:2.7cqw;overflow-wrap:normal}
""")
copyfile(css,root/'style-2201.css')
entry=html.read_text().replace('app-2200.js','app-2201.js').replace('style-2200.css','style-2201.css')
assert 'app-2201.js' in entry and 'style-2201.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.20.0','guindis-v2.20.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.21 premium duel, preserve existing scoring handler and rival filtering
copyfile(Path('duel-premium.webp'),root/'assets/duel-premium.webp')
s=p.read_text()
a=s.index('function duelArena(){')
b=s.index('const paint=()=>',a)
c=s.index(';paint();',b)
s=s[:b]+'''let selected=rivals[0];const paint=()=>{
 const second=selected;
 const team=i=>game.teams?.[i]==="piparraco"?"piparraco":"guindi";
 const slot=(cls,x,y,w,h,body)=>'<div class="dp-slot '+cls+'" style="left:'+x+'%;top:'+y+'%;width:'+w+'%;height:'+h+'%">'+body+'</div>';
 const fighter=(i,x)=>slot("dp-face "+team(i),x,36.5,27.2,20.4,'<img src="assets/avatar-'+team(i)+'.png" alt="">')+slot("dp-name "+team(i),x,56.2,27.2,4.4,esc(game.players[i]));
 d.classList.add("duel-premium");
 d.innerHTML='<section class="dp-board"><img class="dp-art" src="assets/duel-premium.webp" alt="">'+slot("dp-select",27,29.3,46,4.2,'<button data-picker type="button">'+esc(game.players[second])+' ▾</button>')+slot("dp-arrow",18,29,8,5,'<button data-step="-1" aria-label="Rival anterior"></button>')+slot("dp-arrow",74,29,8,5,'<button data-step="1" aria-label="Rival siguiente"></button>')+fighter(first,11.4)+fighter(second,61.1)+slot("dp-winner "+team(first),7.8,79.8,40,7.2,'<button data-winner="'+first+'">👑 '+esc(game.players[first])+' +3</button>')+slot("dp-winner "+team(second),52.3,79.8,40,7.2,'<button data-winner="'+second+'">👑 '+esc(game.players[second])+' +3</button>')+slot("dp-cancel",30,90.5,40,6.1,'<button data-close aria-label="Cancelar"></button>')+'</section>';
 }'''+s[c:]
# Intercept only rival controls; original scoring and close listener remains intact.
needle=';paint();d.addEventListener("change",paint);'
assert needle in s
s=s.replace(needle,''';paint();d.addEventListener("click",e=>{
 const b=e.target.closest("button");if(!b)return;
 if(b.dataset.step!==undefined){selected=rivals[(rivals.indexOf(selected)+Number(b.dataset.step)+rivals.length)%rivals.length];paint();return}
 if(b.hasAttribute("data-picker")){
 const old=d.querySelector(".dp-picker");if(old){old.remove();return}
 const menu=document.createElement("div");menu.className="dp-picker";
 rivals.forEach(i=>{const btn=document.createElement("button");btn.type="button";btn.textContent=game.players[i];btn.onclick=()=>{selected=i;paint()};menu.append(btn)});
 d.querySelector(".dp-board").append(menu);
 }
 });''',1)
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2210.js')
css.write_text(css.read_text()+"""
dialog.arena.duel-premium{position:fixed;inset:0;width:100vw!important;height:100dvh!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;overflow:hidden!important;background:#180b08 url('assets/duel-premium.webp') center/cover no-repeat!important;box-shadow:none!important}
.duel-premium[open]{display:grid!important;place-items:center}
.duel-premium::before{content:"";position:absolute;inset:0;background:inherit;filter:blur(20px);transform:scale(1.1);pointer-events:none}
.dp-board{position:relative;width:min(100vw,75dvh);aspect-ratio:3/4;container-type:inline-size;overflow:hidden}
.dp-art{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;border:0!important;margin:0!important}
.dp-slot{position:absolute;display:flex;align-items:center;justify-content:center;box-sizing:border-box;font-family:Impact,'Arial Narrow',sans-serif;font-weight:900;font-style:italic;color:white;text-shadow:1px 2px #000;font-size:4.7cqw;text-align:center;overflow:hidden}
.dp-slot button{width:100%!important;height:100%!important;min-height:0!important;margin:0!important;padding:0 4px!important;border:0!important;background:transparent!important;box-shadow:none!important;color:inherit!important;font:inherit!important;text-shadow:inherit;overflow:hidden;overflow-wrap:anywhere}
.dp-face{border-radius:50%;background:#551209}.dp-face.piparraco{background:#245b05}.dp-face img{width:100%;height:100%;object-fit:contain;border:0!important;margin:0!important;border-radius:50%}
.dp-name,.dp-winner{background:linear-gradient(#ff5144,#870008);border:1px solid #ffcc62;border-radius:8px}.dp-name.piparraco,.dp-winner.piparraco{background:linear-gradient(#6fce16,#1b5202)}
.dp-winner{font-size:4.7cqw}.dp-select{background:#151312;border-radius:9px}.dp-picker{position:absolute;z-index:5;left:25%;top:33.5%;width:50%;max-height:40%;overflow:auto;background:#201308;border:2px solid #ffc854;border-radius:8px;padding:4px;box-shadow:0 5px 15px #000}.dp-picker button{display:block;width:100%;margin:3px 0;background:#3a250f;color:#ffe9ac;border:1px solid #b78432}
""")
copyfile(css,root/'style-2210.css')
entry=html.read_text().replace('app-2201.js','app-2210.js').replace('style-2201.css','style-2210.css')
assert 'app-2210.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.20.1','guindis-v2.21.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.22 premium play surface; retain existing game DOM and event handlers.
copyfile(Path('game-premium.webp'),root/'assets/game-premium.webp')
s=p.read_text()
s+='''
function mountPremiumPlay(){
 if(app.dataset.screen!=="play"||!game?.current||app.querySelector(".gp-board"))return;
 const bar=app.querySelector(".play-tools"),turn=app.querySelector(".turn-banner"),card=app.querySelector('img[src*="card-'+game.current+'."]'),next=app.querySelector('button[data-act="next"]');
 if(!bar||!turn||!card||!next)return;
 const board=document.createElement("section");board.className="gp-board";
 const art=document.createElement("img");art.className="gp-art";art.src="assets/game-premium.webp";art.alt="";
 const meta=document.createElement("div");meta.className="gp-meta";meta.textContent=cat(game.current)+" · "+(game.deck?.length||0)+" restantes";
 const stage=document.createElement("div");stage.className="gp-card";
 const actions=document.createElement("div");actions.className="gp-actions";
 const more=document.createElement("details");more.className="gp-more";more.innerHTML="<summary>⚠ Infracciones y opciones</summary>";
 const panel=document.createElement("div");panel.className="gp-more-panel";more.append(panel);
 const extras=app.querySelector(".extras");
 const cardNode=card.parentElement.classList.contains("duel-art")?card.parentElement:card;
 board.append(art,bar,turn,meta,stage,actions,more);
 stage.append(cardNode);actions.append(next);
 if(extras){
 for(const b of [...extras.querySelectorAll("button[data-act]")]){
 const act=b.dataset.act;
 if(!b.closest("details")&&(act==="arena"||act.startsWith("score:")||act.startsWith("dice")))actions.append(b);
 }
 panel.append(extras);
 }
 for(const node of [...app.children]){if(node!==board)panel.append(node)}
 app.append(board);
}
new MutationObserver(mountPremiumPlay).observe(app,{childList:true});
mountPremiumPlay();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2220.js')
css.write_text(css.read_text()+"""
body:has(.gp-board){margin:0!important;overflow:hidden!important;background:#180906!important}
#app:has(.gp-board){position:relative!important;width:100%!important;height:100dvh!important;max-width:none!important;margin:0!important;padding:0!important;overflow:hidden!important;display:grid!important;place-items:center!important}
.gp-board{position:relative;width:min(100vw,75dvh);height:100dvh;max-height:100dvh;container-type:inline-size;overflow:hidden;background:#160906;font-family:Impact,'Arial Narrow',sans-serif}
.gp-art{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;border:0!important;margin:0!important;box-shadow:none!important;border-radius:0!important}
#app .gp-board .play-tools{position:absolute!important;left:1.6%;top:11.6%;width:96.8%;height:8.5%;margin:0!important;padding:0!important;background:#180d06!important;gap:4px;box-sizing:border-box;border-radius:12px}
#app .gp-board .play-tools>button{height:100%;min-height:0!important;max-width:17%;margin:0!important;font-size:3.3cqw!important;padding:3px!important}
.gp-board .header-score{height:100%;box-sizing:border-box;border:2px solid #e8ba54;background:#1a1007;margin:0!important;padding:3px!important;display:flex;flex-direction:column;justify-content:center;min-width:0}
.gp-board .header-score-title{font-size:3.1cqw;font-style:italic;white-space:nowrap}
.gp-board .header-score-list{max-height:70%;overflow:auto}
.gp-board .header-score-player{font-size:3.1cqw;padding:2px 4px;align-items:center}
.gp-board .header-score-player b{font-size:3.5cqw}
#app .gp-board .turn-banner{position:absolute;left:17%;top:24%;width:66%;height:7%;margin:0!important;padding:0!important}
#app .gp-board .turn-banner p{display:none}
#app .gp-board .turn-banner h1{height:100%;max-width:none!important;margin:0!important;padding:2px!important;font-size:6cqw!important;border-radius:12px;box-sizing:border-box;background:#201207!important}
.gp-meta{position:absolute;left:24%;top:32.3%;width:52%;height:4%;display:flex;align-items:center;justify-content:center;background:#201207;border:2px solid #e2a840;border-radius:20px;box-sizing:border-box;color:#fff4d7;font-size:3.7cqw;font-style:italic}
.gp-card{position:absolute;left:25.5%;top:38%;width:49%;height:43%;display:grid;place-items:center}
#app .gp-card img{display:block;width:100%!important;height:100%!important;max-width:100%!important;max-height:100%!important;object-fit:contain!important;margin:0!important;border-radius:8px;box-shadow:0 0 18px #ffba43aa}
.gp-card .duel-art{width:100%;height:100%}
.gp-actions{position:absolute;left:5%;top:83%;width:90%;height:10%;display:flex;flex-wrap:wrap;gap:3px;align-content:stretch;box-sizing:border-box;background:#210b06;border:2px solid #f4c25e;border-radius:15px;padding:3px}
#app .gp-actions button{flex:1 1 28%;min-width:0;min-height:0!important;height:auto!important;margin:0!important;padding:3px!important;font-size:3.6cqw!important;line-height:1.05;white-space:normal;background:linear-gradient(#ff4423,#870800) padding-box,var(--gold-edge) border-box}
#app .gp-actions button[data-act=arena]{background:linear-gradient(#a748ce,#451065) padding-box,var(--gold-edge) border-box}
.gp-more{position:absolute;left:7%;bottom:1%;width:86%;height:5%;margin:0!important}
.gp-more>summary{display:flex;align-items:center;justify-content:center;height:100%;background:#160e08;border:1px solid #e9b64d;border-radius:20px;color:#ffe098;font-size:3.6cqw;cursor:pointer}
.gp-more-panel{position:absolute;bottom:110%;left:0;width:100%;max-height:65dvh;overflow:auto;background:#201207;border:2px solid #e6b849;border-radius:12px;box-sizing:border-box;padding:8px;z-index:40}
#app:has(.gp-board)>.undo-action{position:absolute;bottom:6%;right:5%;z-index:41;font-size:11px!important;min-height:28px!important}
""")
copyfile(css,root/'style-2220.css')
entry=html.read_text().replace('app-2210.js','app-2220.js').replace('style-2210.css','style-2220.css')
assert 'app-2220.js' in entry and 'style-2220.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.21.0','guindis-v2.22.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.22.1: larger card and integrated gold controls
css.write_text(css.read_text()+"""
#app .gp-board .play-tools{background:transparent!important;gap:4px}
#app .gp-board .play-tools>button,.gp-board .header-score,#app .gp-board .turn-banner h1{border:3px solid transparent!important;background:linear-gradient(#49300f,#130904) padding-box,var(--gold-edge) border-box!important;box-shadow:inset 0 0 5px #ffd36b99,0 0 8px #ffbd4266!important;border-radius:16px!important}
.gp-board .header-score-player{background:linear-gradient(#c42a17,#650800);border-radius:7px}.gp-board .header-score-player.green{background:linear-gradient(#65a815,#245000)}
#app .gp-board .turn-banner{left:16.5%;width:67%;top:24%;height:7.3%}
.gp-meta{background:linear-gradient(#38200a,#140905);box-shadow:0 0 6px #ffae4077}
.gp-card{left:9%;top:37.5%;width:82%;height:44%;background:radial-gradient(ellipse,#321509,#100904 68%,transparent 84%);border-radius:18px}
#app .gp-card img{width:auto!important;height:100%!important;max-width:100%!important;max-height:100%!important;object-fit:contain!important;border-radius:12px!important;box-shadow:0 0 0 2px #ffdc72,0 0 14px #ffb52e!important}
.gp-card .duel-art{display:grid!important;place-items:center;position:relative;width:auto!important;max-width:100%;height:100%;max-height:100%;aspect-ratio:63/88}
#app .gp-card .duel-art img{width:100%!important;height:100%!important}
.gp-actions{border:0;background:#190906;border-radius:18px;gap:5px}
#app .gp-actions button{border:3px solid transparent!important;border-radius:20px!important;background:linear-gradient(#ff6541,#d2220d 32%,#8d0804 65%,#b81708) padding-box,var(--gold-edge) border-box!important;box-shadow:inset 0 2px 3px #fff4bfaa,inset 0 -3px 4px #5b0501,0 0 6px #ffc44e88!important}
#app .gp-actions button[data-act=arena]{background:linear-gradient(#d97cf9,#8523b9 40%,#4c0876 75%,#9e2bc7) padding-box,var(--gold-edge) border-box!important}
""")
copyfile(css,root/'style-2221.css')
entry=html.read_text().replace('style-2220.css','style-2221.css')
assert 'style-2221.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.22.0','guindis-v2.22.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.22.2: constrain card to an explicit stage, no overlap with controls.
css.write_text(css.read_text()+"""
.gp-card{left:8%;top:37.5%;width:84%;height:43.5%;display:flex!important;align-items:center;justify-content:center;overflow:hidden;container-type:size;background:radial-gradient(ellipse,#321509,#100904 68%,transparent 84%)}
#app .gp-card>.duel-art{display:block!important;position:relative;flex:none;width:min(100cqw,calc(100cqh * 63 / 88))!important;height:auto!important;aspect-ratio:63/88;max-width:100%!important;max-height:100%!important;margin:0!important;line-height:0}
#app .gp-card>img,#app .gp-card>.duel-art>img{display:block!important;position:static!important;flex:none;width:min(100cqw,calc(100cqh * 63 / 88))!important;height:auto!important;max-width:100%!important;max-height:100cqh!important;aspect-ratio:63/88;object-fit:contain!important;margin:0!important;box-shadow:none!important}
#app .gp-card>.duel-art>img{width:100%!important;height:100%!important;max-height:100%!important}
#app .gp-board .play-tools{left:1.8%;top:11.85%;width:96.4%;height:7.8%;gap:1%;background:transparent!important}
#app .gp-board .play-tools>button{border:0!important;background:transparent!important;box-shadow:none!important;color:#fff4d1!important}
.gp-board .header-score{border:0!important;box-shadow:none!important;background:#170c05!important;border-radius:12px!important;margin:0!important}
#app .gp-board .turn-banner{left:22%;top:24.5%;width:59%;height:6%}
#app .gp-board .turn-banner h1{border:0!important;box-shadow:none!important;background:transparent!important}
#app .gp-board .turn-banner h1 .turn-avatar{position:absolute;left:0;top:50%;transform:translate(-50%,-50%);width:12cqw!important;height:12cqw!important}
.gp-actions{top:83%;height:10%;z-index:3}
.gp-more{z-index:4}
""")
copyfile(css,root/'style-2222.css')
entry=html.read_text().replace('style-2221.css','style-2222.css')
assert 'style-2222.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.22.1','guindis-v2.22.2')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.22.3: precise hit areas over original artwork; remove duplicate labels.
css.write_text(css.read_text()+"""
#app .gp-board .play-tools{left:0;top:11.7%;width:100%;height:8.4%;display:block!important}
#app .gp-board .play-tools>button{position:absolute!important;top:0;width:16%!important;max-width:none!important;height:100%!important;min-width:0!important;opacity:0!important}
#app .gp-board .play-tools>button:first-child{left:1%}
#app .gp-board .play-tools>button:last-child{right:1%;opacity:1!important;background:radial-gradient(ellipse,#39230e,#110803 80%)!important;border:0!important;border-radius:20px!important;font-size:3.1cqw!important;white-space:nowrap!important;width:14%!important;right:2%;height:76%!important;top:12%;text-shadow:1px 2px #000}
#app .gp-board .header-score{position:absolute;left:18.5%;top:0;width:62.5%;height:100%;padding:0!important;background:transparent!important;display:block!important}
#app .gp-board .header-score-title{position:absolute;top:-7%;left:29%;width:43%;height:33%;display:flex;align-items:center;justify-content:center;background:#1a0e06;border-radius:12px;font-size:2.7cqw;letter-spacing:0}
#app .gp-board .header-score-list{position:absolute;left:2%;top:37%;width:96%;height:48%;max-height:none;gap:2%;align-items:stretch}
#app .gp-board .header-score-player{min-height:0;border-radius:7px;line-height:1;align-items:center;padding:0 6px;font-size:3.4cqw}
#app .gp-board .header-score-player b{font-size:3.8cqw}
#app .gp-board .turn-banner{left:17%;top:24.2%;width:66%;height:6.8%}
#app .gp-board .turn-banner h1{position:relative;display:flex!important;justify-content:center;padding-left:17%!important;overflow:visible!important}
#app .gp-board .turn-banner h1 .turn-avatar{left:15.5%;top:50%;width:10cqw!important;height:10cqw!important;transform:translate(-50%,-50%);border-radius:50%!important}
.gp-meta{left:24%;top:32.2%;width:52%;height:4.2%;border:0;background:#1c0d05;box-shadow:none}
.gp-card{top:37.5%;height:43.5%;background:none;overflow:hidden}
#app .gp-card>.duel-art,#app .gp-card>img{width:min(100cqw,calc(100cqh * 63 / 88))!important;max-height:100%!important}
.gp-actions{background:#180905;top:83%;height:10%;padding:2px;gap:5px}
#app .gp-actions button{font-size:clamp(11px,3.8cqw,24px)!important;border-radius:24px!important}
""")
copyfile(css,root/'style-2223.css')
entry=html.read_text().replace('style-2222.css','style-2223.css')
assert 'style-2223.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.22.2','guindis-v2.22.3')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.23 tavern play surface: artwork with blank central stage and dynamic action area.
assert Path('game-premium-v223.webp').is_file()
copyfile(Path('game-premium-v223.webp'),root/'assets/game-premium-v223.webp')
s=p.read_text()
s=s.replace('art.src="assets/game-premium.webp"','art.src="assets/game-premium-v223.webp"')
needle='stage.append(cardNode);actions.append(next);'
assert needle in s
s=s.replace(needle,'''stage.append(cardNode);actions.append(next);
 const rules=bar.querySelector('button[data-act="rules"]');
 if(rules){const count=document.createElement("span");count.className="gp-rule-count";count.textContent=game.rules.length;rules.append(count)}
 const heading=turn.querySelector("h1");if(heading)heading.classList.add(game.teams?.[game.turn]==="piparraco"?"gp-green":"gp-red");''',1)
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2230.js')
css.write_text(css.read_text()+"""
body:has(.gp-board){background:#100905 url('assets/game-premium-v223.webp') center/cover no-repeat!important}
#app:has(.gp-board){background:transparent!important}
.gp-board{width:min(100vw,65dvh);height:100dvh;background:#160906;isolation:isolate}
.gp-art{width:100%;height:100%;object-fit:fill!important}
#app .gp-board .play-tools{left:0;top:12.8%;width:100%;height:8%;background:transparent!important}
#app .gp-board .play-tools>button:first-child{left:1%;width:15%!important;opacity:0!important}
#app .gp-board .play-tools>button:last-child{right:1%;top:0;width:15%!important;height:100%!important;opacity:1!important;background:transparent!important;border:0!important;box-shadow:none!important;font-size:0!important;text-shadow:none!important;overflow:visible!important}
.gp-rule-count{position:absolute;right:5%;top:5%;min-width:1.5em;padding:2px;border-radius:20px;background:#a20e08;color:#fff4d1;border:1px solid #ffdc72;font:900 2.8cqw Arial,sans-serif}
#app .gp-board .header-score{left:18.8%;top:0;width:62.4%;height:100%;background:transparent!important;border:0!important;box-shadow:none!important;padding:0!important}
#app .gp-board .header-score-title{left:15%;width:70%;top:-12%;height:33%;background:#170d06;font-size:3.1cqw;border-radius:12px;white-space:nowrap;letter-spacing:0}
#app .gp-board .header-score-list{left:1%;width:98%;top:33%;height:51%;max-height:none;gap:3%;grid-template-columns:repeat(2,minmax(0,1fr));overflow:auto;align-items:stretch}
#app .gp-board .header-score-player{min-height:0;display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:3px;padding:2px 6px;border:0;border-radius:8px;font-size:3.6cqw;color:#fff9de;font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;text-shadow:1px 2px #000;background:linear-gradient(#ef3223,#720500)}
#app .gp-board .header-score-player.green{background:linear-gradient(#65b90b,#174800)}
#app .gp-board .header-score-player b{font-size:4.7cqw;line-height:1}
#app .gp-board .turn-banner{left:20.9%;top:22.3%;width:57.5%;height:7.6%;padding:0!important}
#app .gp-board .turn-banner h1{width:100%;height:100%;position:relative;background:transparent!important;box-shadow:none!important;border:0!important;padding:0 0 0 26%!important;font-size:6.5cqw!important;line-height:1;text-shadow:2px 3px #000;color:#ffe9ac}
#app .gp-board .turn-banner h1.gp-green::before{content:"";position:absolute;left:25%;right:0;top:25%;bottom:10%;background:linear-gradient(#65af15,#164200);border-radius:0 15px 15px 0;z-index:-1}
#app .gp-board .turn-banner h1 .turn-avatar{left:12.1%;top:52%;width:12.5cqw!important;height:12.5cqw!important;object-fit:contain;transform:translate(-50%,-50%);border-radius:50%!important}
.gp-meta{left:24.8%;top:31.2%;width:50.4%;height:2.9%;background:transparent!important;border:0!important;box-shadow:none!important;font-size:3.5cqw;color:#fff1ce;white-space:nowrap}
.gp-card{left:6%;top:35%;width:88%;height:43.2%;container-type:size;background:transparent!important;overflow:hidden;display:flex!important;align-items:center;justify-content:center}
#app .gp-card>img,#app .gp-card>.duel-art{width:min(96cqw,calc(98cqh * 63 / 88))!important;height:auto!important;max-height:98cqh!important;aspect-ratio:63/88;flex:none;object-fit:contain!important;border-radius:8px!important;filter:drop-shadow(0 0 5px #ffbc3988)}
.gp-actions{left:3.6%;top:79.8%;width:92.8%;height:10.4%;background:transparent!important;border:0!important;padding:4px;gap:5px;align-content:stretch;z-index:3}
#app .gp-actions button{font-family:Impact,'Arial Narrow',sans-serif;font-style:italic;font-weight:900;color:#fff6d8;font-size:clamp(10px,4cqw,22px)!important;text-transform:uppercase;line-height:1.05;border:3px solid transparent!important;border-radius:16px!important;background:linear-gradient(#ff5440 0%,#bd0c05 38%,#680400 72%,#d02108) padding-box,linear-gradient(130deg,#995000,#fff5b4 15%,#ffb62d 36%,#815000 50%,#fff5b4 75%,#fda31c) border-box!important;box-shadow:inset 0 2px 4px #fff3bc99,0 0 7px #ffb64d88!important;text-shadow:1px 2px #000}
#app .gp-actions button[data-act=arena]{background:linear-gradient(#d470ff,#8523b9 40%,#4c0876 75%,#9e2bc7) padding-box,linear-gradient(130deg,#995000,#fff5b4 15%,#ffb62d 36%,#815000 50%,#fff5b4 75%,#fda31c) border-box!important}
.gp-more{left:4.5%;top:92%;bottom:auto;width:91%;height:5.1%;z-index:4}
.gp-more>summary{opacity:0!important;background:transparent!important}
.gp-more-panel{bottom:110%}
""")
copyfile(css,root/'style-2230.css')
entry=html.read_text().replace('app-2220.js','app-2230.js').replace('style-2223.css','style-2230.css')
assert 'app-2230.js' in entry and 'style-2230.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.22.3','guindis-v2.23.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.23.1: embed verified artwork directly in the stylesheet; no separate image request.
import base64
art_bytes=(root/'assets/game-premium-v223.webp').read_bytes()
assert art_bytes[:4]==b'RIFF' and art_bytes[8:12]==b'WEBP', 'Invalid WebP artwork'
art_uri='data:image/webp;base64,'+base64.b64encode(art_bytes).decode('ascii')
css.write_text(css.read_text()+"""
#app .gp-board{background-image:url('"""+art_uri+"""')!important;background-position:center!important;background-size:100% 100%!important;background-repeat:no-repeat!important}
#app .gp-board>.gp-art{display:none!important}
#app .gp-board .turn-banner h1.gp-green::before{display:none!important}
""")
copyfile(css,root/'style-2231.css')
entry=html.read_text().replace('style-2230.css','style-2231.css')
assert 'style-2231.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.23.0','guindis-v2.23.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.23.2: distribute the duel artwork vertically across the actual mobile viewport.
# Keep the original width, expand only the gaps between artwork bands.
duel_bytes=(root/'assets/duel-premium.webp').read_bytes()
assert duel_bytes[:4]==b'RIFF' and duel_bytes[8:12]==b'WEBP'
duel_uri='data:image/webp;base64,'+base64.b64encode(duel_bytes).decode('ascii')
s=p.read_text()
needle='d.classList.add("duel-premium");'
assert needle in s
s=s.replace(needle,needle+'''
 const fitDuel=()=>{
 const board=d.querySelector(".dp-board");if(!board)return;
 const W=board.clientWidth,H=board.clientHeight,base=W*4/3;
 if(!W||!H)return;
 const extra=Math.max(0,H-base);
 const bands=[[0,35,0],[35,62,0.24],[62,77,0.55],[77,89,0.78],[89,100,1]];
 const map=y=>{let gap=0;for(let j=1;j<bands.length;j++){if(y>=bands[j][0])gap=bands[j][2];}return y*base/100+gap*extra};
 board.style.setProperty("--dp-scale",base/H);
 for(const slot of board.querySelectorAll(".dp-slot")){
 if(!slot.dataset.origTop){slot.dataset.origTop=slot.style.top;slot.dataset.origHeight=slot.style.height}
 slot.style.top=(map(parseFloat(slot.dataset.origTop))/H*100)+"%";
 slot.style.height=(parseFloat(slot.dataset.origHeight)*base/H)+"%";
 }
 const art=board.querySelector(".dp-art");if(art)art.style.display="none";
 let layer=board.querySelector(".dp-bands");
 if(!layer){layer=document.createElement("div");layer.className="dp-bands";board.prepend(layer)}
 layer.replaceChildren();
 for(const [a,b,g] of bands){
 const part=document.createElement("div");part.className="dp-band";
 part.style.top=(a*base/100+g*extra)+"px";
 part.style.height=((b-a)*base/100)+"px";
 part.style.backgroundSize=W+"px "+base+"px";
 part.style.backgroundPosition="0 -"+(a*base/100)+"px";
 layer.append(part);
 }
 };
 requestAnimationFrame(fitDuel);
 if(!d._dpResize){d._dpResize=new ResizeObserver(fitDuel);d._dpResize.observe(d);d.addEventListener("close",()=>d._dpResize.disconnect(),{once:true})}
''',1)
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2232.js')
css.write_text(css.read_text()+"""
dialog.arena.duel-premium{background:radial-gradient(ellipse at 0 45%,#63100a,transparent 65%),radial-gradient(ellipse at 100% 45%,#204c06,transparent 65%),#110905!important}
.duel-premium::before{display:none!important}
.duel-premium .dp-board{width:min(100vw,75dvh);height:100dvh;aspect-ratio:auto;background:linear-gradient(90deg,#310806,#140905 50%,#102b03);isolation:isolate}
.dp-bands{position:absolute;inset:0;pointer-events:none;z-index:-1}
.dp-band{position:absolute;left:0;width:100%;background-image:url('"""+duel_uri+"""');background-repeat:no-repeat}
.duel-premium .dp-picker{top:29%;max-height:42%;z-index:10}
""")
copyfile(css,root/'style-2232.css')
entry=html.read_text().replace('app-2230.js','app-2232.js').replace('style-2231.css','style-2232.css')
assert 'app-2232.js' in entry and 'style-2232.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.23.1','guindis-v2.23.2')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.23.4: continuous portrait duel template; discard segmented artwork.
copyfile(Path('duel-premium-v234.webp'),root/'assets/duel-premium-v234.webp')
duel_bytes=(root/'assets/duel-premium-v234.webp').read_bytes()
assert duel_bytes[:4]==b'RIFF' and duel_bytes[8:12]==b'WEBP'
duel_uri='data:image/webp;base64,'+base64.b64encode(duel_bytes).decode('ascii')
s=p.read_text()
a=s.index(' const fitDuel=()=>')
b=s.index(' d.innerHTML=',a)
s=s[:a]+s[b:]
a=s.index('let selected=rivals[0];const paint=()=>')
b=s.index(';paint();',a)
part=s[a:b]
part=part.replace('assets/duel-premium.webp','assets/duel-premium-v234.webp')
part=part.replace('x,36.5,27.2,20.4','x,38.2,25.8,14.2').replace('x,56.2,27.2,4.4','x-2,53.35,29.8,3.3')
part=part.replace('27,29.3,46,4.2','25.8,27.5,48.4,3.5').replace('18,29,8,5','16,26.8,8,5').replace('74,29,8,5','76,26.8,8,5')
part=part.replace('fighter(first,11.4)+fighter(second,61.1)','fighter(first,10.6)+fighter(second,63.1)')
part=part.replace('7.8,79.8,40,7.2','6,81.7,40.5,5.5').replace('52.3,79.8,40,7.2','53,81.7,40.5,5.5').replace('30,90.5,40,6.1','27,90.5,46,5.7')
s=s[:a]+part+s[b:]
assert 'const fitDuel=' not in s
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2340.js')
css.write_text(css.read_text()+"""
dialog.arena.duel-premium{background:#120905!important}
.duel-premium .dp-board{width:min(100vw,65dvh);height:100dvh;aspect-ratio:auto;background-image:url('"""+duel_uri+"""')!important;background-size:100% 100%!important;background-position:center!important;background-repeat:no-repeat!important}
.duel-premium .dp-art,.duel-premium .dp-bands{display:none!important}
.duel-premium .dp-face{border-radius:50%;background:radial-gradient(#9b2016,#430300);overflow:hidden}
.duel-premium .dp-face.piparraco{background:radial-gradient(#6aae15,#183b02)}
.duel-premium .dp-face img{object-fit:contain!important;width:100%!important;height:100%!important}
.duel-premium .dp-name{font-size:4.7cqw;border:0;border-radius:8px;background:linear-gradient(#ec3829,#840400)}
.duel-premium .dp-name.piparraco{background:linear-gradient(#79bf18,#245300)}
.duel-premium .dp-winner{border:0;border-radius:15px;background:linear-gradient(#ff5144,#870008)}
.duel-premium .dp-winner.piparraco{background:linear-gradient(#80d91e,#245900)}
.duel-premium .dp-winner button{font-size:4.8cqw!important}
.duel-premium .dp-select{background:transparent!important}
.duel-premium .dp-picker{top:32%;max-height:40%}
""")
copyfile(css,root/'style-2340.css')
entry=html.read_text().replace('app-2232.js','app-2340.js').replace('style-2232.css','style-2340.css')
assert 'app-2340.js' in entry and 'style-2340.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.23.2','guindis-v2.23.4')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.23.5: atomic duel scoring with current custom rival selection.
s=p.read_text()
a=s.index('function duelArena(){')
b=s.index('function battleControls(){',a)
part=s[a:b]
old='if(b.dataset.winner===undefined||game.scored)return;'
assert old in part
part=part.replace(old,'''if(b.dataset.winner===undefined||game.scored||d.dataset.resolved==="1")return;
 const winnerIndex=Number(b.dataset.winner);
 if(winnerIndex!==first&&winnerIndex!==selected)return;
 if(!game.current||game.turn!==first)return;
 const loser=winnerIndex===first?selected:first;
 if(!Number.isInteger(loser)||loser===winnerIndex||!game.players[loser])return;
 d.dataset.resolved="1";game.scored=true;
 d.querySelectorAll("button").forEach(button=>button.disabled=true);
 ''',1)
old='const loser=i===first?Number(d.querySelector("select").value):first;'
assert old in part
part=part.replace(old,'',1)
assert 'game.records[loser].points-=1;' in part
assert 'd.close();save();render()' in part
part=part.replace('d.close();save();render()','d.close();d.remove();save();render()',1)
s=s[:a]+part+s[b:]
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2350.js')
entry=html.read_text().replace('app-2340.js','app-2350.js')
assert 'app-2350.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.23.4','guindis-v2.23.5')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.24 conservative publication cleanup. Source inputs remain available for reproducible builds.
import hashlib
active={'app-2350.js','style-2340.css'}
entry=html.read_text()
assert all(name in entry for name in active)
assert all((root/name).is_file() for name in active)
# Preserve every non-versioned resource, legacy entry point and all media.
# Only remove historical generated snapshots that are not referenced by active code or entry pages.
keep={q:hashlib.sha256(q.read_bytes()).hexdigest() for q in root.rglob('*') if q.is_file() and q.name!='sw.js'}
refs='\n'.join((root/name).read_text() for name in active)+entry+(root/'menu-272.html').read_text()
removed=[]
for q in sorted(root.iterdir()):
    if q.is_file() and re.fullmatch(r'(?:app-\d+\.js|style-\d+\.css)',q.name) and q.name not in active and q.name not in refs:
        removed.append((q.name,q.stat().st_size))
        q.unlink()
assert all(hashlib.sha256(q.read_bytes()).hexdigest()==digest for q,digest in keep.items() if q.exists())
assert all((root/name).is_file() for name in active)
assert all(q.exists() or q.name in {name for name,_ in removed} for q in keep)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.23.5','guindis-v2.24.0')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
assert all(name not in files for name,_ in removed)
assert all(name in files for name in active)
sw.write_text(w)
subprocess.run(['node','--check',str(root/'app-2350.js')],check=True)
subprocess.run(['node','--check',str(sw)],check=True)
print('V2.24 cleanup: removed',len(removed),'obsolete snapshots;',sum(size for _,size in removed),'bytes; active JS/CSS and all media unchanged')


# V2.24.1: approved illustrated rules, preserve existing navigation and readable text.
copyfile(Path('rules-premium-v241.webp'),root/'assets/rules-premium-v241.webp')
rules_bytes=(root/'assets/rules-premium-v241.webp').read_bytes()
assert rules_bytes[:4]==b'RIFF' and rules_bytes[8:12]==b'WEBP'
s=p.read_text()
needle='if(app.dataset.screen!=="help"||app.querySelector(".scoring-help"))return;'
assert needle in s
s=s.replace(needle,'if(app.dataset.screen!=="help"||app.querySelector(".scoring-help,.rp-board"))return;',1)
s+='''
function mountPremiumRules(){
 if(app.dataset.screen!=="help"||app.querySelector(".rp-board"))return;
 const back=app.querySelector(".bar button")||app.querySelector("button[data-act]");
 if(!back)return;
 const board=document.createElement("section");board.className="rp-board";
 const poster=document.createElement("div");poster.className="rp-poster";
 const img=document.createElement("img");img.src="assets/rules-premium-v241.webp";img.alt="Reglamento ilustrado de Guindis vs Piparracos. Consulta la versión de texto al final.";img.className="rp-art";
 const original=[...app.children];
 const detail=document.createElement("details");detail.className="rp-detail";
 detail.innerHTML='<summary>Reglamento completo · ampliar texto</summary><section><h2>Cómo se juega</h2><p>Roba una carta por turno y sigue su instrucción. Las prohibiciones y cambios de reglas se asignan al jugador del turno y siguen activos hasta que el grupo los retire. El comodín permite evitar una carta. Puedes rechazar cualquier actividad.</p><h2>Cartas de duelo</h2><p>Elige un rival y marca quién ha ganado. El ganador suma 3 puntos y el perdedor resta 1. Cada duelo solo se contabiliza una vez. Pasar el duelo resta 1 punto.</p><h2>Beber es voluntario</h2><p>Las bebidas no dan puntos. Solo mayores de 18 años. No conduzcas después de beber.</p></section>';
 const scoring=app.querySelector(".scoring-help");if(scoring)detail.append(scoring);else detail.insertAdjacentHTML("beforeend",scoringHelp());
 back.classList.add("rp-back");back.setAttribute("aria-label","Volver");
 poster.append(img,back);board.append(poster,detail);
 for(const node of original)node.remove();
 app.append(board);
}
new MutationObserver(mountPremiumRules).observe(app,{childList:true,attributes:true,attributeFilter:["data-screen"]});
mountPremiumRules();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2410.js')
css.write_text(css.read_text()+"""
body:has(#app[data-screen=help] .rp-board){background:#100905!important;overflow:auto!important}
#app[data-screen=help]:has(.rp-board){display:block!important;max-width:none!important;width:100%!important;height:100dvh!important;max-height:none!important;margin:0!important;padding:0!important;overflow-y:auto!important;overflow-x:hidden!important;background:#100905!important}
.rp-board{width:min(100%,560px);margin:0 auto;padding:0 0 env(safe-area-inset-bottom,0px);box-sizing:border-box}
.rp-poster{position:relative;width:100%;aspect-ratio:852/1846;overflow:hidden}
#app .rp-art{display:block!important;width:100%!important;height:auto!important;max-height:none!important;margin:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;object-fit:contain!important}
#app .rp-back{position:absolute!important;left:1%;top:9.5%;width:17%;height:4.7%;min-height:0!important;padding:0!important;margin:0!important;opacity:0!important;z-index:5;cursor:pointer}
#app .rp-back:focus-visible{opacity:1!important;outline:3px solid #fff}
.rp-detail{margin:8px 10px 16px;padding:12px;border:1px solid #d6a64c;border-radius:14px;background:#1a1008;color:#fff0cf;text-align:left}
.rp-detail summary{font-weight:900;color:#ffd675;cursor:pointer;text-align:center;padding:8px}
.rp-detail h2{color:#ffd675;font-size:18px}
#app[data-screen=help] .rp-detail p{font-size:15px!important;line-height:1.5!important}
#app[data-screen=help] .rp-detail .scoring-help>div{font-size:15px!important}
""")
copyfile(css,root/'style-2410.css')
entry=html.read_text().replace('app-2350.js','app-2410.js').replace('style-2340.css','style-2410.css')
assert 'app-2410.js' in entry and 'style-2410.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
# Retire only the superseded active snapshots after the replacement is ready.
for name in ('app-2350.js','style-2340.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.24.0','guindis-v2.24.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
assert all(name in files for name in ('app-2410.js','style-2410.css','assets/rules-premium-v241.webp'))
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.1: continuous setup artwork, live original controls and two-player pagination.
copyfile(Path('setup-premium-v251.webp'),root/'assets/setup-premium-v251.webp')
setup_bytes=(root/'assets/setup-premium-v251.webp').read_bytes()
assert setup_bytes[:4]==b'RIFF' and setup_bytes[8:12]==b'WEBP'
setup_uri='data:image/webp;base64,'+base64.b64encode(setup_bytes).decode('ascii')
s=p.read_text()
s+='''
let setupPage=0;
function mountPremiumSetup(){
 if(app.dataset.screen!=="setup"||app.querySelector(".sp-board"))return;
 const players=[...app.querySelectorAll(".player-choice")];
 const get=a=>app.querySelector('button[data-act="'+a+'"]');
 const minus=get("minus"),plus=get("plus"),classic=get("mode:classic"),battle=get("mode:battle"),goal=app.querySelector(".classic-target"),back=app.querySelector(".bar button"),startButton=get("start");
 if(!players.length||!minus||!plus||!classic||!battle||!goal||!back||!startButton)return;
 const cats=["Prohibición","Cambio de reglas","Reto","Bebida","Yo nunca","Acción gamberra","Duelo","Especial"];
 const categoryButtons=cats.map(c=>get("category:"+c)||get("category:"+c+"es"));
 if(categoryButtons.some(b=>!b))return;
 const board=document.createElement("section");board.className="sp-board";
 function place(node,cls,x,y,w,h){node.classList.add("sp-slot",cls);Object.assign(node.style,{left:x+"%",top:y+"%",width:w+"%",height:h+"%"});board.append(node)}
 const original=[...app.children];
 place(back,"sp-hit",4,10,16,4.5);place(minus,"sp-hit",27,18.5,12,4.5);place(plus,"sp-hit",61,18.5,12,4.5);
 const count=document.createElement("div");count.textContent=players.length;place(count,"sp-count",40,18.5,20,4.6);
 const maxPage=Math.ceil(players.length/2)-1;setupPage=Math.max(0,Math.min(setupPage,maxPage));
 const pageNodes=[];
 players.forEach((row,i)=>{
 const input=row.querySelector("input"),buttons=[...row.querySelectorAll(".team-choice button")];
 if(!input||buttons.length!==2)return;
 const item=document.createElement("div");item.className="sp-player";item.dataset.page=Math.floor(i/2);
 input.placeholder="Jugador "+(i+1);item.append(input,...buttons);
 place(item,"sp-player-slot",5,i%2?35.6:26.7,90,7.8);pageNodes.push(item);
 });
 const pager=document.createElement("div");pager.className="sp-pager";
 const prev=document.createElement("button"),next=document.createElement("button"),status=document.createElement("span");
 prev.type=next.type="button";prev.textContent="‹";next.textContent="›";prev.setAttribute("aria-label","Jugadores anteriores");next.setAttribute("aria-label","Jugadores siguientes");
 function showPage(){pageNodes.forEach(n=>n.hidden=Number(n.dataset.page)!==setupPage);prev.disabled=setupPage===0;next.disabled=setupPage===maxPage;status.textContent=(setupPage+1)+" / "+(maxPage+1)}
 prev.onclick=()=>{setupPage=Math.max(0,setupPage-1);showPage()};next.onclick=()=>{setupPage=Math.min(maxPage,setupPage+1);showPage()};
 pager.append(prev,status,next);place(pager,"sp-pages",34,43.5,32,1.9);pager.hidden=maxPage===0;
 place(classic,"sp-mode",6,49.8,43,9);place(battle,"sp-mode",52,49.8,42,9);
 classic.classList.toggle("sp-selected",mode==="classic");battle.classList.toggle("sp-selected",mode==="battle");
 classic.textContent="CLÁSICO (INDIVIDUAL)";battle.textContent="GUINDIS VS PIPARRACOS (EQUIPOS)";
 place(goal,"sp-goal",14,64.9,72,3.8);
 const slots=[[6,75.2,29,4.1],[37,75.2,29,4.1],[67.5,75.2,26,4.1],[6,80.2,18,4],[26,80.2,21,4],[49,80.2,22,4],[73,80.2,21,4],[33,85.1,34,3.2]];
 categoryButtons.forEach((b,i)=>{b.classList.toggle("sp-off",excluded.includes(b.dataset.act.slice(9)));b.setAttribute("aria-pressed",String(!excluded.includes(b.dataset.act.slice(9))));place(b,"sp-category",...slots[i])});
 place(startButton,"sp-hit",6,90.2,88,7);
 for(const node of original)node.remove();app.append(board);showPage();
}
new MutationObserver(mountPremiumSetup).observe(app,{childList:true,attributes:true,attributeFilter:["data-screen"]});
mountPremiumSetup();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2510.js')
css.write_text(css.read_text()+"""
body:has(.sp-board){margin:0!important;overflow:hidden!important;background:#100905!important}
#app[data-screen=setup]:has(.sp-board){width:100%!important;height:100dvh!important;max-width:none!important;margin:0!important;padding:0!important;overflow:hidden!important;display:grid!important;place-items:center!important}
.sp-board{position:relative;width:min(100vw,65dvh);height:100dvh;overflow:hidden;container-type:inline-size;background:url('"""+setup_uri+"""') center/100% 100% no-repeat}
#app .sp-board .sp-slot{position:absolute!important;box-sizing:border-box!important;margin:0!important;min-height:0!important;min-width:0!important;max-width:none!important}
#app .sp-board .sp-hit{opacity:0!important}
.sp-count{display:grid;place-items:center;background:#100e08;font-size:7cqw;font-weight:900;color:white}
#app .sp-player{display:grid;grid-template-columns:40% 29% 29%;gap:1%;align-items:center;padding:1.5%;background:linear-gradient(110deg,#30100b,#110d08,#102607);border:1px solid #e6b65c;border-radius:12px}
#app .sp-player[hidden],#app .sp-pages[hidden]{display:none!important}
#app .sp-player input,#app .sp-player button{width:100%!important;height:75%!important;min-height:0!important;min-width:0!important;padding:2px!important;margin:0!important;font-size:3.3cqw!important;border-radius:9px!important;text-align:center}
#app .sp-player input{background:#181515!important;color:#fff!important}
#app .sp-player button{opacity:1!important;background:#272323!important;color:#aaa!important}
#app .sp-player button[aria-pressed=true]{color:white!important;background:linear-gradient(#e73222,#780600)!important}
#app .sp-player button:last-child[aria-pressed=true]{background:linear-gradient(#76be13,#194600)!important}
.sp-pager{display:flex;align-items:center;justify-content:space-between;background:#160e06;border-radius:8px;color:#ffe7a2;font-size:3cqw}
#app .sp-pager button{height:100%;min-height:0!important;padding:0 10px!important;font-size:4cqw!important}
#app .sp-mode{font-size:4cqw!important;line-height:1.05!important;white-space:normal!important;border:2px solid #cba64d!important;background:linear-gradient(#821d10,#350700)!important;box-shadow:none!important;color:#fff!important;padding:4px!important;border-radius:12px!important}
#app .sp-mode[data-act="mode:battle"]{background:linear-gradient(#397d0e,#103000)!important}
#app .sp-mode.sp-selected{border-color:#fff2b0!important;box-shadow:inset 0 0 12px #fff09b,0 0 7px #ffd471!important}
#app .sp-mode.sp-selected::after{content:" ✓";color:#a7ff61}
#app .sp-goal{background:#160f08!important;border:1px solid #ffd16b!important;color:#fff3cd!important;font-size:4cqw!important;text-align:center;border-radius:12px!important;padding:0!important}
#app .sp-category{background:transparent!important;color:transparent!important;text-shadow:none!important;box-shadow:none!important;border:0!important;padding:0!important;font-size:0!important;border-radius:10px!important}
#app .sp-category::after{content:"✓";position:absolute;right:2px;top:0;color:#a6ff61;background:#153b05;border-radius:50%;font:900 3cqw Arial;padding:1px}
#app .sp-category.sp-off{background:#0009!important}
#app .sp-category.sp-off::after{content:"×";color:#ff7373;background:#480a06}
""")
copyfile(css,root/'style-2510.css')
entry=html.read_text().replace('app-2410.js','app-2510.js').replace('style-2410.css','style-2510.css')
assert 'app-2510.js' in entry and 'style-2510.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2410.js','style-2410.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.24.1','guindis-v2.25.1')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.2: reliable player paging and compact, aligned live controls.
s=p.read_text()
a=s.index('let setupPage=0;')
part=s[a:]
part=part.replace('let setupPage=0;','let setupPage=0,setupLastCount=0;')
part=part.replace('const maxPage=Math.ceil(players.length/2)-1;setupPage=Math.max(0,Math.min(setupPage,maxPage));','const maxPage=Math.ceil(players.length/2)-1;if(setupLastCount&&players.length>setupLastCount)setupPage=maxPage;setupLastCount=players.length;setupPage=Math.max(0,Math.min(setupPage,maxPage));')
part=part.replace('input.placeholder="Jugador "+(i+1);item.append(input,...buttons);','''input.placeholder="Jugador "+(i+1);
 input.setAttribute("aria-label","Jugador "+(i+1));
 buttons.forEach((b,k)=>{b.replaceChildren();const pic=document.createElement("img");pic.src="assets/avatar-"+(k?"piparraco":"guindi")+".png";pic.alt="";const label=document.createElement("span");label.textContent=k?"PIPARRACO":"GUINDI";b.append(pic,label)});
 item.append(input,...buttons);''')
part=part.replace('place(item,"sp-player-slot",5,i%2?35.6:26.7,90,7.8)','place(item,"sp-player-slot",5,i%2?35.5:26.7,90,7.5)')
part=part.replace('prev.textContent="‹";next.textContent="›"','prev.textContent="◀";next.textContent="▶"')
part=part.replace('status.textContent=(setupPage+1)+" / "+(maxPage+1)','status.textContent=(setupPage*2+1)+"–"+Math.min(players.length,setupPage*2+2)+" / "+players.length')
part=part.replace('place(pager,"sp-pages",34,43.5,32,1.9)','place(pager,"sp-pages",27,42.9,46,2.9)')
part=part.replace('place(classic,"sp-mode",6,49.8,43,9);place(battle,"sp-mode",52,49.8,42,9);','place(classic,"sp-mode",6.5,49.8,42.5,8.7);place(battle,"sp-mode",52,49.8,41.5,8.7);')
part=part.replace('classic.textContent="CLÁSICO (INDIVIDUAL)";battle.textContent="GUINDIS VS PIPARRACOS (EQUIPOS)";','classic.innerHTML="<span>♟</span>CLÁSICO<small>INDIVIDUAL</small>";battle.innerHTML="<span>♟♟</span>GUINDIS VS PIPARRACOS<small>POR EQUIPOS</small>";')
assert 'setupLastCount=players.length' in part and 'b.replaceChildren()' in part
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2520.js')
css.write_text(css.read_text()+"""
#app .sp-board .sp-player{grid-template-columns:37% 29% 32%;gap:1%;padding:1.5%;background:linear-gradient(110deg,#3b100a,#130b06,#123105);border:1px solid #ffc95e}
#app .sp-board .sp-player button{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;align-items:center!important;justify-content:center!important;gap:3px!important;overflow:hidden!important;white-space:nowrap!important;font-size:2.9cqw!important;line-height:1!important;letter-spacing:0!important}
#app .sp-board .sp-player button img{position:static!important;width:6.5cqw!important;height:6.5cqw!important;max-width:30%!important;flex:0 0 auto!important;object-fit:contain!important;margin:0!important;border:0!important}
#app .sp-board .sp-player button span{display:block!important;position:static!important;min-width:0;white-space:nowrap!important;font-size:inherit!important}
#app .sp-board .sp-player button[aria-pressed=false] img{filter:grayscale(1)}
#app .sp-board .sp-player input{font-size:4cqw!important}
#app .sp-board .sp-pages{z-index:8;background:#180d06;border:1px solid #d6a64c;border-radius:20px;gap:4px;padding:0 2px;color:#ffe9b0;font-size:3.1cqw;font-weight:900}
#app .sp-board .sp-pages button{display:grid!important;place-items:center!important;width:24%!important;height:100%!important;min-height:0!important;padding:0!important;margin:0!important;font-size:3.8cqw!important;line-height:1!important;border-radius:20px!important}
#app .sp-board .sp-mode{display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:2px!important;font-size:3.6cqw!important;line-height:1!important;position:absolute!important;overflow:hidden!important}
#app .sp-board .sp-mode span{font-size:5.5cqw;color:#ffdb78}
#app .sp-board .sp-mode small{font-size:2.7cqw;color:#ffe9b4}
#app .sp-board .sp-mode.sp-selected::after{position:absolute;right:4%;top:5%;font-size:4cqw;background:#146700;border:1px solid #b8ff85;border-radius:50%;padding:2px;content:"✓"}
#app .sp-board .sp-category.sp-off{background:#0005!important}
#app .sp-board .sp-category::after{right:1px;top:1px;font-size:3cqw}
""")
copyfile(css,root/'style-2520.css')
entry=html.read_text().replace('app-2510.js','app-2520.js').replace('style-2510.css','style-2520.css')
assert 'app-2520.js' in entry and 'style-2520.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2510.js','style-2510.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.1','guindis-v2.25.2')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.3: modular setup, artwork only in header; no painted controls underneath.
s=p.read_text()
a=s.index('let setupPage=0,setupLastCount=0;')
part=s[a:]
part=part.replace('pager.hidden=maxPage===0;','pager.hidden=false;')
part=part.replace('prev.textContent="◀";next.textContent="▶"','prev.textContent="‹";next.textContent="›"')
part=part.replace('classic.innerHTML="<span>♟</span>CLÁSICO<small>INDIVIDUAL</small>";battle.innerHTML="<span>♟♟</span>GUINDIS VS PIPARRACOS<small>POR EQUIPOS</small>";','classic.innerHTML="CLÁSICO<small>Individual</small>";battle.innerHTML="GUINDIS VS PIPARRACOS<small>Por equipos</small>";')
part=part.replace('categoryButtons.forEach((b,i)=>{','categoryButtons.forEach((b,i)=>{b.textContent=["⊘ Prohibición","↻ Cambio de reglas","★ Reto","◉ Bebida","✋ Yo nunca","ϟ Acción gamberra","⚔ Duelo","♛ Especiales"][i];')
part=part.replace('place(startButton,"sp-hit",6,90.2,88,7);','''place(startButton,"sp-start",5,90.2,90,7);
 startButton.textContent="▶ ¡EMPEZAR PARTIDA!";
 minus.textContent="−";plus.textContent="+";
 minus.classList.remove("sp-hit");plus.classList.remove("sp-hit");minus.classList.add("sp-adjust");plus.classList.add("sp-adjust");
 const heading=(label,cls)=>{const h=document.createElement("div");h.textContent=label;h.className="sp-heading "+cls;board.append(h)};
 heading("Nº DE JUGADORES","sp-h-count");heading("MODO DE JUEGO","sp-h-mode");heading("OBJETIVO","sp-h-goal");heading("PERSONALIZAR BARAJA","sp-h-deck");
 const reset=document.createElement("button");reset.type="button";reset.className="sp-reset";reset.textContent="Todas";reset.onclick=()=>{excluded=[];save();render()};board.append(reset);
 ''')
part=part.replace('place(pager,"sp-pages",27,42.9,46,2.9)','place(pager,"sp-pages",23,42.5,54,4)')
part=part.replace('place(item,"sp-player-slot",5,i%2?35.5:26.7,90,7.5)','place(item,"sp-player-slot",5,i%2?34.4:26,90,7.5)')
part=part.replace('place(classic,"sp-mode",6.5,49.8,42.5,8.7);place(battle,"sp-mode",52,49.8,41.5,8.7);','place(classic,"sp-mode",5,50.5,44,8);place(battle,"sp-mode",51,50.5,44,8);')
part=part.replace('const slots=[[6,75.2,29,4.1],[37,75.2,29,4.1],[67.5,75.2,26,4.1],[6,80.2,18,4],[26,80.2,21,4],[49,80.2,22,4],[73,80.2,21,4],[33,85.1,34,3.2]];','const slots=Array.from({length:8},(_,i)=>[5+(i%4)*23,75+Math.floor(i/4)*6.5,21,5.7]);')
assert 'sp-h-deck' in part and 'sp-reset' in part
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2530.js')
css.write_text(css.read_text()+"""
#app .sp-board{background:linear-gradient(90deg,#380805,#100b07 48%,#112a04)!important;box-shadow:inset 2px 0 7px #ff3a22,inset -2px 0 7px #68ff15;isolation:isolate}
.sp-board::before{content:"";position:absolute;inset:0 0 auto;height:14.8%;background-image:url('"""+setup_uri+"""');background-size:100% 675.675%;background-position:top center;background-repeat:no-repeat;pointer-events:none;z-index:-1}
#app .sp-board .sp-heading{position:absolute;left:5%;width:90%;height:3.1%;display:flex;align-items:center;justify-content:center;color:#ffe5a0;font-size:4cqw;font-weight:900;font-style:italic;line-height:1;background:linear-gradient(180deg,#513311,#100a05);border:1px solid #dcb653;border-radius:20px;box-sizing:border-box;text-shadow:1px 2px #000}
.sp-h-count{top:15.5%}.sp-h-mode{top:47%}.sp-h-goal{top:60%}.sp-h-deck{top:70.3%;padding-right:17%}
#app .sp-board .sp-adjust,#app .sp-board .sp-start,#app .sp-board .sp-reset{background:linear-gradient(#624518,#170b04 55%,#33200a)!important;border:2px solid #efc76b!important;border-radius:12px!important;color:#fff4ce!important;box-shadow:inset 0 1px 3px #fff3a8,0 0 4px #fbc64c66!important;display:grid!important;place-items:center!important;padding:0!important;line-height:1!important;font-size:6cqw!important}
#app .sp-board .sp-count{background:transparent!important}
#app .sp-board .sp-player{border:2px solid #cfa44a;box-shadow:inset 0 0 8px #0007}
#app .sp-board .sp-player button{font-size:clamp(9px,2.9cqw,16px)!important}
#app .sp-board .sp-pages{background:#1d1207;border:1px solid #d9b056}
#app .sp-board .sp-pages button{font-family:Arial,sans-serif!important;font-size:7cqw!important;color:#ffe4a0!important;background:linear-gradient(#664719,#160b04)!important}
#app .sp-board .sp-mode{font-size:3.5cqw!important;border-radius:12px!important;box-shadow:inset 0 1px 4px #ffdd8455!important}
#app .sp-board .sp-mode.sp-selected{box-shadow:inset 0 0 8px #ffe4a2,0 0 7px #ffca60!important}
#app .sp-board .sp-goal{top:64%!important;height:5%!important}
#app .sp-board .sp-category{background:linear-gradient(#563811,#140c05)!important;color:#fff1ce!important;font-size:3cqw!important;line-height:1.04!important;white-space:normal!important;border:1px solid #e8b94c!important;padding:2px 8px 2px 3px!important;display:grid!important;place-items:center!important;text-shadow:1px 1px #000!important}
#app .sp-board .sp-category:not(.sp-off){background:linear-gradient(#497a16,#173807)!important}
#app .sp-board .sp-category.sp-off{background:linear-gradient(#30251c,#160e09)!important;color:#e3c9a1!important}
#app .sp-board .sp-category::after{font-size:2.5cqw;right:1px;top:1px}
#app .sp-board .sp-reset{position:absolute!important;right:6%;top:70.5%;width:17%;height:2.7%;font-size:3cqw!important;margin:0!important;min-height:0!important;z-index:2}
#app .sp-board .sp-start{background:linear-gradient(100deg,#ad1007,#5c1504 45%,#347b09)!important;font-size:5.2cqw!important;border-radius:30px!important;text-shadow:1px 2px #000!important}
""")
copyfile(css,root/'style-2530.css')
entry=html.read_text().replace('app-2520.js','app-2530.js').replace('style-2520.css','style-2530.css')
assert 'app-2530.js' in entry and 'style-2530.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2520.js','style-2520.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.2','guindis-v2.25.3')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.4: single continuous illustrated setup with a scrollable player list.
copyfile(Path('setup-premium-v254.webp'),root/'assets/setup-premium-v254.webp')
setup_bytes=(root/'assets/setup-premium-v254.webp').read_bytes()
assert setup_bytes[:4]==b'RIFF' and setup_bytes[8:12]==b'WEBP'
setup_uri='data:image/webp;base64,'+base64.b64encode(setup_bytes).decode('ascii')
s=p.read_text()
a=s.index('let setupPage=0,setupLastCount=0;')
s=s[:a]+'''
let setupLastCount=0,setupScroll=0;
function mountPremiumSetup(){
 if(app.dataset.screen!=="setup"||app.querySelector(".sp4-board"))return;
 const players=[...app.querySelectorAll(".player-choice")];
 const get=a=>app.querySelector('button[data-act="'+a+'"]');
 const minus=get("minus"),plus=get("plus"),classic=get("mode:classic"),battle=get("mode:battle"),goal=app.querySelector(".classic-target"),back=app.querySelector(".bar button"),startButton=get("start");
 if(!players.length||!minus||!plus||!classic||!battle||!goal||!back||!startButton)return;
 const cats=["Prohibición","Cambio de reglas","Reto","Bebida","Yo nunca","Acción gamberra","Duelo","Especial"];
 const categoryButtons=cats.map(c=>get("category:"+c)||get("category:"+c+"es"));
 if(categoryButtons.some(b=>!b))return;
 const original=[...app.children];
 const board=document.createElement("section");board.className="sp4-board";
 const place=(node,cls,x,y,w,h)=>{node.classList.add("sp4-slot",cls);Object.assign(node.style,{left:x+"%",top:y+"%",width:w+"%",height:h+"%"});board.append(node)};
 place(back,"sp4-hit",4,9.5,16,4.2);
 place(minus,"sp4-hit",27,16.5,12,3.8);place(plus,"sp4-hit",61,16.5,12,3.8);
 const count=document.createElement("div");count.textContent=players.length;place(count,"sp4-count",40,16.5,20,3.8);
 const title=document.createElement("div");title.textContent="JUGADORES ("+players.length+")";place(title,"sp4-title",32,23.1,36,2.4);
 const list=document.createElement("div");list.className="sp4-list";list.setAttribute("aria-label","Lista desplazable de jugadores");
 players.forEach((row,i)=>{
 const input=row.querySelector("input"),buttons=[...row.querySelectorAll(".team-choice button")];
 if(!input||buttons.length!==2)return;
 const item=document.createElement("div");item.className="sp4-player";
 const number=document.createElement("span");number.className="sp4-num";number.textContent=i+1;
 input.placeholder="Jugador "+(i+1);input.setAttribute("aria-label","Jugador "+(i+1));
 buttons.forEach((b,k)=>{b.replaceChildren();const pic=document.createElement("img");pic.src="assets/avatar-"+(k?"piparraco":"guindi")+".png";pic.alt="";const label=document.createElement("span");label.textContent=k?"PIPARRACO":"GUINDI";b.append(pic,label)});
 item.append(number,input,...buttons);list.append(item);
 });
 place(list,"sp4-list-slot",4.8,25.9,90.4,16.5);
 const controls=document.createElement("div");controls.className="sp4-list-tools";
 const add=document.createElement("button");add.type="button";add.textContent="+ Añadir jugador";add.disabled=players.length>=20;add.onclick=()=>plus.click();
 const hint=document.createElement("span");hint.textContent=players.length>4?"↕ Desliza la lista":"2–20 jugadores";
 const remove=document.createElement("button");remove.type="button";remove.textContent="− Quitar último";remove.disabled=players.length<=2;remove.onclick=()=>minus.click();
 controls.append(add,hint,remove);place(controls,"sp4-tools-slot",4.8,42.6,90.4,3.9);
 const added=setupLastCount>0&&players.length>setupLastCount;setupLastCount=players.length;
 list.addEventListener("scroll",()=>{setupScroll=list.scrollTop},{passive:true});
 place(classic,"sp4-mode",6.5,51.2,43,7.8);place(battle,"sp4-mode",51.5,51.2,42,7.8);
 classic.classList.toggle("sp4-on",mode==="classic");battle.classList.toggle("sp4-on",mode==="battle");
 classic.setAttribute("aria-pressed",String(mode==="classic"));battle.setAttribute("aria-pressed",String(mode==="battle"));
 classic.innerHTML="<span>♟</span>CLÁSICO<small>Individual</small>";battle.innerHTML="<span>♟♟</span>GUINDIS VS PIPARRACOS<small>Por equipos</small>";
 place(goal,"sp4-goal",26,63.5,48,3.2);
 const slots=[[5.8,73,21,6.1],[28.7,73,21,6.1],[51.3,73,21,6.1],[74,73,20.5,6.1],[5.8,80.4,21,6.1],[28.7,80.4,21,6.1],[51.3,80.4,21,6.1],[74,80.4,20.5,6.1]];
 categoryButtons.forEach((b,i)=>{const enabled=!excluded.includes(b.dataset.act.slice(9));b.classList.toggle("sp4-off",!enabled);b.setAttribute("aria-pressed",String(enabled));place(b,"sp4-category",...slots[i])});
 const reset=document.createElement("button");reset.type="button";reset.textContent="Todas";reset.className="sp4-reset";reset.onclick=()=>{excluded=[];save();render()};place(reset,"sp4-reset-slot",76,68.8,19,3.1);
 place(startButton,"sp4-hit",6,89.3,88,7.8);
 for(const node of original)node.remove();app.append(board);
 list.scrollTop=added?list.scrollHeight:setupScroll;
}
new MutationObserver(mountPremiumSetup).observe(app,{childList:true,attributes:true,attributeFilter:["data-screen"]});
mountPremiumSetup();
'''
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2540.js')
css.write_text(css.read_text()+"""
body:has(.sp4-board){margin:0!important;overflow:hidden!important;background:#100905!important}
#app[data-screen=setup]:has(.sp4-board){width:100%!important;height:100dvh!important;max-width:none!important;margin:0!important;padding:0!important;overflow:hidden!important;display:grid!important;place-items:center!important}
#app .sp4-board{position:relative;width:min(100vw,65dvh);height:100dvh;overflow:hidden;container-type:inline-size;background:url('"""+setup_uri+"""') center/100% 100% no-repeat}
#app .sp4-board .sp4-slot{position:absolute!important;box-sizing:border-box!important;margin:0!important;min-height:0!important;min-width:0!important;max-width:none!important}
#app .sp4-hit{opacity:0!important;cursor:pointer}
#app .sp4-hit:focus-visible{opacity:1!important;outline:2px solid white}
.sp4-count,.sp4-title{display:grid;place-items:center;background:#100e08;color:#fff4d6;font-weight:900;line-height:1;text-align:center}
.sp4-count{font-size:7cqw}.sp4-title{font-size:3.5cqw;border-radius:20px}
#app .sp4-list{display:flex;flex-direction:column;gap:4px;padding:4px 5px;background:linear-gradient(100deg,#310c07,#100b06 50%,#132805);border-radius:8px;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;touch-action:pan-y;scrollbar-width:thin;scrollbar-color:#d6ad50 #190f07}
#app .sp4-player{display:grid;grid-template-columns:8% 35% 26% 29%;gap:0.66%;align-items:center;flex:0 0 max(30px,calc((100dvh * .165 - 20px)/4));min-height:0}
.sp4-num{display:grid;place-items:center;border:1px solid #edbf5c;border-radius:50%;aspect-ratio:1;color:#ffe9ac;background:#201207;font-size:3.6cqw;font-weight:900}
#app .sp4-player input,#app .sp4-player button{width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;box-sizing:border-box!important;margin:0!important;padding:0 3px!important;border:1px solid #e8bc5c!important;border-radius:8px!important;box-shadow:none!important}
#app .sp4-player input{font-family:Arial,sans-serif!important;font-size:max(16px,3.5cqw)!important;background:#141110!important;color:#fff!important;text-align:center}
#app .sp4-player button{display:flex!important;align-items:center!important;justify-content:center!important;flex-wrap:nowrap!important;gap:2px!important;overflow:hidden!important;white-space:nowrap!important;background:linear-gradient(#45413e,#191615)!important;color:#aaa!important;font-size:2.7cqw!important;line-height:1!important}
#app .sp4-player button img{width:5.7cqw!important;height:5.7cqw!important;max-width:29%!important;object-fit:contain!important;margin:0!important;border:0!important;flex:none!important}
#app .sp4-player button span{font-size:inherit!important;white-space:nowrap!important}
#app .sp4-player button[aria-pressed=true]{background:linear-gradient(#fa3525,#780600)!important;color:#fff!important;box-shadow:inset 0 0 4px #ffcf69!important}
#app .sp4-player button:last-child[aria-pressed=true]{background:linear-gradient(#78c819,#194600)!important}
#app .sp4-player button[aria-pressed=false] img{filter:grayscale(1)}
#app .sp4-list-tools{display:grid;grid-template-columns:34% 30% 34%;gap:1%;align-items:center;padding:2px;background:#1a1008;border-radius:8px}
#app .sp4-list-tools button,#app .sp4-reset{min-height:0!important;height:100%!important;margin:0!important;padding:0 3px!important;border:1px solid #ffd16b!important;border-radius:10px!important;background:linear-gradient(#604018,#170c04)!important;color:#fff1ce!important;font-size:2.9cqw!important;line-height:1!important}
.sp4-list-tools span{text-align:center;color:#ffe6a5;font-size:2.6cqw;font-weight:700}
#app .sp4-mode{display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:1px!important;background:linear-gradient(#b01c0b,#470400)!important;color:#fff7d9!important;border:2px solid #e4ad43!important;border-radius:14px!important;font-size:3.6cqw!important;line-height:1!important;padding:2px!important;box-shadow:none!important}
#app .sp4-mode[data-act="mode:battle"]{background:linear-gradient(#4b9410,#153900)!important}
#app .sp4-mode span{font-size:4.7cqw;color:#ffdd7d}
#app .sp4-mode small{font-size:2.8cqw}
#app .sp4-mode.sp4-on{border-color:#fff1a3!important;box-shadow:inset 0 0 8px #fff3a1,0 0 7px #ffdf64!important}
#app .sp4-mode::after{content:"";position:absolute;right:4%;top:6%;width:4cqw;height:4cqw;border:1px solid #fff3c9;border-radius:50%;background:#170d07}
#app .sp4-mode.sp4-on::after{content:"✓";display:grid;place-items:center;background:#218d0b;color:white;font:900 3cqw Arial}
#app .sp4-goal{background:#211306!important;color:#fff4d1!important;border:0!important;border-radius:8px!important;font-size:4cqw!important;text-align:center;padding:0!important}
#app .sp4-category{background:transparent!important;color:transparent!important;border:0!important;box-shadow:none!important;text-shadow:none!important;font-size:0!important;padding:0!important;border-radius:12px!important}
#app .sp4-category::after{content:"✓";position:absolute;right:0;top:0;width:5cqw;height:5cqw;display:grid;place-items:center;background:#169a0c;color:#fff;border:1px solid white;border-radius:50%;font:900 3.8cqw Arial}
#app .sp4-category.sp4-off{background:#0009!important}
#app .sp4-category.sp4-off::after{content:"×";background:#9e160b}
""")
copyfile(css,root/'style-2540.css')
entry=html.read_text().replace('app-2530.js','app-2540.js').replace('style-2530.css','style-2540.css')
assert 'app-2540.js' in entry and 'style-2540.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2530.js','style-2530.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.3','guindis-v2.25.4')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
assert all(name in files for name in ('app-2540.js','style-2540.css','assets/setup-premium-v254.webp'))
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.5: use the illustrated controls themselves, with only live states and a clean player viewport.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
part=part.replace('place(list,"sp4-list-slot",4.8,25.9,90.4,16.5);','place(list,"sp4-list-slot",4.8,26.2,90.4,16.2);')
part=part.replace('classic.innerHTML="<span>♟</span>CLÁSICO<small>Individual</small>";battle.innerHTML="<span>♟♟</span>GUINDIS VS PIPARRACOS<small>Por equipos</small>";','classic.textContent="Clásico individual";battle.textContent="Guindis vs Piparracos por equipos";')
part=part.replace('place(classic,"sp4-mode",6.5,51.2,43,7.8);place(battle,"sp4-mode",51.5,51.2,42,7.8);','place(classic,"sp4-mode",5.5,50.7,44.5,8.5);place(battle,"sp4-mode",51,50.7,43.5,8.5);')
part=part.replace('place(goal,"sp4-goal",26,63.5,48,3.2);','place(goal,"sp4-goal",24,63.4,55,3.4);')
part=part.replace('list.scrollTop=added?list.scrollHeight:setupScroll;','list.scrollTop=added?list.scrollHeight:(players.length<=4?0:setupScroll);')
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2550.js')
css.write_text(css.read_text()+"""
#app .sp4-board .sp4-reset.sp4-slot{height:3.1%!important;max-height:3.1%!important;width:19%!important;display:flex!important;align-items:center!important;justify-content:center!important;z-index:5;background:linear-gradient(#327c09,#102900)!important;border:2px solid #eac15e!important;font-size:3.4cqw!important;color:#fff!important}
#app .sp4-board .sp4-list{padding:2px 4px!important;gap:3px!important;justify-content:flex-start!important;align-items:stretch!important;scroll-padding:2px;box-shadow:inset 0 0 8px #000}
#app .sp4-board .sp4-player{flex:0 0 calc((100% - 9px)/4)!important;min-height:28px!important;max-height:none!important;margin:0!important}
#app .sp4-board .sp4-player button{font-size:clamp(9px,2.7cqw,14px)!important;background:linear-gradient(#49423b,#1b1715 45%,#29221c)!important;border:1px solid #99836a!important}
#app .sp4-board .sp4-player button[aria-pressed=true]{background:linear-gradient(#ff7160,#db1a0c 40%,#710300 70%,#e1280b)!important;border-color:#ffe293!important;box-shadow:inset 0 1px 3px #fff3ac,0 0 4px #ff5f25!important}
#app .sp4-board .sp4-player button:last-child[aria-pressed=true]{background:linear-gradient(#b8f443,#5ba80a 40%,#164000 70%,#4a8f05)!important;box-shadow:inset 0 1px 3px #fff3ac,0 0 4px #7fff2c!important}
#app .sp4-board .sp4-mode{background:transparent!important;color:transparent!important;text-shadow:none!important;font-size:0!important;border:0!important;box-shadow:none!important;overflow:visible!important}
#app .sp4-board .sp4-mode:not(.sp4-on){background:#0005!important}
#app .sp4-board .sp4-mode.sp4-on{box-shadow:inset 0 0 9px #ffe491,0 0 6px #ffc44b!important}
#app .sp4-board .sp4-mode::after{right:1%;top:-1%;width:6.5cqw;height:6.5cqw;box-sizing:border-box;background:#17100d;border:2px solid #ffe6af;box-shadow:0 1px 4px #000}
#app .sp4-board .sp4-mode.sp4-on::after{background:#159d13;font-size:4.7cqw}
#app .sp4-board .sp4-goal{appearance:none!important;-webkit-appearance:none!important;background:#201306!important;border:0!important;box-shadow:none!important;text-align:center!important}
#app .sp4-board .sp4-category::after{width:5.7cqw;height:5.7cqw;right:-.2cqw;top:-.8cqw;box-sizing:border-box;font-size:4cqw;border:2px solid white;box-shadow:0 1px 3px #000}
#app .sp4-board .sp4-category.sp4-off{background:#0006!important}
#app .sp4-board .sp4-category:not(.sp4-off){box-shadow:inset 0 0 7px #ffdf7466!important}
""")
copyfile(css,root/'style-2550.css')
entry=html.read_text().replace('app-2540.js','app-2550.js').replace('style-2540.css','style-2550.css')
assert 'app-2550.js' in entry and 'style-2550.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2540.js','style-2540.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.4','guindis-v2.25.5')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.6: polish setup spacing and selection states.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
part=part.replace('list.className="sp4-list";','list.className="sp4-list";list.dataset.count=String(players.length);')
part=part.replace('place(goal,"sp4-goal",24,63.4,55,3.4);','place(goal,"sp4-goal",22,63.5,58,3.1);')
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2560.js')
css.write_text(css.read_text()+"""
#app .sp4-board .sp4-list[data-count="2"]{justify-content:center!important;gap:8px!important}
#app .sp4-board .sp4-list[data-count="2"] .sp4-player{flex:0 0 calc((100% - 8px)/2)!important;max-height:58px!important}
#app .sp4-board .sp4-list[data-count="3"] .sp4-player{flex:0 0 calc((100% - 6px)/3)!important}
#app .sp4-board .sp4-player input,#app .sp4-board .sp4-player button{height:88%!important;border-radius:10px!important}
#app .sp4-board .sp4-player button img{width:7cqw!important;height:7cqw!important}
#app .sp4-board .sp4-mode.sp4-on{box-shadow:none!important}
#app .sp4-board .sp4-mode::after{right:1%;top:-1%;width:7cqw;height:7cqw;border:2px solid #f9e3a9}
#app .sp4-board .sp4-category::after{right:-.2cqw;top:-.8cqw;width:6.5cqw;height:6.5cqw;background:#148b14;border:2px solid #fff3c9}
#app .sp4-board .sp4-category.sp4-off{background:#0007!important;box-shadow:none!important}
#app .sp4-board .sp4-category.sp4-off::after{content:"";background:#211b16;border:2px solid #a48a61;box-shadow:0 1px 3px #000}
#app .sp4-board .sp4-goal{background:linear-gradient(180deg,#442d0e,#110b05 55%,#33200a)!important;border-radius:25px!important;font-weight:900!important;color:#fff4d2!important}
""")
copyfile(css,root/'style-2560.css')
entry=html.read_text().replace('app-2550.js','app-2560.js').replace('style-2550.css','style-2560.css')
assert 'app-2560.js' in entry and 'style-2560.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2550.js','style-2550.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.5','guindis-v2.25.6')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.7: precise player list sizing and quieter selection controls.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
part=part.replace('place(list,"sp4-list-slot",4.8,26.2,90.4,16.2);','place(list,"sp4-list-slot",4.8,26.2,90.4,16.2);')
part=part.replace('hint.textContent=players.length>4?"↕ Desliza la lista":"2–20 jugadores";','hint.textContent=players.length>4?"Más jugadores ↓":"2–20 jugadores";')
part=part.replace('reset.textContent="Todas";','reset.textContent=excluded.length?"Todas":"✓ Todas";')
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2570.js')
css.write_text(css.read_text()+"""
#app .sp4-board .sp4-list{padding:3px 4px!important;gap:4px!important;scroll-snap-type:y proximity;box-sizing:border-box!important}
#app .sp4-board .sp4-list .sp4-player{flex:0 0 calc((100% - 12px)/4)!important;min-height:0!important;scroll-snap-align:start;grid-template-columns:8% 35% 26% 29%;gap:.66%;align-items:center}
#app .sp4-board .sp4-list[data-count="2"] .sp4-player{flex:0 0 calc((100% - 8px)/2)!important;max-height:58px!important}
#app .sp4-board .sp4-list[data-count="3"] .sp4-player{flex:0 0 calc((100% - 8px)/3)!important}
#app .sp4-board .sp4-player button,#app .sp4-board .sp4-player input{height:94%!important;max-height:100%!important}
#app .sp4-board .sp4-num{height:86%;width:100%;aspect-ratio:auto;border-radius:50%;box-sizing:border-box}
#app .sp4-board .sp4-player button img{display:block!important;visibility:visible!important;opacity:1!important;position:static!important;width:6cqw!important;height:6cqw!important;max-width:28%!important;max-height:90%!important;flex:0 0 auto!important}
#app .sp4-board .sp4-player button[aria-pressed=false] img{filter:grayscale(1) brightness(.85)!important}
#app .sp4-board .sp4-player button[aria-pressed=false]{color:#bdb5a8!important}
#app .sp4-board .sp4-mode::after{right:1%;top:-1%;width:7.8cqw;height:7.8cqw}
#app .sp4-board .sp4-category::after{right:-.45cqw;top:-1.2cqw;width:7.2cqw;height:7.2cqw;background:#148b14;border:2px solid #fff3c9}
#app .sp4-board .sp4-category.sp4-off{background:#0005!important}
#app .sp4-board .sp4-category.sp4-off::after{content:"";background:#211b16;border:2px solid #bca171}
#app .sp4-board .sp4-list-tools{padding:2px!important;gap:1%;background:linear-gradient(90deg,#2c1008,#160e06,#172607);border-radius:8px}
#app .sp4-board .sp4-list-tools button{border:1px solid #ffd47c!important;background:linear-gradient(#6c4a19,#1c1006 55%,#3b260e)!important;box-shadow:inset 0 1px 2px #fff0a655!important}
#app .sp4-board .sp4-list-tools button:disabled{opacity:.55!important}
""")
copyfile(css,root/'style-2570.css')
entry=html.read_text().replace('app-2560.js','app-2570.js').replace('style-2560.css','style-2570.css')
assert 'app-2570.js' in entry and 'style-2570.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2560.js','style-2560.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.6','guindis-v2.25.7')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.8 premium finish, scoped to configuration.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
old='item.className="sp4-player";'
assert old in part
part=part.replace(old,old+'item.dataset.team=teams[i]==="piparraco"?"piparraco":"guindi";',1)
old='reset.textContent=excluded.length?"Todas":"✓ Todas";'
assert old in part
part=part.replace(old,'const enabledCount=categoryButtons.filter(b=>!excluded.includes(b.dataset.act.slice(9))).length;reset.textContent="TODAS · "+enabledCount+"/8";',1)
old='place(startButton,"sp4-hit",6,89.3,88,7.8);'
assert old in part
part=part.replace(old,'''place(startButton,"sp4-start",6,89.3,88,7.8);
 const validDeck=ids.some(id=>!excluded.includes(cat(id)));
 const validTeams=mode!=="battle"||new Set(names.map((_,i)=>teams[i]||"guindi")).size>=2;
 const ready=validDeck&&validTeams;
 startButton.classList.toggle("sp4-ready",ready);
 startButton.classList.toggle("sp4-blocked",!ready);
 startButton.setAttribute("aria-disabled",String(!ready));
 startButton.setAttribute("aria-label",ready?"Empezar partida":!validDeck?"Selecciona al menos una categoría":"Elige jugadores de ambos equipos");
 if(!ready){const reason=document.createElement("div");reason.className="sp4-reason";reason.textContent=!validDeck?"Selecciona al menos una categoría":"Necesitas jugadores de ambos equipos";board.append(reason)}
 ''',1)
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2580.js')
css.write_text(css.read_text()+"""
#app .sp4-board .sp4-list .sp4-player{box-sizing:border-box!important;border:1px solid #91452a;border-radius:10px;padding:2px 3px;background:linear-gradient(100deg,#4b0d0877,#140d0877);box-shadow:inset 0 0 5px #f13b1422}
#app .sp4-board .sp4-list .sp4-player[data-team=piparraco]{border-color:#648b2c;background:linear-gradient(100deg,#183c0877,#111b0877);box-shadow:inset 0 0 5px #8ce92b22}
#app .sp4-board .sp4-num{height:auto!important;width:min(100%,6cqw)!important;aspect-ratio:1!important;justify-self:center;border:1px solid #ffd578;background:radial-gradient(circle at 35% 20%,#745224,#1b1005 75%);box-shadow:inset 0 1px 2px #ffe4a455;font-size:3.3cqw}
#app .sp4-board .sp4-player input{font-family:inherit!important;font-weight:700!important;font-size:max(16px,3.7cqw)!important;letter-spacing:.1px}
#app .sp4-board .sp4-player button img{width:7cqw!important;height:7cqw!important;max-width:34%!important;max-height:92%!important}
#app .sp4-board .sp4-player button[aria-pressed=false] img{filter:grayscale(.8) brightness(.95)!important}
#app .sp4-board .sp4-mode::after{right:1%;top:-1%;width:5.7cqw;height:5.7cqw;font-size:3.6cqw}
#app .sp4-board .sp4-category::after{right:-.45cqw;top:-1.2cqw;width:5.5cqw;height:5.5cqw;font-size:3.6cqw}
#app .sp4-board .sp4-category.sp4-off{background:#0003!important}
#app .sp4-board .sp4-reset.sp4-slot{font-size:2.9cqw!important;white-space:nowrap!important}
#app .sp4-board .sp4-start{background:transparent!important;color:transparent!important;font-size:0!important;border:0!important;text-shadow:none!important;box-shadow:none!important;padding:0!important;border-radius:40px!important;cursor:pointer}
#app .sp4-board .sp4-start.sp4-ready{animation:sp4Ready 2.8s ease-in-out infinite}
@keyframes sp4Ready{0%,100%{box-shadow:0 0 3px #ffd04b33!important}50%{box-shadow:0 0 14px #ffe075bb,inset 0 0 8px #fff3b755!important}}
#app .sp4-board .sp4-start.sp4-blocked{background:#0009!important;cursor:not-allowed}
.sp4-reason{position:absolute;left:8%;width:84%;top:96.6%;height:2.2%;display:grid;place-items:center;background:#201207;color:#ffe1a3;font-size:2.8cqw;font-weight:700;border-radius:9px;text-align:center;pointer-events:none}
@media(prefers-reduced-motion:reduce){#app .sp4-board .sp4-start.sp4-ready{animation:none}}
""")
copyfile(css,root/'style-2580.css')
entry=html.read_text().replace('app-2570.js','app-2580.js').replace('style-2570.css','style-2580.css')
assert 'app-2580.js' in entry and 'style-2580.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2570.js','style-2570.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.7','guindis-v2.25.8')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.9: restore proven start hit target and mask original mode badges.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
old='place(startButton,"sp4-start",6,89.3,88,7.8);'
assert old in part
part=part.replace(old,'place(startButton,"sp4-hit",6,89.3,88,7.8);',1)
part=part.replace('startButton.setAttribute("aria-disabled",String(!ready));','startButton.removeAttribute("aria-disabled");startButton.disabled=false;',1)
# Use the same validated start action as the original setup, without relying on the moved button handler.
needle='startButton.setAttribute("aria-label",ready?"Empezar partida":!validDeck?"Selecciona al menos una categoría":"Elige jugadores de ambos equipos");'
assert needle in part
part=part.replace(needle,needle+'''
 startButton.addEventListener("click",e=>{
 e.preventDefault();e.stopImmediatePropagation();
 if(!ids.some(id=>!excluded.includes(cat(id)))){alert("Selecciona al menos una categoría. Pulsa TODAS para activarlas.");return}
 if(mode==="battle"&&new Set(names.map((_,i)=>teams[i]||"guindi")).size<2){alert("Elige jugadores de ambos equipos");return}
 start();
 },true);
 ''',1)
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-2590.js')
css.write_text(css.read_text()+"""
#app .sp4-board button[data-act="start"].sp4-hit{opacity:1!important;z-index:20!important;pointer-events:auto!important;display:block!important;background:transparent!important;color:transparent!important;border:0!important;box-shadow:none!important;text-shadow:none!important;font-size:0!important;padding:0!important;border-radius:30px!important;touch-action:manipulation}
#app .sp4-board button[data-act="start"].sp4-blocked{background:#0005!important}
#app .sp4-board .sp4-reason{pointer-events:none!important;z-index:21}
#app .sp4-board .sp4-mode::after{right:3.3%;top:-1.6%;width:7.3cqw;height:7.3cqw;border:2px solid #ffe6af;box-shadow:0 0 0 2px #19120a;font-size:4.7cqw;pointer-events:none}
#app .sp4-board .sp4-mode[data-act="mode:battle"]::after{right:3.1%}
""")
copyfile(css,root/'style-2590.css')
entry=html.read_text().replace('app-2580.js','app-2590.js').replace('style-2580.css','style-2590.css')
assert 'app-2590.js' in entry and 'style-2590.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2580.js','style-2580.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.8','guindis-v2.25.9')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.10: clean continuous gold player panel, no residual painted rows.
css.write_text(css.read_text()+"""
#app .sp4-board .sp4-list{top:25.5%!important;height:16.9%!important;left:4.5%!important;width:91%!important;padding:6px 6px 3px!important;gap:3px!important;border-radius:8px!important;background:linear-gradient(100deg,#241006 0%,#100c07 52%,#152006 100%)!important;border:1px solid #a87b32!important;box-shadow:inset 0 2px 6px #000b!important;scrollbar-color:#e4bb5d #251b10!important;scroll-padding-top:6px;z-index:2}
#app .sp4-board .sp4-title{z-index:4}
#app .sp4-board .sp4-list .sp4-player{flex:0 0 calc((100% - 9px)/4)!important;box-sizing:border-box!important;grid-template-columns:9% 34% 26% 29%;gap:.66%;padding:1px 2px 2px!important;border:0!important;border-bottom:1px solid #a7793655!important;border-radius:0!important;background:transparent!important;box-shadow:none!important}
#app .sp4-board .sp4-list[data-count="2"] .sp4-player{flex-basis:calc((100% - 8px)/2)!important;max-height:58px!important}
#app .sp4-board .sp4-list[data-count="3"] .sp4-player{flex-basis:calc((100% - 6px)/3)!important}
#app .sp4-board .sp4-player:last-child{border-bottom:0!important}
#app .sp4-board .sp4-num{width:min(100%,7cqw)!important;aspect-ratio:1!important;height:auto!important;border:2px solid #ffd36d!important;background:radial-gradient(circle at 30% 20%,#b07b28,#39200a 55%,#140a03)!important;box-shadow:inset 0 1px 3px #fff0a8,0 0 4px #ffae3566!important;font-weight:900;font-size:3.7cqw}
#app .sp4-board .sp4-player input{border:1.5px solid #f3cb73!important;border-radius:12px!important;background:linear-gradient(#1b1715,#110d0b)!important;font-style:italic!important;font-weight:800!important;height:90%!important}
#app .sp4-board .sp4-player button{height:90%!important;border-radius:12px!important}
#app .sp4-board .sp4-player button[aria-pressed=false]{background:linear-gradient(#51473c,#211b16 50%,#30271e)!important}
#app .sp4-board .sp4-player button[aria-pressed=false] img{filter:saturate(.4) brightness(.9)!important}
#app .sp4-board .sp4-list-tools{z-index:3;background:linear-gradient(90deg,#2c1408,#191006 50%,#1a2708)!important}
#app .sp4-board .sp4-list-tools button{border:1.5px solid #ffdc8a!important;border-radius:20px!important;background:linear-gradient(#806023,#35200a 38%,#160c04 65%,#51320d)!important;box-shadow:inset 0 1px 3px #fff1b599,0 0 4px #ffb84b44!important}
""")
copyfile(css,root/'style-25100.css')
entry=html.read_text().replace('style-2590.css','style-25100.css')
assert 'style-25100.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
(root/'style-2590.css').unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.9','guindis-v2.25.10')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.11: preserve native start flow, explicitly synchronize setup inputs,
# expose validation failures and ensure the actual button receives touches.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
old='startButton.addEventListener("click",e=>{'
i=part.index(old)
j=part.index('},true);',i)+len('},true);')
part=part[:i]+'''startButton.addEventListener("click",e=>{
 e.preventDefault();e.stopImmediatePropagation();
 const fields=[...board.querySelectorAll(".sp4-player input")];
 fields.forEach((field,i)=>{names[i]=field.value.trim()||"Jugador "+(i+1)});
 target=Number(goal.value);
 if(!ids.some(id=>!excluded.includes(cat(id)))){
 alert("Activa al menos una categoría de cartas pulsando TODAS.");return;
 }
 if(mode==="battle"&&new Set(names.map((_,i)=>teams[i]||"guindi")).size<2){
 alert("Asigna al menos un jugador a cada equipo.");return;
 }
 try{save();start();}catch(err){console.error("Error al iniciar partida",err);alert("No se pudo iniciar: "+(err.message||err));}
 },true);'''+part[j:]
part=part.replace('place(startButton,"sp4-hit",6,89.3,88,7.8);','place(startButton,"sp4-hit",6,89.3,88,7.8);startButton.type="button";',1)
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25110.js')
css.write_text(css.read_text()+"""
#app .sp4-board button[data-act="start"].sp4-hit{position:absolute!important;inset:auto!important;left:6%!important;top:89.3%!important;width:88%!important;height:7.8%!important;max-height:7.8%!important;min-height:0!important;transform:none!important;visibility:visible!important;pointer-events:auto!important;z-index:100!important}
""")
copyfile(css,root/'style-25110.css')
entry=html.read_text().replace('app-2590.js','app-25110.js').replace('style-25100.css','style-25110.css')
assert 'app-25110.js' in entry and 'style-25110.css' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('app-2590.js','style-25100.css'):
    if name not in entry and name not in s and name not in css.read_text():
        (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.10','guindis-v2.25.11')
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.12: the setup renderer moved the real start button into the board,
# then removed it because it was in the original app.children snapshot.
# Only detach nodes that still belong to the old layout.
s=p.read_text()
a=s.index('let setupLastCount=0,setupScroll=0;')
part=s[a:]
old_cleanup='for(const node of original)node.remove();app.append(board);'
new_cleanup='for(const node of original){if(node.parentElement===app)node.remove()}app.append(board);'
assert part.count(old_cleanup)==1
part=part.replace(old_cleanup,new_cleanup,1)
old_start='try{save();start();}catch(err){console.error("Error al iniciar partida",err);alert("No se pudo iniciar: "+(err.message||err));}'
new_start='try{save();if(!game?.current||approvedNewGame)start();else brandedNewGame(startButton);}catch(err){console.error("Error al iniciar partida",err);gvAlert("No se pudo iniciar: "+(err.message||err));}'
assert part.count(old_start)==1
part=part.replace(old_start,new_start,1)
part=part.replace('alert("Activa al menos una categoría de cartas pulsando TODAS.");','gvAlert("Activa al menos una categoría de cartas pulsando TODAS.");',1)
part=part.replace('alert("Asigna al menos un jugador a cada equipo.");','gvAlert("Asigna al menos un jugador a cada equipo.");',1)
s=s[:a]+part
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25120.js')
entry=html.read_text().replace('app-25110.js','app-25120.js')
assert 'app-25120.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
(root/'app-25110.js').unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.11','guindis-v2.25.12')
assert 'guindis-v2.25.12' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.13: fit the illustrated home menu to the actual viewport height.
# The percentage hit areas continue to scale with the same background image.
css.write_text(css.read_text()+"""
@media (max-width: 700px) and (orientation: portrait){
html:has(#app[data-screen=home]),body:has(#app[data-screen=home]){
 height:100dvh!important;min-height:0!important;overflow:hidden!important;
}
body:has(#app[data-screen=home]){
 display:flex!important;align-items:stretch!important;justify-content:center!important;box-sizing:border-box!important;
 padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)!important;
 background:linear-gradient(90deg,#470403 0%,#2a0a03 35%,#201803 54%,#123b04 82%,#071e02 100%)!important;
}
#app[data-screen=home]{
 width:100%!important;max-width:none!important;
 height:100%!important;min-height:0!important;max-height:none!important;
 aspect-ratio:auto!important;margin:0!important;padding:0!important;
 background-size:100% 100%!important;background-position:center!important;
}
}
""")
copyfile(css,root/'style-25130.css')
entry=html.read_text().replace('style-25110.css','style-25130.css')
assert 'style-25130.css' in entry and 'app-25120.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
(root/'style-25110.css').unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.12','guindis-v2.25.13')
assert 'guindis-v2.25.13' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.14: restore undistorted artwork on tall phones.
# The portrait artwork has a native 852:1846 aspect ratio. Scale the entire
# canvas uniformly and bleed the same colored background into safe areas.
css.write_text(css.read_text()+"""
html{background-color:#100904; color-scheme:dark}
@media (max-width:700px) and (orientation:portrait){
html:has(#app[data-screen=home]){background:#100904!important}
body:has(#app[data-screen=home]){
 --home-available:calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px));
 display:flex!important;align-items:center!important;justify-content:center!important;
 position:relative!important;isolation:isolate!important;
 background:#100904!important;
}
body:has(#app[data-screen=home])::before{
 display:block!important;content:""!important;position:fixed!important;inset:-18px!important;
 background:linear-gradient(90deg,#2c04032b,#10090430,#071e022b),url('assets/home-premium.webp') center/100% 100% no-repeat!important;
 filter:blur(16px) brightness(.77)!important;opacity:1!important;z-index:-1!important;pointer-events:none!important;
}
#app[data-screen=home]{
 flex:none!important;width:min(100%,calc(var(--home-available) * 852 / 1846))!important;
 max-width:none!important;height:auto!important;min-height:0!important;max-height:var(--home-available)!important;
 aspect-ratio:852/1846!important;margin:0!important;padding:0!important;
 background:none!important;overflow:hidden!important;
}
#app[data-screen=home]::after{
 display:block!important;content:""!important;position:absolute!important;inset:0!important;
 background:url('assets/home-premium.webp') center/100% 100% no-repeat!important;
 mask-image:linear-gradient(to right,transparent 0%,#000 3%,#000 97%,transparent 100%);
 z-index:0!important;pointer-events:none!important;
}
#app[data-screen=home]::before{
 left:21%!important;top:91.05%!important;width:58%!important;height:2.9%!important;
 background:linear-gradient(90deg,#271007,#111006 50%,#162706)!important;
 color:#fff4d6!important;font-size:clamp(10px,2.65vw,14px)!important;
}
#app[data-screen=home] button.primary{inset:57.5% auto auto 3%!important;width:94%!important;height:9.8%!important}
#app[data-screen=home] button[data-act="resume"]{inset:68.1% auto auto 16%!important;width:68%!important;height:5.7%!important}
#app[data-screen=home] .grid button:nth-child(1){inset:74.7% auto auto 2.5%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(2){inset:74.7% auto auto 51%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(3){inset:81.7% auto auto 2.5%!important;width:47%!important;height:6.3%!important}
#app[data-screen=home] .grid button:nth-child(4){inset:81.7% auto auto 51%!important;width:47%!important;height:6.3%!important}
}
""")
copyfile(css,root/'style-25140.css')
entry=html.read_text().replace('style-25130.css','style-25140.css')
entry=entry.replace('<meta name="theme-color" content="#140b09">','<meta name="theme-color" content="#100904">')
if 'apple-mobile-web-app-status-bar-style' not in entry:
    entry=entry.replace('<meta name="apple-mobile-web-app-capable" content="yes">','<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black">')
assert 'style-25140.css' in entry and 'app-25120.js' in entry and 'apple-mobile-web-app-status-bar-style' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
(root/'style-25130.css').unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.13','guindis-v2.25.14')
assert 'guindis-v2.25.14' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.15: new responsive home with real controls independent of the artwork.
# Use a dedicated DOM screen identifier so historical image-only home CSS
# cannot hide, reposition or clip the interactive menu.
asset=Path('home-responsive.webp')
assert asset.is_file() and asset.stat().st_size>10000, 'Missing home-responsive.webp'
copyfile(asset,root/'assets/home-responsive.webp')
s=p.read_text()
old="app.dataset.screen=screen;let h='';if(screen==='home'){"
new="app.dataset.screen=screen==='home'?'home-menu':screen;let h='';if(screen==='home'){"
assert s.count(old)==1
s=s.replace(old,new,1)
a=s.index("if(screen==='home'){")+len("if(screen==='home'){")
b=s.index("}else if(screen==='setup'){",a)
s=s[:a]+'''h=`<div class="hm-hero"><img src="assets/home-responsive.webp" alt="Guindis vs Piparracos" draggable="false"></div><nav class="hm-actions" aria-label="Menú principal">${btn('<span class="hm-icon" aria-hidden="true">▶</span><span>JUGAR</span>','setup','hm-play')}${game&&game.current?btn('<span class="hm-icon" aria-hidden="true">↻</span><span>CONTINUAR PARTIDA</span>','resume','hm-resume'):'<button type="button" class="hm-resume" disabled aria-label="No hay partida guardada"><span class="hm-icon" aria-hidden="true">↻</span><span>CONTINUAR PARTIDA</span></button>'}<div class="hm-grid">${btn('<span class="hm-icon hm-people" aria-hidden="true">♟</span><span>JUGADORES</span>','setup')}${btn('<span class="hm-icon hm-cards" aria-hidden="true">▣</span><span>CARTAS</span>','gallery')}${btn('<span class="hm-icon" aria-hidden="true">▤</span><span>REGLAS</span>','help')}${btn('<span class="hm-icon" aria-hidden="true">⚙</span><span>AJUSTES</span>','settings')}</div><p class="hm-footer">Diversión sin excesos · +18</p></nav>`''' +s[b:]
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25150.js')
css.write_text(css.read_text()+"""
/* The menu is intentionally outside the legacy illustrated hit-target CSS. */
html:has(#app[data-screen="home-menu"]){background:#100904!important;overflow:hidden!important;height:100dvh!important}
body:has(#app[data-screen="home-menu"]){
 margin:0!important;box-sizing:border-box!important;height:100dvh!important;min-height:0!important;
 padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px)!important;
 display:flex!important;justify-content:center!important;align-items:stretch!important;overflow:hidden!important;
 background:radial-gradient(ellipse at 0% 40%,#4a0805 0%,transparent 60%),radial-gradient(ellipse at 100% 40%,#123b04 0%,transparent 60%),#100904!important;
}
#app[data-screen="home-menu"]{
 position:relative!important;isolation:isolate!important;box-sizing:border-box!important;
 display:flex!important;flex-direction:column!important;gap:0!important;
 width:min(100%,520px,53dvh)!important;max-width:none!important;
 height:100%!important;min-height:0!important;max-height:none!important;
 margin:0!important;padding:0!important;overflow:hidden!important;
 border:none!important;border-radius:0!important;box-shadow:none!important;
 background:radial-gradient(ellipse at left 35%,#500700 0%,transparent 60%),radial-gradient(ellipse at right 35%,#123900 0%,transparent 60%),linear-gradient(90deg,#250501,#100904 50%,#081d02)!important;
}
#app[data-screen="home-menu"]::before,#app[data-screen="home-menu"]::after{display:none!important;content:none!important}
#app[data-screen="home-menu"] .hm-hero{
 position:relative;container-type:size;flex:1 1 0;min-height:0;width:100%;overflow:hidden;
 mask-image:linear-gradient(to bottom,#000 0%,#000 96%,transparent 100%);
}
#app[data-screen="home-menu"] .hm-hero img{
 display:block!important;position:absolute!important;left:50%!important;top:0!important;transform:translateX(-50%)!important;
 width:min(100%,calc(100cqh * .76756757))!important;height:auto!important;max-width:none!important;max-height:none!important;
 border:0!important;border-radius:0!important;filter:none!important;box-shadow:none!important;
 mask-image:linear-gradient(to right,transparent 0%,#000 2%,#000 98%,transparent 100%);
}
#app[data-screen="home-menu"] .hm-actions{
 position:relative;box-sizing:border-box;flex:0 0 auto;display:flex;flex-direction:column;align-items:stretch;
 gap:clamp(7px,1.05dvh,10px);padding:4px clamp(16px,5vw,25px) 8px;
 background:linear-gradient(to bottom,transparent,#10080420 22%,#10080440),url('assets/home-responsive.webp') center bottom/100% auto no-repeat;
}
#app[data-screen="home-menu"] .hm-actions button{
 appearance:none!important;position:relative!important;display:flex!important;align-items:center!important;justify-content:center!important;
 flex-direction:row!important;gap:8px!important;flex-shrink:0;box-sizing:border-box!important;
 margin:0!important;padding:0 8px!important;width:100%!important;min-width:0!important;max-width:none!important;
 min-height:0!important;line-height:1!important;letter-spacing:.1px;
 font-family:system-ui,-apple-system,sans-serif!important;font-weight:900!important;font-style:italic!important;
 font-size:clamp(12px,3.7vw,17px)!important;white-space:nowrap!important;color:#fff4d8!important;
 border:2px solid transparent!important;border-radius:16px!important;
 background:linear-gradient(180deg,#664519 0%,#2d1907 26%,#0f0905 62%,#211206 100%) padding-box,linear-gradient(145deg,#fff1ad 1%,#f3c35d 18%,#ab6a09 44%,#fff5b0 65%,#e59b26 91%,#ffed9a 100%) border-box!important;
 text-shadow:0 2px 2px #000!important;box-shadow:inset 0 0 0 1px #fff0a444,0 3px 8px #0009,0 0 7px #f7a72b44!important;
 cursor:pointer;touch-action:manipulation;opacity:1!important;clip-path:none!important;transition:transform .12s,filter .12s;
}
#app[data-screen="home-menu"] .hm-actions button:active:not(:disabled){transform:translateY(2px) scale(.98);filter:brightness(1.2)}
#app[data-screen="home-menu"] .hm-actions button:focus-visible{outline:2px solid #fff4bc;outline-offset:3px}
#app[data-screen="home-menu"] .hm-actions .hm-play{
 height:clamp(58px,8.2dvh,76px)!important;border-radius:999px!important;border-width:3px!important;
 font-size:clamp(27px,7vw,35px)!important;gap:12px!important;
 background:linear-gradient(180deg,#ff4a24 0%,#d60000 38%,#840b03 74%,#b22c05 100%) padding-box,linear-gradient(150deg,#fff8c8,#ffda62 25%,#a96505 45%,#fff8c1 69%,#e7a421 90%,#fff0ae) border-box!important;
 box-shadow:inset 0 0 0 1px #fff3a655,inset 0 3px 8px #fff3b144,0 0 12px #f7ad324d,0 4px 12px #000a!important;
}
#app[data-screen="home-menu"] .hm-actions .hm-resume{width:84%!important;align-self:center;height:clamp(38px,5.3dvh,48px)!important;border-radius:999px!important;font-size:clamp(12px,3.5vw,16px)!important}
#app[data-screen="home-menu"] .hm-actions .hm-resume:disabled{opacity:.52!important;cursor:default}
#app[data-screen="home-menu"] .hm-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(7px,1dvh,10px)}
#app[data-screen="home-menu"] .hm-grid button{height:clamp(48px,6.2dvh,58px)!important}
#app[data-screen="home-menu"] .hm-icon{flex:0 0 auto;display:inline-grid;place-items:center;min-width:24px;
 font-size:25px;font-style:normal;font-weight:900;line-height:1;color:#ffda6b;
 text-shadow:0 1px 0 #fff4b7,0 2px 2px #7f3b00,0 0 6px #f8ae2955;
}
#app[data-screen="home-menu"] .hm-play .hm-icon{font-size:36px;min-width:36px;color:#ffde49}
#app[data-screen="home-menu"] .hm-footer{
 display:flex;align-items:center;justify-content:center;gap:8px;line-height:1.2;
 margin:3px 0 0;padding:4px 0 0;color:#ffe8b6;font-size:clamp(10px,2.7vw,13px);font-weight:650;font-style:italic;white-space:nowrap;
}
#app[data-screen="home-menu"] .hm-footer::before,#app[data-screen="home-menu"] .hm-footer::after{
 content:"";height:1px;flex:1;max-width:52px;background:linear-gradient(90deg,transparent,#f5c96b,transparent);
}
@media (max-width:700px) and (orientation:portrait){
 #app[data-screen="home-menu"]{width:100%!important}
}
@media(max-height:580px){
 html:has(#app[data-screen="home-menu"]),body:has(#app[data-screen="home-menu"]){overflow:auto!important}
 #app[data-screen="home-menu"]{min-height:530px!important;width:min(100%,420px)!important}
}
@media(prefers-reduced-motion:reduce){#app[data-screen="home-menu"] .hm-actions button{transition:none!important}}
""")
copyfile(css,root/'style-25150.css')
entry=html.read_text().replace('style-25140.css','style-25150.css').replace('app-25120.js','app-25150.js')
assert 'style-25150.css' in entry and 'app-25150.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('style-25140.css','app-25120.js'):
    (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.14','guindis-v2.25.15')
assert 'guindis-v2.25.15' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.16: seamless artwork-to-controls transition and consistent gold icons.
css.write_text(css.read_text()+"""
#app[data-screen="home-menu"] .hm-actions{background:none!important;isolation:isolate}
#app[data-screen="home-menu"] .hm-actions::before{
 content:"";position:absolute;inset:0;pointer-events:none;z-index:-1;
 background:url('assets/home-responsive.webp') center bottom/100% auto no-repeat;
 opacity:.7;mask-image:linear-gradient(to bottom,transparent 0%,#000 29%,#000 100%);
}
#app[data-screen="home-menu"] .hm-actions .hm-icon{
 font-family:Arial,sans-serif!important;font-variant-emoji:text!important;
 filter:grayscale(1) sepia(1) saturate(3) brightness(1.34);
}
#app[data-screen="home-menu"] .hm-actions .hm-play .hm-icon{
 width:31px;height:31px;min-width:31px;font-size:0!important;filter:none!important;
 background:linear-gradient(145deg,#fff1a1,#ffca3b 48%,#d98a09 100%);
 clip-path:polygon(10% 3%,96% 50%,10% 97%);border-radius:4px;
 text-shadow:none!important;
}
#app[data-screen="home-menu"] .hm-grid button{font-size:clamp(13px,3.8vw,18px)!important}
""")
copyfile(css,root/'style-25160.css')
entry=html.read_text().replace('style-25150.css','style-25160.css')
assert 'style-25160.css' in entry and 'app-25150.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
(root/'style-25150.css').unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.15','guindis-v2.25.16')
assert 'guindis-v2.25.16' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.17: restore the exact approved home-natural menu, not a redesign.
# Retain the original illustrated buttons and their relative hit areas.
# The poster keeps its native proportions; only ambient background extends
# to cover unused vertical space and safe areas.
s=p.read_text()
old="app.dataset.screen=screen==='home'?'home-menu':screen;let h='';if(screen==='home'){"
new="app.dataset.screen=screen==='home'?'home-original':screen;let h='';if(screen==='home'){"
assert s.count(old)==1
s=s.replace(old,new,1)
a=s.index("if(screen==='home'){")+len("if(screen==='home'){")
b=s.index("}else if(screen==='setup'){",a)
s=s[:a]+'''h=`<section class="ho-poster" aria-label="Guindis vs Piparracos"><div class="ho-art" aria-hidden="true"></div>${btn('JUGAR','setup','ho-play')}${game&&game.current?btn('CONTINUAR PARTIDA','resume','ho-resume'):'<button type="button" class="ho-resume ho-disabled" disabled aria-label="No hay partida guardada">CONTINUAR PARTIDA</button>'}${btn('JUGADORES','setup','ho-players')}${btn('CARTAS','gallery','ho-cards')}${btn('REGLAS','help','ho-rules')}${btn('AJUSTES','settings','ho-settings')}<div class="ho-footer">Diversión sin excesos · +18</div></section>`''' +s[b:]
p.write_text(s)
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25170.js')
css.write_text(css.read_text()+"""
/* Original illustrated home, proportional and full-bleed. */
html:has(#app[data-screen="home-original"]){
 background:#100904!important;height:100dvh!important;overflow:hidden!important;
}
body:has(#app[data-screen="home-original"]){
 margin:0!important;padding:0!important;box-sizing:border-box!important;
 height:100dvh!important;min-height:0!important;overflow:hidden!important;
 display:flex!important;align-items:stretch!important;justify-content:center!important;
 background:#100904!important;
}
#app[data-screen="home-original"]{
 --ho-height:calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px));
 position:relative!important;isolation:isolate!important;box-sizing:border-box!important;
 display:flex!important;align-items:center!important;justify-content:center!important;
 width:100%!important;max-width:none!important;height:100dvh!important;min-height:0!important;max-height:none!important;
 margin:0!important;padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px)!important;
 overflow:hidden!important;border:none!important;border-radius:0!important;box-shadow:none!important;
 background:linear-gradient(90deg,#4c0703,#120904 50%,#103805)!important;
}
#app[data-screen="home-original"]::before{
 content:""!important;display:block!important;position:absolute!important;inset:-12px!important;
 background:url('assets/home-natural.webp') center/100% 100% no-repeat!important;
 filter:blur(25px) brightness(.55) saturate(1.2)!important;pointer-events:none!important;z-index:-1!important;
}
#app[data-screen="home-original"]::after{display:none!important;content:none!important}
#app[data-screen="home-original"] .ho-poster{
 isolation:isolate;position:relative;flex:none;box-sizing:border-box;margin:0;padding:0;border:0;
 width:min(100%,calc(var(--ho-height) * 852 / 1490));aspect-ratio:852/1490;
 max-height:var(--ho-height);height:auto;overflow:hidden;
}
#app[data-screen="home-original"] .ho-art{
 position:absolute;inset:0;pointer-events:none;z-index:0;
 background:url('assets/home-natural.webp') center/100% 100% no-repeat;
 /* Fade just the outer 1.5% so the artwork blends into its extended background. */
 mask-image:linear-gradient(to bottom,transparent 0%,#000 1.5%,#000 98.5%,transparent 100%);
}
#app[data-screen="home-original"] .ho-poster::after{
 content:"";position:absolute;inset:0;z-index:2;pointer-events:none;
 background:linear-gradient(to right,#260400 0%,#260400 1%,transparent 4%,transparent 96%,#071b02 99%,#071b02 100%);
}
#app[data-screen="home-original"] .ho-poster button{
 position:absolute!important;display:block!important;box-sizing:border-box!important;
 margin:0!important;padding:0!important;min-width:0!important;min-height:0!important;
 max-width:none!important;max-height:none!important;border:0!important;border-radius:14px!important;
 background:transparent!important;color:transparent!important;box-shadow:none!important;text-shadow:none!important;
 font-size:0!important;opacity:1!important;z-index:5!important;touch-action:manipulation;cursor:pointer;
}
#app[data-screen="home-original"] .ho-poster button:focus-visible{outline:2px solid #fff4ad!important;outline-offset:1px}
#app[data-screen="home-original"] .ho-poster button:active:not(:disabled){background:#ffffff18!important}
#app[data-screen="home-original"] .ho-poster .ho-play{left:12%;top:57.5%;width:76%;height:9.5%}
#app[data-screen="home-original"] .ho-poster .ho-resume{left:23%;top:67.5%;width:54%;height:5.5%}
#app[data-screen="home-original"] .ho-poster .ho-disabled{background:#0007!important;cursor:default}
#app[data-screen="home-original"] .ho-poster .ho-players{left:10%;top:74%;width:39.5%;height:6.5%}
#app[data-screen="home-original"] .ho-poster .ho-cards{left:51%;top:74%;width:39.5%;height:6.5%}
#app[data-screen="home-original"] .ho-poster .ho-rules{left:10%;top:82%;width:39.5%;height:6.5%}
#app[data-screen="home-original"] .ho-poster .ho-settings{left:51%;top:82%;width:39.5%;height:6.5%}
#app[data-screen="home-original"] .ho-footer{
 position:absolute;left:25%;top:93.1%;width:50%;height:3.1%;z-index:4;
 display:flex;align-items:center;justify-content:center;white-space:nowrap;pointer-events:none;
 background:linear-gradient(90deg,#280906,#100d06 50%,#102507);
 color:#fff4d6;font-family:Arial,sans-serif;font-style:italic;font-weight:600;font-size:clamp(10px,2.7vw,15px);
}
""")
copyfile(css,root/'style-25170.css')
entry=html.read_text().replace('style-25160.css','style-25170.css').replace('app-25150.js','app-25170.js')
assert 'style-25170.css' in entry and 'app-25170.js' in entry
html.write_text(entry)
(root/'menu-272.html').write_text(entry)
for name in ('style-25160.css','app-25150.js'):
    (root/name).unlink(missing_ok=True)
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text().replace('guindis-v2.25.16','guindis-v2.25.17')
assert 'guindis-v2.25.17' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w)
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.18: official new square mascot icon, iOS and Android.
from shutil import copyfile
import json
import re
root = Path('public')
assets = root / 'assets'
assets.mkdir(exist_ok=True)
for size in (192, 512):
    filename = f'icon-{size}-v2518.png'
    copyfile(Path(filename), assets / filename)
    # Keep the older paths functional for existing installations.
    copyfile(Path(filename), assets / f'icon-{size}.png')
manifest = root / 'manifest.webmanifest'
data = json.loads(manifest.read_text(encoding='utf-8'))
data['icons'] = [
    {'src': f'assets/icon-{size}-v2518.png', 'sizes': f'{size}x{size}', 'type': 'image/png', 'purpose': 'any'}
    for size in (192, 512)
]
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for filename in ('index.html', 'menu-272.html'):
    page = root / filename
    entry = page.read_text(encoding='utf-8')
    entry = entry.replace('assets/icon-192.png', 'assets/icon-192-v2518.png')
    assert 'assets/icon-192-v2518.png' in entry, f'Apple touch icon missing in {filename}'
    page.write_text(entry, encoding='utf-8')
sw = root / 'sw.js'
files = ['./'] + sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name != 'sw.js' and not any(x.startswith('.') or x == '__MACOSX' for x in q.relative_to(root).parts))
w = sw.read_text(encoding='utf-8').replace('guindis-v2.25.17', 'guindis-v2.25.18')
assert 'guindis-v2.25.18' in w
w = re.sub(r'const FILES=.*?;', lambda _: 'const FILES=' + json.dumps(files) + ';', w, count=1)
sw.write_text(w, encoding='utf-8')
subprocess.run(['node', '--check', str(sw)], check=True)


# V2.25.19: full-screen royal legendary-card reveal.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root = Path('public')
assets = root / 'assets'
copyfile(Path('legend-royal-v2519.webp'), assets / 'legend-royal-v2519.webp')
p = root / 'app.js'
css = root / 'style.css'
s = p.read_text(encoding='utf-8')
start = s.index('function showLegendary(id){')
end = s.index('function individualRanking()', start)
s = s[:start] + r'''
function showLegendary(id){
 const old=document.querySelector(".legend-reveal");
 if(old){if(typeof old.royalClose==="function")old.royalClose();else old.remove()}
 const previousFocus=document.activeElement,wasInert=app.inert;
 const el=document.createElement("div");
 el.className="legend-reveal royal-reveal";
 el.setAttribute("role","dialog");
 el.setAttribute("aria-modal","true");
 el.setAttribute("aria-label","¡Carta legendaria!");
 const stage=document.createElement("section");stage.className="royal-stage";
 const card=document.createElement("div");card.className="royal-card";
 const flip=document.createElement("div");flip.className="royal-flip";
 const back=document.createElement("img");back.className="royal-back";back.src="assets/back.webp";back.alt="";back.setAttribute("aria-hidden","true");back.draggable=false;
 const art=document.createElement("img");art.className="royal-front";art.src=img(id);art.alt="Carta especial revelada";art.draggable=false;
 flip.append(back,art);card.append(flip);
 const glow=document.createElement("div");glow.className="royal-glow";glow.setAttribute("aria-hidden","true");
 for(let i=0;i<24;i++){
   const spark=document.createElement("i");spark.className="royal-spark";
   spark.style.setProperty("--x",(20+Math.random()*60)+"%");
   spark.style.setProperty("--y",(28+Math.random()*47)+"%");
   spark.style.setProperty("--delay",(Math.random()*.6)+"s");
   spark.style.setProperty("--dx",((Math.random()-.5)*140)+"px");
   spark.style.setProperty("--dy",((Math.random()-.5)*190)+"px");
   spark.setAttribute("aria-hidden","true");stage.append(spark)
 }
 const next=document.createElement("button");next.type="button";next.className="royal-continue";next.textContent="CONTINUAR";
 stage.append(glow,card,next);el.append(stage);document.body.append(el);
 app.inert=true;document.body.classList.add("royal-reveal-open");
 let closed=false;
 const close=()=>{
   if(closed)return;closed=true;app.inert=wasInert;
   document.body.classList.remove("royal-reveal-open");el.remove();
   if(previousFocus?.isConnected)previousFocus.focus();
 };
 el.royalClose=close;
 next.addEventListener("click",ev=>{ev.stopPropagation();close()});
 card.addEventListener("click",()=>card.classList.add("royal-instant"));
 el.addEventListener("keydown",ev=>{
   if(ev.key==="Escape"){ev.preventDefault();close()}
   else if(ev.key==="Tab"){ev.preventDefault();next.focus()}
 });
 requestAnimationFrame(()=>{if(!closed)next.focus({preventScroll:true})});
}

''' + s[end:]
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25190.js')
css.write_text(css.read_text(encoding='utf-8')+r'''
/* Royal special-card presentation: original artwork + dynamic full card. */
body.royal-reveal-open{overflow:hidden!important;overscroll-behavior:none!important}
.legend-reveal.royal-reveal{
 position:fixed!important;inset:0!important;z-index:100001!important;
 width:100vw!important;height:100dvh!important;max-width:none!important;
 display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important;margin:0!important;
 background:#160b03!important;animation:none!important;overflow:hidden!important;
 touch-action:none!important;cursor:default!important;isolation:isolate;
}
.royal-reveal .royal-stage{
 position:relative!important;display:block!important;isolation:isolate;
 width:100%!important;height:100%!important;max-width:min(100vw,61dvh)!important;max-height:none!important;
 padding:0!important;margin:0!important;border:0!important;border-radius:0!important;
 background:url('assets/legend-royal-v2519.webp') center/100% 100% no-repeat!important;
 overflow:hidden!important;
}
.royal-reveal .royal-card{
 position:absolute!important;left:50%;top:53%;width:min(70%,calc(45dvh * .716))!important;
 aspect-ratio:63/88;max-height:46%;height:auto;
 transform:translate(-50%,-50%);z-index:3;perspective:1000px;
}
.royal-reveal .royal-flip{
 position:absolute;inset:0;transform-style:preserve-3d;
 animation:royal-flip 1.65s cubic-bezier(.22,.74,.15,1) both;
 /* Gold outline is placed on each card face to preserve 3D flipping. */
}
.royal-reveal .royal-card img{
 position:absolute!important;inset:0!important;width:100%!important;height:100%!important;
 max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;
 object-fit:contain!important;border:0!important;border-radius:8px!important;box-shadow:0 0 20px #ffbd24aa!important;
 backface-visibility:hidden;-webkit-backface-visibility:hidden;animation:none!important;
 pointer-events:none;display:block!important;
}
.royal-reveal .royal-back{transform:rotateY(0deg)}
.royal-reveal .royal-front{transform:rotateY(180deg)}
.royal-reveal .royal-card.royal-instant .royal-flip{animation:none;transform:rotateY(180deg)}
.royal-reveal .royal-glow{
 position:absolute;z-index:1;left:50%;top:53%;width:90%;height:56%;transform:translate(-50%,-50%);
 pointer-events:none;background:radial-gradient(ellipse,#fff1bc66 0%,#ffb30030 45%,transparent 73%);
 animation:royal-glow 2.4s ease-out both;
}
.legend-reveal.royal-reveal .royal-spark{
 position:absolute;left:var(--x);top:var(--y);height:4px;width:4px;z-index:4;
 border-radius:50%;background:#fff5cb;box-shadow:0 0 12px 3px #ffd12d;
 animation:royal-spark 1.35s calc(.55s + var(--delay)) both;pointer-events:none;
}
.royal-reveal .royal-continue{
 appearance:none!important;position:absolute!important;left:50%!important;bottom:max(5.1%,calc(env(safe-area-inset-bottom,0px) + 10px))!important;
 transform:translateX(-50%)!important;width:82%!important;height:7.8%!important;min-height:44px!important;
 max-width:none!important;margin:0!important;padding:0 9px!important;z-index:5!important;
 display:flex!important;align-items:center!important;justify-content:center!important;white-space:nowrap!important;
 border:3px solid #ffc23d!important;border-radius:999px!important;
 background:linear-gradient(180deg,#5a370b 0%,#160b04 36%,#050302 66%,#442903 100%)!important;
 color:#fff1b1!important;text-shadow:0 2px 0 #673000,0 0 9px #ffac14!important;
 box-shadow:inset 0 0 0 2px #fff0a1,inset 0 0 14px #f7b621,0 0 20px #ffbc3199!important;
 font-family:Impact,'Arial Narrow',Arial,sans-serif!important;font-weight:900!important;font-style:italic!important;
 font-size:clamp(22px,6.6vw,36px)!important;letter-spacing:1px!important;touch-action:manipulation!important;cursor:pointer!important;
}
.royal-reveal .royal-continue:active{filter:brightness(.85)}
.royal-reveal .royal-continue:focus-visible{outline:2px solid #fff!important;outline-offset:3px}
@keyframes royal-flip{0%{transform:scale(.62) rotateY(0deg);opacity:0}25%{transform:scale(.93) rotateY(0deg);opacity:1}72%{transform:scale(1.035) rotateY(180deg);opacity:1}100%{transform:scale(1) rotateY(180deg);opacity:1}}
@keyframes royal-glow{0%{opacity:0;scale:.7}52%{opacity:1;scale:1.04}100%{opacity:.63;scale:1}}
@keyframes royal-spark{from{opacity:0;transform:translate(0,0) scale(.5)}18%{opacity:1}to{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.1)}}
@media (prefers-reduced-motion:reduce){
 .royal-reveal .royal-flip{animation:none!important;transform:rotateY(180deg)!important}
 .royal-reveal .royal-glow,.royal-reveal .royal-spark{animation:none!important}
 .royal-reveal .royal-spark{display:none!important}
}
''',encoding='utf-8')
copyfile(css,root/'style-25190.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('style-25170.css','style-25190.css').replace('app-25170.js','app-25190.js')
    assert 'style-25190.css' in entry and 'app-25190.js' in entry
    page.write_text(entry,encoding='utf-8')
for filename in ('style-25170.css','app-25170.js'):
    (root/filename).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.18','guindis-v2.25.19')
assert 'guindis-v2.25.19' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.20: save verified wild cards directly from the royal reveal.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='if(a==="wild-save"){if(((game.current>=96&&game.current<=100)&&game.current<=100)&&gvConfirm("¿Es una carta Comodín?")){game.wild??={};game.wild[game.turn]=(game.wild[game.turn]||0)+1;game.turn=(game.turn+1)%game.players.length;draw()}return}'
new='if(a==="wild-save"){if(!saveRevealedWild(game?.current)){gvAlert("Solo se puede guardar una carta Comodín.")}return}'
assert s.count(old)==1, 'Expected one legacy wild-save handler'
s=s.replace(old,new,1)
a=s.index('function showLegendary(id){')
b=s.index('function individualRanking()',a)
part=s[a:b]
part=part.replace('function showLegendary(id){','''function isWildCard(id){return id===96||id===97}
function saveRevealedWild(id){
 if(!game||!isWildCard(id)||game.current!==id)return false;
 game.wild??={};
 game.wild[game.turn]=(game.wild[game.turn]||0)+1;
 game.turn=(game.turn+1)%game.players.length;
 draw();
 return true;
}
function showLegendary(id){''',1)
part=part.replace('const previousFocus=document.activeElement,wasInert=app.inert;','const previousFocus=document.activeElement,wasInert=app.inert,revealGame=game,revealTurn=game?.turn;\n const wild=isWildCard(id);',1)
part=part.replace('next.textContent="CONTINUAR";','next.textContent=wild?"GUARDAR COMODÍN":"CONTINUAR";',1)
part=part.replace('next.addEventListener("click",ev=>{ev.stopPropagation();close()});','''next.addEventListener("click",ev=>{
   ev.stopPropagation();if(closed)return;
   const shouldSave=wild&&game===revealGame&&game?.current===id&&game?.turn===revealTurn;
   close();
   if(shouldSave)saveRevealedWild(id);
 });''',1)
assert 'next.textContent=wild?' in part and 'if(shouldSave)saveRevealedWild(id);' in part
s=s[:a]+part+s[b:]
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
copyfile(p,root/'app-25200.js')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25190.js','app-25200.js')
    assert 'app-25200.js' in entry
    page.write_text(entry,encoding='utf-8')
(root/'app-25190.js').unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.19','guindis-v2.25.20')
assert 'guindis-v2.25.20' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.21 — strategic single-use wild-card shield.
from pathlib import Path
from shutil import copyfile
import json, re, subprocess
root=Path('public')
p=root/'app.js'
s=p.read_text(encoding='utf-8')
def shield_replace(old,new):
    global s
    assert old in s, old[:150]
    s=s.replace(old,new,1)
shield_replace('${esc(game.players[game.turn])}</h1>', '${esc(game.players[game.turn])}${shieldBadge(game.turn,true)}</h1>')
shield_replace("esc(r.name)+'</span><b>'+r.points", "esc(r.name)+shieldBadge(r.i,false)+'</span><b>'+r.points")
shield_replace("btn(\"Incumplido −1\",\"fault\")+'<div class=\"wild-row\">'+btn(\"Usar comodín (\"+(game.wild?.[game.turn]||0)+\")\",\"wild-use\")+\"</div>\"", """btn("Incumplido −1","fault")+(game.players.some((_,i)=>shieldCount(i)>0)?'<div class="wild-row">'+btn("🛡 Anular infracción","wild-fault")+'</div>':"")+(shieldCount(game.turn)>0&&!game.scored&&!isWildCard(game.current)?'<div class="wild-row">'+btn("🛡 Usar comodín ("+shieldCount(game.turn)+")","wild-use")+'</div>':"")""")
shield_replace("esc(n)+'</option>').join(\"\")+'</select>'+btn(\"Incumplido", "esc(n)+(shieldCount(i)>0?' · 🛡 '+shieldCount(i):'')+'</option>').join(\"\")+'</select>'+btn(\"Incumplido")
shield_replace('btn("Guardar comodín","wild-save")+(game.mode!=="battle"?btn("Usar comodín ("+(game.wild?.[game.turn]||0)+")","wild-use"):"")', '(isWildCard(game.current)?btn("Guardar comodín","wild-save"):"")')
a=s.index('if(a==="wild-use"){')
b=s.index('if(a==="roulette"){',a)
s=s[:a]+'if(a==="wild-use"){requestShieldCard();return}if(a==="wild-fault"){requestShieldFault();return}'+s[b:]
s=s.replace('El comodín permite evitar una carta.', 'El comodín es un escudo de un solo uso: permite saltar la carta actual sin perder puntos o anular una infracción antes de registrarla. Beber es voluntario.')
helper=r'''
function shieldCount(i){return Math.max(0,Math.floor(Number(game?.wild?.[i])||0))}
function shieldBadge(i,interactive){
 const n=shieldCount(i);if(!n)return "";
 const html='<span class="shield-symbol" aria-hidden="true">★</span><span>'+n+'</span>';
 return interactive?'<button type="button" class="shield-badge" data-act="wild-use" aria-label="Usar comodín, '+n+' disponible(s)">'+html+'</button>':'<span class="shield-badge shield-static" aria-label="'+n+' comodines">'+html+'</span>';
}
function shieldState(){return {game,turn:game?.turn,card:game?.current,drawn:game?.stats?.drawn}}
function shieldValid(state){return !!game&&game===state.game&&game.current!=null&&game.turn===state.turn&&game.current===state.card&&game.stats?.drawn===state.drawn}
function consumeShield(i){
 if(!shieldCount(i))return false;
 game.wild[i]=shieldCount(i)-1;
 game.stats??={drawn:0,completed:0,wildUsed:0};
 game.stats.wildUsed=(game.stats.wildUsed||0)+1;
 return true;
}
function executeShieldCard(state){
 if(!shieldValid(state)||game.scored||isWildCard(game.current)||!consumeShield(state.turn))return false;
 delete game.drinkLedger?.[drinkKey()];
 game.rules=game.rules.filter(r=>!(r.id===game.current&&r.player===game.turn));
 game.turn=(game.turn+1)%game.players.length;
 draw();return true;
}
function executeShieldFault(state,i){
 if(!shieldValid(state)||!Number.isInteger(i)||i<0||i>=game.players.length||!consumeShield(i))return false;
 save();render();return true;
}
function requestShieldCard(){
 if(!game?.current||!shieldCount(game.turn)){gvAlert("No tienes ningún comodín guardado.");return}
 if(game.scored){gvAlert("El resultado ya está registrado. Guarda el comodín para otra carta.");return}
 if(isWildCard(game.current)){gvAlert("Primero guarda el comodín que has robado.");return}
 const state=shieldState(),name=game.players[state.turn];
 gvDialog(name+", ¿usar un comodín para saltar esta carta sin perder puntos?",()=>{
  if(shieldValid(state)&&!game.scored&&shieldCount(state.turn))shieldEffect(name,()=>executeShieldCard(state));
 },()=>{},{accept:"USAR COMODÍN"});
}
function requestShieldFault(){
 const select=document.querySelector("#fault-player"),i=select?Number(select.value):-1;
 if(!game?.current||!Number.isInteger(i)||i<0||i>=game.players.length)return;
 if(!shieldCount(i)){gvAlert(game.players[i]+" no tiene ningún comodín guardado.");return}
 const state=shieldState(),name=game.players[i];
 gvDialog(name+", ¿usar un comodín para anular esta infracción sin perder puntos?",()=>{
  if(shieldValid(state)&&shieldCount(i))shieldEffect(name,()=>executeShieldFault(state,i));
 },()=>{},{accept:"ANULAR INFRACCIÓN"});
}
function shieldEffect(name,done){
 if(document.querySelector(".shield-reveal-overlay"))return;
 const el=document.createElement("div"),wasInert=app.inert;
 el.className="shield-reveal-overlay";el.setAttribute("role","status");
 el.innerHTML='<div class="shield-reveal-inner"><span class="shield-emblem">★</span><h2>¡COMODÍN ACTIVADO!</h2><p></p><strong>0 PUNTOS PERDIDOS</strong></div>';
 el.querySelector("p").textContent=name;
 app.inert=true;document.body.append(el);
 let closed=false;
 const finish=()=>{if(closed)return;closed=true;el.remove();app.inert=wasInert;done()};
 el.addEventListener("click",finish,{once:true});setTimeout(finish,1250);
}
'''
shield_replace('function isWildCard(id)',helper+'\nfunction isWildCard(id)')
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.21 shield */
.shield-badge,.gp-board .turn-banner h1 .shield-badge{display:inline-flex!important;align-items:center;justify-content:center;gap:4px;vertical-align:middle;flex:0 0 auto;width:auto!important;min-width:0!important;height:auto!important;min-height:0!important;margin:0 0 0 6px!important;padding:3px 7px!important;border:1px solid #ffdc72!important;border-radius:8px!important;background:linear-gradient(180deg,#623800,#210e00)!important;color:#fff4bc!important;font:900 clamp(11px,3vw,16px)/1.2 system-ui,sans-serif!important;box-shadow:0 0 8px #f4a600aa!important;white-space:nowrap}
.shield-symbol{display:inline-grid;place-items:center;width:16px;height:18px;background:linear-gradient(145deg,#fff8c7,#ffcb37 48%,#a65c00);clip-path:polygon(0 0,100% 0,95% 66%,50% 100%,5% 66%);color:#542400;font-size:12px;line-height:1;text-shadow:none}
.shield-static{font-size:11px!important;padding:2px 4px!important}
button[data-act="wild-fault"],.wild-row button[data-act="wild-use"]{background:linear-gradient(180deg,#563601,#221200)!important;border-color:#ffc84b!important;color:#fff2b0!important}
.shield-reveal-overlay{position:fixed;inset:0;z-index:2147483640;display:grid;place-items:center;padding:24px;text-align:center;background:radial-gradient(ellipse at center,#a76700c9 0%,#271000ed 40%,#000f 76%);color:#fff3ce;isolation:isolate}
.shield-reveal-inner{width:min(100%,420px);animation:shield-reveal-in .35s cubic-bezier(.17,.8,.25,1.3) both}
.shield-emblem{display:grid;place-items:center;margin:auto;width:min(36vw,150px);aspect-ratio:4/5;clip-path:polygon(0 0,100% 0,94% 67%,50% 100%,6% 67%);background:linear-gradient(135deg,#fff9cf,#ffc12d 30%,#9f5100 52%,#fff5b4 74%,#ba6b04);font-size:clamp(42px,16vw,75px);color:#632f00;text-shadow:0 1px 2px #fff3ad;filter:drop-shadow(0 0 20px #ffcf38)}
.shield-reveal-inner h2{color:#ffdc6b;font-size:clamp(24px,7vw,40px);font-weight:1000;font-style:italic;line-height:1.04;margin:20px 0 9px;text-shadow:0 2px #8f4300,0 0 20px #ffc13f}
.shield-reveal-inner p{font-size:22px;margin:6px 0 15px;overflow-wrap:anywhere}
.shield-reveal-inner strong{display:inline-block;background:linear-gradient(#1b490d,#082a05);border:1px solid #caff5d;border-radius:10px;padding:8px 15px;color:#d4ff8e;font-size:16px}
@keyframes shield-reveal-in{from{opacity:0;transform:scale(.72)}to{opacity:1;transform:scale(1)}}
@media(prefers-reduced-motion:reduce){.shield-reveal-inner{animation:none}}
''',encoding='utf-8')
copyfile(p,root/'app-25210.js')
copyfile(css,root/'style-25210.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25200.js','app-25210.js').replace('style-25190.css','style-25210.css')
    assert 'app-25210.js' in entry and 'style-25210.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25200.js','style-25190.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.20','guindis-v2.25.21')
assert 'guindis-v2.25.21' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.22 — visible wildcard rules while preserving the original illustrated poster.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='poster.append(img,back);board.append(poster,detail);'
new=r'''const wildRules=document.createElement("section");wildRules.className="rp-wild-rules";wildRules.setAttribute("aria-label","Uso del comodín");
 wildRules.innerHTML='<div class="rp-wild-frame"><h2><span class="rp-wild-mini" aria-hidden="true">★</span> COMODÍN</h2><div class="rp-wild-copy">Guárdalo y úsalo una sola vez.<br>Salta una carta o duelo sin perder puntos,<br>o anula una infracción antes de registrarla.</div><span class="rp-wild-emblem" aria-hidden="true">★</span></div>';
 poster.append(img,wildRules,back);board.append(poster,detail);'''
assert s.count(old)==1
s=s.replace(old,new,1)
old='El comodín es un escudo de un solo uso: permite saltar la carta actual sin perder puntos o anular una infracción antes de registrarla. Beber es voluntario. Puedes rechazar cualquier actividad.</p><h2>Cartas de duelo</h2>'
new='Puedes rechazar cualquier actividad.</p><h2>Comodín</h2><p>Al robarlo, pulsa «Guardar comodín». El escudo junto a tu nombre indica cuántos tienes. Pulsa el escudo para saltar la carta actual, incluido un duelo, antes de registrar su resultado. Para evitar una infracción, selecciona al jugador en Infracciones y pulsa «Anular infracción». No se pierden puntos y el comodín se consume. No permite deshacer penalizaciones ya registradas.</p><h2>Cómo ganar</h2><p>Gana quien alcanza la puntuación objetivo o, en partida libre, quien tiene más puntos al terminar.</p><h2>Cartas de duelo</h2>'
assert s.count(old)==1
s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.22: same poster, replace the redundant how-to-win panel without cropping the artwork. */
.rp-poster{container-type:inline-size}
.rp-wild-rules{position:absolute;z-index:2;left:2.9%;top:75.65%;width:94.2%;height:7.7%;box-sizing:border-box;padding:0.65cqw 0.55cqw 0.65cqw;background:linear-gradient(90deg,#310d04 0%,#120903 12%,#120905 82%,#112300 100%);text-align:left}
.rp-wild-frame{box-sizing:border-box;position:relative;width:100%;height:100%;margin-top:0;border:0.32cqw solid #ffca47;border-radius:3.5cqw;background:linear-gradient(110deg,#3b1007,#170d05 43%,#102200);box-shadow:0 0 0.6cqw #ffa315,inset 0 0 0.7cqw #b65b03;padding:3.4cqw 15cqw 0.5cqw 6.6cqw}
.rp-wild-frame h2{position:absolute;left:2.5cqw;top:-0.4cqw;display:flex;align-items:center;gap:1cqw;margin:0!important;padding:0.25cqw 3.2cqw 0.35cqw 1cqw;border:0.27cqw solid #ffce53;border-radius:4cqw;background:linear-gradient(#392000,#100903);color:#fff4d5;font:900 italic 3.65cqw/1.1 'Arial Narrow',Arial,sans-serif!important;text-shadow:0.18cqw 0.25cqw #160700,0 0 0.55cqw #ffb938;box-shadow:0 0 0.55cqw #ff9a00;white-space:nowrap;letter-spacing:-0.05cqw}
.rp-wild-copy{margin-top:1.55cqw;color:#fff4dd;font:500 2.67cqw/1.16 Arial,sans-serif;letter-spacing:-0.035cqw;text-shadow:0 0.22cqw #000}
.rp-wild-mini,.rp-wild-emblem{display:grid;place-items:center;clip-path:polygon(0 0,100% 0,95% 66%,50% 100%,5% 66%);background:linear-gradient(145deg,#fff8c7,#ffcb37 48%,#a65c00 78%,#ffcf50);color:#672e00;text-shadow:0 0.12cqw #fff1a3}
.rp-wild-mini{width:3.8cqw;height:4.15cqw;font-size:2.7cqw}
.rp-wild-emblem{position:absolute;right:4.5cqw;top:3.2cqw;width:10.4cqw;height:11.2cqw;font-size:6.5cqw;filter:drop-shadow(0 0 1cqw #ffcf38)}
''',encoding='utf-8')
copyfile(p,root/'app-25220.js')
copyfile(css,root/'style-25220.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25210.js','app-25220.js').replace('style-25210.css','style-25220.css')
    assert 'app-25220.js' in entry and 'style-25220.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25210.js','style-25210.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.21','guindis-v2.25.22')
assert 'guindis-v2.25.22' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.23 — preserve the seven illustrated category tiles and add Duelo as the eighth.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='poster.append(img,wildRules,back);board.append(poster,detail);'
new=r'''const cardTypes=document.createElement("section");cardTypes.className="rp-card-types";cardTypes.setAttribute("aria-label","Tipos de cartas");
 const types=[
  ["Prohibición","Cosas que no puedes hacer.",44,110],
  ["Cambio de reglas","Modifican cómo se juega.",157,109],
  ["Reto","Desafíos para demostrar tu habilidad.",268,108],
  ["Duelo","Reta a otro jugador.",0,0],
  ["Bebida","Acciones para beber.",378,108],
  ["Yo nunca","Confesiones divertidas del grupo.",487,108],
  ["Acción gamberra","Acciones locas y humorísticas.",596,108],
  ["Especiales","Cartas únicas con efectos especiales.",706,108]
 ];
 for(const [name,description,x,w] of types){
  const tile=document.createElement("div");tile.className="rp-type-tile";
  tile.setAttribute("role","img");tile.setAttribute("aria-label",name+": "+description);
  if(name==="Duelo"){
   tile.classList.add("rp-duel-tile");
   tile.innerHTML='<span class="rp-duel-swords" aria-hidden="true">⚔️</span><strong aria-hidden="true">DUELO</strong><span class="rp-duel-copy" aria-hidden="true">Reta a otro jugador.</span>';
  }else{
   const sprite=document.createElement("img");sprite.src=img.src;sprite.alt="";sprite.setAttribute("aria-hidden","true");sprite.className="rp-type-sprite";
   for(const [prop,value] of Object.entries({width:(852/w*100)+"%",left:(-x/w*100)+"%",height:(1846/186*100)+"%",top:(-689/186*100)+"%"}))sprite.style.setProperty(prop,value,"important");
   tile.append(sprite);
  }
  cardTypes.append(tile);
 }
 poster.append(img,cardTypes,wildRules,back);board.append(poster,detail);'''
assert s.count(old)==1
s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.23: eight categories in the original framed row. */
.rp-card-types{position:absolute;z-index:2;left:5.1%;top:37.32%;width:90.7%;height:10.08%;display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:0.36cqw;background:linear-gradient(90deg,#2c0e07,#170905 48%,#112300);box-sizing:border-box;padding:0;overflow:hidden}
.rp-type-tile{min-width:0;height:100%;position:relative;overflow:hidden;margin:0;padding:0;border:0;border-radius:0;text-align:center;box-sizing:border-box}
.rp-card-types .rp-type-sprite{position:absolute!important;display:block!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;object-fit:fill!important;pointer-events:none}
.rp-duel-tile{height:calc(100% - .8cqw);margin-top:.55cqw;border:0.2cqw solid #ffa72b;border-radius:1.75cqw;background:radial-gradient(ellipse at 50% 3%,#ffb43c 0%,transparent 34%),linear-gradient(145deg,#8b1907,#350a09 45%,#102700 100%);box-shadow:inset 0 0 0.8cqw #f098226e,0 0 0.3cqw #ffb82b;display:flex;flex-direction:column;align-items:center;padding:0 0.35cqw}
.rp-duel-swords{font-size:5.8cqw;line-height:1.14;display:block;height:7.1cqw;text-shadow:0 0.25cqw #120700,0 0 0.5cqw #ffbb47;filter:drop-shadow(0 0.2cqw 0.15cqw #000)}
.rp-duel-tile strong{font:900 italic 2.45cqw/1.1 'Arial Narrow',Arial,sans-serif;color:#fff4db;text-shadow:0.15cqw 0.24cqw #000,0 0 .25cqw #000;white-space:nowrap;margin:0.05cqw 0 1.15cqw}
.rp-duel-copy{font:500 1.99cqw/1.18 Arial,sans-serif;color:#fff4df;text-shadow:0 0.15cqw #000;max-width:100%;overflow-wrap:normal}
''',encoding='utf-8')
copyfile(p,root/'app-25230.js')
copyfile(css,root/'style-25230.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25220.js','app-25230.js').replace('style-25220.css','style-25230.css')
    assert 'app-25230.js' in entry and 'style-25230.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25220.js','style-25220.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.22','guindis-v2.25.23')
assert 'guindis-v2.25.23' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.24 — replace the duel emoji with a bespoke illustrated red/green glove icon.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess,base64
root=Path('public')
assets=root/'assets'
assets.mkdir(exist_ok=True)
icon=assets/'duel-rule-icon-v2524.webp'
icon.write_bytes(base64.b64decode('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'))
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='<span class="rp-duel-swords" aria-hidden="true">⚔️</span>'
new='<span class="rp-duel-art" aria-hidden="true"><img src="assets/duel-rule-icon-v2524.webp" alt=""></span>'
assert s.count(old)==1
p.write_text(s.replace(old,new,1),encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.24: illustrated gloves, strong contrast and condensed category title. */
.rp-duel-tile{background:radial-gradient(ellipse at 18% 0%,#d84812 0%,transparent 38%),radial-gradient(ellipse at 86% 0%,#71bf12 0%,transparent 38%),linear-gradient(145deg,#60110b,#220906 48%,#112300 100%);border-color:#ffbf4a;box-shadow:inset 0 0 .65cqw #f098226e,0 0 .3cqw #ffb82b}
.rp-duel-art{display:flex;align-items:center;justify-content:center;height:7.1cqw;width:100%;flex:0 0 7.1cqw}
.rp-duel-art img{display:block!important;position:static!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;object-fit:contain!important;border:0!important;border-radius:0!important;box-shadow:none!important;filter:drop-shadow(0 .15cqw .15cqw #000)}
.rp-duel-tile strong{font:900 italic 2.62cqw/1.1 'Arial Narrow',Arial,sans-serif;transform:scaleX(.83);text-shadow:.17cqw .25cqw #000,0 0 .3cqw #000;margin:.05cqw 0 1.1cqw}
''',encoding='utf-8')
copyfile(p,root/'app-25240.js')
copyfile(css,root/'style-25240.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25230.js','app-25240.js').replace('style-25230.css','style-25240.css')
    assert 'app-25240.js' in entry and 'style-25240.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25230.js','style-25230.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.23','guindis-v2.25.24')
assert 'guindis-v2.25.24' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.25 — bundle condensed typography so it is consistent on iOS, Android and desktop.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess,base64
root=Path('public')
assets=root/'assets'
assets.mkdir(exist_ok=True)
(assets/'rules-heading-v2525.ttf').write_bytes(base64.b64decode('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'))
(assets/'rules-description-v2525.ttf').write_bytes(base64.b64decode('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'))
(assets/'rules-fonts-license.txt').write_bytes(base64.b64decode('Q29weXJpZ2h0IDIwMTcgVGhlIEJhcmxvdyBQcm9qZWN0IEF1dGhvcnMgKGh0dHBzOi8vZ2l0aHViLmNvbS9qcHQvYmFybG93KQoKVGhpcyBGb250IFNvZnR3YXJlIGlzIGxpY2Vuc2VkIHVuZGVyIHRoZSBTSUwgT3BlbiBGb250IExpY2Vuc2UsIFZlcnNpb24gMS4xLgpUaGlzIGxpY2Vuc2UgaXMgY29waWVkIGJlbG93LCBhbmQgaXMgYWxzbyBhdmFpbGFibGUgd2l0aCBhIEZBUSBhdDoKaHR0cDovL3NjcmlwdHMuc2lsLm9yZy9PRkwKCgotLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLQpTSUwgT1BFTiBGT05UIExJQ0VOU0UgVmVyc2lvbiAxLjEgLSAyNiBGZWJydWFyeSAyMDA3Ci0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tCgpQUkVBTUJMRQpUaGUgZ29hbHMgb2YgdGhlIE9wZW4gRm9udCBMaWNlbnNlIChPRkwpIGFyZSB0byBzdGltdWxhdGUgd29ybGR3aWRlCmRldmVsb3BtZW50IG9mIGNvbGxhYm9yYXRpdmUgZm9udCBwcm9qZWN0cywgdG8gc3VwcG9ydCB0aGUgZm9udCBjcmVhdGlvbgplZmZvcnRzIG9mIGFjYWRlbWljIGFuZCBsaW5ndWlzdGljIGNvbW11bml0aWVzLCBhbmQgdG8gcHJvdmlkZSBhIGZyZWUgYW5kCm9wZW4gZnJhbWV3b3JrIGluIHdoaWNoIGZvbnRzIG1heSBiZSBzaGFyZWQgYW5kIGltcHJvdmVkIGluIHBhcnRuZXJzaGlwCndpdGggb3RoZXJzLgoKVGhlIE9GTCBhbGxvd3MgdGhlIGxpY2Vuc2VkIGZvbnRzIHRvIGJlIHVzZWQsIHN0dWRpZWQsIG1vZGlmaWVkIGFuZApyZWRpc3RyaWJ1dGVkIGZyZWVseSBhcyBsb25nIGFzIHRoZXkgYXJlIG5vdCBzb2xkIGJ5IHRoZW1zZWx2ZXMuIFRoZQpmb250cywgaW5jbHVkaW5nIGFueSBkZXJpdmF0aXZlIHdvcmtzLCBjYW4gYmUgYnVuZGxlZCwgZW1iZWRkZWQsIApyZWRpc3RyaWJ1dGVkIGFuZC9vciBzb2xkIHdpdGggYW55IHNvZnR3YXJlIHByb3ZpZGVkIHRoYXQgYW55IHJlc2VydmVkCm5hbWVzIGFyZSBub3QgdXNlZCBieSBkZXJpdmF0aXZlIHdvcmtzLiBUaGUgZm9udHMgYW5kIGRlcml2YXRpdmVzLApob3dldmVyLCBjYW5ub3QgYmUgcmVsZWFzZWQgdW5kZXIgYW55IG90aGVyIHR5cGUgb2YgbGljZW5zZS4gVGhlCnJlcXVpcmVtZW50IGZvciBmb250cyB0byByZW1haW4gdW5kZXIgdGhpcyBsaWNlbnNlIGRvZXMgbm90IGFwcGx5CnRvIGFueSBkb2N1bWVudCBjcmVhdGVkIHVzaW5nIHRoZSBmb250cyBvciB0aGVpciBkZXJpdmF0aXZlcy4KCkRFRklOSVRJT05TCiJGb250IFNvZnR3YXJlIiByZWZlcnMgdG8gdGhlIHNldCBvZiBmaWxlcyByZWxlYXNlZCBieSB0aGUgQ29weXJpZ2h0CkhvbGRlcihzKSB1bmRlciB0aGlzIGxpY2Vuc2UgYW5kIGNsZWFybHkgbWFya2VkIGFzIHN1Y2guIFRoaXMgbWF5CmluY2x1ZGUgc291cmNlIGZpbGVzLCBidWlsZCBzY3JpcHRzIGFuZCBkb2N1bWVudGF0aW9uLgoKIlJlc2VydmVkIEZvbnQgTmFtZSIgcmVmZXJzIHRvIGFueSBuYW1lcyBzcGVjaWZpZWQgYXMgc3VjaCBhZnRlciB0aGUKY29weXJpZ2h0IHN0YXRlbWVudChzKS4KCiJPcmlnaW5hbCBWZXJzaW9uIiByZWZlcnMgdG8gdGhlIGNvbGxlY3Rpb24gb2YgRm9udCBTb2Z0d2FyZSBjb21wb25lbnRzIGFzCmRpc3RyaWJ1dGVkIGJ5IHRoZSBDb3B5cmlnaHQgSG9sZGVyKHMpLgoKIk1vZGlmaWVkIFZlcnNpb24iIHJlZmVycyB0byBhbnkgZGVyaXZhdGl2ZSBtYWRlIGJ5IGFkZGluZyB0bywgZGVsZXRpbmcsCm9yIHN1YnN0aXR1dGluZyAtLSBpbiBwYXJ0IG9yIGluIHdob2xlIC0tIGFueSBvZiB0aGUgY29tcG9uZW50cyBvZiB0aGUKT3JpZ2luYWwgVmVyc2lvbiwgYnkgY2hhbmdpbmcgZm9ybWF0cyBvciBieSBwb3J0aW5nIHRoZSBGb250IFNvZnR3YXJlIHRvIGEKbmV3IGVudmlyb25tZW50LgoKIkF1dGhvciIgcmVmZXJzIHRvIGFueSBkZXNpZ25lciwgZW5naW5lZXIsIHByb2dyYW1tZXIsIHRlY2huaWNhbAp3cml0ZXIgb3Igb3RoZXIgcGVyc29uIHdobyBjb250cmlidXRlZCB0byB0aGUgRm9udCBTb2Z0d2FyZS4KClBFUk1JU1NJT04gJiBDT05ESVRJT05TClBlcm1pc3Npb24gaXMgaGVyZWJ5IGdyYW50ZWQsIGZyZWUgb2YgY2hhcmdlLCB0byBhbnkgcGVyc29uIG9idGFpbmluZwphIGNvcHkgb2YgdGhlIEZvbnQgU29mdHdhcmUsIHRvIHVzZSwgc3R1ZHksIGNvcHksIG1lcmdlLCBlbWJlZCwgbW9kaWZ5LApyZWRpc3RyaWJ1dGUsIGFuZCBzZWxsIG1vZGlmaWVkIGFuZCB1bm1vZGlmaWVkIGNvcGllcyBvZiB0aGUgRm9udApTb2Z0d2FyZSwgc3ViamVjdCB0byB0aGUgZm9sbG93aW5nIGNvbmRpdGlvbnM6CgoxKSBOZWl0aGVyIHRoZSBGb250IFNvZnR3YXJlIG5vciBhbnkgb2YgaXRzIGluZGl2aWR1YWwgY29tcG9uZW50cywKaW4gT3JpZ2luYWwgb3IgTW9kaWZpZWQgVmVyc2lvbnMsIG1heSBiZSBzb2xkIGJ5IGl0c2VsZi4KCjIpIE9yaWdpbmFsIG9yIE1vZGlmaWVkIFZlcnNpb25zIG9mIHRoZSBGb250IFNvZnR3YXJlIG1heSBiZSBidW5kbGVkLApyZWRpc3RyaWJ1dGVkIGFuZC9vciBzb2xkIHdpdGggYW55IHNvZnR3YXJlLCBwcm92aWRlZCB0aGF0IGVhY2ggY29weQpjb250YWlucyB0aGUgYWJvdmUgY29weXJpZ2h0IG5vdGljZSBhbmQgdGhpcyBsaWNlbnNlLiBUaGVzZSBjYW4gYmUKaW5jbHVkZWQgZWl0aGVyIGFzIHN0YW5kLWFsb25lIHRleHQgZmlsZXMsIGh1bWFuLXJlYWRhYmxlIGhlYWRlcnMgb3IKaW4gdGhlIGFwcHJvcHJpYXRlIG1hY2hpbmUtcmVhZGFibGUgbWV0YWRhdGEgZmllbGRzIHdpdGhpbiB0ZXh0IG9yCmJpbmFyeSBmaWxlcyBhcyBsb25nIGFzIHRob3NlIGZpZWxkcyBjYW4gYmUgZWFzaWx5IHZpZXdlZCBieSB0aGUgdXNlci4KCjMpIE5vIE1vZGlmaWVkIFZlcnNpb24gb2YgdGhlIEZvbnQgU29mdHdhcmUgbWF5IHVzZSB0aGUgUmVzZXJ2ZWQgRm9udApOYW1lKHMpIHVubGVzcyBleHBsaWNpdCB3cml0dGVuIHBlcm1pc3Npb24gaXMgZ3JhbnRlZCBieSB0aGUgY29ycmVzcG9uZGluZwpDb3B5cmlnaHQgSG9sZGVyLiBUaGlzIHJlc3RyaWN0aW9uIG9ubHkgYXBwbGllcyB0byB0aGUgcHJpbWFyeSBmb250IG5hbWUgYXMKcHJlc2VudGVkIHRvIHRoZSB1c2Vycy4KCjQpIFRoZSBuYW1lKHMpIG9mIHRoZSBDb3B5cmlnaHQgSG9sZGVyKHMpIG9yIHRoZSBBdXRob3Iocykgb2YgdGhlIEZvbnQKU29mdHdhcmUgc2hhbGwgbm90IGJlIHVzZWQgdG8gcHJvbW90ZSwgZW5kb3JzZSBvciBhZHZlcnRpc2UgYW55Ck1vZGlmaWVkIFZlcnNpb24sIGV4Y2VwdCB0byBhY2tub3dsZWRnZSB0aGUgY29udHJpYnV0aW9uKHMpIG9mIHRoZQpDb3B5cmlnaHQgSG9sZGVyKHMpIGFuZCB0aGUgQXV0aG9yKHMpIG9yIHdpdGggdGhlaXIgZXhwbGljaXQgd3JpdHRlbgpwZXJtaXNzaW9uLgoKNSkgVGhlIEZvbnQgU29mdHdhcmUsIG1vZGlmaWVkIG9yIHVubW9kaWZpZWQsIGluIHBhcnQgb3IgaW4gd2hvbGUsCm11c3QgYmUgZGlzdHJpYnV0ZWQgZW50aXJlbHkgdW5kZXIgdGhpcyBsaWNlbnNlLCBhbmQgbXVzdCBub3QgYmUKZGlzdHJpYnV0ZWQgdW5kZXIgYW55IG90aGVyIGxpY2Vuc2UuIFRoZSByZXF1aXJlbWVudCBmb3IgZm9udHMgdG8KcmVtYWluIHVuZGVyIHRoaXMgbGljZW5zZSBkb2VzIG5vdCBhcHBseSB0byBhbnkgZG9jdW1lbnQgY3JlYXRlZAp1c2luZyB0aGUgRm9udCBTb2Z0d2FyZS4KClRFUk1JTkFUSU9OClRoaXMgbGljZW5zZSBiZWNvbWVzIG51bGwgYW5kIHZvaWQgaWYgYW55IG9mIHRoZSBhYm92ZSBjb25kaXRpb25zIGFyZQpub3QgbWV0LgoKRElTQ0xBSU1FUgpUSEUgRk9OVCBTT0ZUV0FSRSBJUyBQUk9WSURFRCAiQVMgSVMiLCBXSVRIT1VUIFdBUlJBTlRZIE9GIEFOWSBLSU5ELApFWFBSRVNTIE9SIElNUExJRUQsIElOQ0xVRElORyBCVVQgTk9UIExJTUlURUQgVE8gQU5ZIFdBUlJBTlRJRVMgT0YKTUVSQ0hBTlRBQklMSVRZLCBGSVRORVNTIEZPUiBBIFBBUlRJQ1VMQVIgUFVSUE9TRSBBTkQgTk9OSU5GUklOR0VNRU5UCk9GIENPUFlSSUdIVCwgUEFURU5ULCBUUkFERU1BUkssIE9SIE9USEVSIFJJR0hULiBJTiBOTyBFVkVOVCBTSEFMTCBUSEUKQ09QWVJJR0hUIEhPTERFUiBCRSBMSUFCTEUgRk9SIEFOWSBDTEFJTSwgREFNQUdFUyBPUiBPVEhFUiBMSUFCSUxJVFksCklOQ0xVRElORyBBTlkgR0VORVJBTCwgU1BFQ0lBTCwgSU5ESVJFQ1QsIElOQ0lERU5UQUwsIE9SIENPTlNFUVVFTlRJQUwKREFNQUdFUywgV0hFVEhFUiBJTiBBTiBBQ1RJT04gT0YgQ09OVFJBQ1QsIFRPUlQgT1IgT1RIRVJXSVNFLCBBUklTSU5HCkZST00sIE9VVCBPRiBUSEUgVVNFIE9SIElOQUJJTElUWSBUTyBVU0UgVEhFIEZPTlQgU09GVFdBUkUgT1IgRlJPTQpPVEhFUiBERUFMSU5HUyBJTiBUSEUgRk9OVCBTT0ZUV0FSRS4KQ29weXJpZ2h0IDIwMTYgVGhlIE9zd2FsZCBQcm9qZWN0IEF1dGhvcnMgKGh0dHBzOi8vZ2l0aHViLmNvbS9nb29nbGVmb250cy9Pc3dhbGRGb250KQ0KDQpUaGlzIEZvbnQgU29mdHdhcmUgaXMgbGljZW5zZWQgdW5kZXIgdGhlIFNJTCBPcGVuIEZvbnQgTGljZW5zZSwgVmVyc2lvbiAxLjEuDQpUaGlzIGxpY2Vuc2UgaXMgY29waWVkIGJlbG93LCBhbmQgaXMgYWxzbyBhdmFpbGFibGUgd2l0aCBhIEZBUSBhdDoNCmh0dHBzOi8vc2NyaXB0cy5zaWwub3JnL09GTA0KDQoNCi0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tDQpTSUwgT1BFTiBGT05UIExJQ0VOU0UgVmVyc2lvbiAxLjEgLSAyNiBGZWJydWFyeSAyMDA3DQotLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLQ0KDQpQUkVBTUJMRQ0KVGhlIGdvYWxzIG9mIHRoZSBPcGVuIEZvbnQgTGljZW5zZSAoT0ZMKSBhcmUgdG8gc3RpbXVsYXRlIHdvcmxkd2lkZQ0KZGV2ZWxvcG1lbnQgb2YgY29sbGFib3JhdGl2ZSBmb250IHByb2plY3RzLCB0byBzdXBwb3J0IHRoZSBmb250IGNyZWF0aW9uDQplZmZvcnRzIG9mIGFjYWRlbWljIGFuZCBsaW5ndWlzdGljIGNvbW11bml0aWVzLCBhbmQgdG8gcHJvdmlkZSBhIGZyZWUgYW5kDQpvcGVuIGZyYW1ld29yayBpbiB3aGljaCBmb250cyBtYXkgYmUgc2hhcmVkIGFuZCBpbXByb3ZlZCBpbiBwYXJ0bmVyc2hpcA0Kd2l0aCBvdGhlcnMuDQoNClRoZSBPRkwgYWxsb3dzIHRoZSBsaWNlbnNlZCBmb250cyB0byBiZSB1c2VkLCBzdHVkaWVkLCBtb2RpZmllZCBhbmQNCnJlZGlzdHJpYnV0ZWQgZnJlZWx5IGFzIGxvbmcgYXMgdGhleSBhcmUgbm90IHNvbGQgYnkgdGhlbXNlbHZlcy4gVGhlDQpmb250cywgaW5jbHVkaW5nIGFueSBkZXJpdmF0aXZlIHdvcmtzLCBjYW4gYmUgYnVuZGxlZCwgZW1iZWRkZWQsIA0KcmVkaXN0cmlidXRlZCBhbmQvb3Igc29sZCB3aXRoIGFueSBzb2Z0d2FyZSBwcm92aWRlZCB0aGF0IGFueSByZXNlcnZlZA0KbmFtZXMgYXJlIG5vdCB1c2VkIGJ5IGRlcml2YXRpdmUgd29ya3MuIFRoZSBmb250cyBhbmQgZGVyaXZhdGl2ZXMsDQpob3dldmVyLCBjYW5ub3QgYmUgcmVsZWFzZWQgdW5kZXIgYW55IG90aGVyIHR5cGUgb2YgbGljZW5zZS4gVGhlDQpyZXF1aXJlbWVudCBmb3IgZm9udHMgdG8gcmVtYWluIHVuZGVyIHRoaXMgbGljZW5zZSBkb2VzIG5vdCBhcHBseQ0KdG8gYW55IGRvY3VtZW50IGNyZWF0ZWQgdXNpbmcgdGhlIGZvbnRzIG9yIHRoZWlyIGRlcml2YXRpdmVzLg0KDQpERUZJTklUSU9OUw0KIkZvbnQgU29mdHdhcmUiIHJlZmVycyB0byB0aGUgc2V0IG9mIGZpbGVzIHJlbGVhc2VkIGJ5IHRoZSBDb3B5cmlnaHQNCkhvbGRlcihzKSB1bmRlciB0aGlzIGxpY2Vuc2UgYW5kIGNsZWFybHkgbWFya2VkIGFzIHN1Y2guIFRoaXMgbWF5DQppbmNsdWRlIHNvdXJjZSBmaWxlcywgYnVpbGQgc2NyaXB0cyBhbmQgZG9jdW1lbnRhdGlvbi4NCg0KIlJlc2VydmVkIEZvbnQgTmFtZSIgcmVmZXJzIHRvIGFueSBuYW1lcyBzcGVjaWZpZWQgYXMgc3VjaCBhZnRlciB0aGUNCmNvcHlyaWdodCBzdGF0ZW1lbnQocykuDQoNCiJPcmlnaW5hbCBWZXJzaW9uIiByZWZlcnMgdG8gdGhlIGNvbGxlY3Rpb24gb2YgRm9udCBTb2Z0d2FyZSBjb21wb25lbnRzIGFzDQpkaXN0cmlidXRlZCBieSB0aGUgQ29weXJpZ2h0IEhvbGRlcihzKS4NCg0KIk1vZGlmaWVkIFZlcnNpb24iIHJlZmVycyB0byBhbnkgZGVyaXZhdGl2ZSBtYWRlIGJ5IGFkZGluZyB0bywgZGVsZXRpbmcsDQpvciBzdWJzdGl0dXRpbmcgLS0gaW4gcGFydCBvciBpbiB3aG9sZSAtLSBhbnkgb2YgdGhlIGNvbXBvbmVudHMgb2YgdGhlDQpPcmlnaW5hbCBWZXJzaW9uLCBieSBjaGFuZ2luZyBmb3JtYXRzIG9yIGJ5IHBvcnRpbmcgdGhlIEZvbnQgU29mdHdhcmUgdG8gYQ0KbmV3IGVudmlyb25tZW50Lg0KDQoiQXV0aG9yIiByZWZlcnMgdG8gYW55IGRlc2lnbmVyLCBlbmdpbmVlciwgcHJvZ3JhbW1lciwgdGVjaG5pY2FsDQp3cml0ZXIgb3Igb3RoZXIgcGVyc29uIHdobyBjb250cmlidXRlZCB0byB0aGUgRm9udCBTb2Z0d2FyZS4NCg0KUEVSTUlTU0lPTiAmIENPTkRJVElPTlMNClBlcm1pc3Npb24gaXMgaGVyZWJ5IGdyYW50ZWQsIGZyZWUgb2YgY2hhcmdlLCB0byBhbnkgcGVyc29uIG9idGFpbmluZw0KYSBjb3B5IG9mIHRoZSBGb250IFNvZnR3YXJlLCB0byB1c2UsIHN0dWR5LCBjb3B5LCBtZXJnZSwgZW1iZWQsIG1vZGlmeSwNCnJlZGlzdHJpYnV0ZSwgYW5kIHNlbGwgbW9kaWZpZWQgYW5kIHVubW9kaWZpZWQgY29waWVzIG9mIHRoZSBGb250DQpTb2Z0d2FyZSwgc3ViamVjdCB0byB0aGUgZm9sbG93aW5nIGNvbmRpdGlvbnM6DQoNCjEpIE5laXRoZXIgdGhlIEZvbnQgU29mdHdhcmUgbm9yIGFueSBvZiBpdHMgaW5kaXZpZHVhbCBjb21wb25lbnRzLA0KaW4gT3JpZ2luYWwgb3IgTW9kaWZpZWQgVmVyc2lvbnMsIG1heSBiZSBzb2xkIGJ5IGl0c2VsZi4NCg0KMikgT3JpZ2luYWwgb3IgTW9kaWZpZWQgVmVyc2lvbnMgb2YgdGhlIEZvbnQgU29mdHdhcmUgbWF5IGJlIGJ1bmRsZWQsDQpyZWRpc3RyaWJ1dGVkIGFuZC9vciBzb2xkIHdpdGggYW55IHNvZnR3YXJlLCBwcm92aWRlZCB0aGF0IGVhY2ggY29weQ0KY29udGFpbnMgdGhlIGFib3ZlIGNvcHlyaWdodCBub3RpY2UgYW5kIHRoaXMgbGljZW5zZS4gVGhlc2UgY2FuIGJlDQppbmNsdWRlZCBlaXRoZXIgYXMgc3RhbmQtYWxvbmUgdGV4dCBmaWxlcywgaHVtYW4tcmVhZGFibGUgaGVhZGVycyBvcg0KaW4gdGhlIGFwcHJvcHJpYXRlIG1hY2hpbmUtcmVhZGFibGUgbWV0YWRhdGEgZmllbGRzIHdpdGhpbiB0ZXh0IG9yDQpiaW5hcnkgZmlsZXMgYXMgbG9uZyBhcyB0aG9zZSBmaWVsZHMgY2FuIGJlIGVhc2lseSB2aWV3ZWQgYnkgdGhlIHVzZXIuDQoNCjMpIE5vIE1vZGlmaWVkIFZlcnNpb24gb2YgdGhlIEZvbnQgU29mdHdhcmUgbWF5IHVzZSB0aGUgUmVzZXJ2ZWQgRm9udA0KTmFtZShzKSB1bmxlc3MgZXhwbGljaXQgd3JpdHRlbiBwZXJtaXNzaW9uIGlzIGdyYW50ZWQgYnkgdGhlIGNvcnJlc3BvbmRpbmcNCkNvcHlyaWdodCBIb2xkZXIuIFRoaXMgcmVzdHJpY3Rpb24gb25seSBhcHBsaWVzIHRvIHRoZSBwcmltYXJ5IGZvbnQgbmFtZSBhcw0KcHJlc2VudGVkIHRvIHRoZSB1c2Vycy4NCg0KNCkgVGhlIG5hbWUocykgb2YgdGhlIENvcHlyaWdodCBIb2xkZXIocykgb3IgdGhlIEF1dGhvcihzKSBvZiB0aGUgRm9udA0KU29mdHdhcmUgc2hhbGwgbm90IGJlIHVzZWQgdG8gcHJvbW90ZSwgZW5kb3JzZSBvciBhZHZlcnRpc2UgYW55DQpNb2RpZmllZCBWZXJzaW9uLCBleGNlcHQgdG8gYWNrbm93bGVkZ2UgdGhlIGNvbnRyaWJ1dGlvbihzKSBvZiB0aGUNCkNvcHlyaWdodCBIb2xkZXIocykgYW5kIHRoZSBBdXRob3Iocykgb3Igd2l0aCB0aGVpciBleHBsaWNpdCB3cml0dGVuDQpwZXJtaXNzaW9uLg0KDQo1KSBUaGUgRm9udCBTb2Z0d2FyZSwgbW9kaWZpZWQgb3IgdW5tb2RpZmllZCwgaW4gcGFydCBvciBpbiB3aG9sZSwNCm11c3QgYmUgZGlzdHJpYnV0ZWQgZW50aXJlbHkgdW5kZXIgdGhpcyBsaWNlbnNlLCBhbmQgbXVzdCBub3QgYmUNCmRpc3RyaWJ1dGVkIHVuZGVyIGFueSBvdGhlciBsaWNlbnNlLiBUaGUgcmVxdWlyZW1lbnQgZm9yIGZvbnRzIHRvDQpyZW1haW4gdW5kZXIgdGhpcyBsaWNlbnNlIGRvZXMgbm90IGFwcGx5IHRvIGFueSBkb2N1bWVudCBjcmVhdGVkDQp1c2luZyB0aGUgRm9udCBTb2Z0d2FyZS4NCg0KVEVSTUlOQVRJT04NClRoaXMgbGljZW5zZSBiZWNvbWVzIG51bGwgYW5kIHZvaWQgaWYgYW55IG9mIHRoZSBhYm92ZSBjb25kaXRpb25zIGFyZQ0Kbm90IG1ldC4NCg0KRElTQ0xBSU1FUg0KVEhFIEZPTlQgU09GVFdBUkUgSVMgUFJPVklERUQgIkFTIElTIiwgV0lUSE9VVCBXQVJSQU5UWSBPRiBBTlkgS0lORCwNCkVYUFJFU1MgT1IgSU1QTElFRCwgSU5DTFVESU5HIEJVVCBOT1QgTElNSVRFRCBUTyBBTlkgV0FSUkFOVElFUyBPRg0KTUVSQ0hBTlRBQklMSVRZLCBGSVRORVNTIEZPUiBBIFBBUlRJQ1VMQVIgUFVSUE9TRSBBTkQgTk9OSU5GUklOR0VNRU5UDQpPRiBDT1BZUklHSFQsIFBBVEVOVCwgVFJBREVNQVJLLCBPUiBPVEhFUiBSSUdIVC4gSU4gTk8gRVZFTlQgU0hBTEwgVEhFDQpDT1BZUklHSFQgSE9MREVSIEJFIExJQUJMRSBGT1IgQU5ZIENMQUlNLCBEQU1BR0VTIE9SIE9USEVSIExJQUJJTElUWSwNCklOQ0xVRElORyBBTlkgR0VORVJBTCwgU1BFQ0lBTCwgSU5ESVJFQ1QsIElOQ0lERU5UQUwsIE9SIENPTlNFUVVFTlRJQUwNCkRBTUFHRVMsIFdIRVRIRVIgSU4gQU4gQUNUSU9OIE9GIENPTlRSQUNULCBUT1JUIE9SIE9USEVSV0lTRSwgQVJJU0lORw0KRlJPTSwgT1VUIE9GIFRIRSBVU0UgT1IgSU5BQklMSVRZIFRPIFVTRSBUSEUgRk9OVCBTT0ZUV0FSRSBPUiBGUk9NDQpPVEhFUiBERUFMSU5HUyBJTiBUSEUgRk9OVCBTT0ZUV0FSRS4NCg=='))
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='<span class="rp-duel-copy" aria-hidden="true">Reta a otro jugador.</span>'
new='<span class="rp-duel-copy" aria-hidden="true">Reta a otro<br>jugador.</span>'
assert s.count(old)==1
p.write_text(s.replace(old,new,1),encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.25: match the illustrated condensed arcade lettering. */
@font-face{font-family:"RulesArcadeHeading";src:url("assets/rules-heading-v2525.ttf") format("truetype");font-weight:700;font-style:italic;font-display:swap}
@font-face{font-family:"RulesArcadeBody";src:url("assets/rules-description-v2525.ttf") format("truetype");font-weight:400;font-style:normal;font-display:swap}
.rp-duel-tile strong{font-family:"RulesArcadeHeading","Arial Narrow",Arial,sans-serif!important;font-weight:700!important;font-style:italic!important;font-size:3.05cqw!important;line-height:1!important;letter-spacing:-.04cqw;transform:scaleX(.93);color:#fffdf1;-webkit-text-stroke:.055cqw #fffdf1;text-shadow:-.15cqw -.15cqw #090500,.15cqw -.15cqw #090500,-.15cqw .15cqw #090500,.15cqw .15cqw #090500,0 .3cqw .15cqw #000;margin:.05cqw 0 1.15cqw!important}
.rp-duel-copy{font-family:"RulesArcadeBody","Arial Narrow",Arial,sans-serif!important;font-weight:400!important;font-size:2.33cqw!important;line-height:1.15!important;letter-spacing:-.035cqw;color:#fff4df;text-shadow:0 .2cqw .15cqw #000}
.rp-wild-frame h2{font-family:"RulesArcadeHeading","Arial Narrow",Arial,sans-serif!important;font-size:3.95cqw!important;font-weight:700!important;font-style:italic!important;letter-spacing:0;-webkit-text-stroke:.055cqw #fff4d5;text-shadow:0 .18cqw #160700,0 .3cqw .2cqw #000,0 0 .45cqw #ffb938}
''',encoding='utf-8')
copyfile(p,root/'app-25250.js')
copyfile(css,root/'style-25250.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25240.js','app-25250.js').replace('style-25240.css','style-25250.css')
    assert 'app-25250.js' in entry and 'style-25250.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25240.js','style-25240.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.24','guindis-v2.25.25')
assert 'guindis-v2.25.25' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.26 — complete unified illustrated rulebook; no overlay typography.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
asset=Path('reglamento-guindis-v2526.webp')
assert asset.is_file(), 'Missing unified rulebook asset'
copyfile(asset,root/'assets'/asset.name)
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='img.src="assets/rules-premium-v241.webp";'
assert s.count(old)==1
s=s.replace(old,'img.src="assets/reglamento-guindis-v2526.webp";',1)
a=s.index('const wildRules=document.createElement("section");')
b=s.index('board.append(poster,detail);',a)
assert 'poster.append(img,cardTypes,wildRules,back);' in s[a:b]
s=s[:a]+'poster.append(img,back);'+s[b:]
old='<h2>Comodín</h2><p>Al robarlo,'
new='<h2>Tipos de cartas</h2><p>Prohibición: limita acciones. Cambio de reglas: modifica cómo se juega. Reto: supera una prueba. Duelo: reta a otro jugador. Bebida: acciones de bebida voluntaria. Yo nunca: confesiones divertidas. Acción gamberra: acciones humorísticas. Especiales: cartas de efectos únicos.</p><h2>Comodín</h2><p>Al robarlo,'
assert s.count(old)==1
s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
# The poster keeps the original 852 × 1846 composition and back-button hitbox.
css=root/'style.css'
c=css.read_text(encoding='utf-8')
# Drop the previous rulebook-specific overlay styles; the original poster and detail styles remain.
a=c.index('/* V2.25.22: same poster, replace the redundant how-to-win panel')
c=c[:a]
css.write_text(c,encoding='utf-8')
for oldasset in ('duel-rule-icon-v2524.webp','rules-heading-v2525.ttf','rules-description-v2525.ttf','rules-fonts-license.txt'):
    (root/'assets'/oldasset).unlink(missing_ok=True)
copyfile(p,root/'app-25260.js')
copyfile(css,root/'style-25260.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25250.js','app-25260.js').replace('style-25250.css','style-25260.css')
    assert 'app-25260.js' in entry and 'style-25260.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25250.js','style-25250.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.25','guindis-v2.25.26')
assert 'guindis-v2.25.26' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.27 — add the card-pass clarification to the unified rulebook and accessible text.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
asset=Path('reglamento-guindis-v2527.webp')
assert asset.is_file()
copyfile(asset,root/'assets'/asset.name)
p=root/'app.js'
s=p.read_text(encoding='utf-8')
old='img.src="assets/reglamento-guindis-v2526.webp";'
assert s.count(old)==1
s=s.replace(old,'img.src="assets/reglamento-guindis-v2527.webp";',1)
old='<div><span>Reto fallido, pasado o infracción</span><b class="negative">−1</b></div>'
new='<div><span>Reto fallido o infracción</span><b class="negative">−1</b></div><div><span>Pasar carta: 1 trago</span><b class="negative">−1</b></div>'
assert s.count(old)==1
s=s.replace(old,new,1)
old='Puedes rechazar cualquier actividad.</p><h2>Tipos de cartas</h2>'
new='Puedes rechazar cualquier actividad. Pasar una carta: -1 punto y 1 trago. Beber sigue siendo voluntario.</p><h2>Tipos de cartas</h2>'
assert s.count(old)==1
s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
copyfile(p,root/'app-25270.js')
copyfile(css,root/'style-25270.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25260.js','app-25270.js').replace('style-25260.css','style-25270.css')
    assert 'app-25270.js' in entry and 'style-25270.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25260.js','style-25260.css'):
    (root/old).unlink(missing_ok=True)
(root/'assets'/'reglamento-guindis-v2526.webp').unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.26','guindis-v2.25.27')
assert 'guindis-v2.25.27' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)


# V2.25.28 — explicit pass action, one penalty and one game-ledger assignment per card.
from pathlib import Path
from shutil import copyfile
import json,re,subprocess
root=Path('public')
p=root/'app.js'
s=p.read_text(encoding='utf-8')
def pass_replace(old,new):
    global s
    assert s.count(old)==1, (old[:120],s.count(old))
    s=s.replace(old,new,1)
pass_replace('btn("⚔ Iniciar duelo","arena")+btn("Pasar duelo −1","score:-1:pass")','btn("⚔ Iniciar duelo","arena")')
pass_replace('btn("Reto fallido −1","score:-1:failed")+btn("Pasar reto −1","score:-1:pass")','btn("Reto fallido −1","score:-1:failed")')
pass_replace('c==="Acción gamberra"?btn("Acción realizada +2","score:2:accion"):""))+\'<details class="tool-panel penalty-panel" open>',
'''c==="Acción gamberra"?btn("Acción realizada +2","score:2:accion"):""))+(!game.scored&&!isWildCard(game.current)?btn("PASAR CARTA −1","pass-card","pass-card"):"")+(game.current>=108&&game.current<=111&&!game.diceResult?btn("TIRAR DADO","dice-open"):"")+'<details class="tool-panel penalty-panel" open>''')
pass_replace('if(a==="arena"){duelArena();return}', 'if(a==="pass-card"||a==="score:-1:pass"){requestPassCard();return}if(a==="dice-open"){openDice();return}if(a==="arena"){duelArena();return}')
pass_replace('act==="arena"||act.startsWith("score:")||act.startsWith("dice")','act==="pass-card"||act==="arena"||act.startsWith("score:")||act.startsWith("dice")')
pass_replace('stage.append(cardNode);actions.append(next);','stage.append(cardNode);actions.append(next);const passButton=extras?.querySelector("button[data-act=pass-card]");if(passButton)actions.append(passButton);')
helper=r'''
function canPassCard(state){
 return shieldValid(state)&&!game.scored&&!isWildCard(game.current);
}
function executePassCard(state){
 if(!canPassCard(state))return false;
 const i=state.turn,team=game.teams?.[i]||"guindi",key=drinkKey(),name=game.players[i];
 game.records??=game.players.map(()=>({points:0,retos:0,faults:0}));
 game.score??={guindi:0,piparraco:0};
 game.records[i].points=(Number(game.records[i].points)||0)-1;
 if(game.mode==="battle")game.score[team]=(Number(game.score[team])||0)-1;
 game.stats??={drawn:0,completed:0,wildUsed:0};
 game.stats.passed=(game.stats.passed||0)+1;
 // Replace (rather than add to) the original card's nominal drink assignment.
 drinkLedger()[key]={[i]:1};
 game.rules=game.rules.filter(r=>!(r.id===state.card&&r.player===i));
 game.scored=true;scoreFlash={team,delta:-1,player:i};
 game.turn=(i+1)%game.players.length;
 draw();
 showPassNotice(name);
 return true;
}
function requestPassCard(onCancel){
 if(screen!=="play"||!game?.current||game.scored||isWildCard(game.current)||app.inert||document.querySelector("dialog[open]"))return;
 const state=shieldState(),name=game.players[state.turn];
 const opts={accept:"PASAR CARTA · −1"};
 if(shieldCount(state.turn)>0)opts.alternative={label:"USAR COMODÍN ("+shieldCount(state.turn)+")",action:()=>{
  if(canPassCard(state)&&shieldCount(state.turn))shieldEffect(name,()=>executeShieldCard(state));
 }};
 gvDialog(name+", ¿pasar esta carta? −1 punto y 1 trago. Beber es voluntario.",()=>executePassCard(state),()=>{if(canPassCard(state))onCancel?.()},opts);
}
function showPassNotice(name){
 document.querySelector(".pass-notice")?.remove();
 const el=document.createElement("div");el.className="pass-notice";el.setAttribute("role","status");
 el.innerHTML='<strong>CARTA PASADA</strong><span></span><b>−1 PUNTO · 1 TRAGO</b>';
 el.querySelector("span").textContent=name;
 document.body.append(el);
 setTimeout(()=>el.remove(),1600);
}
'''
pass_replace('function requestShieldCard(){',helper+'\nfunction requestShieldCard(){')
pass_replace('d.close();d.remove();if(ok)yes?.();else no?.()','d.close();d.remove();if(ok==="alternative")options.alternative?.action?.();else if(ok)yes?.();else no?.()')
pass_replace('accept.onclick=()=>finish(true);cancel.onclick=()=>finish(false);','''accept.onclick=()=>finish(true);cancel.onclick=()=>finish(false);
 if(options.alternative){
  const alt=document.createElement("button");alt.type="button";alt.className="gv-shield-choice";
  alt.textContent=options.alternative.label;alt.onclick=()=>finish("alternative");cancel.before(alt);
 }''')
# The dice dialog used to label its close button "Pasar carta" without the penalty.
# Wire that button into the same flow, and allow cancellation to reopen the dice.
pass_replace('if(game.diceResult||document.querySelector(".dice-dialog"))return;','if(game.diceResult||document.querySelector("dialog[open]")||app.inert)return;\n const diceState=shieldState();let passRequested=false;')
pass_replace('d.querySelector(".dice-close").onclick=()=>d.close();\n d.addEventListener("close",()=>{cleanup();if(!done){game.diceResult=-1;save()}d.remove();mountDrinkLedger()});',
'''d.querySelector(".dice-close").onclick=()=>{passRequested=!done;d.close()};
 d.addEventListener("close",()=>{
  cleanup();d.remove();if(!shieldValid(diceState))return;
  if(passRequested&&!done){requestPassCard(()=>{if(shieldValid(diceState))openDice()});return}
  if(!done){game.diceResult=-1;save()}mountDrinkLedger();
 });''')
pass_replace('Pasar una carta: -1 punto y 1 trago. Beber sigue siendo voluntario.','Pulsa «Pasar carta» para registrar -1 punto y 1 trago y avanzar el turno. Si tienes un comodín, puedes usarlo para evitar la penalización. Beber sigue siendo voluntario.')
p.write_text(s,encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
css=root/'style.css'
css.write_text(css.read_text(encoding='utf-8')+r'''
/* V2.25.28: consistent two-column action bar and shield alternative. */
.gp-actions{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:minmax(0,1fr);align-content:stretch;align-items:stretch}
.gp-actions button[data-act="next"]{order:0}
.gp-actions button[data-act="pass-card"]{order:1;background:linear-gradient(#952612,#4b0d06 54%,#290805) padding-box,linear-gradient(130deg,#995000,#fff5b4 15%,#ffb62d 36%,#815000 50%,#fff5b4 75%,#fda31c) border-box!important;font-size:clamp(10px,3.8cqw,20px)!important}
.gp-actions button:not([data-act="next"]):not([data-act="pass-card"]){order:2}
.gp-actions button:only-child,.gp-actions button:nth-child(3):last-child{grid-column:1/-1}
.gv-modal .gv-shield-choice{display:block;width:100%;margin:7px 0;background:linear-gradient(#6f4509,#2d1704)!important;border:2px solid #ffc45a!important;color:#fff4bb!important;box-shadow:0 0 8px #f4a600aa;font-weight:900}
.pass-notice{position:fixed;z-index:90;top:max(12dvh,env(safe-area-inset-top));left:50%;transform:translateX(-50%);width:min(85vw,340px);box-sizing:border-box;padding:9px 14px;border:2px solid #ffc04a;border-radius:14px;background:linear-gradient(#6c120b,#210805);box-shadow:0 0 16px #fc632988;text-align:center;color:#fff3ce;pointer-events:none;display:grid;gap:3px}
.pass-notice strong{font:900 italic 19px/1.1 Impact,"Arial Narrow",sans-serif;color:#ffd675}
.pass-notice span{font:700 14px system-ui;overflow-wrap:anywhere}
.pass-notice b{font:900 15px system-ui;color:#ffcfac}
''',encoding='utf-8')
copyfile(p,root/'app-25280.js')
copyfile(css,root/'style-25280.css')
for filename in ('index.html','menu-272.html'):
    page=root/filename
    entry=page.read_text(encoding='utf-8').replace('app-25270.js','app-25280.js').replace('style-25270.css','style-25280.css')
    assert 'app-25280.js' in entry and 'style-25280.css' in entry
    page.write_text(entry,encoding='utf-8')
for old in ('app-25270.js','style-25270.css'):
    (root/old).unlink(missing_ok=True)
sw=root/'sw.js'
files=['./']+sorted(q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file() and q.name!='sw.js' and not any(x.startswith('.') or x=='__MACOSX' for x in q.relative_to(root).parts))
w=sw.read_text(encoding='utf-8').replace('guindis-v2.25.27','guindis-v2.25.28')
assert 'guindis-v2.25.28' in w
w=re.sub(r'const FILES=.*?;',lambda _: 'const FILES='+json.dumps(files)+';',w,count=1)
sw.write_text(w,encoding='utf-8')
subprocess.run(['node','--check',str(sw)],check=True)

# V2.26: isolated security/stability stage; legacy transformations stay intact.
subprocess.run(['python3', 'stability/harden.py'], check=True)
