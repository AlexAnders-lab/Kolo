#!/usr/bin/env python3
"""Build anims.js: hand-drawn animated SVG figures for topic pages (window.KoloAnims).

The figures are drawn from scratch in this file (no outside images). Each moving part is a <g> with
CSS keyframes; prefers-reduced-motion shows one still pose, and the page's pause button stops them.

    python3 tools/build_anims.py                 # writes anims.js
    python3 tools/build_anims.py --frames DIR    # also writes a GIF preview of each figure (needs cairosvg, Pillow)
"""
import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent

# Palette (same family as the birth-ball figure).
BG, MAT = '#fbf1ea', '#d6ebe7'
ONE, ONE2 = '#7fb0aa', '#6a9c96'          # baby's onesie
SKIN, SHADE, CHEEK = '#f4cdb5', '#e7b293', '#f2a58f'
HAIR, EYE = '#8a5a44', '#6b4a3c'
ASKIN, SLEEVE, SLEEVE2 = '#e9b796', '#e79a80', '#c46f58'  # adult


def f(x):
    s = f'{x:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def stroke(d, color, w):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def baby_back():
    """Baby lying on the back, side view: head on the left, face up, knees bent."""
    return ''.join([
        stroke('M26,-4L40,-19L55,-9', ONE, 10),
        f'<circle cx="57" cy="-8" r="5" fill="{SKIN}"/>',
        f'<ellipse cx="4" cy="0" rx="30" ry="15" fill="{ONE}"/>',
        stroke('M-12,-9L4,-20', ONE2, 8),
        f'<circle cx="6" cy="-21" r="4.5" fill="{SKIN}"/>',
        f'<circle cx="-40" cy="-3" r="17" fill="{SKIN}"/>',
        stroke('M-55,6A17,17 0 0 1 -48,-17', HAIR, 4),
        f'<circle cx="-44" cy="1" r="3.2" fill="{SHADE}"/>',
        stroke('M-38,-12q3,2.5 6,0', EYE, 1.6),
        f'<circle cx="-31" cy="-5" r="3" fill="{CHEEK}" opacity=".6"/>',
    ])


def baby_tummy(head_attr):
    """Baby on the tummy, head on the left; the head group turns up (tummy time)."""
    return ''.join([
        stroke('M28,6L58,10', ONE, 10),
        f'<circle cx="61" cy="9" r="5" fill="{SKIN}"/>',
        f'<ellipse cx="4" cy="2" rx="31" ry="13" fill="{ONE}"/>',
        stroke('M-14,10L-30,13', ONE2, 8),
        f'<circle cx="-33" cy="13" r="4.5" fill="{SKIN}"/>',
        f'<g {head_attr}>',
        f'<circle cx="-40" cy="1" r="16" fill="{SKIN}"/>',
        stroke('M-52,-9A16,16 0 0 1 -28,-12', HAIR, 4),
        f'<circle cx="-36" cy="0" r="3.2" fill="{SHADE}"/>',
        stroke('M-53,4q2,2.5 5,1', EYE, 1.6),
        f'<circle cx="-47" cy="9" r="3" fill="{CHEEK}" opacity=".6"/>',
        '</g>',
    ])


def hand(sleeve=SLEEVE, reach=170):
    """Adult forearm and palm; the palm is at 0,0 and the arm runs along +x."""
    return ''.join([
        stroke(f'M52,0L{reach},0', sleeve, 24),
        stroke('M6,0L60,0', ASKIN, 15),
        f'<ellipse cx="0" cy="0" rx="14" ry="7.5" fill="{ASKIN}"/>',
    ])


def at(x, y, rot=0, sx=1, sy=1, body=''):
    t = f'translate({f(x)},{f(y)})'
    if rot:
        t += f' rotate({f(rot)})'
    if sx != 1 or sy != 1:
        t += f' scale({f(sx)},{f(sy)})'
    return f'<g transform="{t}">{body}</g>'


# ---- Animations: parts are placeholders {A:name} filled with a class (live) or a still transform (frames).

