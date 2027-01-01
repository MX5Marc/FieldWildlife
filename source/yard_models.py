"""Build all yard models. For four-bird work alone, use bird_detail.py."""
from models import export
from yard_detail import mouse, sparrow, generate
from bird_detail import songbird
from bird_plumage import paint

def build(kind):
    if kind=='houseMouse':return mouse()
    if kind in ('houseSparrow','houseSparrowHen'):return sparrow(kind=='houseSparrowHen')
    if kind in ('robin','piedWagtail'):return songbird(kind=='piedWagtail')
    raise ValueError(kind)

if __name__=='__main__':
    generate()
    paint()
    for name in ('piedWagtail','robin'):
        export(build(name),name,'birdFeathers_diffuse')
