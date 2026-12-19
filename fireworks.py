#!/usr/bin/env python3
"""ASCII New Year fireworks in the terminal.

Terminal twin of ThreeJSASCIINewYearFireworks: the show below is a port of the three.js page's
simulation (same seed, same layout, same physics). Standard library only.
"""
import argparse
import math
import os
import select
import shutil
import signal
import sys
import time

# ---------- simulation (shared with the three.js page) ----------
# Positions are fractions of the screen height (x is divided by the aspect to stay round).
SEED = 2027
HORIZON = 0.72
GRAVITY = 0.28
FINALE_S = 8
TYPES = ['peony', 'willow', 'ring', 'crackle']
COLORS = [(255, 70, 80), (255, 200, 60), (80, 190, 255), (140, 255, 120), (230, 110, 255), (255, 255, 255)]
WILLOW = (255, 185, 80)
TRAIL = (255, 170, 90)
RAMP = ' .,:-~=+*vxo%#&W@'
M32 = 0xFFFFFFFF


def imul(a, b):
    return (a * b) & M32


def mulberry32(seed):
    state = [seed & M32]

    def rnd():
        state[0] = (state[0] + 0x6D2B79F5) & M32
        t = state[0]
        t = imul(t ^ (t >> 15), 1 | t)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & M32) ^ t
        return ((t ^ (t >> 14)) & M32) / 4294967296
    return rnd


def make_show():
    r = mulberry32(SEED)
    stars = [{'x': r(), 'y': r() * 0.6, 'ph': r() * 6.283, 'sp': 0.6 + r() * 2.2, 'b': 0.3 + r() * 0.5}
             for _ in range(220)]
    buildings = []
    x = -0.01
    while x < 1:
        w, h = 0.03 + r() * 0.06, 0.05 + r() * 0.15
        wins = []
        wy = 0.015
        while wy < h - 0.015:
            wx = 0.007
            while wx < w - 0.01:
                if r() < 0.4:
                    wins.append((wx, wy))
                wx += 0.014
            wy += 0.03
        buildings.append({'x': x, 'w': w, 'h': h, 'wins': wins})
        x += w + r() * 0.008
    return {'r': r, 'stars': stars, 'buildings': buildings, 'shells': [], 'sparks': [],
            'next': 0.3, 'finale': 0.0, 'flash': 0.0, 'bursts': 0}


def launch(show, x, ty):
    r = show['r']
    show['shells'].append({'x': x, 'y': HORIZON, 'vy': -math.sqrt(2 * GRAVITY * (HORIZON - ty)),
                           'type': TYPES[int(r() * len(TYPES))], 'c': COLORS[int(r() * len(COLORS))]})


def burst(show, s):
    r = show['r']
    show['bursts'] += 1
    show['flash'] = min(1.0, show['flash'] + 0.6)

    def add(ang, sp, drag, life, c, grav, crackle):
        show['sparks'].append({'x': s['x'], 'y': s['y'], 'vx': math.cos(ang) * sp, 'vy': math.sin(ang) * sp,
                               'drag': drag, 'life': life, 'max': life, 'c': c, 'grav': grav,
                               'crackle': crackle, 'ph': r() * 6.283})

    if s['type'] == 'peony':
        for _ in range(80):
            add(r() * 6.283, 0.16 + r() * 0.08, 1.4, 1.4 + r() * 0.6, s['c'], 1, False)
    elif s['type'] == 'willow':
        for _ in range(60):
            add(r() * 6.283, 0.1 + r() * 0.06, 2.4, 2.6 + r() * 0.8, WILLOW, 0.5, False)
    elif s['type'] == 'ring':
        for i in range(48):
            add((i / 48) * 6.283, 0.19, 1.4, 1.5 + r() * 0.2, s['c'], 1, False)
    else:
        for _ in range(60):
            add(r() * 6.283, 0.1 + r() * 0.1, 1.6, 1.0 + r() * 0.5, s['c'], 1, True)