def lift():
    parts = {
        'carry': dict(o=(0, 0), k=[(0, {}), (22, {}), (52, dict(tx=112, ty=-60, r=-8)), (74, dict(tx=112, ty=-60, r=-8)),
                                    (80, dict(tx=112, ty=-60, r=-8, op=0)), (81, dict(op=0)), (90, dict(op=1)), (100, {})]),
        'hh': dict(o=(0, 0), k=[(0, dict(tx=-70, ty=34, op=0)), (14, {}), (80, {}), (81, dict(tx=-70, ty=34, op=0)), (100, dict(tx=-70, ty=34, op=0))]),
        'hb': dict(o=(0, 0), k=[(0, dict(tx=70, ty=34, op=0)), (6, dict(tx=70, ty=34, op=0)), (18, {}), (80, {}), (81, dict(tx=70, ty=34, op=0)), (100, dict(tx=70, ty=34, op=0))]),
        'r1': dict(o=(-34, 15), k=[(0, dict(op=0)), (14, dict(op=0)), (18, dict(op=1)), (28, dict(op=0, s=1.7)), (100, dict(op=0, s=1.7))]),
        'r2': dict(o=(22, 15), k=[(0, dict(op=0)), (18, dict(op=0)), (22, dict(op=1)), (32, dict(op=0, s=1.7)), (100, dict(op=0, s=1.7))]),
    }
    svg = ''.join([
        f'<rect width="320" height="220" rx="24" fill="{BG}"/>',
        f'<rect x="268" y="-4" width="40" height="40" rx="12" fill="{ASKIN}"/>',
        f'<rect x="246" y="26" width="110" height="220" rx="44" fill="{SLEEVE}"/>',
        f'<rect x="24" y="172" width="210" height="14" rx="7" fill="{MAT}"/>',
        '<g transform="translate(130,157)"><g {A:carry}>',
        '<g {A:hh}>', at(-34, 15, 155, body=hand()), '</g>',
        '<g {A:hb}>', at(22, 15, 25, body=hand()), '</g>',
        baby_back(),
        f'<circle cx="-34" cy="15" r="15" fill="none" stroke="{SLEEVE2}" stroke-width="3" {{A:r1}}/>',
        f'<circle cx="22" cy="15" r="15" fill="none" stroke="{SLEEVE2}" stroke-width="3" {{A:r2}}/>',
        '</g></g>',
    ])
    return 'lift', 9, parts, svg


def cradle_pose():
    return ''.join([
        stroke('M238,82L236,150', SLEEVE2, 26), stroke('M236,150L206,151', SLEEVE2, 24), stroke('M210,151L134,153', ASKIN, 17),
        stroke('M84,82L90,146', SLEEVE2, 26), stroke('M90,146L128,152', SLEEVE2, 24), stroke('M124,152L146,150', ASKIN, 15),
        f'<ellipse cx="150" cy="149" rx="13" ry="7" fill="{ASKIN}"/>',
        at(178, 128, sx=-1, body=baby_back()),
    ])


def shoulder_pose():
    return ''.join([
        at(205, 110, 90, body=baby_back()),
        stroke('M238,82L240,120', SLEEVE2, 26),
        at(190, 90, 150, body=hand(SLEEVE2, 120)),
        stroke('M84,82L92,140', SLEEVE2, 26),
        at(204, 150, 172, body=hand(SLEEVE2, 112)),
    ])


def hold():
    sway = dict(o=(160, 150))
    parts = {
        'a': dict(o=(160, 150), k=[(0, dict(r=-1.5)), (20, dict(r=1.5)), (40, dict(r=-1.5)), (46, dict(op=0)), (94, dict(op=0)), (100, dict(r=-1.5))]),
        'b': dict(o=(160, 150), k=[(0, dict(op=0)), (44, dict(op=0)), (50, dict(r=-1.5)), (70, dict(r=1.5)), (90, dict(r=-1.5)), (96, dict(op=0)), (100, dict(op=0))], alt=True),
    }
    del sway
    svg = ''.join([
        f'<rect width="320" height="220" rx="24" fill="{BG}"/>',
        f'<circle cx="160" cy="16" r="30" fill="{ASKIN}"/>',
        stroke('M132,4A30,30 0 0 1 188,4', HAIR, 7),
        f'<rect x="144" y="34" width="32" height="34" rx="10" fill="{ASKIN}"/>',
        f'<path d="M64,224L64,118Q66,72 122,64L198,64Q254,72 256,118L256,224Z" fill="{SLEEVE}"/>',
        '<g {A:a}>', cradle_pose(), '</g>',
        '<g {A:b}>', shoulder_pose(), '</g>',
    ])
    return 'hold', 10, parts, svg


def roll():
    parts = {
        'back': dict(o=(0, 15), k=[(0, {}), (18, {}), (27, dict(sy=0.12)), (27.5, dict(sy=0.12, op=0)), (90, dict(sy=0.12, op=0)),
                                   (90.5, dict(sy=0.12)), (99, {}), (100, {})]),
        'tum': dict(o=(0, 15), k=[(0, dict(sy=0.12, op=0)), (27.5, dict(sy=0.12, op=0)), (28, dict(sy=0.12)), (36, {}), (84, {}),
                                  (90, dict(sy=0.12)), (90.5, dict(sy=0.12, op=0)), (100, dict(sy=0.12, op=0))], alt=True),
        'head': dict(o=(-24, 4), k=[(0, {}), (44, {}), (56, dict(r=36)), (72, dict(r=36)), (80, {}), (100, {})]),
        'gh': dict(o=(0, 0), k=[(0, dict(tx=40, ty=-60, op=0)), (8, dict(tx=40, ty=-60, op=0)), (16, {}), (38, {}), (46, dict(tx=40, ty=-60, op=0)),
                                (100, dict(tx=40, ty=-60, op=0))]),
        'toy': dict(o=(58, 150), k=[(0, {}), (44, {}), (52, dict(r=-12)), (60, dict(r=12)), (68, dict(r=-8)), (74, {}), (100, {})]),
    }
    svg = ''.join([
        f'<rect width="320" height="220" rx="24" fill="{BG}"/>',
        f'<rect x="18" y="160" width="284" height="16" rx="8" fill="{MAT}"/>',
        '<g {A:toy}>', stroke('M58,150L58,130', SLEEVE2, 4),
        f'<circle cx="58" cy="124" r="10" fill="{SLEEVE}"/><circle cx="58" cy="124" r="4" fill="{BG}"/>',
        f'<circle cx="58" cy="152" r="7" fill="{ONE2}"/></g>',
        '<g transform="translate(160,145)">',
        '<g {A:back}>', baby_back(), '</g>',
        '<g {A:tum}>', baby_tummy('{A:head}'), '</g>',
        '<g {A:gh}>', at(20, -16, -62, body=hand()), '</g>',
        '</g>',
    ])
    return 'roll', 10, parts, svg


