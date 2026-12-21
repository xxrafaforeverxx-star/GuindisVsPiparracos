const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const code=fs.readFileSync("stability/state.js","utf8");
let stored,notice=[];
const ctx={localStorage:{getItem:()=>stored},window:{addEventListener(){}},document:{readyState:"loading",addEventListener(){notice.push(true)}}};
vm.createContext(ctx);vm.runInContext(code,ctx);
const read=x=>{stored=JSON.stringify(x);return JSON.parse(JSON.stringify(vm.runInContext("gvReadState()",ctx)))};
const saved={names:["Rafa","María"],teams:["guindi","piparraco"],mode:"battle",target:15,excluded:["Duelo"],music:false,sound:false,volMusic:.4,game:{players:["Rafa","María"],teams:["guindi","piparraco"],deck:[51,31,96],current:32,turn:1,mode:"battle",target:15,rematchExcluded:["Duelo"],records:[{points:-2,retos:2,faults:1},{points:3,retos:1,faults:0,duelsWon:1}],score:{guindi:-2,piparraco:3},stats:{drawn:4,completed:3,wildUsed:1,passed:1},rules:[{id:2,player:0}],wild:{0:1},drinkLedger:{"3:0:51":{0:2,1:1}},diceResult:-1,scored:false}};
const valid=read(saved);
for(const key of ["players","teams","deck","current","turn","mode","target","rematchExcluded","score","stats","rules","wild","drinkLedger","diceResult","scored"])assert.deepEqual(valid.game[key],saved.game[key],key);
assert.equal(valid.game.records[0].points,-2);
assert.equal(valid.game.records[1].duelsWon,1);
assert.deepEqual(valid.names,saved.names);
assert.equal(valid.music,false);
assert.equal(valid.volMusic,.4);
const malicious=structuredClone(saved);
malicious.game.records[0].points='<img src=x onerror=alert(1)>';
malicious.game.teams[0]='"><svg onload=alert(1)>';
malicious.game.score.guindi='evil';
malicious.game.target='evil';
malicious.game.drinkLedger["3:0:51"][0]='evil';
const cleaned=read(malicious);
assert.equal(cleaned.game.records[0].points,0);
assert.equal(cleaned.game.teams[0],"guindi");
assert.equal(cleaned.game.score.guindi,0);
assert.equal(cleaned.game.target,15);
assert.deepEqual(cleaned.game.drinkLedger,{"3:0:51":{1:1}});
malicious.game.current='<script>';
assert.equal(read(malicious).game,null);
stored="{ invalid";
assert.equal(vm.runInContext("gvReadState()",ctx),null);
assert(notice.length>=2);
const sw=fs.readFileSync("public/sw.js","utf8");
const manifest=JSON.parse(sw.match(/const FILES = (.*);/)[1]);
assert(manifest.includes("app-2702.js")&&manifest.includes("style-2702.css"));
assert(!manifest.includes("app.js")&&!manifest.includes("style.css"));
assert(manifest.every(p=>fs.existsSync("public/"+p)));
const html=fs.readFileSync("public/index.html","utf8");
assert(html.includes("script-src 'self'")&&!html.includes("unsafe-eval"));
assert(html.includes("app-2702.js")&&html.includes("style-2702.css"));
assert(manifest.includes("./")&&!manifest.includes("index.html")&&!manifest.includes("menu-272.html"));
assert(sw.includes('names.some(n => n.startsWith("guindis-v2.26.0-"))'));
assert(sw.includes('redirect:"error"'));
assert(sw.includes("new Response(response.body"));
console.log("PASS: saved game migration, malicious/corrupted input, CSP, cache manifest and non-forced update");

// Audio-session negotiation must work even when the API is missing or throws.
for(const navigator of [{audioSession:{type:"auto"}},{},{get audioSession(){throw Error("unavailable")}}]){
 const events={};const context={navigator,document:{addEventListener:(type,cb)=>events[type]=cb}};
 vm.runInNewContext(fs.readFileSync("audio/mix.js","utf8"),context);
 let session;try{session=navigator.audioSession}catch{}
 if(session){assert.equal(session.type,"ambient");session.type="playback";events.pointerdown();assert.equal(session.type,"ambient");}
}
console.log("PASS: mixable audio session and unsupported-browser fallback");
