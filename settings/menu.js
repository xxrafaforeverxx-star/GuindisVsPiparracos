/* V2.27 premium settings. Existing audio handlers and saved preferences are reused. */
function gvSettingsMenu(){
  const toggle=(action,label,description,on,icon)=>`<button type="button" class="gv-set-toggle" data-act="${action}" aria-pressed="${on}" aria-label="${label}"><span class="gv-set-icon gv-set-${icon}" aria-hidden="true">${icon==="music"?"♫":""}</span><span class="gv-set-copy"><strong>${label}</strong><small>${description}</small></span><span class="gv-set-control"><span class="gv-set-switch" aria-hidden="true"><i></i></span><span class="gv-set-state">${on?"Activado":"Desactivado"}</span></span></button>`;
  const installed=window.matchMedia("(display-mode: standalone)").matches || navigator.standalone===true;
  return `<section class="gv-settings" aria-label="Ajustes del juego">
    <header class="gv-set-header"><button type="button" class="gv-set-back" data-act="back" aria-label="Volver al menú principal">‹ Volver</button><h1>Ajustes</h1></header>
    <section class="gv-set-panel gv-set-audio" aria-labelledby="gv-set-sound-title">
      <h2 id="gv-set-sound-title">Sonido</h2>
      ${toggle("music","Música","Banda sonora del juego",music,"music")}
      ${toggle("sound","Efectos y vibración","Sonidos y avisos del juego",sound,"vibrate")}
    </section>
    <section class="gv-set-panel gv-set-network" aria-label="Estado de conexión">
      <span class="gv-set-icon gv-set-network-icon" aria-hidden="true">⌁</span>
      <span class="gv-set-copy"><strong>Conexión</strong><small id="gv-set-cache">${navigator.serviceWorker?.controller?"Caché del juego preparada":"Preparando el modo sin conexión"}</small></span>
      <span id="offline" class="gv-set-online" data-online="${navigator.onLine}" role="status"><i aria-hidden="true"></i>${navigator.onLine?"Con conexión":"Sin conexión"}</span>
    </section>
    <section class="gv-set-panel gv-set-install" aria-labelledby="gv-set-install-title">
      <div class="gv-set-install-title"><h2 id="gv-set-install-title">Instalar aplicación</h2>${installed?'<span class="gv-set-installed">Instalada</span>':""}</div>
      <div class="gv-set-platform"><span class="gv-set-device" aria-hidden="true"></span><div><h3>iPhone</h3><p>Safari → Compartir → Añadir a pantalla de inicio.</p></div></div>
      <div class="gv-set-platform"><span class="gv-set-device gv-set-android" aria-hidden="true"></span><div><h3>Android</h3><p>Chrome → Menú ⋮ → Instalar aplicación o añadir a pantalla de inicio.</p></div></div>
    </section>
    <footer class="gv-set-footer">Guindis vs Piparracos <span>·</span> V2.27</footer>
  </section>`;
}
function gvUpdateSettingsStatus(){
  const indicator=document.getElementById("offline");
  if(!indicator || !indicator.classList.contains("gv-set-online"))return;
  indicator.dataset.online=String(navigator.onLine);
  indicator.replaceChildren(document.createElement("i"),document.createTextNode(navigator.onLine?"Con conexión":"Sin conexión"));
  indicator.firstChild.setAttribute("aria-hidden","true");
  const status=document.getElementById("gv-set-cache");
  if(status)status.textContent=navigator.serviceWorker?.controller?"Caché del juego preparada":"Preparando el modo sin conexión";
}
window.addEventListener("online",gvUpdateSettingsStatus);
window.addEventListener("offline",gvUpdateSettingsStatus);
navigator.serviceWorker?.addEventListener("controllerchange",gvUpdateSettingsStatus);
