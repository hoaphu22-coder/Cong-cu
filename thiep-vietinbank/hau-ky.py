import sys
from PIL import Image,ImageFilter,ImageChops
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB');a=np.asarray(im).astype('f')/255
mx,mn=a.max(2),a.min(2);k=im.width/1800
m=np.clip((mx-.80)/.2,0,1)*np.clip((mx-mn-.30)/.4,0,1)      # bright AND saturated = light lines only
g=np.zeros_like(a)
for r,s in ((5,.5),(16,.55),(48,.6)):
    for c in range(3): g[...,c]+=s*np.asarray(Image.fromarray((a[...,c]*m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r*k))).astype('f')/255
a=1-(1-a)*(1-np.clip(g,0,1)*.75)
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(sys.argv[2],quality=96)
