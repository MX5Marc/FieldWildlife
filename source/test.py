"""Test the packaged Lua against all real I3D hierarchies in a synthetic world."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from lupa.lua51 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]
with ZipFile(ROOT/'FS25/FS25_DM_FieldWildlife.zip') as z:
    manifest=ET.fromstring(z.read('modDesc.xml'))
    assert manifest.get('descVersion')=='117'
    assert manifest.find('dependencies') is None
    runtime=LuaRuntime()
    runtime.execute((ROOT/'source/world.lua').read_text())
    def node(n):
        return runtime.table_from({child.get('name'):node(child) for child in n})
    for scene in (s for s in z.namelist() if s.endswith('.i3d')):
        runtime.globals().scenes[scene]=node(ET.fromstring(z.read(scene)).find('Scene'))
    assert sum(1 for _ in runtime.globals().scenes)==25
    for script in manifest.findall('extraSourceFiles/sourceFile'):
        runtime.execute(z.read(script.get('filename')))
    runtime.execute((ROOT/'source/check.lua').read_text())
    runtime.execute((ROOT/'source/yard_check.lua').read_text())
    runtime.execute((ROOT/'source/field_check.lua').read_text())
    runtime.execute((ROOT/'source/margin_check.lua').read_text())
    runtime.execute((ROOT/'source/pollinator_check.lua').read_text())
    runtime.execute((ROOT/'source/health_check.lua').read_text())
    runtime.execute((ROOT/'source/country_check.lua').read_text())
