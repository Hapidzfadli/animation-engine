"""Compare downloaded Colab drafts. Run from the repository root with
.venv/Scripts/python.exe -m stories.jakarta.review
"""
from pathlib import Path
import json

import cv2
import numpy as np
from engine.review import grid, save
from .scene import scene, START, STOP, FALL

OUT=Path(__file__).parent/'out'


def inspect(folder):
    checks=json.loads((folder/'checks.json').read_text(encoding='utf-8'))
    print(folder.name, 'engine', checks['passed'], checks['audio'])
    cap=cv2.VideoCapture(str(folder/'draft.mp4'))
    frames={}
    light=[]
    pts={round(t*30) for t in (.65,2.61,3.86,STOP+.28,FALL+.39,10.6)}
    try:
        assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS)==30
        while cap.grab():
            ok, frame=cap.retrieve()
            assert ok and frame.shape==(960,540,3)
            if len(light) in pts:
                frames[len(light)]=frame
            light.append(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY).mean())
    finally:
        cap.release()
    assert len(light)==len(scene.frames())
    cuts={round(s.start*30) for s in scene.shots}
    delta=max(abs(light[i]-light[i-1]) for i in range(1,len(light)) if i not in cuts)
    print(len(light), 'frames, luma range', round(min(light),1), round(max(light),1),
          'largest delta outside cuts', round(delta,1))
    return frames


def main():
    before=inspect(OUT/'revisi')
    target=OUT/'kabin'
    after=inspect(target)
    board=[]
    times=[.65,2.61,3.86]
    for frame in [round(t*30) for t in times]:
        for heading, source in [('Sebelum',before), ('Kabin baru',after)]:
            board.append((f'{heading}   {frame/30+START:.2f} s',source[frame]))
    grid(board,target/'perbandingan.jpg',2)
    save(target/'posisi.jpg',cv2.hconcat([after[round(t*30)] for t in times]))


if __name__=='__main__':
    main()