ANIMS = [lift, hold, roll]


def full(kf):
    return dict(tx=kf.get('tx', 0), ty=kf.get('ty', 0), r=kf.get('r', 0), s=kf.get('s', 1),
                sy=kf.get('sy', 1), op=kf.get('op', 1))


def tf(v, o):
    ox, oy = o
    sx, sy = v['s'], v['s'] * v['sy']
    return (f'translate({f(v["tx"] + ox)}px,{f(v["ty"] + oy)}px) rotate({f(v["r"])}deg) '
            f'scale({f(sx)},{f(sy)}) translate({f(-ox)}px,{f(-oy)}px)')


def tf_attr(v, o):
    ox, oy = o
    return (f'translate({f(v["tx"] + ox)},{f(v["ty"] + oy)}) rotate({f(v["r"])}) '
            f'scale({f(v["s"])},{f(v["s"] * v["sy"])}) translate({f(-ox)},{f(-oy)})')


def live(name, dur, parts, svg):
    css = []
    for p, spec in parts.items():
        cls = f'k-{name}-{p}'
        has_op = any('op' in kf for _, kf in spec['k'])
        frames = []
        for pct, kf in spec['k']:
            v = full(kf)
            rule = f'transform:{tf(v, spec["o"])}'
            if has_op:
                rule += f';opacity:{f(v["op"])}'
            frames.append(f'{f(pct)}%{{{rule}}}')
        css.append(f'.{cls}{{animation:{cls} {dur}s ease-in-out infinite}}@keyframes {cls}{{{"".join(frames)}}}')
        svg = svg.replace('{A:' + p + '}', f'class="{cls}{" k-alt" if spec.get("alt") else ""}"')
    style = ('<style>' + ''.join(css) +
             '@media (prefers-reduced-motion:reduce){[class^="k-"],[class*=" k-"]{animation:none!important}.k-alt{display:none}}</style>')
    return f'<svg viewBox="0 0 320 220" role="img" aria-hidden="true" focusable="false">{style}{svg}</svg>'


def ease(t):
    return t * t * (3 - 2 * t)


def still(name, dur, parts, svg, pct):
    for p, spec in parts.items():
        ks = spec['k']
        a, b = ks[0], ks[-1]
        for i in range(len(ks) - 1):
            if ks[i][0] <= pct <= ks[i + 1][0]:
                a, b = ks[i], ks[i + 1]
                break
        span = b[0] - a[0]
        t = ease((pct - a[0]) / span) if span else 0
        va, vb = full(a[1]), full(b[1])
        v = {k: va[k] + (vb[k] - va[k]) * t for k in va}
        svg = svg.replace('{A:' + p + '}', f'transform="{tf_attr(v, spec["o"])}" opacity="{f(v["op"])}"')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 220" width="480" height="330">{svg}</svg>'


def main():
    out = {}
    built = [a() for a in ANIMS]
    for name, dur, parts, svg in built:
        out[name] = live(name, dur, parts, svg)
    js = ('/* Kolo: animated figures for topic pages, drawn from scratch by tools/build_anims.py (do not edit by hand). */\n'
          'window.KoloAnims=' + json.dumps(out, ensure_ascii=False).replace('</', '<\\/') + ';\n')
    (root / 'anims.js').write_text(js, encoding='utf-8')
    print('anims.js', len(js.encode('utf-8')), 'bytes')
    if '--frames' in sys.argv:
        import io
        import cairosvg
        from PIL import Image
        outdir = Path(sys.argv[sys.argv.index('--frames') + 1])
        outdir.mkdir(parents=True, exist_ok=True)
        for name, dur, parts, svg in built:
            n = dur * 8
            imgs = []
            for i in range(n):
                png = cairosvg.svg2png(bytestring=still(name, dur, parts, svg, 100 * i / n).encode())
                imgs.append(Image.open(io.BytesIO(png)).convert('P', palette=Image.ADAPTIVE))
            imgs[0].save(outdir / f'{name}.gif', save_all=True, append_images=imgs[1:], duration=125, loop=0, optimize=True)
            for pct in (0, 30, 60):
                cairosvg.svg2png(bytestring=still(name, dur, parts, svg, pct).encode(), write_to=str(outdir / f'{name}-{pct}.png'))
            print(name, 'gif ok')


if __name__ == '__main__':
    main()
