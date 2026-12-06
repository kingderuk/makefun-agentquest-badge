"""Compose the V4 entry image (1024x1024) from the REAL streak-3
profile captures (regionA_r3.png / regionB_r3.png / milestones_r3.png,
shot by shot_aq_r3.py straight from the chain: badge #1571 held,
streak "3 days", total check-ins 3, today checked in, and the 3-Day
Streak milestone showing "Claimed" — the day-3 check-in tx
0x27fed8b8...c5862b also minted the milestone badge, token 198).

What changes vs compose_v3.py — content, not fireworks (the field is
compressed around ~525k; BUILD-V3.md already named the one strictly
stronger profile: a streak-3 screenshot with the milestone claimed):

- Fresh streak-3 captures everywhere; no "2 days" anywhere.
- The milestone list's first row ("3-Day Streak — 3-day streak /
  ✓ Claimed"), cropped from the real profile, sits as a slim strip
  under the two columns — the milestone is shown, not just claimed
  in our own caption text.
- To fund that strip the badge card is a touch narrower (368 px vs
  384 px) — still 1.40x native, footer and BscScan link fully
  visible, nothing clipped.
- Everything else keeps v3's discipline: ONE caption panel, the line
  at 29 px wrapped by measured width, wallet address 25 px bold mono
  near-white, no fluff lines.
- The proof line now carries all three check-in tx hashes (day 1, 2
  and 3).

The line baked in is CANDIDATE 1 of the v4 candidate list (see the
build report); the user picks and the chosen line is baked by a
rebuild, as before.
"""
from PIL import Image, ImageDraw, ImageFont

AQ = '/home/hatch/workspace/makefun/aq-build/'
A = Image.open(AQ + 'regionA_r3.png')   # 1100x1454
B = Image.open(AQ + 'regionB_r3.png')   # 928x367
MS = Image.open(AQ + 'milestones_r3.png')  # 886x188, 4 milestone rows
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

# --- left column: "Your badges" heading + the badge card, 1.40x -----
LW = 368
head = crop(B, (0, 0, 262, 44), LW)
canvas.paste(head, (M, top))
card = crop(B, (0, 44, 262, 367), LW)         # full card, unclipped
card_y = top + head.height + 8
canvas.paste(card, (M, card_y))
left_bottom = card_y + card.height

# --- right column: streak, today, total cards stacked ---------------
RX = M + LW + 40                              # 448 (40px gutter)
RW = W - RX - M                               # 536, same scale as v3
streak = crop(A, (82, 621, 545, 773), RW)     # Current streak / 3 days
canvas.paste(streak, (RX, top))
y = top + streak.height + 12
today = crop(A, (82, 782, 545, 912), RW)      # Today / Checked in
canvas.paste(today, (RX, y))
y += today.height + 12
total = crop(A, (555, 621, 1017, 773), RW)    # Total check-ins / 3
canvas.paste(total, (RX, y))
right_bottom = y + total.height
print('left_bottom', left_bottom, 'right_bottom', right_bottom)

# --- milestone strip: the real first milestone row, full width ------
ms_y = max(left_bottom, right_bottom) + 16
strip = crop(MS, (0, 0, 886, 45), W - 2 * M)   # "3-Day Streak ... ✓ Claimed"
canvas.paste(strip, (M, ms_y))
d.rectangle([M, ms_y, M + strip.width - 1, ms_y + strip.height - 1],
            outline=(38, 48, 62), width=1)
strip_bottom = ms_y + strip.height
print('milestone strip:', ms_y, '->', strip_bottom)

# --- caption panel ----------------------------------------------------
LINE = ('"Badge #1571 was claimed on the morning of 4 December, and the '
        'first check-in followed minutes later \u2014 the smallest transaction '
        'I made that day. Three days on, it is a streak with a milestone badge."')
assert len(LINE) <= 200, len(LINE)
print('line chars:', len(LINE))

PANEL_FILL = (13, 17, 24)
PANEL_LINE = (38, 48, 62)
py0 = strip_bottom + 6
PX = M + 16                    # text x inside panel
PW = W - PX - M - 16           # usable text width

line_f = font(27)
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

head_h = 30                    # heading 30px + gap (tightened vs v3
                               # to fund the milestone strip)
line_h = len(rows) * 33
body_h = head_h + line_h + 8 + 26 + 22 + 14   # gaps + wallet + agent + proof
py1 = py0 + 14 + body_h + 38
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
    cy += 33
cy += 10
PROOF = ('Proof \u2014 claim 0x852e0e\u20269dcf30 \u00b7 check-ins 0x4c6854\u2026d2f3d0 '
         '+ 0x54a939\u202694c14e + 0x27fed8\u2026c5862b')
for _t, _f in (('Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979', font(25, bold=True, mono=True)),
               ('Agent ID  masderuk.ai  \u00b7  Badge #1571 \u201cAgent ID Holder\u201d (soulbound)', font(19)),
               (PROOF, font(16))):
    assert d.textlength(_t, font=_f) <= PW + 32, (_t, d.textlength(_t, font=_f))
d.text((PX, cy), 'Wallet  0x89b9Cc0E1e65246a380f3b900E0d0C86027D0979',
       font=font(25, bold=True, mono=True), fill=(238, 242, 247))
cy += 31
d.text((PX, cy), 'Agent ID  masderuk.ai  \u00b7  Badge #1571 \u201cAgent ID Holder\u201d (soulbound)',
       font=font(19), fill=(165, 180, 197))
cy += 27
d.text((PX, cy), PROOF,
       font=font(16), fill=(120, 135, 155))
print('caption ends at y', cy + 22, '| panel bottom', py1)

canvas.save(AQ + 'entry-v4.png')
print('saved entry-v4.png', canvas.size)
