/* V2.26: validate persisted data before anything can render it as HTML. */
function gvReadState() {
  let raw;
  try { raw = localStorage.getItem("guindis-v1"); } catch { gvStorageNotice(); return null; }
  if (!raw) return null;
  try {
    const s = JSON.parse(raw);
    const obj = x => x !== null && typeof x === "object" && !Array.isArray(x);
    const integer = (x, fallback = 0) => Number.isSafeInteger(x) ? x : fallback;
    const count = x => Math.max(0, integer(x));
    const validCard = x => Number.isInteger(x) && x >= 1 && x <= 111 && x !== 77;
    const team = x => x === "piparraco" ? "piparraco" : "guindi";
    const name = x => typeof x === "string" ? x.slice(0,24) : "";
    const targetValue = x => Number.isInteger(x) && x >= 0 && x <= 30 ? x : 15;
    const volume = (x, fallback) => typeof x === "number" && Number.isFinite(x) ? Math.min(1,Math.max(0,x)) : fallback;
    const cats = ["Prohibición","Cambio de reglas","Reto","Bebida","Yo nunca","Acción gamberra","Especial","Duelo"];
    const exclusions = x => Array.isArray(x) ? x.filter(c => cats.includes(c)) : [];
    if (!obj(s)) throw Error("invalid state");
    const names = Array.isArray(s.names) && s.names.length >= 2 && s.names.length <= 20 ? s.names.map(name) : ["","","",""];
    let game = null;
    const g = s.game;
    if (obj(g) && Array.isArray(g.players) && g.players.length >= 2 && g.players.length <= 20 &&
        Array.isArray(g.deck) && g.deck.every(validCard) && g.deck.length <= 110 &&
        (g.current === null || validCard(g.current)) &&
        Number.isInteger(g.turn) && g.turn >= 0 && g.turn < g.players.length) {
      const n = g.players.length;
      const playerIndex = x => Number.isInteger(x) && x >= 0 && x < n;
      const counterMap = x => Object.fromEntries(Array.from({length:n},(_,i)=>[i,count(x?.[i])]).filter(([,v])=>v>0));
      const ledger = {};
      if (obj(g.drinkLedger)) for (const [k,v] of Object.entries(g.drinkLedger)) {
        if (/^\d+:\d+:(?:\d+|null)$/.test(k) && obj(v)) ledger[k] = counterMap(v);
      }
      game = {
        players:g.players.map((p,i)=>name(p)||"Jugador "+(i+1)),
        teams:g.players.map((_,i)=>team(g.teams?.[i])),
        deck:g.deck.slice(), current:g.current, turn:g.turn,
        mode:g.mode==="battle"?"battle":"classic", target:targetValue(g.target),
        rematchExcluded:exclusions(g.rematchExcluded),
        records:g.players.map((_,i)=> {
          const r=g.records?.[i];
          return {points:integer(r?.points),retos:count(r?.retos),faults:count(r?.faults),duelsWon:count(r?.duelsWon),duelsLost:count(r?.duelsLost)};
        }),
        score:{guindi:integer(g.score?.guindi),piparraco:integer(g.score?.piparraco)},
        stats:{drawn:count(g.stats?.drawn),completed:count(g.stats?.completed),wildUsed:count(g.stats?.wildUsed),passed:count(g.stats?.passed)},
        scored:g.scored===true,
        rules:Array.isArray(g.rules)?g.rules.map(r=>Number.isInteger(r)?{id:r,player:null}:r).filter(r=>obj(r)&&validCard(r.id)&&r.id<=30&&(r.player==null||playerIndex(r.player))).map(r=>({id:r.id,player:r.player??null})):[],
        wild:counterMap(g.wild), drinkLedger:ledger,
        diceResult:Number.isInteger(g.diceResult)&&g.diceResult>=-1&&g.diceResult<=6?g.diceResult:null
      };
    } else if (g != null) {
      gvStateNotice("No se pudo recuperar la partida guardada. Puedes iniciar una nueva.");
    }
    return {names,teams:names.map((_,i)=>team(s.teams?.[i])),game,mode:s.mode==="battle"?"battle":"classic",
      excluded:exclusions(s.excluded),target:targetValue(s.target),volMusic:volume(s.volMusic,.28),volFX:volume(s.volFX,.85),
      sound:s.sound!==false,music:s.music!==false};
  } catch {
    gvStateNotice("No se pudieron leer los datos guardados. Puedes iniciar una nueva partida.");
    return null;
  }
}
function gvStateNotice(message) {
  function show() {
    if (document.querySelector("#gv-stability-notice")) return;
    const box=document.createElement("aside");
    box.id="gv-stability-notice";
    box.setAttribute("role","status");
    box.style.cssText="position:fixed;z-index:9999;bottom:max(14px,env(safe-area-inset-bottom));left:12px;right:12px;max-width:440px;margin:auto;padding:12px;border:1px solid #ffc45a;border-radius:12px;background:#23130d;color:#fff4bb;font:14px system-ui;box-shadow:0 4px 20px #000b";
    const text=document.createElement("span");text.textContent=message;
    const button=document.createElement("button");button.type="button";button.textContent="Entendido";button.style.cssText="display:block;margin:8px auto 0;min-height:32px";button.onclick=()=>box.remove();
    box.append(text,button);document.body.append(box);
  }
  if (document.readyState==="loading") document.addEventListener("DOMContentLoaded",show,{once:true}); else show();
}
let gvStorageWarned=false;
function gvStorageNotice() {
  if(gvStorageWarned)return;
  gvStorageWarned=true;
  gvStateNotice("El dispositivo no permite guardar la partida. Puedes seguir jugando, pero podría perderse al cerrar la app.");
}
window.addEventListener("error", event => {
  if (event instanceof ErrorEvent) gvStateNotice("Ha ocurrido un error. Si el juego no responde, cierra y vuelve a abrir la app.");
});
