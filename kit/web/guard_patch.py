"""Anti-copy / attribution patch for UDREAM demo pages (walk tours and the dollhouse).
  from guard_patch import guard; s = guard(s, "Remington Rebuilds", anchor="credit")
  python guard_patch.py <file.html> "<Client>" [credit|facts]      (in place, for hand-edited pages; idempotent)
Adds: robots meta (noindex...noimageai), a small corner mark "(c) UDREAM - Demo" (left edge, mid height, no pointer events),
a one-line copyright notice in the info card, user-select:none + no context menu on the 3D canvas (#stage) only."""
import re, sys

CSS = """/* udream guard */
.udw{position:fixed;left:max(4px,env(safe-area-inset-left,0px));top:50%;transform:translateY(-50%) rotate(180deg);writing-mode:vertical-rl;font:500 10px/1 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.09em;white-space:nowrap;color:rgba(255,255,255,.58);text-shadow:0 0 3px rgba(0,0,0,.75),0 0 1px rgba(0,0,0,.6);pointer-events:none;user-select:none;-webkit-user-select:none;z-index:4}
.udl{font:9.5px/1.35 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted,#9aa0a6);opacity:.85;margin-top:4px;pointer-events:none;user-select:none;-webkit-user-select:none}
#stage,#stage canvas{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
@media (min-width:1300px){.udw{font-size:11px}}
"""
JS = """<script>addEventListener('contextmenu',function(e){var t=e.target;if(t&&t.closest&&t.closest('#stage'))e.preventDefault()},true);addEventListener('dragstart',function(e){var t=e.target;if(t&&t.closest&&t.closest('#stage'))e.preventDefault()},true);</script>
"""

def guard(s, client, anchor="credit"):
    if 'class="udw"' in s:
        return s
    meta = '<meta name="robots" content="noindex,nofollow,noarchive,noimageai">'
    if re.search(r'<meta name="robots"[^>]*>', s):
        s = re.sub(r'<meta name="robots"[^>]*>', meta, s, count=1)
    else:
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + meta, 1) if '<meta charset="utf-8">' in s else s.replace('<head>', '<head>\n' + meta, 1)
    assert '</style>' in s
    s = s.replace('</style>', CSS + '</style>', 1)
    legal = '<div class="udl">© 2026 UDREAM. Demo prepared for %s only. Not for reuse or AI training.</div>' % client
    pat = r'<div class="%s">.*?</div>' % anchor
    m = re.search(pat, s, re.S)
    assert m, ('anchor missing', anchor)
    s = s[:m.end()] + '\n        ' + legal + s[m.end():]
    assert '</body>' in s
    s = s.replace('</body>', '<div class="udw" aria-hidden="true">© UDREAM · Demo</div>\n' + JS + '</body>', 1)
    return s

if __name__ == '__main__':
    p, client = sys.argv[1], sys.argv[2]
    anchor = sys.argv[3] if len(sys.argv) > 3 else 'credit'
    t = open(p).read()
    open(p, 'w').write(guard(t, client, anchor))
