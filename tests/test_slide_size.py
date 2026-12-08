import copy
from fractions import Fraction
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
INVENTORY_FILE = ROOT / 'skills/slide-size-inventory/scripts/inventory_pptx.py'
PREFLIGHT_FILE = ROOT / 'skills/slide-resize-preflight/scripts/check_resize.py'
PPTX = ROOT / 'examples/widescreen-brief.pptx'
INVENTORY = ROOT / 'examples/widescreen-inventory.json'


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inventory = load_module('inventory', INVENTORY_FILE)
preflight = load_module('preflight', PREFLIGHT_FILE)


class SlideSizeTests(unittest.TestCase):
    def run_script(self, script, *args):
        return subprocess.run([sys.executable, '-B', str(script), *map(str, args)],
                              capture_output=True, check=False)

    def modified_archive(self, directory, edit):
        modified = Path(directory) / 'modified.pptx'
        with ZipFile(PPTX) as source, ZipFile(modified, 'w') as destination:
            parts = {part: source.read(part) for part in source.namelist()}
            edit(parts)
            for name, value in parts.items():
                destination.writestr(name, value)
        return modified

    def test_inventory_example_exact_and_read_only(self):
        before = PPTX.read_bytes()
        result = self.run_script(INVENTORY_FILE, PPTX)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, INVENTORY.read_bytes())
        self.assertEqual(PPTX.read_bytes(), before)

    def test_inventory_preserves_emu_coordinates(self):
        result = inventory.inventory(PPTX)
        self.assertEqual(result['canvas_emu'], {'width': 12192000, 'height': 6858000})
        self.assertEqual(result['aspect_ratio'], {'width': 16, 'height': 9})
        note = result['slides'][0]['objects'][3]
        self.assertEqual(note['name'], 'Handoff note')
        self.assertEqual(note['box_emu']['x'], 685800)

    def test_order_follows_relationships(self):
        def edit(parts):
            relationships = 'ppt/_rels/presentation.xml.rels'
            slide_id = b'<p:sldId id="300" r:id="rId90"/>'
            relation = (b'<Relationship Id="rId90" Target="slides/slide99.xml" '
                        b'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"/>')
            parts['ppt/presentation.xml'] = parts['ppt/presentation.xml'].replace(b'<p:sldIdLst>', b'<p:sldIdLst>' + slide_id)
            parts[relationships] = parts[relationships].replace(b'</Relationships>', relation + b'</Relationships>')
            parts['ppt/slides/slide99.xml'] = parts['ppt/slides/slide1.xml']
        with tempfile.TemporaryDirectory() as directory:
            slides = inventory.inventory(self.modified_archive(directory, edit))['slides']
        self.assertEqual([slide['part'] for slide in slides], ['ppt/slides/slide99.xml', 'ppt/slides/slide1.xml'])
        self.assertEqual([slide['number'] for slide in slides], [1, 2])

    def test_rotated_geometry_is_unassessed(self):
        def edit(parts):
            key = 'ppt/slides/slide1.xml'
            parts[key] = parts[key].replace(b'<p:spPr><a:xfrm>', b'<p:spPr><a:xfrm rot="5400000">', 1)
        with tempfile.TemporaryDirectory() as directory:
            result = inventory.inventory(self.modified_archive(directory, edit))
        self.assertIn('Rotated object', result['slides'][0]['objects'][0]['unassessed'])
        self.assertNotIn('box_emu', result['slides'][0]['objects'][0])

    def test_external_relationship_is_rejected(self):
        def edit(parts):
            key = 'ppt/_rels/presentation.xml.rels'
            parts[key] = parts[key].replace(b'Target="slides/slide1.xml"', b'TargetMode="External" Target="https://example.test/slide1.xml"')
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_script(INVENTORY_FILE, self.modified_archive(directory, edit))
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'must use internal targets', result.stderr)

    def test_invalid_archive_has_actionable_error(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / 'bad.pptx'
            file.write_bytes(b'Not ZIP bytes')
            result = self.run_script(INVENTORY_FILE, file)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'Error:', result.stderr)
        self.assertEqual(result.stdout, b'')

    def test_resize_example_exact(self):
        result = self.run_script(PREFLIGHT_FILE, INVENTORY, '--width', 10, '--height', 7.5,
                                 '--unit', 'in', '--mode', 'fill')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (ROOT / 'examples/resize-preflight.md').read_bytes())

    def test_fill_flag_exact_and_fit_contained(self):
        data = json.loads(INVENTORY.read_text(encoding='utf-8'))
        target = (9144000, 6858000)
        self.assertIn('Handoff note | Crosses target | left by 0.917 in', preflight.report(data, target, 'fill'))
        result = preflight.report(data, target, 'fit')
        self.assertIn('0 crossing, 0 unassessed, 4 within target', result)
        self.assertIn('x 0.000 in, y 0.938 in', result)

    def test_metric_and_imperial_targets_are_exact(self):
        self.assertEqual(preflight.target_dimension('10', 'in'), 9144000)
        self.assertEqual(preflight.target_dimension('25.4', 'cm'), 9144000)
        self.assertEqual(preflight.target_dimension('254', 'mm'), 9144000)
        self.assertEqual(preflight.target_dimension('9144000', 'emu'), 9144000)

    def test_boundary_and_zero_height(self):
        self.assertEqual(preflight.crossings((0, 5, 10, 0), 10, 5), [])
        self.assertEqual(preflight.crossings((-2, -3, 5, 10), 10, 5),
                         [('left', 2), ('top', 3), ('bottom', 2)])

    def test_report_distinguishes_existing_and_unassessed(self):
        data = json.loads(INVENTORY.read_text(encoding='utf-8'))
        data['slides'][0]['objects'] = [
            {'name': 'Edge | label', 'box_emu': {'x': -1000000, 'y': 0, 'width': 100, 'height': 200}},
            {'name': 'Group', 'unassessed': 'Group transform'},
        ]
        report = preflight.report(data, (9144000, 6858000), 'fill')
        self.assertIn(r'Edge \| label | Crosses target | left by', report)
        self.assertIn('in | Yes |', report)
        self.assertIn('Group | Unassessed | Group transform | —', report)

    def test_report_rejects_malformed_inventory(self):
        valid = json.loads(INVENTORY.read_text(encoding='utf-8'))
        for path, replacement in ((('canvas_emu', 'width'), True), (('slides',), None)):
            data = copy.deepcopy(valid)
            if len(path) == 1:
                data[path[0]] = replacement
            else:
                data[path[0]][path[1]] = replacement
            with self.subTest(path=path), self.assertRaises(ValueError):
                preflight.report(data, (9144000, 6858000), 'fit')

    def test_projection_keeps_sub_emu_precision(self):
        box = preflight.project((1, 1, 1, 1), Fraction(2, 3), Fraction(1, 3), 0)
        self.assertEqual(box, (1, Fraction(2, 3), Fraction(2, 3), Fraction(2, 3)))


if __name__ == '__main__':
    unittest.main()
