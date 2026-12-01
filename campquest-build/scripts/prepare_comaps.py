#!/usr/bin/env python3
"""Apply CampQuest identity to a checked-out CoMaps iOS build tree."""
import shutil
import sys
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
if len(sys.argv) != 2:
    raise SystemExit('Usage: prepare_comaps.py COMAPS_DIRECTORY')
app = Path(sys.argv[1])
project = app / 'iphone/Maps/Maps.xcodeproj/project.pbxproj'
text = project.read_text()
for old, new in [
    ('BUNDLE_IDENTIFIER = app.comaps;', 'BUNDLE_IDENTIFIER = com.campquest.navigation;'),
    ('PRODUCT_BUNDLE_IDENTIFIER = app.comaps.widgetextension;', 'PRODUCT_BUNDLE_IDENTIFIER = com.campquest.navigation.widgetextension;'),
]:
    if old not in text:
        raise SystemExit(f'Expected upstream build setting missing: {old}')
    text = text.replace(old, new)
project.write_text(text)
# Do not claim or attempt to use CoMaps' iCloud container from a different app ID.
for rel in ['iphone/Maps/CoMaps-Release.entitlements', 'iphone/Maps/CoMaps.plist',
            'iphone/Maps/Core/iCloud/CloudDirectoryMonitor.swift']:
    path = app / rel
    text = path.read_text()
    path.write_text(text.replace('iCloud.app.comaps', 'iCloud.com.campquest.navigation'))
icon = repo / 'ios/CampQuest/Assets.xcassets/AppIcon.appiconset/AppIcon.png'
icons = app / 'iphone/Maps/Images.xcassets/Icon.appiconset'
for name in ['Light.png', 'Dark.png', 'Tinted.png']:
    shutil.copyfile(icon, icons / name)
