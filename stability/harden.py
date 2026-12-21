"""Final, isolated V2.27.2 build stage. Run after the historical patch."""
from pathlib import Path
import json
import re
import hashlib
import subprocess

root = Path("public")
source = root / "app.js"
js = source.read_text(encoding="utf-8")
old_read = "JSON.parse(localStorage.getItem('guindis-v1'))"
new_read = "gvReadState()"
assert js.count(old_read) == 1
js = js.replace(old_read, new_read)
old_save = "localStorage.setItem('guindis-v1',JSON.stringify({names,game,sound,music,teams,mode,excluded,volMusic,volFX,target}))}catch{}"
new_save = "localStorage.setItem('guindis-v1',JSON.stringify({names,game,sound,music,teams,mode,excluded,volMusic,volFX,target}))}catch{gvStorageNotice()}"
assert js.count(old_save) == 1
js = js.replace(old_save, new_save)
# Prepend validation before the existing synchronous restore, with no global DOM changes.
guard = Path("stability/state.js").read_text(encoding="utf-8")
js = Path("audio/mix.js").read_text(encoding="utf-8") + "\n" + guard + "\n" + js
# Replace only the old settings section. Existing click handlers still toggle audio.
start = js.index("else if(screen==='settings'){")
end = js.index("}app.innerHTML=h", start)
assert "navigator.onLine" in js[start:end] and "Efectos y vibración" in js[start:end]
js = js[:start] + "else if(screen==='settings'){h=gvSettingsMenu()" + js[end:]
js += "\n" + Path("settings/menu.js").read_text(encoding="utf-8")
css = root / "style.css"
css.write_text(css.read_text(encoding="utf-8") + "\n" + Path("settings/menu.css").read_text(encoding="utf-8"), encoding="utf-8")
(root / "style-25280.css").write_text(css.read_text(encoding="utf-8"), encoding="utf-8")

# The new entry files are immutable by version; keep the two legacy aliases as
# compatibility paths for installs from older releases, but do not precache them.
source.write_text(js, encoding="utf-8")
(root / "app-2702.js").write_text(js, encoding="utf-8")
(root / "style-25280.css").rename(root / "style-2702.css")
(root / "app-25280.js").unlink()
policy = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
          "img-src 'self' data: blob:; media-src 'self' data: blob:; "
          "font-src 'self' data:; connect-src 'self'; worker-src 'self'; "
          "object-src 'none'; base-uri 'none'; form-action 'none'")
for name in ("index.html", "menu-272.html"):
    page = root / name
    html = page.read_text(encoding="utf-8")
    assert html.count('app-25280.js') == html.count('style-25280.css') == 1
    html = html.replace('app-25280.js', 'app-2702.js').replace('style-25280.css', 'style-2702.css')
    html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="' + policy + '"><meta name="referrer" content="no-referrer">')
    page.write_text(html, encoding="utf-8")
# Install the approved settings artwork before calculating the offline manifest.
from shutil import copyfile
art = Path("A97BFE87-2076-4BE2-8F23-B92A98A912CC.png")
assert art.is_file(), "No se encuentra la imagen de Ajustes subida a GitHub"
copyfile(art, root / "assets" / "ajustes-premium.png")
# Cache only runtime files, not documentation and duplicate JS/CSS aliases.
files = ["./", "manifest.webmanifest", "app-2702.js", "style-2702.css"]
files += sorted(p.relative_to(root).as_posix() for p in (root / "assets").rglob("*") if p.is_file() and not any(part.startswith(".") or part == "__MACOSX" for part in p.relative_to(root).parts))
assert len(files) == len(set(files))
assert all((root / ("index.html" if p == "./" else p)).is_file() for p in files)
digest = hashlib.sha256()
for name in files:
    digest.update(name.encode())
    digest.update((root / ("index.html" if name == "./" else name)).read_bytes())
digest.update(Path("stability/sw.js").read_bytes())
cache = "guindis-v2.27.2-" + digest.hexdigest()[:12]
sw = Path("stability/sw.js").read_text(encoding="utf-8").replace("__CACHE__", json.dumps(cache)).replace("__FILES__",json.dumps(files))
(root / "sw.js").write_text(sw, encoding="utf-8")
for script in ("app-2702.js", "sw.js"):
    subprocess.run(["node", "--check", str(root / script)], check=True)
print(f"V2.27.2 verified: {len(files)} offline entries, {cache}")
