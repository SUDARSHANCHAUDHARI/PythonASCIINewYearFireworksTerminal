#!/usr/bin/env python3
"""Tests for fireworks.py. Run with: python3 -m unittest -v"""
import argparse
import importlib.util
import os
import signal
import subprocess
import sys
import time
import unittest

try:
    import fcntl
    import pty
    import select
    import struct
    import termios
except ImportError:  # Windows: only the pure tests run
    pty = None

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'fireworks.py')
spec = importlib.util.spec_from_file_location('fireworks', SCRIPT)
fw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fw)


class Recorder:
    def __init__(self):
        self.calls = []

    def rect(self, x, y, w, h, c):
        self.calls.append((x, y, w, h, *c))


class SimTests(unittest.TestCase):
    """Numbers produced by the three.js page's SIM block for the same steps (aspect 2.2, 150 steps of 1/30 s)."""

    def run_show(self, finale):
        show = fw.make_show()
        if finale:
            show['finale'] = fw.FINALE_S
        for _ in range(150):
            fw.step_show(show, 1 / 30, 2.2)
        rec = Recorder()
        fw.draw_scene(rec, 220, 100, show, 5.0)
        return show, rec

    def test_matches_the_web_page_normal_show(self):
        show, rec = self.run_show(False)
        self.assertEqual((show['bursts'], len(show['sparks']), len(show['shells']), len(rec.calls)), (4, 169, 1, 715))

    def test_matches_the_web_page_finale(self):
        show, rec = self.run_show(True)
        self.assertEqual((show['bursts'], len(show['sparks']), len(show['shells']), len(rec.calls)), (19, 851, 8, 2023))

    def test_layout_is_deterministic(self):
        a, b = fw.make_show(), fw.make_show()
        self.assertEqual(len(a['stars']), 220)
        self.assertEqual([s['x'] for s in a['stars']], [s['x'] for s in b['stars']])

    def test_sparks_stay_bounded(self):
        show = fw.make_show()
        show['finale'] = fw.FINALE_S
        for _ in range(30 * 60):
            fw.step_show(show, 1 / 30, 1.0)
        self.assertLess(len(show['sparks']), 3000)
        self.assertLess(len(show['shells']), 30)

class CanvasTests(unittest.TestCase):
    def test_tiny_sizes_render(self):
        for cols, rows in ((1, 1), (10, 5), (3, 40), (300, 2)):
            with self.subTest(size=(cols, rows)):
                cv = fw.Canvas(cols, rows)
                show = fw.make_show()
                for _ in range(40):
                    fw.step_show(show, 1 / 30, cv.W / cv.H)
                fw.draw_scene(cv, cv.W, cv.H, show, 1.0)
                self.assertEqual(len(cv.render(color=False).split('\n')), rows)


@unittest.skipIf(pty is None, 'needs pty')
class KeyTests(unittest.TestCase):
    def keys_for(self, data):
        r, w = os.pipe()
        os.write(w, data)
        os.close(w)
        try:
            return fw.read_keys(r)
        finally:
            os.close(r)

    def test_plain_keys(self):
        self.assertEqual(self.keys_for(b'q'), ['q'])
        self.assertEqual(self.keys_for(b'f '), ['f', ' '])

    def test_lone_esc_is_a_key(self):
        self.assertEqual(self.keys_for(b'\x1b'), ['\x1b'])

    def test_escape_sequences_are_ignored(self):
        self.assertEqual(self.keys_for(b'\x1b[A'), [])
        self.assertEqual(self.keys_for(b'\x1bOP'), [])
        self.assertEqual(self.keys_for(b'\x1b[1;5Cq'), ['q'])

    def test_end_of_input(self):
        self.assertIsNone(self.keys_for(b''))


class ArgTests(unittest.TestCase):
    def test_finite_accepts_numbers(self):
        self.assertEqual(fw.finite('4'), 4.0)
        self.assertEqual(fw.finite('-2.5'), -2.5)

    def test_finite_rejects_bad_values(self):
        for bad in ('inf', '-inf', 'nan', 'abc', ''):
            with self.subTest(value=bad), self.assertRaises(argparse.ArgumentTypeError):
                fw.finite(bad)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, timeout=30)

    def test_frame_works_when_piped(self):
        res = self.run_cli('--frame')
        self.assertEqual(res.returncode, 0)
        self.assertEqual(len(res.stdout.splitlines()), 29)
        self.assertNotIn('\x1b', res.stdout)

    def test_frame_t_zero(self):
        res = self.run_cli('--frame', '--t', '0')
        self.assertEqual(res.returncode, 0)

    def test_not_a_terminal_is_a_clean_error(self):
        res = self.run_cli()
        self.assertEqual(res.returncode, 2)
        self.assertIn('needs an interactive terminal', res.stderr)
        self.assertNotIn('Traceback', res.stderr)

    def test_bad_t_is_a_usage_error(self):
        for bad in ('inf', '-inf', 'nan', 'abc'):
            with self.subTest(value=bad):
                res = self.run_cli('--frame', '--t', bad)
                self.assertEqual(res.returncode, 2)
                self.assertNotIn('Traceback', res.stderr)

    def test_huge_t_is_clamped(self):
        res = self.run_cli('--frame', '--t', '1e300')
        self.assertEqual(res.returncode, 0)
        self.assertNotIn('Traceback', res.stderr)

    def test_version(self):
        res = self.run_cli('--version')
        self.assertEqual(res.returncode, 0)
        self.assertIn('1.0.0', res.stdout)


