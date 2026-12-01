#!/usr/bin/env python3
"""Publish the CoMaps-based app as the single CampQuest listing."""
import datetime
import json
import os
import plistlib
import shutil
import zipfile
from pathlib import Path

feed = Path('feed')
ipa = Path('comaps/CoMaps-navigation-foundation.ipa')
source_path = feed / 'source.json'
root = 'https://raw.githubusercontent.com/zachgus33/CampQuest-Updates/main/'
external_url = os.environ.get('CAMPQUEST_MAPS_RELEASE_URL')
if ipa.stat().st_size > 95_000_000 and not external_url:
    raise SystemExit('IPA exceeds the safe size for GitHub repository files; publish as a release asset instead.')
with zipfile.ZipFile(ipa) as archive:
    info = plistlib.loads(archive.read('Payload/CoMaps.app/Info.plist'))
if info.get('CFBundleIdentifier') != 'com.campquest.navigation':
    raise SystemExit('Unexpected app identifier; refusing to publish.')
version = str(info['CFBundleShortVersionString'])
build_version = str(info['CFBundleVersion'])
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
url = external_url or root + 'CampQuest-Maps.ipa'
release = {'version': version, 'buildVersion': build_version, 'date': now, 'downloadURL': url, 'size': ipa.stat().st_size,
           'localizedDescription': 'CoMaps-based test build with CampQuest camping reports. Test offline before use.', 'minOSVersion': '15.6'}
app = {'name': 'CampQuest Maps', 'bundleIdentifier': 'com.campquest.navigation', 'developerName': 'CampQuest / CoMaps contributors',
       'subtitle': 'Offline maps and camping reports', 'localizedDescription': 'Based on CoMaps and OpenStreetMap. Camping reports require independent access verification.',
       'iconURL': root + 'icon.png', 'tintColor': '294d3d', 'version': version, 'buildVersion': build_version, 'versionDate': now,
       'downloadURL': url, 'size': release['size'], 'versions': [release]}
source = json.loads(source_path.read_text())
source['apps'] = [a for a in source.get('apps', []) if a.get('bundleIdentifier') not in (app['bundleIdentifier'], 'com.campquest.app')] + [app]
if not external_url:
    shutil.copyfile(ipa, feed / 'CampQuest-Maps.ipa')
source_path.write_text(json.dumps(source, indent=2) + '\n')
print('Prepared CampQuest Maps', version, release['size'], 'bytes')
