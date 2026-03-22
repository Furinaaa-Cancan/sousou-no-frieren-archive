"""Frieren pixel art sprite - 48x48 based on official character design.

Official design key features:
- Silver hair, center-parted, two high pigtails
- Green eyes, thick eyebrows, pointed elf ears
- White jacket with gold cuffs over striped black-white shirt
- White skirt with black belt
- Black tights, brown boots
- Red staff with gold crescent tip holding red orb
"""

from palette import FRIEREN as C

# Shorthand
O = C["outline"]
Os = C["outline_soft"]
Oh = C["outline_hair"]

HL = C["hair_light"]
HM = C["hair_mid"]
HD = C["hair_dark"]
HS = C["hair_shadow"]
HN = C["hair_shine"]

SK = C["skin"]
SS = C["skin_shadow"]
SB = C["skin_blush"]

EG = C["eye_green"]
EL = C["eye_light"]
ED = C["eye_dark"]
EW = C["eye_white"]
EH = C["eye_highlight"]
EB = C["eyebrow"]

JW = C["jacket_white"]
JL = C["jacket_light"]
JM = C["jacket_mid"]
JSh = C["jacket_shadow"]
JF = C["jacket_fold"]

GO = C["gold"]
GL = C["gold_light"]
GD = C["gold_dark"]
GS = C["gold_shine"]

SW = C["skirt_white"]
SSk = C["skirt_shadow"]

BT = C["belt"]
BB = C["belt_buckle"]

SBk = C["stripe_black"]
SWh = C["stripe_white"]

TG = C["tights"]
TH = C["tights_highlight"]

BO = C["boot"]
BD = C["boot_dark"]
BL = C["boot_light"]

SR = C["staff_red"]
SRD = C["staff_red_dark"]
SRL = C["staff_red_light"]
SGo = C["staff_gold"]
SGD = C["staff_gold_dark"]
SOr = C["staff_orb"]
SOS = C["staff_orb_shine"]
SOD = C["staff_orb_dark"]

EI = C["ear_inner"]
MO = C["mouth"]


