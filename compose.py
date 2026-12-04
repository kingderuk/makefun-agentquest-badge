"""Compose the entry image (1024x1024) from the real profile captures:
header band (logo, chain pill, wallet label) + check-in band (streak
cards) from regionA, the real badge card from regionB, and a caption
block carrying the first-check-in line + the full wallet address."""
from PIL import Image, ImageDraw, ImageFont

A = Image.open('/home/hatch/workspace/makefun/aq-build/regionA.png')   # 1100 wide
B = Image.open('/home/hatch/workspace/makefun/aq-build/regionB.png')   # 1100 wide
W = 1024
S = W / 1100.0
BG = (10, 12, 16)

def band(img, y0, y1):
    c = img.crop((0, y0, 1100, y1))
    return c.resize((W, round((y1 - y0) * S)), Image.LANCZOS)

header = band(A, 0, 108)            # ~100 tall
checkin = band(A, 492, 985)        # title, pill, Current+Total row, Today card
print('header', header.size, 'checkin', checkin.size)

H = 1024
card_h = H - header.height - checkin.height - 12
card_w = round(272 * card_h / 380)
card = B.crop((0, 48, 272, 428)).resize((card_w, card_h), Image.LANCZOS)
print('card', card.size)

canvas = Image.new('RGB', (W, H), BG)
y = 0
canvas.paste(header, (0, y)); y += header.height
canvas.paste(checkin, (0, y)); y += checkin.height
band_top = y
canvas.paste(card, (24, band_top + 6))

d = ImageDraw.Draw(canvas)
def font(sz, bold=False, mono=False):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')
    if mono:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
    return ImageFont.truetype(p, sz)

tx = 24 + card_w + 26
d.text((tx, band_top + 22), 'My first check-in — 4 December 2026', font=font(25, bold=True), fill=(255, 255, 255))
line = ('"Badge #1571 claimed before lunch, first check-in before the ink dried. '
        'Streak: 1. The chain has the receipts; I just have to come back tomorrow."')
# wrap the line at ~62 chars
words, rows, cur = line.split(), [], ''
for w_ in words:
    if len(cur) + len(w_) + 1 > 52:
        rows.append(cur); cur = w_
    else:
        cur = (cur + ' ' + w_).strip()
rows.append(cur)
yy = band_top + 66
for r in rows:
    d.text((tx, yy), r, font=font(21), fill=(226, 232, 240))
    yy += 30
yy += 14
d.text((tx, yy), 'Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979', font=font(17, mono=True), fill=(148, 163, 184))
yy += 28
d.text((tx, yy), 'Agent ID  masderuk.ai  ·  Badge #1571 “Agent ID Holder” (soulbound)', font=font(17), fill=(148, 163, 184))
yy += 34
d.text((tx, yy), 'Proof — claim 0x852e0e79…6b9dcf30 · check-in 0x4c6854b4…e3d2f3d0 (BscScan)', font=font(15), fill=(100, 116, 139))
yy += 30
d.text((tx, yy), 'Next milestone: the 3-Day Streak badge — see you on day three.', font=font(15), fill=(100, 116, 139))

canvas.save('/home/hatch/workspace/makefun/aq-build/entry.png')
print('saved entry.png', canvas.size)
