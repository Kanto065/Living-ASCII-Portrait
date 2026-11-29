import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IMG_PATH = os.path.join(HERE, '..', 'photo_no_bg.png')
SCRATCH_DIR = os.path.join(HERE, '..', 'tools', 'preview')
OUT_JS = os.path.join(HERE, '..', 'portrait-data.js')
os.makedirs(SCRATCH_DIR, exist_ok=True)

# Photo -> 1024x576 frame: crop head+shoulders, scale, place on the right (renderer expects subject at x>=285)
CROP_X, CROP_Y, SCALE, OX = 160, 400, 0.95, 280
def T(x, y):
    return ((x - CROP_X) * SCALE + OX, (y - CROP_Y) * SCALE)

COLS = 220
ROWS = 92
W, H = 1024, 576
CW = W / COLS
CH = H / ROWS

# Region IDs
R_HAIR = 1
R_FACE = 2
R_EYE_L = 3
R_EYE_R = 4
R_BINDI = 5
R_HAND = 6
R_BODY = 7

# Exact polygon helper
def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside

def dist_to_poly_edges(x, y, poly):
    min_d = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 < 1e-9:
            d = math.hypot(x - x1, y - y1)
        else:
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / l2))
            d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
        if d < min_d:
            min_d = d
    return min_d

# Polygons traced in photo pixel coords (photo_no_bg.png, 960x1280), mapped into the frame by T
def TP(poly): return [T(x, y) for x, y in poly]

FACE_POLY = TP([
    (380, 560), (420, 535), (480, 530), (540, 540), (580, 560), (600, 600),
    (610, 650), (600, 720), (570, 780), (530, 810), (480, 815), (440, 795),
    (410, 760), (392, 710), (385, 650)
])

HAND_POLY = TP([
    (530, 690), (565, 630), (600, 620), (625, 640), (640, 700), (665, 760),
    (700, 800), (712, 840), (745, 880), (790, 920), (790, 1010), (700, 1010),
    (690, 920), (670, 880), (640, 860), (600, 830), (570, 800), (545, 770),
    (550, 745), (530, 720)
])

LEFT_SHOULDER_POLY = TP([(150, 1010), (180, 900), (260, 860), (330, 900), (420, 830), (520, 820), (560, 1010)])
RIGHT_SHOULDER_POLY = TP([(560, 1010), (600, 830), (680, 760), (700, 690), (780, 700), (860, 820), (960, 1010)])
CHEST_POLY = TP([(150, 1010), (960, 1010), (960, 1300), (150, 1300)])

def TE(cx, cy, rx, ry, tilt):
    x, y = T(cx, cy)
    return {'cx': x, 'cy': y, 'rx': rx * SCALE, 'ry': ry * SCALE, 'tilt': tilt, 'iris_x': x, 'iris_y': y}

# Viewer's left eye ~ x 380..442, y 648..672; right eye ~ x 476..534, y 636..660
EYE_L = TE(411, 661, 31, 13, -0.05)
EYE_R = TE(505, 648, 30, 13, -0.10)

# No bindi in this photo: park it off-frame
BINDI = {'cx': -1000.0, 'cy': -1000.0, 'rx': 1.0, 'ry': 1.0}

def eye_local_coords(x, y, eye):
    dx = x - eye['cx']
    dy = y - eye['cy']
    ct, st = math.cos(eye['tilt']), math.sin(eye['tilt'])
    rx_p = dx * ct + dy * st
    ry_p = -dx * st + dy * ct
    u = rx_p / eye['rx']
    v = ry_p / eye['ry']
    # Almond shape boundary: |v| <= (1 - u^2)^0.72
    if abs(u) >= 1.0:
        return None
    max_v = (1.0 - u * u) ** 0.70
    if abs(v) <= max_v:
        # Normalize v to [-1, 1] inside almond vertical span
        return (u, v / (max_v + 1e-6), max_v)
    return None