def get_base_pixels():
    """Return the base Frieren sprite as {(x, y): color} dict. 48x48 canvas."""
    p = {}

    # ============================================
    # STAFF (behind character, drawn first)
    # Red shaft runs from top to bottom on right side
    # ============================================
    # Staff shaft (x=37)
    for y in range(8, 45):
        p[(37, y)] = SR
        p[(38, y)] = SRD
    # Staff highlight
    for y in range(10, 44, 3):
        p[(37, y)] = SRL

    # Gold crescent at top of staff
    # Crescent shape: curved gold holding a red orb
    p[(35, 4)] = SGo
    p[(36, 3)] = SGo
    p[(37, 2)] = SGo
    p[(38, 2)] = SGo
    p[(39, 3)] = SGo
    p[(40, 4)] = SGo
    p[(40, 5)] = SGo
    p[(40, 6)] = SGo
    p[(39, 7)] = SGo
    p[(35, 5)] = SGD
    p[(35, 6)] = SGD
    p[(36, 7)] = SGD

    # Red orb in the crescent
    p[(37, 4)] = SOr
    p[(38, 4)] = SOr
    p[(37, 5)] = SOr
    p[(38, 5)] = SOS
    p[(37, 6)] = SOD
    p[(38, 6)] = SOr
    p[(36, 5)] = SOD
    p[(39, 5)] = SOS

    # ============================================
    # HAIR - twin high pigtails + center part
    # ============================================

    # -- Left pigtail (rows 1-8) --
    for x in range(10, 14):
        p[(x, 1)] = Oh
    p[(10, 2)] = Oh
    for x in range(11, 14):
        p[(x, 2)] = HL
    p[(14, 2)] = Oh
    p[(9, 3)] = Oh
    for x in range(10, 14):
        p[(x, 3)] = HM
    p[(10, 3)] = HL
    p[(14, 3)] = Oh
    p[(9, 4)] = Oh
    for x in range(10, 14):
        p[(x, 4)] = HL
    p[(12, 4)] = HN
    p[(14, 4)] = Oh
    p[(10, 5)] = Oh
    p[(11, 5)] = HM
    p[(12, 5)] = HD
    p[(13, 5)] = Oh

    # -- Right pigtail (rows 1-8) --
    for x in range(25, 29):
        p[(x, 1)] = Oh
    p[(24, 2)] = Oh
    for x in range(25, 28):
        p[(x, 2)] = HL
    p[(28, 2)] = Oh
    p[(24, 3)] = Oh
    for x in range(25, 29):
        p[(x, 3)] = HM
    p[(27, 3)] = HN
    p[(29, 3)] = Oh
    p[(24, 4)] = Oh
    for x in range(25, 29):
        p[(x, 4)] = HL
    p[(29, 4)] = Oh
    p[(25, 5)] = Oh
    p[(26, 5)] = HD
    p[(27, 5)] = HM
    p[(28, 5)] = Oh

    # -- Hair ties (small round ties at base of pigtails) --
    p[(12, 6)] = O
    p[(13, 6)] = O
    p[(11, 6)] = O
    p[(25, 6)] = O
    p[(26, 6)] = O
    p[(27, 6)] = O

    # -- Top of head (rows 6-9) --
    for x in range(14, 25):
        p[(x, 6)] = Oh
    for x in range(13, 26):
        p[(x, 7)] = HL
    p[(13, 7)] = Oh
    p[(25, 7)] = Oh
    p[(18, 7)] = HN
    p[(19, 7)] = HN
    p[(20, 7)] = HN

    for x in range(12, 27):
        p[(x, 8)] = HL
    p[(12, 8)] = Oh
    p[(26, 8)] = Oh
    p[(15, 8)] = HN
    p[(22, 8)] = HM

    # -- Hair sides coming down (rows 9-11) --
    for x in range(11, 28):
        p[(x, 9)] = HL
    p[(11, 9)] = Oh
    p[(27, 9)] = Oh
    p[(14, 9)] = HM
    p[(24, 9)] = HM
    p[(19, 9)] = HN

    for x in range(11, 28):
        p[(x, 10)] = HL
    p[(11, 10)] = Oh
    p[(27, 10)] = Oh
    p[(13, 10)] = HD
    p[(25, 10)] = HD

    # ============================================
    # FACE (rows 10-19)
    # ============================================

    # Forehead row 11 - face starts showing
    p[(10, 11)] = Oh
    p[(11, 11)] = HL
    p[(12, 11)] = O  # left face edge
    for x in range(13, 26):
        p[(x, 11)] = SK
    p[(26, 11)] = O  # right face edge
    p[(27, 11)] = HL
    p[(28, 11)] = Oh

    # Bangs hanging over forehead
    p[(15, 11)] = HL
    p[(16, 11)] = HM
    p[(17, 11)] = HL  # center part
    p[(21, 11)] = HL
    p[(22, 11)] = HM

    # Row 12 - more forehead, bangs end
    p[(10, 12)] = Oh
    p[(11, 12)] = HD
    p[(12, 12)] = O
    for x in range(13, 26):
        p[(x, 12)] = SK
    p[(26, 12)] = O
    p[(27, 12)] = HD
    p[(28, 12)] = Oh
    # Bang tips
    p[(15, 12)] = HM
    p[(16, 12)] = HL
    p[(22, 12)] = HL

    # Row 13 - eyebrows
    p[(10, 13)] = Oh
    p[(11, 13)] = HL
    p[(12, 13)] = O
    for x in range(13, 26):
        p[(x, 13)] = SK
    p[(26, 13)] = O
    p[(27, 13)] = HL
    p[(28, 13)] = Oh
    # Thick eyebrows
    p[(15, 13)] = EB
    p[(16, 13)] = EB
    p[(17, 13)] = EB
    p[(21, 13)] = EB
    p[(22, 13)] = EB
    p[(23, 13)] = EB

    # -- EARS (pointed elf ears sticking out) --
    # Left ear
    p[(9, 12)] = Oh
    p[(8, 13)] = Oh
    p[(9, 13)] = EI
    p[(10, 13)] = Oh
    p[(7, 14)] = Oh
    p[(8, 14)] = EI
    p[(9, 14)] = SK
    p[(10, 14)] = O
    p[(7, 15)] = Oh
    p[(8, 15)] = Oh
    p[(9, 15)] = O

    # Right ear
    p[(29, 12)] = Oh
    p[(29, 13)] = EI
    p[(30, 13)] = Oh
    p[(29, 14)] = SK
    p[(30, 14)] = EI
    p[(31, 14)] = Oh
    p[(29, 15)] = O
    p[(30, 15)] = Oh
    p[(31, 15)] = Oh

    # Row 14 - EYES
    p[(10, 14)] = O
    p[(11, 14)] = HD
    p[(12, 14)] = O
    for x in range(13, 26):
        p[(x, 14)] = SK
    p[(26, 14)] = O
    p[(27, 14)] = HD
    p[(28, 14)] = Oh

    # Left eye
    p[(15, 14)] = O
    p[(16, 14)] = EW
    p[(17, 14)] = EG
    p[(18, 14)] = O

    # Right eye
    p[(20, 14)] = O
    p[(21, 14)] = EW
    p[(22, 14)] = EG
    p[(23, 14)] = O

    # Row 15 - lower eyes
    p[(10, 15)] = Oh
    p[(11, 15)] = HL
    p[(12, 15)] = O
    for x in range(13, 26):
        p[(x, 15)] = SK
    p[(26, 15)] = O
    p[(27, 15)] = HL
    p[(28, 15)] = Oh

    # Left eye bottom
    p[(15, 15)] = O
    p[(16, 15)] = ED
    p[(17, 15)] = EG
    p[(18, 15)] = O

    # Right eye bottom
    p[(20, 15)] = O
    p[(21, 15)] = ED
    p[(22, 15)] = EG
    p[(23, 15)] = O

    # Row 16 - under eyes, cheeks
    p[(10, 16)] = Oh
    p[(11, 16)] = HM
    p[(12, 16)] = O
    for x in range(13, 26):
        p[(x, 16)] = SK
    p[(26, 16)] = O
    p[(27, 16)] = HM
    p[(28, 16)] = Oh

    # Blush on cheeks
    p[(14, 16)] = SB
    p[(15, 16)] = SB
    p[(23, 16)] = SB
    p[(24, 16)] = SB

    # Nose
    p[(19, 16)] = SS

    # Row 17 - mouth area
    p[(11, 17)] = Oh
    p[(12, 17)] = O
    for x in range(13, 26):
        p[(x, 17)] = SK
    p[(26, 17)] = O
    p[(27, 17)] = Oh

    # Small mouth
    p[(18, 17)] = MO
    p[(19, 17)] = MO
    p[(20, 17)] = MO

    # Row 18 - chin
    p[(11, 18)] = Oh
    p[(12, 18)] = HM
    p[(13, 18)] = O
    for x in range(14, 25):
        p[(x, 18)] = SK
    p[(25, 18)] = O
    p[(26, 18)] = HM
    p[(27, 18)] = Oh

    # Row 19 - lower chin / neck
    p[(12, 19)] = Oh
    p[(13, 19)] = HL
    p[(14, 19)] = O
    for x in range(15, 24):
        p[(x, 19)] = SS
    p[(24, 19)] = O
    p[(25, 19)] = HL
    p[(26, 19)] = Oh

    # ============================================
    # NECK (row 20)
    # ============================================
    p[(13, 20)] = Oh
    p[(14, 20)] = O
    for x in range(15, 24):
        p[(x, 20)] = SK
    p[(18, 20)] = SS
    p[(19, 20)] = SS
    p[(24, 20)] = O
    p[(25, 20)] = Oh

    # ============================================
    # JACKET + STRIPED UNDERSHIRT (rows 21-32)
    # ============================================

    # Collar / neckline row 21
    p[(12, 21)] = O
    for x in range(13, 16):
        p[(x, 21)] = JW
    p[(16, 21)] = JL
    # V-neck showing striped shirt
    p[(17, 21)] = SBk
    p[(18, 21)] = SWh
    p[(19, 21)] = SBk
    p[(20, 21)] = SWh
    p[(21, 21)] = SBk
    p[(22, 21)] = JL
    for x in range(23, 27):
        p[(x, 21)] = JW
    p[(27, 21)] = O

    # Shoulders row 22
    p[(10, 22)] = O
    for x in range(11, 17):
        p[(x, 22)] = JW
    p[(13, 22)] = JL
    # Stripe undershirt visible
    p[(17, 22)] = SBk
    p[(18, 22)] = SWh
    p[(19, 22)] = SBk
    p[(20, 22)] = SWh
    p[(21, 22)] = JL
    for x in range(22, 29):
        p[(x, 22)] = JW
    p[(28, 22)] = O

    # Jacket body rows 23-27
    for row in range(23, 28):
        p[(9, row)] = O
        for x in range(10, 17):
            p[(x, row)] = JW
            if x == 11 or x == 12:
                p[(x, row)] = JL if row % 2 == 0 else JW
        # Center stripe show
        p[(17, row)] = SBk if row % 2 == 0 else SWh
        p[(18, row)] = SWh if row % 2 == 0 else SBk
        p[(19, row)] = SBk if row % 2 == 0 else SWh
        p[(20, row)] = SWh if row % 2 == 0 else SBk
        for x in range(21, 30):
            p[(x, row)] = JW
            if x == 27 or x == 26:
                p[(x, row)] = JL if row % 2 == 0 else JW
        p[(29, row)] = O

    # Jacket fold shadows
    p[(14, 24)] = JF
    p[(14, 25)] = JF
    p[(24, 24)] = JF
    p[(24, 25)] = JF

    # -- GOLD CUFFS on sleeves (rows 26-27 on sides) --
    # Left cuff
    for row in [26, 27]:
        p[(9, row)] = O
        p[(10, row)] = GD
        p[(11, row)] = GO
        p[(12, row)] = GL
        p[(13, row)] = GO

    # Right cuff
    for row in [26, 27]:
        p[(26, row)] = GO
        p[(27, row)] = GL
        p[(28, row)] = GO
        p[(29, row)] = GD
        p[(30, row)] = O

    # Hands below cuffs row 28
    p[(10, 28)] = O
    p[(11, 28)] = SK
    p[(12, 28)] = SK
    p[(13, 28)] = O

    p[(26, 28)] = O
    p[(27, 28)] = SK
    p[(28, 28)] = SK
    p[(29, 28)] = O

    # ============================================
    # BELT (row 28-29)
    # ============================================
    for x in range(14, 26):
        p[(x, 28)] = BT
    p[(19, 28)] = BB
    p[(20, 28)] = BB

    for x in range(14, 26):
        p[(x, 29)] = BT

    # ============================================
    # SKIRT (rows 30-38)
    # ============================================
    for row in range(30, 39):
        spread = (row - 30) // 2
        left = 13 - spread
        right = 26 + spread

        p[(left, row)] = O
        for x in range(left + 1, right):
            p[(x, row)] = SW
            # Add shadow folds
            if x == left + 1 or x == right - 1:
                p[(x, row)] = SSk
            if x == 19 and row % 2 == 0:
                p[(x, row)] = SSk  # center fold
        p[(right, row)] = O

    # Skirt bottom edge
    row = 39
    spread = 4
    left = 13 - spread
    right = 26 + spread
    for x in range(left, right + 1):
        p[(x, 39)] = O

    # ============================================
    # TIGHTS (rows 39-42)
    # ============================================
    # Left leg
    for row in range(39, 43):
        for x in range(14, 19):
            p[(x, row)] = TG
        p[(15, row)] = TH  # highlight

    # Right leg
    for row in range(39, 43):
        for x in range(21, 26):
            p[(x, row)] = TG
        p[(23, row)] = TH  # highlight

    # Gap between legs
    for row in range(39, 43):
        p[(19, row)] = O if row == 39 else (0, 0, 0, 0)
        p[(20, row)] = O if row == 39 else (0, 0, 0, 0)

    # Tights outlines
    for row in range(39, 43):
        p[(13, row)] = O
        p[(19, row)] = O
        p[(20, row)] = O
        p[(26, row)] = O

    # ============================================
    # BOOTS (rows 43-46)
    # ============================================
    # Left boot
    for row in range(43, 47):
        p[(12, row)] = O
        for x in range(13, 19):
            p[(x, row)] = BO
        p[(19, row)] = O
        p[(14, row)] = BL  # highlight
        p[(13, 43)] = BD   # top edge dark
        p[(18, row)] = BD

    # Right boot
    for row in range(43, 47):
        p[(20, row)] = O
        for x in range(21, 27):
            p[(x, row)] = BO
        p[(27, row)] = O
        p[(22, row)] = BL  # highlight
        p[(21, 43)] = BD
        p[(26, row)] = BD

    # Boot soles
    for x in range(12, 20):
        p[(x, 47)] = O
    for x in range(20, 28):
        p[(x, 47)] = O

    # ============================================
    # HAIR flowing down sides (long side strands)
    # ============================================
    # Left hair strand (going past shoulders)
    for row in range(11, 35):
        offset = row - 11
        hx = 10 - offset // 5
        if hx >= 6:
            p[(hx, row)] = HL if row % 3 != 0 else HM
            p[(hx + 1, row)] = HM if row % 2 == 0 else HL
            p[(hx - 1, row)] = Oh

    # Right hair strand
    for row in range(11, 35):
        offset = row - 11
        hx = 28 + offset // 5
        if hx <= 33:
            p[(hx, row)] = HL if row % 3 != 0 else HM
            p[(hx - 1, row)] = HM if row % 2 == 0 else HL
            p[(hx + 1, row)] = Oh

    return p


