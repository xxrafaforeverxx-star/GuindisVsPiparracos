/* V2.27.1 — Artwork-based settings, shared audio state and accessible controls. */
function gvSettingsMenu(){
  const toggle=(action,label,on)=>`<button type="button" class="gv-set-toggle gv-set-${action}" data-act="${action}" aria-pressed="${on}" aria-label="${label}"><span class="gv-set-off" aria-hidden="true"><i></i><b>NO</b></span></button>`;
  return `<section class="gv-settings" aria-label="Ajustes del juego">
    <h1 class="gv-set-sr">Ajustes</h1>
    <button class="gv-set-back" type="button" data-act="back" aria-label="Volver al menú principal"></button>
    <h2 class="gv-set-sr">Sonido</h2>
    ${toggle("music","Música",music)}
    ${toggle("sound","Efectos y vibración",sound)}
    <section class="gv-set-install gv-set-sr"><h2>Instalar aplicación</h2><p>iPhone: Safari, Compartir, Añadir a pantalla de inicio.</p><p>Android: Chrome, Instalar aplicación o Añadir a pantalla de inicio.</p></section>
    <div id="offline" class="gv-set-online" data-online="${navigator.onLine}" role="status"><span class="gv-set-sr">${navigator.onLine?"Con conexión":"Sin conexión"}</span><span class="gv-set-disconnected" aria-hidden="true"><i></i> SIN CONEXIÓN</span></div>
    <footer class="gv-set-footer"><span class="gv-set-sr">Versión 2.27.1</span></footer>
  </section>`;
}
function gvUpdateSettingsStatus(){
  const indicator=document.getElementById("offline");
  if(!indicator || !indicator.classList.contains("gv-set-online"))return;
  indicator.dataset.online=String(navigator.onLine);
  indicator.querySelector(".gv-set-sr").textContent=navigator.onLine?"Con conexión":"Sin conexión";
}
window.addEventListener("online",gvUpdateSettingsStatus);
window.addEventListener("offline",gvUpdateSettingsStatus);
