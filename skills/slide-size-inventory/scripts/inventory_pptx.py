#!/usr/bin/env python3
"""Read exact canvas and slide-local axis-aligned boxes from a PPTX package."""

import argparse
import json
from math import gcd
from pathlib import Path
import posixpath
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

PACKAGE_RELATIONSHIPS = '{http://schemas.openxmlformats.org/package/2006/relationships}'
NAMESPACE_FAMILIES = (
    ('http://schemas.openxmlformats.org/presentationml/2006/main',
     'http://schemas.openxmlformats.org/drawingml/2006/main',
     'http://schemas.openxmlformats.org/officeDocument/2006/relationships'),
    ('http://purl.oclc.org/ooxml/presentationml/main',
     'http://purl.oclc.org/ooxml/drawingml/main',
     'http://purl.oclc.org/ooxml/officeDocument/relationships'),
)
MAX_XML_BYTES = 16 * 1024 * 1024


def read_xml(archive, part):
    try:
        entry = archive.getinfo(part)
    except KeyError:
        raise ValueError(f'Missing XML package part: {part}') from None
    if entry.file_size > MAX_XML_BYTES:
        raise ValueError(f'XML package part exceeds 16 MiB: {part}')
    data = archive.read(entry)
    upper = data.replace(b'\x00', b'').upper()
    if b'<!DOCTYPE' in upper or b'<!ENTITY' in upper:
        raise ValueError(f'Unsupported DTD or entity declaration: {part}')
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise ValueError(f'Invalid XML in {part}: {exc}') from exc


def related_part(source, relationship):
    if relationship.get('TargetMode') not in (None, 'Internal'):
        raise ValueError('Slide and presentation relationships must use internal targets.')
    target = relationship.get('Target', '')
    url = urlsplit(target)
    path = unquote(url.path)
    if not path or '\\' in path or url.scheme or url.netloc or url.query or url.fragment:
        raise ValueError(f'Invalid internal part target: {target}')
    candidate = path.lstrip('/') if path.startswith('/') else posixpath.join(posixpath.dirname(source), path)
    part = posixpath.normpath(candidate)
    if part in ('.', '..') or part.startswith('../'):
        raise ValueError(f'Internal part target leaves the package: {target}')
    return part


def relationship_elements(archive, part):
    root = read_xml(archive, part)
    if root.tag != PACKAGE_RELATIONSHIPS + 'Relationships':
        raise ValueError(f'Invalid relationship part: {part}')
    return root.findall(PACKAGE_RELATIONSHIPS + 'Relationship')


def presentation_part(archive):
    relationships = relationship_elements(archive, '_rels/.rels')
    accepted_types = {family[2] + '/officeDocument' for family in NAMESPACE_FAMILIES}
    matches = [item for item in relationships if item.get('Type') in accepted_types]
    if len(matches) != 1:
        raise ValueError('Expected exactly one main Office document relationship.')
    return related_part('', matches[0])


def namespaces(presentation):
    for p, a, r in NAMESPACE_FAMILIES:
        if presentation.tag == f'{{{p}}}presentation':
            return f'{{{p}}}', f'{{{a}}}', f'{{{r}}}'
    raise ValueError('The main package part is not a PowerPoint presentation.')


def integer_attribute(node, name):
    try:
        return int(node.attrib[name])
    except (AttributeError, KeyError, ValueError):
        raise ValueError(f'Expected integer {name}.') from None


def slide_parts(archive, part, presentation, p, r):
    entries = presentation.findall(f'{p}sldIdLst/{p}sldId')
    if not entries:
        return []
    directory, name = posixpath.split(part)
    rel_path = posixpath.join(directory, '_rels', name + '.rels')
    relationships = {}
    for item in relationship_elements(archive, rel_path):
        key = item.get('Id')
        if not key or key in relationships:
            raise ValueError(f'Missing or duplicate relationship ID in {rel_path}.')
        relationships[key] = item
    parts = []
    for item in entries:
        key = item.get(r + 'id')
        relationship = relationships.get(key)
        if relationship is None or relationship.get('Type') != r[1:-1] + '/slide':
            raise ValueError(f'Expected slide relationship for {key!r}.')
        parts.append(related_part(part, relationship))
    return parts


def shape_identity(shape, p):
    for child in shape:
        properties = child.find(p + 'cNvPr')
        if properties is not None:
            return properties.get('id'), properties.get('name')
    return None, None


def shape_geometry(shape, kind, p, a):
    if kind == 'grpSp':
        return 'Grouped object. Inspect group and child transforms in PowerPoint.', None
    if any(child.find(f'{p}nvPr/{p}ph') is not None for child in shape):
        return 'Placeholder. Inspect inherited layout geometry in PowerPoint.', None
    if kind == 'graphicFrame':
        transform = shape.find(p + 'xfrm')
    elif kind in ('sp', 'pic', 'cxnSp'):
        transform = shape.find(f'{p}spPr/{a}xfrm')
    else:
        return 'Unsupported object type.', None
    if transform is None:
        return 'No direct transform.', None
    try:
        rotation = int(transform.get('rot', '0'))
        if rotation % 21600000:
            return 'Rotated object. Inspect its visual bounds in PowerPoint.', None
        origin = transform.find(a + 'off')
        size = transform.find(a + 'ext')
        x = integer_attribute(origin, 'x')
        y = integer_attribute(origin, 'y')
        width = integer_attribute(size, 'cx')
        height = integer_attribute(size, 'cy')
        if width < 0 or height < 0:
            raise ValueError('Negative object size.')
    except ValueError:
        return 'Incomplete or invalid direct transform.', None
    return None, {'x': x, 'y': y, 'width': width, 'height': height}


def inspect_slide(archive, part, number, p, a):
    slide = read_xml(archive, part)
    if slide.tag != p + 'sld':
        raise ValueError(f'Invalid slide part: {part}')
    tree = slide.find(f'{p}cSld/{p}spTree')
    if tree is None:
        raise ValueError(f'Missing shape tree in {part}.')
    objects = []
    for shape in tree:
        if shape.tag in (p + 'nvGrpSpPr', p + 'grpSpPr', p + 'extLst'):
            continue
        kind = shape.tag.rsplit('}', 1)[-1]
        object_id, name = shape_identity(shape, p)
        reason, box = shape_geometry(shape, kind, p, a)
        record = {
            'id': object_id, 'name': name or f'Object {len(objects) + 1}', 'type': kind,
        }
        if box is None:
            record['unassessed'] = reason
        else:
            record['box_emu'] = box
        objects.append(record)
    return {'number': number, 'part': part, 'objects': objects}


def inventory(path):
    if path.suffix.casefold() != '.pptx':
        raise ValueError('Supply a .pptx file.')
    with ZipFile(path) as archive:
        part = presentation_part(archive)
        presentation = read_xml(archive, part)
        p, a, r = namespaces(presentation)
        slide_size = presentation.find(p + 'sldSz')
        width = integer_attribute(slide_size, 'cx')
        height = integer_attribute(slide_size, 'cy')
        if width <= 0 or height <= 0:
            raise ValueError('Slide canvas dimensions must be positive.')
        common = gcd(width, height)
        slides = [inspect_slide(archive, slide_part, number, p, a)
                  for number, slide_part in enumerate(slide_parts(archive, part, presentation, p, r), 1)]
    return {
        'schema_version': 1,
        'source': path.name,
        'canvas_emu': {'width': width, 'height': height},
        'aspect_ratio': {'width': width // common, 'height': height // common},
        'slides': slides,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx', type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.pptx)
    except (OSError, ValueError, BadZipFile, RuntimeError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
