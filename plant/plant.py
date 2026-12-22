"""The chilli plant on my profile. Its soil dries out, visitors water it, and it grows.

python plant/plant.py tick            the hours go by
python plant/plant.py water <user>    someone brought water
"""
import json, math, re, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
STATE = HERE / 'state.json'
DRY_PER_DAY, WATER, FULL = 9, 22, 85


def now(): return datetime.now(timezone.utc)


def step(s, t):
    days = max(0, (t - datetime.fromisoformat(s['at'])).total_seconds() / 86400)
    s['soil'], s['at'] = max(4, s['soil'] - DRY_PER_DAY * days), t.isoformat()


def water(s, user, t):
    """Returns the reply for the visitor. Too much water hurts a plant, so a full pot is left alone."""
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}', user): raise SystemExit('unexpected user name')
    if s['soil'] >= FULL:
        return f"Thank you, @{user}! The soil is already at {round(s['soil'])}%, and too much water hurts the roots. Come back in a few days?"
    before = round(s['soil']); s['soil'] = min(100, s['soil'] + WATER); s['count'] += 1; s['last'], s['watered'] = user, t.isoformat()
    return f"Thank you, @{user}! The soil went from {before}% to {round(s['soil'])}%. You are visitor number {s['count']} to water this plant. 🌱"


def mood(soil):
    if soil < 20: return 'So thirsty. Water, please?'
    if soil < 40: return 'Getting dry. A little water?'
    if soil < FULL: return 'Feeling good today.'
    return 'All full. Thank you!'


