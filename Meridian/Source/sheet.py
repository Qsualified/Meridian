from PIL import Image,ImageDraw
from pathlib import Path
import sys
source=Path(sys.argv[1])
files=sorted(source.glob('*.jpg')) if len(sys.argv)==2 else [source/f'{int(f):04d}.jpg' for f in sys.argv[2:]]
cols=3
w,h=296,166
canvas=Image.new('RGB',(cols*w,h*((len(files)+cols-1)//cols)))
for i,path in enumerate(files):
    im=Image.open(path).resize((w,h),Image.Resampling.LANCZOS)
    ImageDraw.Draw(im).text((3,2),path.stem,fill='white',stroke_width=1,stroke_fill='black')
    canvas.paste(im,((i%cols)*w,(i//cols)*h))
canvas.save(source.with_suffix('.jpg'),quality=75)

