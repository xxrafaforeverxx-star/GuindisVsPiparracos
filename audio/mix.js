/* Mix game audio with other applications (Spotify, Apple Music, etc.). */
function gvMixWithOtherAudio(){
  try{
    const session=navigator.audioSession;
    if(session && session.type!=="ambient")session.type="ambient";
  }catch(_){ /* Unsupported browser or unavailable session: keep normal audio. */ }
}
gvMixWithOtherAudio();
// Request a mixable session before any existing playback handler runs.
document.addEventListener("pointerdown",gvMixWithOtherAudio,true);
document.addEventListener("visibilitychange",gvMixWithOtherAudio,true);