def step_show(show, dt, aspect):
    r = show['r']
    show['next'] -= dt
    if show['next'] <= 0:
        launch(show, 0.08 + r() * 0.84, 0.1 + r() * 0.3)
        show['next'] = 0.08 + r() * 0.15 if show['finale'] > 0 else 0.5 + r() * 1.1
    show['finale'] = max(0.0, show['finale'] - dt)
    show['flash'] = max(0.0, show['flash'] - dt * 2.5)
    for s in show['shells']:
        s['vy'] += GRAVITY * dt
        s['y'] += s['vy'] * dt
        show['sparks'].append({'x': s['x'] + (r() - 0.5) * 0.004, 'y': s['y'], 'vx': 0, 'vy': 0.02, 'drag': 3,
                               'life': 0.35, 'max': 0.35, 'c': TRAIL, 'grav': 0.2, 'crackle': False, 'ph': 0})
    keep = []
    for s in show['shells']:
        if s['vy'] >= -0.02:
            burst(show, s)
        else:
            keep.append(s)
    show['shells'] = keep
    for p in show['sparks']:
        p['vy'] += GRAVITY * p['grav'] * dt
        p['vx'] *= 1 - p['drag'] * dt
        p['vy'] *= 1 - p['drag'] * dt
        p['x'] += p['vx'] * dt / aspect
        p['y'] += p['vy'] * dt
        p['life'] -= dt
    show['sparks'] = [p for p in show['sparks'] if p['life'] > 0 and p['y'] <= HORIZON]


def spark_color(p, t):
    k = min(1.0, p['life'] / (0.4 * p['max']))
    if p['crackle'] and p['life'] < 0.5:
        return (255, 250, 220) if math.sin(t * 40 + p['ph'] * 7) > 0.2 else None
    return (p['c'][0] * k, p['c'][1] * k, p['c'][2] * k)


def draw_scene(g, W, H, show, t):
    hy = round(H * HORIZON)
    f = show['flash']
    for y in range(0, hy, 2):
        k = y / hy
        g.rect(0, y, W, 2, (3 + 7 * k + 22 * f, 4 + 4 * k + 14 * f, 14 + 12 * k + 22 * f))
    for s in show['stars']:
        b = s['b'] * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * s['sp'] + s['ph'])))
        v = round(190 * b)
        g.rect(math.floor(s['x'] * W), math.floor(s['y'] * H), 1, 1, (v, v, min(255, v + 30)))
    px = max(2, round(H * 0.008))
    pts = []
    for p in show['sparks']:
        c = spark_color(p, t)
        if c:
            pts.append((p['x'] * W, p['y'] * H, c))
    for s in show['shells']:
        pts.append((s['x'] * W, s['y'] * H, (255, 230, 170)))
    for x, y, c in pts:
        g.rect(x, y, px, px, c)
    for y in range(hy, H, 2):
        k = (y - hy) / (H - hy)
        g.rect(0, y, W, 2, (4 + 3 * k + 10 * f, 6 + 3 * k + 8 * f, 18 - 6 * k + 14 * f))
    # Reflection: mirrored about the horizon, squashed into the river, dimmer, wobbling with the water.
    for x, y, c in pts:
        ry = hy + (hy - y) * (H - hy) / hy
        if ry >= H:
            continue
        dim = 0.4 * (1 - (ry - hy) / (H - hy))
        g.rect(x + math.sin(t * 2.5 + ry * 0.35) * W * 0.004, ry, px, px, (c[0] * dim, c[1] * dim, c[2] * dim))
    for bd in show['buildings']:
        bx, bw, bh = bd['x'] * W, bd['w'] * W, bd['h'] * H
        by = hy - bh
        g.rect(bx, by, bw, bh, (5, 6, 11))
        for wx, wy in bd['wins']:
            g.rect(bx + wx * W, by + wy * H, max(1, 0.005 * W), max(1, 0.01 * H), (140, 105, 50))


# ---------- terminal canvas: 2 square pixels per cell, stacked ----------
class Canvas:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.W, self.H = cols, rows * 2
        self.px = [[(0, 0, 0)] * self.W for _ in range(self.H)]

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.W, max(int(x) + 1, int(x + w))), min(self.H, max(int(y) + 1, int(y + h)))
        if x0 >= x1 or y0 >= y1:
            return
        c = (int(c[0]), int(c[1]), int(c[2]))
        for yy in range(y0, y1):
            row = self.px[yy]
            row[x0:x1] = [c] * (x1 - x0)

    def render(self, color=True):
        out = []
        n = len(RAMP)
        for r in range(self.rows):
            top, bot = self.px[r * 2], self.px[r * 2 + 1]
            line, last = [], None
            for x in range(self.cols):
                a, b = top[x], bot[x]
                c = a if max(a) >= max(b) else b
                lum = max(c) / 255
                ch = RAMP[int(min(max((lum ** 0.75) * 1.1, 0), 0.999) * n)]
                if color and ch != ' ':
                    k = (0.45 + 0.75 * lum) / max(lum, 1e-3) / 255
                    col = tuple(min(255, int(v * k * 255)) for v in c)
                    if col != last:
                        line.append('\x1b[38;2;%d;%d;%dm' % col)
                        last = col
                line.append(ch)
            out.append(''.join(line))
        return ('\x1b[0m\r\n' if color else '\n').join(out)


