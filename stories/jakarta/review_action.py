"""Decode the action draft and make comparison grids from the actual MP4s."""
import json
from pathlib import Path
import cv2
from engine.review import grid
from .film import scene

OUT = Path(__file__).parent/'out'
DEST = OUT/'aksi'
COMPARE = [16.68,17.12,18.50,37.70,41.30]
ACTION = [15.90,16.37,16.68,17.03,17.29,17.65,18.26,18.62,19.06,19.61,
          36.50,37.18,37.69,38.60,39.22,40.98,41.80,42.40,46.34,50.87]


def thumbnail(im,w,h):
    scaled=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    return cv2.copyMakeBorder(scaled,34,0,0,0,cv2.BORDER_CONSTANT,value=(42,24,18))


def verify(path, label, current):
    cap=cv2.VideoCapture(str(path))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS)==30
    compare,action,overview=[],[],[]
    cuts={round(shot.start*30) for shot in scene.shots}
    match={round(t*30) for t in COMPARE}
    beats={round(t*30) for t in ACTION}
    luma,diffs=[],[]
    last=None
    try:
        for f in scene.frames():
            ok,im=cap.read()
            assert ok and im.shape==(960,540,3), (path,f)
            time=f'{f/30:.2f}s'
            if f in match:
                compare.append((label+' '+time,thumbnail(im,252,448)))
            if not current:
                continue
            if f in beats:
                action.append((time,thumbnail(im,234,416)))
            if f%30==0:
                overview.append((time,thumbnail(im,135,240)))
            tiny=cv2.resize(im,(90,160),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(tiny,cv2.COLOR_BGR2GRAY)
            luma.append(float(gray.mean()))
            if last is not None and f not in cuts:
                diffs.append((float(cv2.absdiff(gray,last).mean()),f))
            last=gray
        assert not cap.grab()
    finally:
        cap.release()
    assert len(compare)==len(COMPARE)
    if current:
        assert 15<min(luma) and max(luma)<237
        grid(action,DEST/'gerak.jpg',5)
        grid(overview,DEST/'menit.jpg',9)
        # Check the file itself for held frames, ignoring intended cuts.
        repeats=[f for d,f in diffs if d==0]
        report=dict(frames=len(luma),fps=30,width=540,height=960,shots=len(cuts),
                    repeated_frames=repeats,
                    min_luma=round(min(luma),2),max_luma=round(max(luma),2),
                    peak_changes=[dict(frame=f,mean_diff=round(d,2),shot=scene.shot(f).name)
                                  for d,f in sorted(diffs,reverse=True)[:8]])
        print(report)
        (DEST/'review.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        checks=DEST/'checks.json'
        if checks.exists():
            data=json.loads(checks.read_text(encoding='utf-8'))
            print(data['audio'],data['passed'])
            assert data['passed'] and len(data['camera'])==len(scene.shots)
    return compare


if __name__=='__main__':
    new=verify(DEST/'draft.mp4','Aksi',True)
    prior=OUT/'full/draft/draft.mp4'
    if prior.exists():
        old=verify(prior,'Lama',False)
        grid(old+new,DEST/'perbandingan.jpg',5)
