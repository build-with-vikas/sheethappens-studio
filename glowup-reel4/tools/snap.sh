# usage: snap.sh <blobpdf> <name> <page>
cd /home/user/sheethappens-studio/glowup-reel4 && cp "$1" snap/$2.pdf && pdftoppm -r 300 -png -f $3 -l $3 snap/$2.pdf snap/tmp 2>/dev/null && uv run -q --with pillow python -I -c "
from PIL import Image; import glob
f=glob.glob('snap/tmp-*.png')[0]; im=Image.open(f).convert('RGB'); bb=im.convert('L').point(lambda v:255 if v<250 else 0).getbbox(); print(bb); BB=bb if '$2'[:2]!='yw' else (208,223,2343,2580)
im.crop(BB).save('snap/$2.png'); im.crop(BB).resize((711,786)).save('/tmp/claude-0/s/999596275438/scratchpad/$2.png')" && rm snap/tmp-*.png
