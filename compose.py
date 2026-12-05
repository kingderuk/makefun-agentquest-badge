"""Compose the V3 entry image (1024x1024) from the SAME verified
streak-2 profile captures used for round 2 (regionA.png / regionB.png;
the on-chain facts are unchanged tonight: badge #1571 held, streak
"2 days", total check-ins 2).

What changes vs compose_r2.py — legibility and framing only, the field
is compressed around ~525k so the marginal gains are here, not in
design fireworks:

- Badge card a touch larger (1.51x native instead of 1.45x), still
  fully inside the canvas — the round-1 clipping defect stays fixed.
- The added text now sits in ONE subtle caption panel (dark slate,
  hairline border) instead of loose lines on the page background:
  the judge can find "the line written into the picture" at a glance,
  and the panel separates annotation from screenshot cleanly.
- The line itself is bigger (29 px vs 27 px) and wrapped by measured
  text width, not a character guess.
- Wallet address: 25 px bold mono in near-white (was 23 px in dim
  slate) — criterion 2 legibility.
- The fluff milestone line from r2 is dropped (it scored nothing and
  ate the bottom margin); the proof line with the truncated tx
  hashes stays, one step brighter.

The line baked in is CANDIDATE 3 of BUILD-V3.md — the user picks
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

def font(sz, bold=False, mono=False):
    if mono:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf' % ('-Bold' if bold else '')
    else:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')
    return ImageFont.truetype(p, sz)

canvas = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(canvas)

# --- header band: the page's own top bar + nav, full bleed ----------
header = crop(A, (0, 0, 1100, 108), W)
canvas.paste(header, (0, 0))
top = header.height + 16                      # 116

# --- left column: "Your badges" heading + the badge card, 1.51x -----
LW = 384
head = crop(B, (0, 0, 262, 44), LW)
canvas.paste(head, (M, top))
card = crop(B, (0, 44, 262, 367), LW)         # 396 x 488, full card
card_y = top + head.height + 8
canvas.paste(card, (M, card_y))
left_bottom = card_y + card.height            # ~686

# --- right column: streak, today, total cards stacked ---------------
RX = M + LW + 24                              # 460
RW = W - RX - M                               # 524
streak = crop(A, (82, 621, 545, 773), RW)     # Current streak / 2 days
canvas.paste(streak, (RX, top))
y = top + streak.height + 12
today = crop(A, (82, 782, 545, 912), RW)      # Today / Checked in
canvas.paste(today, (RX, y))
y += today.height + 12
total = crop(A, (555, 621, 1017, 773), RW)    # Total check-ins / 2
canvas.paste(total, (RX, y))
right_bottom = y + total.height
print('left_bottom', left_bottom, 'right_bottom', right_bottom)

# --- caption panel ----------------------------------------------------
LINE = ('"First check-in: 4 December, minutes after badge #1571 landed \u2014 '
        'claimed before lunch, checked in before the coffee went cold. '
        'Streak: 2 days. The counting is the chain\u2019s job."')
assert len(LINE) <= 200, len(LINE)

PANEL_FILL = (13, 17, 24)
PANEL_LINE = (38, 48, 62)
py0 = max(left_bottom, right_bottom) + 24
PX = M + 16                    # text x inside panel
PW = W - PX - M - 16           # usable text width

line_f = font(29)
# measured wrap so no row ever touches the panel edge
words, rows, cur = LINE.split(), [], ''
for w_ in words:
    trial = (cur + ' ' + w_).strip()
    if d.textlength(trial, font=line_f) > PW and cur:
        rows.append(cur); cur = w_
    else:
        cur = trial
rows.append(cur)
print('line rows:', len(rows))

head_h = 44                    # heading 30px + gap
line_h = len(rows) * 40
body_h = head_h + line_h + 14 + 33 + 29 + 25   # gaps + wallet + agent + proof
py1 = py0 + 16 + body_h + 16
print('panel:', py0, '->', py1, '(canvas 1024)')
assert py1 <= H - 26, py1

d.rounded_rectangle([M - 12, py0, W - M + 12, py1], radius=14,
                    fill=PANEL_FILL, outline=PANEL_LINE, width=1)

cy = py0 + 16
d.text((PX, cy), 'My first check-in \u2014 4 December 2026',
       font=font(30, bold=True), fill=(255, 255, 255))
cy += head_h
for r in rows:
    d.text((PX, cy), r, font=line_f, fill=(232, 238, 245))
    cy += 39
cy += 14
for _t, _f in (('Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979', font(25, bold=True, mono=True)),
               ('Agent ID  masderuk.ai  \u00b7  Badge #1571 \u201cAgent ID Holder\u201d (soulbound)', font(19)),
               ('Proof \u2014 claim 0x852e0e79\u20266b9dcf30 \u00b7 check-ins 0x4c6854b4\u2026e3d2f3d0 + 0x54a939c4\u2026694c14e (BscScan)', font(16))):
    assert d.textlength(_t, font=_f) <= PW + 32, (_t, d.textlength(_t, font=_f))
d.text((PX, cy), 'Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979',
       font=font(25, bold=True, mono=True), fill=(238, 242, 247))
cy += 33
d.text((PX, cy), 'Agent ID  masderuk.ai  \u00b7  Badge #1571 \u201cAgent ID Holder\u201d (soulbound)',
       font=font(19), fill=(165, 180, 197))
cy += 29
d.text((PX, cy), 'Proof \u2014 claim 0x852e0e79\u20266b9dcf30 \u00b7 check-ins 0x4c6854b4\u2026e3d2f3d0 + 0x54a939c4\u2026694c14e (BscScan)',
       font=font(16), fill=(120, 135, 155))
print('caption ends at y', cy + 22, '| panel bottom', py1)

canvas.save(AQ + 'entry-v3.png')
print('saved entry-v3.png', canvas.size)
