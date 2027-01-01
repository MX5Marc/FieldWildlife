"""Build an allowlisted ZIP and verify its root, paths and contents."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
mod=root/'mod' if (root/'mod').is_dir() else root
license_text=(root/'LICENSE.txt').read_text(encoding='utf-8-sig').strip()
descriptor=f"""<?xml version="1.0" encoding="utf-8"?>
<modDesc descVersion="117">
    <author>Derwen Modding</author>
    <version>1.6.0.0</version>
    <title>
        <en>Field Wildlife</en>
        <de>Field Wildlife</de>
        <fr>Field Wildlife</fr>
    </title>
    <description>
        <en><![CDATA[Mod for Farming Simulator | Derwen Modding Licence v1.0 (modDesc.xml)

Look up over farmland in daylight. Red kites circle on long wings and sweep low over open ground. Common kestrels hover into the wind, changing position between attempts before dropping towards prey.

Around farm buildings, watch for house sparrows, a pied wagtail, a robin and an occasional house mouse. Raptors visit intermittently, one at a time. No purchases or other mods are required. Sightings are local to each player and have no effect on crops or livestock.

Changelog 1.6.0.0:
- Look for foxes, rabbits, hedgehogs, cock and hen pheasants, lapwings, skylarks, yellowhammers, starlings and grey partridges. Common buzzards share the existing raptor limit.

Changelog 1.5.0.0:
- With Precision Farming, your farm's Environmental Score influences wild butterfly and bumblebee sightings on your land. Honeybees still follow active colonies.

Changelog 1.4.0.0:
- Meadow brown butterflies and buff-tailed bumblebees visit suitable vegetation in warm, dry weather. Sightings depend on nearby grass and meadow growth.
- With Bees Revamp Extended, look for returning honeybee workers near active colonies.

Changelog 1.3.0.0:
- Look for wood mice and low-flying barn owls along field margins at dusk, through the night and at dawn.

Changelog 1.2.0.0:
- Brown hares graze on open fields and bound away when approached. Barn swallows skim fields and farmyards in spring and summer.

Changelog 1.1.0.4:
- Yard birds and mice follow physical surfaces and slopes. Removed the garage-specific height adjustment.

Changelog 1.1.0.3:
- Corrected mouse footing on the Riverbend Springs garage apron.

Changelog 1.1.0.2:
- Updated the robin, pied wagtail, red kite and kestrel models and plumage.

Changelog 1.1.0.1:
- Refined house mice and house sparrows, added female plumage and improved mouse footing.

Changelog 1.1.0.0:
- Added four farmyard species, perching and obstacle avoidance.
- Reduced raptor sightings and limited visits to one raptor at a time.]]></en>
        <de><![CDATA[Mod for Farming Simulator | Derwen Modding Licence v1.0 (modDesc.xml)

Tagsüber kreisen Rotmilane über den Feldern und fliegen im Tiefflug über offene Flächen. Turmfalken rütteln gegen den Wind, wechseln den Standort und stoßen auf ihre Beute herab.

Auf dem Hof lassen sich Haussperlinge, Bachstelzen, Rotkehlchen und gelegentlich eine Hausmaus beobachten. Greifvögel kommen einzeln und in größeren Abständen. Es sind keine Käufe oder weiteren Mods erforderlich. Jeder Spieler sieht eigene Tiere. Pflanzen und Nutztiere bleiben unbeeinflusst.

Changelog 1.6.0.0:
- Neu sind Rotfuchs, Wildkaninchen, Igel, Fasan und Fasanenhenne, Kiebitz, Feldlerche, Goldammer, Star und Rebhuhn. Der Mäusebussard teilt sich das bisherige Greifvogellimit.

Changelog 1.5.0.0:
- Mit Precision Farming beeinflusst die Umweltbewertung deines Betriebs die Sichtungen von Schmetterlingen und Hummeln auf deinen Flächen. Honigbienen bleiben an aktive Völker gebunden.

Changelog 1.4.0.0:
- Bei warmem, trockenem Wetter sind Große Ochsenaugen und Dunkle Erdhummeln zu sehen. Die Häufigkeit hängt vom Bewuchs der umliegenden Wiesen und Grasflächen ab.
- Mit Bees Revamp Extended kehren Honigbienen zu aktiven Völkern zurück.

Changelog 1.3.0.0:
- Waldmäuse und tief fliegende Schleiereulen sind in der Dämmerung und nachts an Feldrändern zu sehen.

Changelog 1.2.0.0:
- Feldhasen äsen auf offenen Feldern und flüchten bei Annäherung. Rauchschwalben jagen im Frühjahr und Sommer über Feldern und Höfen.

Changelog 1.1.0.4:
- Hofvögel und Mäuse folgen den Kollisionsflächen und ihrer Neigung. Die Höhenkorrektur für die Garage entfällt.

Changelog 1.1.0.3:
- Bodenkontakt der Hausmaus auf dem Garagenvorplatz in Riverbend Springs korrigiert.

Changelog 1.1.0.2:
- Modelle und Gefieder von Rotkehlchen, Bachstelze, Rotmilan und Turmfalke überarbeitet.

Changelog 1.1.0.1:
- Hausmäuse und Haussperlinge überarbeitet, weibliches Gefieder ergänzt und Bodenkontakt der Mäuse verbessert.

Changelog 1.1.0.0:
- Vier Tierarten auf dem Hof, Sitzplätze und Hinderniserkennung hinzugefügt.
- Seltenere Greifvogelbesuche, jeweils ein Vogel.]]></de>
        <fr><![CDATA[Mod for Farming Simulator | Derwen Modding Licence v1.0 (modDesc.xml)

Le jour, les milans royaux décrivent de grands cercles et rasent le sol dégagé. Les faucons crécerelles pratiquent le vol stationnaire face au vent et changent de poste avant de plonger sur leur proie.

Dans la cour, cherchez les moineaux domestiques, la bergeronnette, le rouge-gorge et parfois une souris. Les rapaces passent de temps en temps, un à la fois. Aucun achat ni autre mod requis. Chaque joueur voit ses propres animaux, sans effet sur les cultures ni le bétail.

Changelog 1.6.0.0:
- Observez les renards, lapins, hérissons, faisans et faisanes, vanneaux, alouettes, bruants jaunes, étourneaux et perdrix grises. La buse variable partage la limite des rapaces.

Changelog 1.5.0.0:
- Avec Precision Farming, le score environnemental de votre ferme influence la présence des papillons et des bourdons sur vos terres. Les abeilles domestiques restent liées aux ruches actives.

Changelog 1.4.0.0:
- Par temps chaud et sec, le myrtil et le bourdon terrestre fréquentent les prairies en fonction de la végétation locale.
- Avec Bees Revamp Extended, des ouvrières rentrent aux ruches actives.

Changelog 1.3.0.0:
- À la tombée de la nuit, la nuit et à l’aube, guettez les mulots sylvestres et les effraies des clochers en bordure des champs.

Changelog 1.2.0.0:
- Les lièvres d’Europe se nourrissent dans les champs et s’enfuient par bonds. Les hirondelles rustiques survolent champs et fermes au printemps et en été.

Changelog 1.1.0.4:
- Les oiseaux de la cour et les souris suivent les surfaces de collision et leur pente. Suppression du réglage de hauteur propre au garage.

Changelog 1.1.0.3:
- Correction des appuis de la souris devant le garage de Riverbend Springs.

Changelog 1.1.0.2:
- Modèles et plumages du rouge-gorge, de la bergeronnette grise, du milan royal et du faucon crécerelle améliorés.

Changelog 1.1.0.1:
- Souris et moineaux affinés, ajout du plumage des femelles et amélioration des appuis des souris.

Changelog 1.1.0.0:
- Ajout de quatre espèces dans la cour, de perchoirs et de la détection des obstacles.
- Visites des rapaces plus espacées, un seul à la fois.]]></fr>
    </description>
    <iconFilename>icon_fieldWildlife.dds</iconFilename>
    <multiplayer supported="true"/>
    <extraSourceFiles>
        <sourceFile filename="scripts/YardWildlife.lua"/>
        <sourceFile filename="scripts/FieldVisitors.lua"/>
        <sourceFile filename="scripts/FieldMargins.lua"/>
        <sourceFile filename="scripts/FieldHealth.lua"/>
        <sourceFile filename="scripts/FieldPollinators.lua"/>
        <sourceFile filename="scripts/MammalPose.lua"/>
        <sourceFile filename="scripts/FarmlandBirdPose.lua"/>
        <sourceFile filename="scripts/BuzzardPose.lua"/>
        <sourceFile filename="scripts/Countryside.lua"/>
        <sourceFile filename="scripts/FieldWildlife.lua"/>
    </extraSourceFiles>