_src = Image.open(IMG_PATH).convert('RGBA')
_flat = Image.new('RGBA', _src.size, (0, 0, 0, 255)); _flat.alpha_composite(_src)
_cw, _ch = int(W / SCALE + 1), int(H / SCALE + 1)
_crop = _flat.crop((CROP_X, CROP_Y, CROP_X + _cw, CROP_Y + _ch)).resize((int(_cw * SCALE), int(_ch * SCALE)), Image.LANCZOS)
FRAME = Image.new('RGB', (W, H), (0, 0, 0)); FRAME.paste(_crop.convert('RGB'), (OX, 0))
# Dark hair / maroon dress on a pale face: equalize brightness over the subject only so all of it reads as ASCII
_mask = Image.new('L', (W, H), 0); _mask.paste(_crop.split()[3], (OX, 0))
_mask = _mask.point(lambda a: 255 if a > 128 else 0)
_gray = FRAME.convert('L')
_eq = ImageOps.equalize(_gray, mask=_mask)
img = Image.composite(Image.blend(_gray, _eq, 0.3), _gray, _mask)
# Face + hand keep their original tones (equalizing flattens their shading)
_skin = Image.new('L', (W, H), 0); ImageDraw.Draw(_skin).polygon(FACE_POLY, fill=255); ImageDraw.Draw(_skin).polygon(HAND_POLY, fill=255)
img = Image.composite(_gray, img, _skin)
_skin_px = np.array(_gray, dtype=float)[np.array(_skin) > 0]
SKIN_LO, SKIN_HI = np.percentile(_skin_px, 4), np.percentile(_skin_px, 99.5)
EYE_SKIN_GAMMA = 0.75  # gamma right next to the eyes (<1 lifts lids/under-eyes)
EYE_SOFT_OUTER = 2.4  # how far (in eye radii) that lift fades out
SKIN_GAMMA = 1.6  # >1 deepens cheek/nose/jaw shadows; lower toward 1.0 for a flatter face
smooth = img.filter(ImageFilter.GaussianBlur(radius=1.7))
raw_arr = np.array(img, dtype=float)
sm_arr = np.array(smooth, dtype=float)

# Rich ASCII density ramp matching reference aesthetic
RAMP = " .,:;-~=+*!?#%@08&$"

cells = []
mask_img = FRAME.copy()
mdraw = ImageDraw.Draw(mask_img)

# Preview render
prev = Image.new('RGB', (1280, 720), (0, 0, 0))
pdraw = ImageDraw.Draw(prev)
try:
    font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', int(720 / ROWS * 1.08))
except Exception:
    font = ImageFont.load_default()
sx_p, sy_p = 1280 / COLS, 720 / ROWS

# Compute eyelid baseline luminance from forehead/brow skin right above each eye
def sample_val(x, y):
    c = min(COLS - 1, max(0, int(x / CW)))
    r = min(ROWS - 1, max(0, int(y / CH)))
    y0, y1 = int(r * CH), max(int(r * CH) + 1, int((r + 1) * CH))
    x0, x1 = int(c * CW), max(int(c * CW) + 1, int((c + 1) * CW))
    return 0.52 * sm_arr[y0:y1, x0:x1].mean() + 0.48 * raw_arr[y0:y1, x0:x1].mean()

region_counts = {1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0}