def get_eye_open_pixels():
    """Eye pixels in open state."""
    return {
        # Left eye
        (15, 14): O, (16, 14): EW, (17, 14): EG, (18, 14): O,
        (15, 15): O, (16, 15): ED, (17, 15): EG, (18, 15): O,
        # Right eye
        (20, 14): O, (21, 14): EW, (22, 14): EG, (23, 14): O,
        (20, 15): O, (21, 15): ED, (22, 15): EG, (23, 15): O,
    }


def get_eye_closed_pixels():
    """Eye pixels in closed/blink state - horizontal line."""
    return {
        # Left eye closed
        (15, 14): SK, (16, 14): SK, (17, 14): SK, (18, 14): SK,
        (15, 15): O, (16, 15): O, (17, 15): O, (18, 15): SK,
        # Right eye closed
        (20, 14): SK, (21, 14): SK, (22, 14): SK, (23, 14): SK,
        (20, 15): O, (21, 15): O, (22, 15): O, (23, 15): SK,
    }


def get_eye_highlight_pixels():
    """Cute highlights in the eyes."""
    return {
        (17, 14): EH,  # left eye sparkle
        (22, 14): EH,  # right eye sparkle
    }


def get_happy_mouth():
    """Happy expression - wider smile."""
    return {
        (17, 17): MO,
        (18, 17): C["mouth_happy"],
        (19, 17): C["mouth_happy"],
        (20, 17): C["mouth_happy"],
        (21, 17): MO,
    }
