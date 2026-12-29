"""The words, sixteen colours to a sprite, with a dark edge; the font is Outfit (SIL OFL), read from assets/."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def word(text, w=256, h=28, size=21):
    k = 4; f = ImageFont.truetype('assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); im = Image.new('L', (w*k, h*k)); d = ImageDraw.Draw(im); L = d.textlength(text, font=f)
    if L > (w-10)*k: f = ImageFont.truetype('assets/outfit-variable.ttf', int(size*k*(w-10)*k/L)); f.set_variation_by_axes([800])
    d.text((w*k/2, h*k/2), text, 255, f, anchor='mm'); edge = np.asarray(im.filter(ImageFilter.MaxFilter(13)).resize((w, h), Image.BOX)); a = np.asarray(im.resize((w, h), Image.BOX))
    o = np.where(a > 24, 2+np.minimum(5, a.astype(int)*6//256), np.where(edge > 110, 1, 0)).reshape(h, w//2, 2); return (o[..., 0] << 4 | o[..., 1]).astype("u1").tobytes()