for r in range(ROWS):
    y0, y1 = int(r * CH), max(int(r * CH) + 1, int((r + 1) * CH))
    cy = (r + 0.5) * CH
    for c in range(COLS):
        x0, x1 = int(c * CW), max(int(c * CW) + 1, int((c + 1) * CW))
        cx = (c + 0.5) * CW

        val_sm = sm_arr[y0:y1, x0:x1].mean()
        val_raw = raw_arr[y0:y1, x0:x1].mean()
        val_p90 = np.percentile(raw_arr[y0:y1, x0:x1], 90)
        raw_v = 0.50 * val_sm + 0.35 * val_raw + 0.15 * val_p90

        # Check eye sockets first
        el = eye_local_coords(cx, cy, EYE_L)
        er = eye_local_coords(cx, cy, EYE_R)

        # Check bindi
        bd = ((cx - BINDI['cx']) / BINDI['rx']) ** 2 + ((cy - BINDI['cy']) / BINDI['ry']) ** 2

        region = R_HAIR
        extra = {}

        if el is not None:
            region = R_EYE_L
            extra = {'u': round(el[0], 3), 'v': round(el[1], 3), 'mv': round(el[2], 3)}
        elif er is not None:
            region = R_EYE_R
            extra = {'u': round(er[0], 3), 'v': round(er[1], 3), 'mv': round(er[2], 3)}
        elif bd <= 1.0:
            region = R_BINDI
        elif point_in_poly(cx, cy, HAND_POLY):
            region = R_HAND
        elif point_in_poly(cx, cy, FACE_POLY):
            region = R_FACE
        elif point_in_poly(cx, cy, LEFT_SHOULDER_POLY) or point_in_poly(cx, cy, RIGHT_SHOULDER_POLY) or point_in_poly(cx, cy, CHEST_POLY):
            region = R_BODY
        else:
            region = R_HAIR

        # Region-specific tone shaping
        if region == R_HAIR:
            # Give delicate silver hair strands slightly richer luminance so flowing waves shine cleanly
            v = max(0.0, (raw_v - 4.0) * 1.48)
            v = min(255.0, (v / 255.0) ** 0.84 * 255.0) if v > 0 else 0.0
            threshold = 10.5
        elif region in (R_EYE_L, R_EYE_R):
            # Include EVERY cell inside the eye socket so blinking/tracking can animate dark pupils seamlessly!
            v = min(255.0, max(0.0, (raw_v - 6.0) * 1.34))
            threshold = -1.0  # Keep all eye cells
        elif region == R_BINDI:
            # Preserve the iconic crisp dark bindi!
            v = min(255.0, max(0.0, (raw_v - 18.0) * 0.9))
            threshold = 28.0
        elif region in (R_FACE, R_HAND):
            t = min(1.0, max(0.0, (raw_v - SKIN_LO) / (SKIN_HI - SKIN_LO)))
            # Around the eyes, ease the shadow curve so lids/under-eyes don't read as dark circles
            d_eye = min(math.hypot((cx - e['cx']) / e['rx'], (cy - e['cy']) / e['ry'] * 0.55) for e in (EYE_L, EYE_R))
            w_eye = min(1.0, max(0.0, (EYE_SOFT_OUTER - d_eye) / (EYE_SOFT_OUTER - 1.0)))
            v = 255.0 * t ** (SKIN_GAMMA + (EYE_SKIN_GAMMA - SKIN_GAMMA) * w_eye)
            threshold = 6.0
        else:
            v = min(255.0, max(0.0, (raw_v - 6.0) * 1.32))
            threshold = 12.0

        if v < threshold:
            continue

        # Hair metadata: strand ID, zone, and anchor weight (0 near scalp/face, 1 on free-flowing cascade)
        hw = 0.0
        hs = 0
        hz = 0
        if region == R_HAIR:
            # Distance from face/head anchor
            d_face = dist_to_poly_edges(cx, cy, FACE_POLY)
            # Crown anchor near top parting (x: 560..640, y: 15..85)
            d_top_root = math.hypot((cx - 605) * 0.6, max(0.0, cy - 38))
            # Hair weight grows smoothly with distance from face AND vertically downward
            w_dist = min(1.0, d_face / 85.0)
            w_vert = min(1.0, max(0.0, (cy - 22.0) / 240.0))
            hw = max(0.08, min(1.0, 0.25 * w_dist + 0.75 * (w_dist ** 0.65) * (0.38 + 0.62 * w_vert)))
            # Extra freedom near the very bottom ends & outer left cascade
            if cy > 340:
                hw = min(1.0, hw * 1.18)

            # Determine hair zone:
            # 0 = top crown, 1 = left long cascade, 2 = right cascade, 3 = left shoulder strands, 4 = right shoulder/neck strands
            if cy < 95 and 460 < cx < 710:
                hz = 0
                hs = int((cx - 460) / 32) % 8
            elif cx <= 575:
                if cy > 350 and cx > 340:
                    hz = 3  # Left shoulder-adjacent strands
                else:
                    hz = 1  # Long sweeping left cascade
                # Curved strand grouping following the natural S-wave of her left hair
                wave_shift = math.sin(cy * 0.014) * 28.0
                hs = int(((cx + wave_shift) - 280) / 34.0) % 10
            else:
                if cy > 300:
                    hz = 4  # Right shoulder/neck strands
                else:
                    hz = 2  # Right cascade
                wave_shift = math.sin(cy * 0.016 + 1.2) * 20.0
                hs = (10 + int(((cx - 650) + wave_shift) / 28.0)) % 16

            # Outer edge flag (useful for occasional drifting stray hair characters!)
            # Check if neighbor 2 cells outward is dark
            outer_c = max(0, c - 2) if cx < 610 else min(COLS - 1, c + 2)
            ox0, ox1 = int(outer_c * CW), int((outer_c + 1) * CW)
            is_edge = 1 if sm_arr[y0:y1, ox0:ox1].mean() < 8.0 and cy > 45 else 0
            extra['edge'] = is_edge

        idx = 0 if v < (4 if region in (R_FACE, R_HAND) else 10) else min(len(RAMP) - 1, max(1, int((v / 255.0) ** 0.90 * (len(RAMP) - 1))))
        if region in (R_FACE, R_HAND):
            lum = int(min(255, 22 + v * 0.91))  # wider range than other regions = visible shadow depth
        else:
            lum = int(min(255, 0 if v < 10 else (50 + v * 0.82)))

        # Pack compactly: [c, r, idx, lum, region, hw_int(0..100), hs, hz, u_or_edge, v_or_0]
        if region in (R_EYE_L, R_EYE_R):
            u_int = int(round(extra['u'] * 100))
            v_int = int(round(extra['v'] * 100))
        else:
            u_int = extra.get('edge', 0)
            v_int = 0

        cells.append([c, r, idx, lum, region, int(round(hw * 100)), hs, hz, u_int, v_int])
        region_counts[region] += 1

        # Draw preview
        if idx > 0:
            pdraw.text((c * sx_p, r * sy_p), RAMP[idx], fill=(lum, lum, lum), font=font)

        # Draw mask overlay color
        colors = {
            R_HAIR: (40, 140, 255) if hz in (0, 1, 2) else (0, 220, 220),
            R_FACE: (255, 200, 80),
            R_EYE_L: (80, 255, 110),
            R_EYE_R: (80, 255, 110),
            R_BINDI: (255, 40, 80),
            R_HAND: (230, 110, 255),
            R_BODY: (170, 170, 170),
        }
        col_rgb = colors[region]
        if idx > 0 or region in (R_EYE_L, R_EYE_R):
            mdraw.rectangle([x0, y0, x0 + 3, y0 + 4], fill=col_rgb)

