#!/usr/bin/env python3
"""Project a slide-size inventory onto a target canvas and flag crossing boxes."""

import argparse
from fractions import Fraction
import json
from math import gcd
from pathlib import Path
import re

UNITS_IN_EMU = {'in': 914400, 'cm': 360000, 'mm': 36000, 'emu': 1}
BOX_FIELDS = ('x', 'y', 'width', 'height')


def require_object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f'{label} must be a JSON object.')
    return value


def require_list(value, label):
    if not isinstance(value, list):
        raise ValueError(f'{label} must be a JSON array.')
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be nonempty text.')
    return value


def integer(value, label, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        requirement = 'an integer' if minimum is None else f'an integer ≥ {minimum}'
        raise ValueError(f'{label} must be {requirement}.')
    return value


def dimensions(value, label):
    record = require_object(value, label)
    return tuple(integer(record.get(k), f'{label}.{k}', 1) for k in ('width', 'height'))


def target_dimension(value, unit):
    if not re.fullmatch(r'\+?(?:\d{1,15}(?:\.\d{0,12})?|\.\d{1,12})', value, flags=re.ASCII):
        raise ValueError('Target dimensions must be positive plain decimals.')
    emu = round(Fraction(value) * UNITS_IN_EMU[unit])
    if emu <= 0:
        raise ValueError('Target dimensions must round to at least one EMU.')
    return emu


def rendered(value, places=3):
    factor = 10 ** places
    signed = round(value * factor)
    whole, fraction = divmod(abs(signed), factor)
    return f'{"-" if signed < 0 else ""}{whole}.{fraction:0{places}d}'


def inches(value):
    return rendered(value / UNITS_IN_EMU['in'])


def canvas_label(width, height):
    divisor = gcd(width, height)
    return (f'{inches(Fraction(width))} × {inches(Fraction(height))} in '
            f'({width // divisor}:{height // divisor})')


def markdown(value):
    line = ' '.join(value.split())
    return re.sub(r'([\\`*_{}\[\]<>|])', r'\\\1', line)


def project(box, scale, dx, dy):
    x, y, width, height = box
    return x * scale + dx, y * scale + dy, width * scale, height * scale


def crossings(box, width, height):
    x, y, w, h = box
    return [(edge, distance) for edge, distance in (
        ('left', -x), ('top', -y), ('right', x + w - width), ('bottom', y + h - height)
    ) if distance > 0]


def classify(record, number, scale, dx, dy, source, target):
    obj = require_object(record, f'Slide {number} object')
    name = text(obj.get('name'), f'Slide {number} object name')
    has_box = 'box_emu' in obj
    has_reason = 'unassessed' in obj
    if has_box == has_reason:
        raise ValueError(f'{name} must have exactly one of box_emu and unassessed.')
    if has_reason:
        reason = text(obj['unassessed'], f'{name}.unassessed')
        return name, 'Unassessed', reason, False
    coords = require_object(obj['box_emu'], f'{name}.box_emu')
    box = tuple(integer(coords.get(key), f'{name}.{key}', 0 if key in ('width', 'height') else None)
                for key in BOX_FIELDS)
    source_crosses = bool(crossings(box, *source))
    beyond = crossings(project(box, scale, dx, dy), *target)
    if not beyond:
        return name, 'Within target', '—', source_crosses
    details = []
    for edge, amount in beyond:
        distance = inches(amount)
        details.append(f'{edge} <0.001 in' if distance == '0.000' else f'{edge} by {distance} in')
    return name, 'Crosses target', ', '.join(details), source_crosses


def report(data, target, mode):
    data = require_object(data, 'Inventory')
    if type(data.get('schema_version')) is not int or data['schema_version'] != 1:
        raise ValueError('Expected slide-size inventory schema_version 1.')
    name = text(data.get('source'), 'Source filename')
    source = dimensions(data.get('canvas_emu'), 'canvas_emu')
    width, height = target
    sw, sh = source
    ratios = (Fraction(width, sw), Fraction(height, sh))
    scale = min(ratios) if mode == 'fit' else max(ratios)
    dx = (width - sw * scale) / 2
    dy = (height - sh * scale) / 2
    rows = []
    last_slide = 0
    for slide in require_list(data.get('slides'), 'Slides'):
        slide = require_object(slide, 'Slide')
        number = integer(slide.get('number'), 'Slide number', 1)
        if number != last_slide + 1:
            raise ValueError('Slide numbers must be consecutive and in presentation order.')
        last_slide = number
        for obj in require_list(slide.get('objects'), f'Slide {number} objects'):
            rows.append((number, *classify(obj, number, scale, dx, dy, source, target)))
    flagged = sum(item[2] == 'Crosses target' for item in rows)
    unassessed = sum(item[2] == 'Unassessed' for item in rows)
    output = [
        '# Slide resize preflight', '',
        f'- Source: {markdown(name)}',
        f'- Source canvas: {canvas_label(*source)}',
        f'- Target canvas: {canvas_label(*target)}',
        f'- Projection: centered {mode}, uniform scale {rendered(scale, 6)}',
        f'- Translation: x {inches(dx)} in, y {inches(dy)} in',
        f'- Results: {flagged} crossing, {unassessed} unassessed, {len(rows) - flagged - unassessed} within target.',
        '',
    ]
    if rows:
        output.extend((
            '| Slide | Object | Projection | Detail | Source already crosses |',
            '| ---: | --- | --- | --- | --- |',
        ))
        for number, name, status, detail, source_crosses in rows:
            source_status = '—' if status == 'Unassessed' else ('Yes' if source_crosses else 'No')
            output.append(f'| {number} | {markdown(name)} | {status} | {markdown(detail)} | {source_status} |')
    else:
        output.append('No slide objects were recorded.')
    output.extend(('', 'Review the flagged and unassessed objects in PowerPoint. This report uses a geometric model.'))
    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--width', required=True)
    parser.add_argument('--height', required=True)
    parser.add_argument('--unit', choices=UNITS_IN_EMU, required=True)
    parser.add_argument('--mode', choices=('fit', 'fill'), required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.inventory.read_text(encoding='utf-8-sig'))
        target = (target_dimension(args.width, args.unit), target_dimension(args.height, args.unit))
        print(report(data, target, args.mode))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
