const fs=require("fs"),vm=require("vm"),assert=require("assert");
const s=fs.readFileSync("public/app.js","utf8");
const ctx={app:{inert:false},screen:"play",draws:0,notices:0,dialogs:[],document:{querySelector(){return null}},esc:x=>x,btn:(label,act)=>'<button data-act="'+act+'">'+label+'</button>',cat:id=>({1:"Prohibición",31:"Reto",32:"Duelo",51:"Bebida",66:"Yo nunca",78:"Acción gamberra",96:"Especial",98:"Especial",108:"Bebida"})[id],draw(){ctx.draws++;ctx.game.current=101;ctx.game.scored=false;ctx.game.stats.drawn++},scoreFlash:null,gvDialog(msg,yes,no,options){ctx.dialogs.push({msg,yes,no,options})},shieldEffect(name,done){done()}};
vm.createContext(ctx);
vm.runInContext(s.slice(s.indexOf("function shieldCount"),s.indexOf("function requestShieldCard")),ctx);
vm.runInContext(s.slice(s.indexOf("function isWildCard"),s.indexOf("function saveRevealedWild")),ctx);
vm.runInContext(s.slice(s.indexOf("function drinkKey"),s.indexOf("function drinkTotals")),ctx);
vm.runInContext(s.slice(s.indexOf("function battleControls"),s.indexOf("function scoreStrip")),ctx);
ctx.showPassNotice=()=>ctx.notices++;
function reset(mode,card=1,remaining=1){
 ctx.game={mode,turn:0,current:card,players:["A","B"],teams:["guindi","piparraco"],wild:{0:remaining,1:0},stats:{drawn:4,completed:0,wildUsed:0},score:{guindi:3,piparraco:4},records:[{points:3},{points:4}],rules:[{id:card,player:0},{id:3,player:1}],drinkLedger:{["4:0:"+card]:{1:2},old:{1:1}},scored:false};
 ctx.draws=ctx.notices=0;ctx.dialogs=[];
}
for(const mode of ["classic","battle"]){
 for(const card of [1,31,32,51,66,78,98,108]){
  reset(mode,card,0);
  assert.equal((ctx.battleControls().match(/data-act="pass-card"/g)||[]).length,1);
  ctx.requestPassCard();
  assert.equal(ctx.dialogs.length,1);const d=ctx.dialogs[0];assert.equal(d.options.alternative,undefined);
  d.yes();d.yes();assert.equal(ctx.draws,1);assert.equal(ctx.notices,1);assert.equal(ctx.game.turn,1);assert.equal(ctx.game.records[0].points,2);assert.equal(ctx.game.records[1].points,4);
  assert.equal(ctx.game.score.guindi,mode==="battle"?2:3);assert.equal(ctx.game.score.piparraco,4);
  assert.deepEqual(JSON.parse(JSON.stringify(ctx.game.drinkLedger["4:0:"+card])),{"0":1});assert.equal(ctx.game.drinkLedger.old[1],1);assert.equal(ctx.game.rules.length,1);assert.equal(ctx.game.stats.passed,1);assert.equal(ctx.game.stats.completed,0);
  assert.equal(ctx.game.wild[0],0);
 }
 reset(mode,32,1);ctx.requestPassCard();assert(ctx.dialogs[0].options.alternative);ctx.dialogs[0].options.alternative.action();assert.equal(ctx.draws,1);assert.equal(ctx.game.records[0].points,3);assert.equal(ctx.game.score.guindi,3);assert.equal(ctx.game.wild[0],0);assert.equal(ctx.game.stats.wildUsed,1);assert.equal(ctx.game.drinkLedger["4:0:32"],undefined);
 reset(mode,31,1);ctx.requestPassCard();ctx.dialogs[0].yes();assert.equal(ctx.game.records[0].points,2);assert.equal(ctx.game.wild[0],1);
 reset(mode,31);ctx.requestPassCard();ctx.dialogs[0].no();assert.equal(ctx.draws,0);assert.equal(ctx.game.records[0].points,3);
 reset(mode,31);ctx.game.scored=true;assert(!ctx.battleControls().includes('data-act="pass-card"'));ctx.requestPassCard();assert.equal(ctx.dialogs.length,0);assert(!ctx.executePassCard(ctx.shieldState()));
 reset(mode,96);assert(!ctx.battleControls().includes('data-act="pass-card"'));ctx.requestPassCard();assert.equal(ctx.dialogs.length,0);assert(!ctx.executePassCard(ctx.shieldState()));
}
console.log("PASS: all card types, classic/battle, single deduction, drink assignment replaced, rule removed, cancel, wildcard, already-scored and stale state guarded.");