def finite(text):
    """argparse type: a finite number."""
    try:
        v = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError('invalid number: %r' % text)
    if not math.isfinite(v):
        raise argparse.ArgumentTypeError('must be a finite number')
    return v


def read_keys(fd):
    """Return the keys waiting on fd, or None at end of input.

    A lone Esc comes back as the ESC character. Arrow keys and other escape sequences are dropped, so they
    do not quit the app.
    """
    data = os.read(fd, 1024).decode(errors='ignore')
    if not data:
        return None
    keys, i = [], 0
    while i < len(data):
        if data[i] == '\x1b' and data[i + 1:i + 2] in ('[', 'O'):
            i += 2
            while i < len(data) and not '@' <= data[i] <= '~':
                i += 1
        else:
            keys.append(data[i])
        i += 1
    return keys


def stop_on_signal(signum, frame):
    raise SystemExit(128 + signum)


def main():
    ap = argparse.ArgumentParser(description='ASCII New Year fireworks in the terminal.')
    ap.add_argument('--frame', action='store_true', help='run the show for --t seconds, print one plain-text frame and exit')
    ap.add_argument('--t', type=finite, default=4, help='seconds to run before --frame prints (default 4)')
    ap.add_argument('--finale', action='store_true', help='start with the finale')
    ap.add_argument('--version', action='version', version='%(prog)s 1.0.0')
    args = ap.parse_args()

    show = make_show()
    if args.finale:
        show['finale'] = FINALE_S

    if args.frame:
        size = shutil.get_terminal_size((100, 30))
        cv = Canvas(size.columns, max(1, size.lines - 1))
        for _ in range(int(min(60, max(0, args.t)) * 30)):
            step_show(show, 1 / 30, cv.W / cv.H)
        draw_scene(cv, cv.W, cv.H, show, args.t)
        print(cv.render(color=False))
        return

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.stderr.write('fireworks.py: needs an interactive terminal (use --frame for plain text)\n')
        sys.exit(2)
    try:
        import termios
        import tty
    except ImportError:
        termios = None
    fd = sys.stdin.fileno()
    old = None
    if termios:
        try:
            old = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except termios.error as err:
            sys.stderr.write('fireworks.py: cannot read keys from this terminal: %s\n' % err)
            sys.exit(2)
    for name in ('SIGTERM', 'SIGHUP'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), stop_on_signal)
    sys.stdout.write('\x1b[?1049h\x1b[?25l')
    paused, sim_t, last_size = False, 0.0, None
    last_t = time.monotonic()
    try:
        while True:
            quit_now = False
            if old is not None and select.select([sys.stdin], [], [], 0)[0]:
                keys = read_keys(fd)
                quit_now = keys is None
                for key in keys or ():
                    if key in ('q', 'Q', '\x1b'):
                        quit_now = True
                    elif key in ('f', 'F'):
                        show['finale'] = FINALE_S
                    elif key == ' ':
                        paused = not paused
            if quit_now:
                break
            t = time.monotonic()
            dt = min(0.05, t - last_t)
            last_t = t
            size = shutil.get_terminal_size((100, 30))
            if size != last_size:
                sys.stdout.write('\x1b[2J')
                last_size = size
            cv = Canvas(size.columns, max(1, size.lines - 1))
            if not paused:
                sim_t += dt
                step_show(show, dt, cv.W / cv.H)
            draw_scene(cv, cv.W, cv.H, show, sim_t)
            status = f"{show['bursts']} bursts" + (' · finale' if show['finale'] > 0 else '') + (' · paused' if paused else '')
            sys.stdout.write('\x1b[H' + cv.render() + '\x1b[0m\r\n\x1b[2K' + status[:size.columns])
            sys.stdout.flush()
            time.sleep(1 / 15)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            sys.stdout.write('\x1b[0m\x1b[?25h\x1b[?1049l')
            sys.stdout.flush()
        except OSError:
            pass
        if old is not None:
            try:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)
            except termios.error:
                pass


if __name__ == '__main__':
    main()
