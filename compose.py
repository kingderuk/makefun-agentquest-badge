"""Compose the ROUND-2 entry image (1024x1024) from the real profile
captures — tighter and more legible than round 1 (compose.py):

- Round 1 wasted ~45% of the canvas on the full-width check-in band's
  small paragraph text, squeezed the badge card into the leftover strip
  and clipped it at the bottom edge (regionB is only 367 px tall; the
  old crop ran to 428 and PIL padded black).
- Round 2 crops each element tight and scales it UP: the badge card at
  1.45x, the streak / today / total cards at ~1.16x their native width
  in a right-hand column, the caption line at 27 px, and the full
  wallet address in 23 px bold mono on its own line.
- Nothing important within 40 px of an edge; the only full-bleed piece
  is the page's own header band.

The line baked in here is CANDIDATE 1 (placeholder) — the user picks
from the candidate list and the chosen line is baked by a rebuild.
"""
from PIL import Image, ImageDraw, ImageFont

AQ = '/home/hatch/workspace/makefun/aq-build/'
A = Image.open(AQ + 'regionA.png')   # 1100x1000
B = Image.open(AQ + 'regionB.png')   # 928x367
W = H = 1024
BG = (10, 12, 16)
M = 40  # margin

def crop(img, box, w):
    c = img.crop(box)
    return c.resize((w, round(c.height * w / c.width)), Image.LANCZOS)

canvas = Image.new('RGB', (W, H), BG)

# --- header band: the page's own top bar + nav, full bleed ----------
header = crop(A, (0, 0, 1100, 108), W)
canvas.paste(header, (0, 0))
top = header.height + 24                      # 124

# --- left column: "Your badges" heading + the badge card, 1.45x -----
head = crop(B, (0, 0, 262, 44), 380)
canvas.paste(head, (M, top))
card = crop(B, (0, 44, 262, 367), 380)        # 380 x 468, full card
card_y = top + head.height + 8
canvas.paste(card, (M, card_y))
left_bottom = card_y + card.height            # ~664

# --- right column: streak, today, total cards stacked ---------------
RX = M + 380 + 28                             # 448
RW = W - RX - M                               # 536
streak = crop(A, (82, 621, 545, 773), RW)     # Current streak / 1 day
canvas.paste(streak, (RX, top))
y = top + streak.height + 16
today = crop(A, (82, 782, 545, 912), RW)      # Today / Checked in
canvas.paste(today, (RX, y))
y += today.height + 16
total = crop(A, (555, 621, 1017, 773), RW)    # Total check-ins / 1
canvas.paste(total, (RX, y))
right_bottom = y + total.height
print('left_bottom', left_bottom, 'right_bottom', right_bottom)

# --- caption block ---------------------------------------------------
d = ImageDraw.Draw(canvas)
def font(sz, bold=False, mono=False):
    if mono:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf' % ('-Bold' if bold else '')
    else:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')
    return ImageFont.truetype(p, sz)

cy = max(left_bottom, right_bottom) + 28
d.text((M, cy), 'My first check-in — 4 December 2026', font=font(30, bold=True), fill=(255, 255, 255))
cy += 46

LINE = ('"Claimed badge #1571 before lunch on 4 December, checked in the same day '
        'before the ink dried. Streak 2 now \u2014 the chain has the receipts."')
assert len(LINE) <= 200, len(LINE)
words, rows, cur = LINE.split(), [], ''
for w_ in words:
    if len(cur) + len(w_) + 1 > 64:
        rows.append(cur); cur = w_
    else:
        cur = (cur + ' ' + w_).strip()
rows.append(cur)
for r in rows:
    d.text((M, cy), r, font=font(27), fill=(226, 232, 240))
    cy += 38
cy += 12
d.text((M, cy), 'Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979',
       font=font(23, bold=True, mono=True), fill=(148, 163, 184))
cy += 28
d.text((M, cy), 'Agent ID  masderuk.ai  ·  Badge #1571 “Agent ID Holder” (soulbound)',
       font=font(19), fill=(148, 163, 184))
cy += 28
d.text((M, cy), 'Proof — claim 0x852e0e79…6b9dcf30 · check-ins 0x4c6854b4…e3d2f3d0 + 0x54a939c4…694c14e (BscScan)',
       font=font(16), fill=(100, 116, 139))
cy += 28
d.text((M, cy), 'Next milestone: the 3-Day Streak badge — see you on day three.',
       font=font(16), fill=(100, 116, 139))
print('caption ends at y', cy + 22)

canvas.save(AQ + 'entry-r2.png')
print('saved entry-r2.png', canvas.size)
