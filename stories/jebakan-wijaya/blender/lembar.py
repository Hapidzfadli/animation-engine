import os
import sys
from PIL import Image
n,k,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; i=[Image.open(fos.environ.get('BL_DIR',os.path.expanduser('~/bl'))+'/out/{n}_{float(a):.2f}.png').convert('RGB') for a in f]; h=int(W*16/9); o=Image.new('RGB',(W*k,h*((len(i)+k-1)//k)))
[o.paste(x.resize((W,h)),((j%k)*W,j//k*h)) for j,x in enumerate(i)]; o.save(os.environ.get('BL_DIR',os.path.expanduser('~/bl'))+'/out/t.jpg')
