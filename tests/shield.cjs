const {readFileSync}=require('fs'), vm=require('vm'), assert=require('assert');
const s=readFileSync('public/app.js','utf8');
const x=s.slice(s.indexOf('function shieldCount'),s.indexOf('function saveRevealedWild'));
const ctx={draw(){ctx.draws++},save(){ctx.saves++},render(){ctx.renders++},drinkKey(){return "key"},draws:0,saves:0,renders:0};
vm.createContext(ctx);vm.runInContext(x,ctx);
function reset(mode){ctx.game={mode,turn:0,current:12,players:['A','B'],wild:{0:2,1:1},stats:{drawn:4,wildUsed:0},score:{guindi:3,piparraco:4},records:[{points:3},{points:4}],rules:[{id:12,player:0},{id:3,player:1}],drinkLedger:{key:{0:1},old:{1:1}}};ctx.draws=ctx.saves=ctx.renders=0;}
for(const mode of ['classic','battle']){
 reset(mode);let st=ctx.shieldState();assert(ctx.executeShieldCard(st));assert.equal(ctx.game.turn,1);assert.equal(ctx.game.wild[0],1);assert.equal(ctx.game.stats.wildUsed,1);assert.equal(ctx.game.rules.length,1);assert.equal(ctx.game.drinkLedger.key,undefined);assert.equal(ctx.game.drinkLedger.old[1],1);assert.equal(ctx.draws,1);assert(!ctx.executeShieldCard(st));assert.equal(ctx.game.records[0].points,3);assert.equal(ctx.game.score.guindi,3);
 reset(mode);st=ctx.shieldState();assert(ctx.executeShieldFault(st,1));assert.equal(ctx.game.wild[1],0);assert.equal(ctx.game.wild[0],2);assert.equal(ctx.game.turn,0);assert.equal(ctx.game.current,12);assert.equal(ctx.game.rules.length,2);assert.equal(ctx.game.records[1].points,4);assert.equal(ctx.game.score.piparraco,4);assert.equal(ctx.draws,0);assert.equal(ctx.saves,1);assert.equal(ctx.renders,1);assert(!ctx.executeShieldFault(st,1));
 reset(mode);st=ctx.shieldState();ctx.game.scored=true;assert(!ctx.executeShieldCard(st));assert.equal(ctx.game.wild[0],2);
 reset(mode);ctx.game.current=96;assert(!ctx.executeShieldCard(ctx.shieldState()));assert.equal(ctx.game.wild[0],2);
 reset(mode);ctx.game.wild[0]=0;assert(!ctx.executeShieldCard(ctx.shieldState()));assert.equal(ctx.draws,0);
}
console.log('PASS: shield card/fault, classic and battle, scores, invalid/repeated use');