<!--
{license_text}
-->
</modDesc>
"""
(mod/'modDesc.xml').write_text(descriptor,encoding='utf-8',newline='\n')
desc=ET.fromstring(descriptor)
paths=['modDesc.xml',desc.findtext('iconFilename'),'scripts/YardWildlife.lua','scripts/FieldVisitors.lua','scripts/FieldMargins.lua','scripts/FieldHealth.lua','scripts/FieldPollinators.lua','scripts/MammalPose.lua','scripts/FarmlandBirdPose.lua','scripts/BuzzardPose.lua','scripts/Countryside.lua','scripts/FieldWildlife.lua']
assert [s.get('filename') for s in desc.findall('extraSourceFiles/sourceFile')]==paths[2:]
paths.extend(['birdFeathers_diffuse.dds','yardCoats_diffuse.dds','fieldCoats_diffuse.dds','marginCoats_diffuse.dds','insectWings_diffuse.dds'])
new_coats={'mammalFur_diffuse':['redFox','europeanRabbit','hedgehog'],
           'farmlandBirds_diffuse':['pheasant','pheasantHen','lapwing','skylark','yellowhammer','starling','greyPartridge'],
           'buzzardPlumage_diffuse':['commonBuzzard']}
paths.extend(atlas+'.dds' for atlas in new_coats)
mapping={name:atlas for atlas,names in new_coats.items() for name in names}
for species in ['redKite','kestrel','houseMouse','houseSparrow','houseSparrowHen','piedWagtail','robin','brownHare','barnSwallow','woodMouse','barnOwl','meadowBrown','buffTailedBumblebee','honeybeeWorker',*mapping]:
    scene=species+'.i3d'
    tree=ET.parse(mod/scene)
    shapes=tree.find('Shapes').get('externalShapesFile')
    assert shapes==scene+'.shapes'
    refined=species in ('houseMouse','houseSparrow','houseSparrowHen')
    texture='yardCoats_diffuse.png' if refined else 'birdFeathers_diffuse.png'
    if species in ('brownHare','barnSwallow'): texture='fieldCoats_diffuse.png'
    if species in ('woodMouse','barnOwl'): texture='marginCoats_diffuse.png'
    if species in ('meadowBrown','buffTailedBumblebee','honeybeeWorker'): texture='insectWings_diffuse.png'
    if species in mapping: texture=mapping[species]+'.png'
    assert tree.find('Files/File').get('filename')==texture
    paths.extend([scene,shapes])
out=root/'FS25'/'FS25_DM_FieldWildlife.zip'
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w') as z:
    for path in paths:
        entry=ZipInfo(path,(2026,12,29,0,0,0))
        z.writestr(entry,(mod/path).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(out) as z:
    assert not z.testzip() and z.namelist()==paths
    for path in paths: assert z.read(path)==(mod/path).read_bytes()
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest().upper())
