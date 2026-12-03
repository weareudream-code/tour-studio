"""Walk page HUD: no Photo-real switch (always photo-real), and a smaller title card on phones.
usage: python hud_patch.py <walk page.html> ..."""
import sys, re
for f in sys.argv[1:]:
    s = open(f).read()
    s = re.sub(r'<button class="mode glass" id="mode"[^>]*>[^<]*</button>', '', s)
    s = s.replace("  const b = document.getElementById('mode'); b.textContent = on ? 'Photo-real: on' : 'Photo-real: off'; b.setAttribute('aria-pressed', String(on));\n", "")
    s = s.replace("document.getElementById('mode').addEventListener('click', () => setMode(!photo));\n", "")
    if 'title card on phones' not in s:
        s = s.replace("@media (max-width:560px){.room{display:none}}",
            "@media (max-width:560px){.room{display:none}\n  /* title card on phones */ .title{padding:7px 10px;border-radius:11px;max-width:none}.eyebrow{font-size:9px;letter-spacing:.08em}h1{font-size:17px;margin:3px 0 2px}.facts{font-size:9.5px;white-space:nowrap}}", 1)
    assert "getElementById('mode')" not in s and 'id="mode"' not in s and 'title card on phones' in s, f
    open(f, 'w').write(s); print(f, 'ok')
