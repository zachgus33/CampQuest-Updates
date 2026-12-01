import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.export_comaps_camps import export

NS = {'k': 'http://www.opengis.net/kml/2.2'}

class CampsiteExportTests(unittest.TestCase):
    def test_all_lists_are_readable_and_include_user_pin(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            count, groups = export(output)
            files = list(output.glob('*.kmz'))
            self.assertEqual(len(files), groups)
            actual = 0
            for path in files:
                with zipfile.ZipFile(path) as archive:
                    root = ET.fromstring(archive.read('doc.kml'))
                actual += len(root.findall('.//k:Placemark', NS))
            self.assertEqual(actual, count)
            self.assertGreater(actual, 19_000)
            with zipfile.ZipFile(output / 'CampQuest-GA.kmz') as archive:
                root = ET.fromstring(archive.read('doc.kml'))
            place = next(p for p in root.findall('.//k:Placemark', NS)
                         if p.findtext('k:name', namespaces=NS) == 'Swords #2, Lake Oconee')
            self.assertEqual(place.findtext('k:Point/k:coordinates', namespaces=NS), '-83.30622800,33.55284200,0')
            self.assertIn('unconfirmed', place.findtext('k:description', namespaces=NS))

if __name__ == '__main__':
    unittest.main()
