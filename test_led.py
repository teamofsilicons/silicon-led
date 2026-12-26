"""Tests for the tools and the examples. Everything is drawn in a temporary folder.

Run from the repository root: python3 -m unittest -v

`led render` is not covered: it needs Blender. Its renderer is only checked to be valid Python.
"""
import py_compile, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
LED = ROOT / 'led'
ORANGE = (255, 132, 24)

# The generators and panels in the README's artwork table, which is the only table there with five columns.
ROWS = [line.split('|') for line in (ROOT / 'README.md').read_text(encoding='utf-8').splitlines()]
ROWS = [cells for cells in ROWS if len(cells) == 7 and '.py' in cells[2]]
COMMANDS = [command for cells in ROWS for command in re.findall('`(.+?)`', cells[2])] + ['zap_motion.py']
PANELS = [panel for cells in ROWS for panel in re.findall('`(.+?)`', cells[3])]
PANELS += [f'frames/zap-{n:02d}-panel.png' for n in range(24)]


def run(folder, *command):
    return subprocess.run([str(part) for part in command], cwd=folder, capture_output=True, text=True)


class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Draw every example twice, each time in a new folder, with `out` as the last argument as in the README."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.runs = []
        for name in ('first', 'second'):
            out = Path(folder.name, name, 'out')
            out.mkdir(parents=True)
            for command in COMMANDS:
                script, *layout = command.split()
                cls.runs.append((command, run(out.parent, sys.executable, ROOT / 'examples' / script, *layout, 'out')))
        cls.first, cls.second = (Path(folder.name, name, 'out') for name in ('first', 'second'))

    def test_the_readme_names_every_example(self):
        self.assertEqual({command.split()[0] for command in COMMANDS},
                         {path.name for path in (ROOT / 'examples').glob('*.py')})

    def test_every_example_draws_its_panels(self):
        for command, done in self.runs:
            with self.subTest(command):
                self.assertEqual(done.returncode, 0, done.stderr)
        drawn = [path.relative_to(self.first).as_posix() for path in self.first.rglob('*-panel.png')]
        self.assertEqual(sorted(drawn), sorted(PANELS))
        for panel in PANELS:
            with self.subTest(panel), Image.open(self.first / panel) as img:
                # `led check` accepts an empty panel, so make sure that some LEDs are lit.
                self.assertGreater(max(high for low, high in img.convert('RGB').getextrema()), 31)

    def test_led_check_accepts_every_panel(self):
        for panel in PANELS:
            with self.subTest(panel):
                done = run(self.first, LED, 'check', panel)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines()[2:], ['  looks right'])

    def test_drawing_twice_gives_the_same_pixels(self):
        for panel in PANELS:
            with self.subTest(panel), Image.open(self.first / panel) as a, Image.open(self.second / panel) as b:
                self.assertEqual((a.mode, a.size), (b.mode, b.size))
                self.assertTrue(a.tobytes() == b.tobytes(), 'the pixels differ')


class LedTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def led(self, *args):
        done = run(self.folder, LED, *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def check(self, box=(2, 2, 18, 18), pixels=()):
        """What `led check` prints for a 20 x 20 panel with an orange box, after recolouring the box's first pixels.

        It exits with 0 even when it finds a problem, so only the text tells."""
        img = Image.new('RGB', (20, 20))
        img.paste(ORANGE, box)
        for n, colour in enumerate(pixels):
            img.putpixel((box[0] + n % 16, box[1] + n // 16), colour)
        img.save(self.folder / 'thing-panel.png')
        return self.led('check', 'thing-panel.png')

    def assert_one_problem(self, lines, problem):
        self.assertEqual(len(lines), 3, lines)
        self.assertTrue(lines[2].startswith('  ! '), lines)
        self.assertIn(problem, lines[2])

    def test_check_accepts_a_panel_just_inside_the_limits(self):
        lines = self.check(pixels=[(32, 0, 0)] + [(216, 216, 216)] * 20)       # 20 of 256 is under 8%
        self.assertEqual(lines, ['20 x 20 LEDs, 256 lit (64%), 3 colours, exposure auto -> -1.8',
                                 'art spans x 2..17, y 2..17 (16 x 16 LEDs)', '  looks right'])

    def test_check_reports_pixels_too_dark_to_light(self):
        self.assert_one_problem(self.check(pixels=[(31, 31, 31), (1, 0, 0)]), '2 pixels are too dark to light')

    def test_check_reports_too_much_near_white(self):
        self.assert_one_problem(self.check(pixels=[(216, 216, 216)] * 21), '8% of lit pixels are near-white')

    def test_check_reports_a_small_margin_on_any_side(self):
        for box in ((1, 2, 18, 18), (2, 1, 18, 18), (2, 2, 19, 18), (2, 2, 18, 19)):
            with self.subTest(box):
                self.assert_one_problem(self.check(box), 'under 2 LEDs of margin')

    def test_check_shows_the_exposure_it_picks(self):
        for box, exposure in (((7, 7, 13, 13), '-1.0'), ((6, 6, 14, 15), '-1.34'), ((2, 2, 18, 18), '-1.8')):
            with self.subTest(exposure):
                self.assertTrue(self.check(box)[0].endswith(f'exposure auto -> {exposure}'))

    def test_preview_draws_lit_and_unlit_dots(self):
        img = Image.new('RGB', (20, 10))
        img.putpixel((5, 5), ORANGE)
        img.save(self.folder / 'thing-panel.png')
        self.assertEqual(self.led('preview', 'thing-panel.png'), ['thing-panel-dots.png'])
        with Image.open(self.folder / 'thing-panel-dots.png') as dots:
            self.assertEqual(dots.size, (540, 270))                             # 27 pixels for each LED
            self.assertEqual(dots.getpixel((5 * 27 + 13, 5 * 27 + 13)), ORANGE)
            self.assertEqual(dots.getpixel((6 * 27 + 13, 5 * 27 + 13)), (20, 20, 24))
            self.assertEqual(dots.getpixel((5 * 27, 5 * 27)), (8, 8, 10))       # the gap between the dots

    def test_pixelate_makes_a_panel_that_check_accepts(self):
        logo = Image.new('RGBA', (96, 48))                                      # transparent, so unlit
        logo.paste((20, 20, 20, 255), (0, 0, 96, 12))                           # near-black, so unlit too
        logo.paste(ORANGE + (255,), (24, 12, 72, 36))
        logo.save(self.folder / 'logo.png')
        self.assertEqual(self.led('pixelate', 'logo.png', '--width', '48'), ['logo-panel.png'])
        with Image.open(self.folder / 'logo-panel.png') as panel:
            self.assertEqual(panel.size, (48 + 8, 24 + 8))                      # with a margin of 4 on each side
            self.assertEqual(panel.getbbox(), (16, 10, 40, 22))
            self.assertEqual(panel.getpixel((28, 16)), ORANGE)
        self.assertEqual(self.led('check', 'logo-panel.png')[2:], ['  looks right'])

    def test_the_renderer_is_valid_python(self):
        py_compile.compile(ROOT / 'blender' / 'build_wall.py', cfile=self.folder / 'build_wall.pyc', doraise=True)


if __name__ == '__main__':
    unittest.main()
