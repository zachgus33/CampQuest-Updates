#!/usr/bin/env python3
"""Export CampQuest's sourced campsite records as CoMaps-compatible KMZ lists."""
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = 'http://www.opengis.net/kml/2.2'
ET.register_namespace('', NS)

def element(parent, tag, text):
    node = ET.SubElement(parent, f'{{{NS}}}{tag}')
    node.text = str(text)
    return node

def export(output):
    output.mkdir(parents=True, exist_ok=True)
    camps = json.loads((ROOT / 'ios/CampQuest/community-sites.json').read_text())
    agency = json.loads((ROOT / 'ios/CampQuest/starter-sites.json').read_text())
    grouped = defaultdict(list)
    for site in camps:
        state = site.get('details', {}).get('State', '')
        grouped[state if re.fullmatch(r'[A-Z]{2}', state) else 'Other'].append(site)
    grouped['Agency-FL-GA'].extend(agency)
    grouped['GA'].append({'name': 'Swords #2, Lake Oconee', 'latitude': 33.552842, 'longitude': -83.306228,
        'kind': 'Dispersed', 'cost': 'Unknown', 'notes': 'User-supplied location. Individual camping permission and access are unconfirmed.',
        'website': 'https://www.fs.usda.gov/media/242661'})
    for group, sites in grouped.items():
        root = ET.Element(f'{{{NS}}}kml')
        doc = ET.SubElement(root, f'{{{NS}}}Document')
        element(doc, 'name', f'CampQuest camping reports — {group}')
        element(doc, 'description', 'Reported places, not permission to camp. Verify closures, access, fees and conditions. Community data: American Adventurer / davelalande.com and © OpenStreetMap contributors, ODbL 1.0. https://davelalande.com/data/dataset/')
        for site in sites:
            lat, lon = site['latitude'], site['longitude']
            if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError(f'Invalid coordinates: {site.get("name")}')
            placemark = ET.SubElement(doc, f'{{{NS}}}Placemark')
            element(placemark, 'name', site['name'])
            details = [f'Type: {site.get("kind", "Unknown")}', f'Cost: {site.get("cost", "Unknown")}', site.get('notes', '')]
            details.extend(f'{key}: {value}' for key, value in site.get('details', {}).items() if value)
            if site.get('website'): details.append(f'Source website: {site["website"]}')
            details.append('Current access and camping permission must be confirmed.')
            element(placemark, 'description', '\n'.join(filter(None, details)))
            point = ET.SubElement(placemark, f'{{{NS}}}Point')
            element(point, 'coordinates', f'{lon:.8f},{lat:.8f},0')
        with zipfile.ZipFile(output / f'CampQuest-{group}.kmz', 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('doc.kml', ET.tostring(root, encoding='utf-8', xml_declaration=True))
    return sum(map(len, grouped.values())), len(grouped)

if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit('Usage: export_comaps_camps.py OUTPUT_DIRECTORY')
    count, groups = export(Path(sys.argv[1]))
    print(f'Exported {count} source-reported places in {groups} lists.')