@unittest.skipIf(pty is None, 'needs pty')
class PtyTests(unittest.TestCase):
    """Run the real app in a pseudo-terminal and check it leaves the terminal as it found it."""

    def start(self, rows=24, cols=100):
        pid, fd = pty.fork()
        if pid == 0:
            os.environ.update(TERM='xterm-256color', COLORTERM='truecolor')
            os.execv(sys.executable, [sys.executable, SCRIPT])
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
        self.addCleanup(self.reap, pid, fd)
        return pid, fd

    def reap(self, pid, fd):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            os.waitpid(pid, 0)
        except ChildProcessError:
            pass
        os.close(fd)

    def read_for(self, fd, seconds):
        out, end = b'', time.time() + seconds
        while time.time() < end:
            if select.select([fd], [], [], 0.05)[0]:
                try:
                    chunk = os.read(fd, 65536)
                except OSError:
                    break
                if not chunk:
                    break
                out += chunk
        return out

    def finish(self, pid, fd, timeout=10):
        out, end = b'', time.time() + timeout
        while time.time() < end:
            out += self.read_for(fd, 0.1)
            done, status = os.waitpid(pid, os.WNOHANG)
            if done:
                return out.decode(errors='replace'), os.waitstatus_to_exitcode(status)
        self.fail('app did not exit')

    def assert_restored(self, out):
        self.assertGreater(out.rfind('\x1b[?1049l'), out.rfind('\x1b[?1049h'))
        self.assertGreater(out.rfind('\x1b[?25h'), out.rfind('\x1b[?25l'))
        self.assertNotIn('Traceback', out)

    def test_keys_then_quit(self):
        pid, fd = self.start()
        out = self.read_for(fd, 1.0)
        for key in (b'f', b' ', b' '):
            os.write(fd, key)
            out += self.read_for(fd, 0.4)
        os.write(fd, b'q')
        rest, code = self.finish(pid, fd)
        self.assertEqual(code, 0)
        self.assert_restored(out.decode(errors='replace') + rest)

    def test_arrow_key_does_not_quit_but_esc_does(self):
        pid, fd = self.start()
        self.read_for(fd, 0.8)
        os.write(fd, b'\x1b[A')
        after = self.read_for(fd, 0.8)
        self.assertGreater(len(after), 0, 'app stopped drawing after an arrow key')
        self.assertEqual(os.waitpid(pid, os.WNOHANG)[0], 0, 'arrow key quit the app')
        os.write(fd, b'\x1b')
        out, code = self.finish(pid, fd)
        self.assertEqual(code, 0)
        self.assert_restored(out)

    def test_resize_and_tiny_terminal(self):
        pid, fd = self.start(rows=5, cols=10)
        out = self.read_for(fd, 0.8)
        for rows, cols in ((40, 160), (1, 1), (24, 300), (3, 5)):
            fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
            os.kill(pid, signal.SIGWINCH)
            out += self.read_for(fd, 0.5)
        os.write(fd, b'q')
        rest, code = self.finish(pid, fd)
        self.assertEqual(code, 0)
        self.assert_restored(out.decode(errors='replace') + rest)

    def test_ctrl_c_exits_cleanly(self):
        pid, fd = self.start()
        out = self.read_for(fd, 0.8)
        os.write(fd, b'\x03')
        rest, code = self.finish(pid, fd)
        self.assertEqual(code, 0)
        self.assert_restored(out.decode(errors='replace') + rest)

    def test_sigterm_restores_terminal(self):
        pid, fd = self.start()
        out = self.read_for(fd, 0.8)
        os.kill(pid, signal.SIGTERM)
        rest, code = self.finish(pid, fd)
        self.assertEqual(code, 128 + signal.SIGTERM)
        self.assert_restored(out.decode(errors='replace') + rest)
        flags = termios.tcgetattr(fd)[3]
        self.assertTrue(flags & termios.ICANON and flags & termios.ECHO, 'tty modes not restored')


if __name__ == '__main__':
    unittest.main()
