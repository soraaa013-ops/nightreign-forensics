"""Independent transform oracle, HUD occlusion, real symbol compositing and no-map cases."""
import argparse
from pathlib import Path
import cv2
import numpy as np
from recognition import Atlas, REF_SIZE, read_pixels

ROOT = Path(__file__).resolve().parents[1]


def place(image, icon, xy, width):
    h = round(icon.shape[0]*width/icon.shape[1])
    sprite = cv2.resize(icon,(width,h),interpolation=cv2.INTER_AREA)
    a = sprite[:,:,3:]/255.
    x, y = round(xy[0])-width//2, round(xy[1])-h//2
    roi = image[y:y+h,x:x+width]
    roi[:] = roi*(1-a) + sprite[:,:,:3]*a


def test(cache=None):
    atlas = Atlas(ROOT, cache)
    anchor = np.array([.51,.48])
    worst = 0.
    for layer in atlas.layers:
        ref = read_pixels(ROOT/f'assets/maps/hd/{layer}.webp',cv2.IMREAD_COLOR)
        for world_size, shift in [(570, (0,0)), (1140,(-70,50)), (2600,(115,-55))]:
            dest = np.array([440,300]) + shift
            offset = dest - anchor*world_size
            expected = np.array([[world_size/1536,0,offset[0]], [0,world_size/1536,offset[1]]])
            frame = cv2.warpAffine(ref,expected,(880,600),borderValue=(16,23,31))
            frame = cv2.convertScaleAbs(frame,alpha=.84,beta=16)
            cv2.rectangle(frame,(0,465),(180,599),(25,30,35),-1)
            matches=atlas.alignment(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY))
            assert layer in {m[2] for m in matches}, (layer,world_size,[m[:3] for m in matches])
            for xy in [anchor,anchor+(.05,.05),anchor-(.05,.05)]:
                pos=matches[0][3] @ [*list(xy*REF_SIZE),1]
                err=np.linalg.norm(pos-(offset+xy*world_size))
                worst=max(worst,err)
                assert err<4,(layer,world_size,err)
    print(f"21 terrain/scale/pan cases, worst marker error {worst:.2f} px",flush=True)
    atlas.reset()
    image = read_pixels(ROOT/'assets/maps/hd/default.webp',cv2.IMREAD_COLOR)
    image = cv2.resize(image,(850,850))
    p=next(p for p in atlas.points if p['key']=='Major Base - Northeast Stormhill' and 'Default' in p['terrains'])
    place(image, read_pixels(ROOT/'assets/map-icons/fort.png',-1), (p['x']*850,p['y']*850),39)
    result=atlas.analyze(image)
    assert any(o['value']=='Fort' and o['key']==p['key'] for o in result['state']['observations']),result
    assert 0<result['count']<240 and result['marks']
    result=atlas.analyze(cv2.resize(image[185:590,200:605],(850,850)))
    assert result['count']<240 and any(o['key']==p['key'] for o in result['state']['observations'])
    for blank in (np.zeros((450,700,3),np.uint8),np.random.default_rng(24).integers(0,256,(450,700,3),np.uint8)):
        result=atlas.analyze(blank)
        assert not result['marks'] and 'state' not in result and not atlas.evidence
    print('Icon filtering, evidence across zoom, off-map reset and negative frames passed')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache')
    test(parser.parse_args().cache)