def draw(s, dark, t):
    soil, n = s['soil'], s['count']; droop = min(1, max(0, (42 - soil) / 38)); fresh = bool(s.get('watered')) and (t - datetime.fromisoformat(s['watered'])).total_seconds() < 86400
    c = dict(sky='#16302e', sky2='#23473f', sill='#4a3426', sill2='#3a281d', ink='#eef6ee', soft='#a9c2b4', leaf='#5f9d4c', leaf2='#7cb862', stem='#6f9a4d', pot='#8fae8a', pot2='#75946f', earth='#2a1b12', wet='#4fb6b0', frame='#2f5750') if dark else \
        dict(sky='#fbe9cf', sky2='#dcebd3', sill='#c89b6c', sill2='#b18457', ink='#24382b', soft='#5b7263', leaf='#4d8a3d', leaf2='#6fae55', stem='#6a9444', pot='#9dbb95', pot2='#84a37c', earth='#5a3c28', wet='#3f9fa8', frame='#ffffff')
    o = []
    a = o.append
    # ---- window
    a(f'<rect width="846" height="380" rx="22" fill="url(#sky)"/>')
    if dark:
        a('<circle cx="120" cy="82" r="30" fill="#f4eccb"/><circle cx="133" cy="74" r="26" fill="#1b3835"/>')
        for i, (x, y) in enumerate(((52, 52), (208, 44), (252, 104), (62, 150), (392, 60), (440, 132), (610, 38), (760, 62), (700, 30), (800, 120))): a(f'<circle class="star" style="animation-delay:-{i*.9:.1f}s" cx="{x}" cy="{y}" r="{1.6+i%3*.5}" fill="#f7f1d4"/>')
    else:
        a('<circle class="sun" cx="120" cy="84" r="58" fill="#ffd98a" opacity=".45"/><circle cx="120" cy="84" r="34" fill="#ffc75f"/>')
        for x, y, k, d in ((210, 72, 1, 46), (520, 46, .72, 62)): a(f'<g class="cloud" style="animation-duration:{d}s"><g transform="translate({x} {y}) scale({k})" fill="#fff" opacity=".85"><circle r="20"/><circle cx="24" cy="-9" r="25"/><circle cx="52" r="19"/><rect x="-18" y="1" width="88" height="19" rx="9.5"/></g></g>')
    a(f'<path d="M0 262C90 226 170 246 250 236S430 214 540 238 740 226 846 244V320H0Z" fill="{c["leaf2"]}" opacity="{.22 if dark else .38}"/><rect y="312" width="846" height="6" fill="{c["frame"]}" opacity="{.5 if dark else .8}"/>')
    a(f'<path d="M0 318H846V358a22 22 0 0 1-22 22H22a22 22 0 0 1-22-22Z" fill="{c["sill"]}"/><path d="M0 330H846" stroke="{c["sill2"]}" stroke-width="2" opacity=".5"/><ellipse cx="262" cy="350" rx="118" ry="10" fill="#000" opacity=".16"/>')
    # ---- the little gardener, peeking out from behind the pot
    a(f'''<g transform="translate(16 0)"><g class="peek"><ellipse cx="368" cy="306" rx="34" ry="36" fill="#22352a"/><g class="look"><g class="blink"><ellipse cx="361" cy="302" rx="4.5" ry="6.5" fill="#fff"/><ellipse cx="380" cy="302" rx="4.5" ry="6.5" fill="#fff"/></g></g>
<path d="M314 292Q340 274 369 238Q398 274 424 292Q369 308 314 292Z" fill="#3f7a4b"/><path d="M314 292Q369 308 424 292Q369 299 314 292Z" fill="#2f5f3a"/><path d="M369 240q-2-13 8-19q3 13-8 19M369 240q-12-3-13-14q12 1 13 14" fill="{c["leaf2"]}"/></g></g>''')
    # ---- plant: more care, more leaves, flowers and chillies
    H = 128 + min(46, n * 1.6); lean = 26 * droop; top = 256 - H + 30 * droop
    def at(u): return 262 + lean * u * u + 7 * math.sin(u * 5), 256 - (256 - top) * u
    pts = [at(i / 12) for i in range(13)]
    a('<g class="sway">'); a('<path d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f'" fill="none" stroke="{c["stem"]}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')
    leaves = 9 + min(8, n // 3)
    for i in range(leaves):
        u = .20 + .80 * i / (leaves - 1); x, y = at(u); side = -1 if i % 2 else 1; size = (1.18 - .50 * u) * (.92 + .16 * ((i * 7) % 5) / 4)
        r = -90 + side * (66 - 40 * u) if i < leaves - 1 else -90 + 20 * droop; r += side * droop * 96
        a(f'<g transform="translate({x:.1f} {y:.1f}) rotate({r:.0f}) scale({size:.2f})"><g class="leaf" style="animation-delay:-{i*.7:.1f}s"><path d="M0 0C18-24 52-24 76 0C52 20 18 20 0 0Z" fill="{c["leaf"] if i % 3 else c["leaf2"]}"/><path d="M4 0H66" stroke="#fff" stroke-opacity=".28" stroke-width="2" stroke-linecap="round"/></g></g>')
    for i in range(min(5, 1 + n // 6)):   # flowers
        x, y = at(.48 + .11 * i); x += (-1) ** i * (40 - 5 * i); y += 4
        a(f'<g transform="translate({x:.1f} {y:.1f})">' + ''.join(f'<ellipse cy="-8" rx="5" ry="8.5" fill="#fffdf4" transform="rotate({k*72})"/>' for k in range(5)) + '<circle r="4" fill="#f0b93a"/></g>')
    for i in range(min(7, 2 + n // 4)):   # chillies
        x, y = at(.42 + .075 * i); x += (1 if i % 2 else -1) * (58 - 6 * i); a(f'<g transform="translate({x:.1f} {y:.1f})"><g class="leaf" style="animation-delay:-{i*1.1:.1f}s"><path d="M-5 0Q-9 22 4 40Q10 20 6 0Z" fill="#d8392b"/><path d="M-6 1Q0-7 7 1Z" fill="{c["stem"]}"/></g></g>')
    a('</g>')
    # ---- pot with a window into the soil
    a(f'<path d="M184 252H340L324 340a12 12 0 0 1-12 10H212a12 12 0 0 1-12-10Z" fill="{c["pot"]}"/><rect x="176" y="240" width="172" height="24" rx="9" fill="{c["pot2"]}"/><ellipse cx="262" cy="243" rx="74" ry="6" fill="{c["earth"]}"/>')
    lv = 332 - 52 * soil / 100
    a(f'<clipPath id="w"><rect x="216" y="280" width="92" height="52" rx="12"/></clipPath><g clip-path="url(#w)"><rect x="216" y="280" width="92" height="52" fill="{c["earth"]}"/><path class="wave" d="M156 {lv:.1f}q15-5 30 0t30 0 30 0 30 0 30 0 30 0V340H156Z" fill="{c["wet"]}" opacity=".9"/></g>')
    if fresh:
        for i, x in enumerate((226, 262, 296)): a(f'<path class="drop" style="animation-delay:-{i*.8:.1f}s" d="M{x} 206q-6 9 0 13q6-4 0-13Z" fill="{c["wet"]}"/>')
    # ---- visitors from the garden
    if dark:
        for i, p in enumerate(('M150 220C220 160 330 250 430 190S330 120 150 220', 'M470 250C420 180 330 210 200 160S420 290 470 250')): a(f'<circle class="fly" r="3.5" fill="#ffe9a0"><animateMotion dur="{17+i*6}s" repeatCount="indefinite" path="{p}"/></circle>')
    else: a('<g class="fly"><animateMotion dur="24s" repeatCount="indefinite" path="M120 210C190 120 330 190 440 120S390 60 260 110 60 280 120 210"/><g class="wing"><path d="M0 0C-4-16-20-16-17-3C-15 6-4 5 0 0C4 5 15 6 17-3C20-16 4-16 0 0" fill="#f08a4b"/></g><path d="M0-6V7" stroke="#4a3426" stroke-width="2.5" stroke-linecap="round"/></g>')
    # ---- words
    who = f'Last watered by @{s["last"]}' if s.get('last') else 'Be the first to water it'
    size = min(24, round(345 / (.56 * len(who)), 1))
    a(f'<g font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" fill="{c["ink"]}"><text x="486" y="150" font-size="76" font-weight="700" letter-spacing="-3">{round(soil)}%</text><text x="488" y="192" font-size="26" font-weight="600">{mood(soil)}</text><text x="488" y="228" font-size="{size}" fill="{c["soft"]}">{who}</text><text x="488" y="260" font-size="24" fill="{c["soft"]}">{"Watered " + str(n) + (" time" if n == 1 else " times") if n else "It grows with every visit"}</text></g>')
    css = '''.sway{transform-origin:262px 256px;animation:sway 7s ease-in-out infinite alternate}@keyframes sway{from{transform:rotate(-1.4deg)}to{transform:rotate(1.6deg)}}
.leaf{animation:leaf 5s ease-in-out infinite alternate}@keyframes leaf{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}
.look{animation:look 11s ease-in-out infinite}@keyframes look{0%,22%{transform:none}30%,50%{transform:translate(-7px,-4px)}60%,80%{transform:translate(7px,-1px)}90%,100%{transform:none}}
.blink{transform-origin:370px 302px;animation:blink 6.5s ease-in-out infinite}@keyframes blink{0%,93%,100%{transform:none}96.5%{transform:scaleY(.12)}}
.peek{animation:peek 9s ease-in-out infinite alternate}@keyframes peek{from{transform:translate(-9px,4px)}to{transform:translate(7px,0)}}
.wave{animation:wave 6s linear infinite}@keyframes wave{to{transform:translateX(60px)}}
.cloud{animation:cloud 50s ease-in-out infinite alternate}@keyframes cloud{from{transform:translateX(-26px)}to{transform:translateX(60px)}}
.sun{transform-origin:120px 84px;animation:sun 8s ease-in-out infinite alternate}@keyframes sun{to{transform:scale(1.14)}}
.star{animation:star 9s ease-in-out infinite alternate}@keyframes star{from{opacity:.45}to{opacity:1}}
.wing{animation:wing 1.1s ease-in-out infinite alternate}@keyframes wing{from{transform:none}to{transform:scaleX(.55)}}
.drop{animation:drop 2.4s ease-in infinite}@keyframes drop{0%{opacity:0;transform:none}25%{opacity:1}100%{opacity:0;transform:translateY(32px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.fly{display:none}}'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 380" role="img" aria-label="A chilli plant in a pot. Soil moisture {round(soil)}%. {mood(soil)}"><style>{css}</style><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{c["sky"]}"/><stop offset="1" stop-color="{c["sky2"]}"/></linearGradient></defs>{"".join(o)}</svg>'


def main(argv):
    s = json.loads(STATE.read_text()); t = now(); step(s, t)
    if argv[0] == 'water': print(water(s, argv[1], t))
    STATE.write_text(json.dumps(s, indent=2) + '\n')
    for name, dark in (('day', False), ('night', True)): (HERE / f'{name}.svg').write_text(draw(s, dark, t), encoding='utf-8')


def check():
    t = now(); s = dict(soil=50, at=t.isoformat(), count=0, last='', watered='')
    assert '50% to 72%' in water(s, 'octo-cat', t) and s['count'] == 1
    s['soil'] = 90; water(s, 'octo-cat', t); assert s['count'] == 1 and s['soil'] == 90
    for bad in ('', 'a b', '<svg>', '$(id)', 'x' * 40):
        try: water(s, bad, t); raise AssertionError(bad)
        except SystemExit: pass
    from xml.etree import ElementTree as E
    for soil in (4, 30, 60, 100):
        for n in (0, 1, 60): E.fromstring(draw(dict(s, soil=soil, count=n), n == 1, t))
    print('ok')


if __name__ == '__main__': check() if sys.argv[1:] == ['check'] else main(sys.argv[1:])