# Save diagnostic images
prev.save(os.path.join(SCRATCH_DIR, 'ascii_preview_tuned.png'))
mask_img.save(os.path.join(SCRATCH_DIR, 'mask_preview.png'))

# Write portrait-data.js
payload = {
    'cols': COLS,
    'rows': ROWS,
    'srcW': W,
    'srcH': H,
    'ramp': RAMP,
    'faceCenter': [T(470, 670)[0] / W, T(470, 670)[1] / H],
    'eyes': {
        'left': {'cx': EYE_L['cx'] / W, 'cy': EYE_L['cy'] / H, 'rx': EYE_L['rx'] / W, 'ry': EYE_L['ry'] / H},
        'right': {'cx': EYE_R['cx'] / W, 'cy': EYE_R['cy'] / H, 'rx': EYE_R['rx'] / W, 'ry': EYE_R['ry'] / H},
    },
    'cells': cells
}

with open(OUT_JS, 'w', encoding='utf-8') as f:
    f.write('// Auto-generated from reference ASCII portrait (220x92 grid)\n')
    f.write('window.PORTRAIT_DATA = ')
    json.dump(payload, f, separators=(',', ':'))
    f.write(';\n')

print('Total cells exported:', len(cells))
print('Region breakdown:', region_counts)
print('JS size (KB):', round(os.path.getsize(OUT_JS) / 1024, 1))
