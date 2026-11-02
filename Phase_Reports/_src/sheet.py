import sys,glob
from PIL import Image
d=sys.argv[1]; fs=sorted(glob.glob(d+'/p-*.png')); n=5
for k in range(0,len(fs),n):
    im=[Image.open(f) for f in fs[k:k+n]]; w=sum(i.width for i in im); h=max(i.height for i in im)
    s=Image.new('RGB',(w,h),'white'); x=0
    for i in im: s.paste(i,(x,0)); x+=i.width
    s.save(f'{d}/sheet{k//n}.jpg',quality=80)
print(len(fs))
