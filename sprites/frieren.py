"""Frieren pixel art sprite - 32x32 with animations."""

from palette import FRIEREN as C, MAGIC as M

# Shorthand aliases
O = C["outline"]
Os = C["outline_soft"]
HL = C["hair_light"]
HM = C["hair_mid"]
HD = C["hair_dark"]
HS = C["hair_shadow"]
SK = C["skin"]
SS = C["skin_shadow"]
SB = C["skin_blush"]
EG = C["eye_green"]
ED = C["eye_dark"]
EH = C["eye_highlight"]
RW = C["robe_white"]
RL = C["robe_light"]
RM = C["robe_mid"]
RS = C["robe_shadow"]
RP = C["robe_purple"]
RD = C["robe_purple_dark"]
RA = C["robe_purple_light"]
MO = C["mouth"]
ET = C["ear_tip"]
SW = C["staff_wood"]
SDk = C["staff_dark"]
SG = C["staff_gem"]
SGG = C["staff_gem_glow"]


def get_base_pixels():
    """Return the base Frieren sprite as {(x, y): color} dict.

    32x32 canvas, character centered.
    Facing slightly to the right, in her iconic white robe with purple cape.
    Long flowing silver-white hair, green eyes, pointed elf ears.
    """
    p = {}

    # === HAIR TOP (rows 2-7) - Long flowing silver hair ===
    # Top of head / hair poof
    for x in range(12, 21):
        p[(x, 2)] = O
    for x in range(11, 22):
        p[(x, 3)] = O
    for x in range(12, 21):
        p[(x, 3)] = HL
    p[(11, 3)] = O
    p[(21, 3)] = O

    # Hair volume row 4
    p[(10, 4)] = O
    for x in range(11, 22):
        p[(x, 4)] = HL
    p[(13, 4)] = HM
    p[(14, 4)] = HM
    p[(22, 4)] = O

    # Hair row 5
    p[(10, 5)] = O
    for x in range(11, 23):
        p[(x, 5)] = HL
    p[(12, 5)] = HM
    p[(13, 5)] = HD
    p[(20, 5)] = HM
    p[(23, 5)] = O

    # Hair row 6 - starts showing face outline
    p[(9, 6)] = O
    for x in range(10, 12):
        p[(x, 6)] = HL
    p[(12, 6)] = O  # face edge
    for x in range(19, 23):
        p[(x, 6)] = HL
    p[(19, 6)] = O  # face edge
    p[(21, 6)] = HM
    p[(23, 6)] = O

    # === FACE (rows 6-12) ===
    # Forehead row 7
    p[(9, 7)] = O
    p[(10, 7)] = HM
    p[(11, 7)] = O
    for x in range(12, 20):
        p[(x, 7)] = SK
    p[(20, 7)] = O
    p[(21, 7)] = HL
    p[(22, 7)] = HM
    p[(23, 7)] = O

    # Hair bang detail
    p[(13, 7)] = HL
    p[(14, 7)] = HM
    p[(15, 7)] = HL

    # Eye row 8
    p[(9, 8)] = O
    p[(10, 8)] = HD
    p[(11, 8)] = O
    p[(12, 8)] = SK
    p[(13, 8)] = SK
    p[(14, 8)] = SK
    p[(15, 8)] = SK
    p[(16, 8)] = SK
    p[(17, 8)] = SK
    p[(18, 8)] = SK
    p[(19, 8)] = SK
    p[(20, 8)] = O
    p[(21, 8)] = HL
    p[(22, 8)] = HD
    p[(23, 8)] = O

    # Ear left
    p[(8, 8)] = O
    p[(8, 9)] = O
    p[(7, 9)] = O
    p[(9, 9)] = ET

    # Eye detail row 9 - eyes!
    p[(9, 9)] = O
    p[(10, 9)] = Os
    p[(11, 9)] = O
    p[(12, 9)] = SK
    # Left eye
    p[(13, 9)] = O
    p[(14, 9)] = EG
    # space
    p[(15, 9)] = SK
    p[(16, 9)] = SK
    # Right eye
    p[(17, 9)] = O
    p[(18, 9)] = EG
    p[(19, 9)] = SK
    p[(20, 9)] = O
    p[(21, 9)] = HL
    p[(22, 9)] = HS
    p[(23, 9)] = O

    # Ear right
    p[(24, 8)] = O
    p[(24, 9)] = O
    p[(25, 9)] = O
    p[(23, 9)] = O

    # Under eye row 10
    p[(9, 10)] = O
    p[(10, 10)] = Os
    p[(11, 10)] = O
    p[(12, 10)] = SK
    p[(13, 10)] = O
    p[(14, 10)] = ED
    p[(15, 10)] = SK
    p[(16, 10)] = SK
    p[(17, 10)] = O
    p[(18, 10)] = ED
    p[(19, 10)] = SK
    p[(20, 10)] = O
    p[(21, 10)] = HM
    p[(22, 10)] = HD
    p[(23, 10)] = O

    # Eye highlight
    p[(14, 9)] = EG
    p[(18, 9)] = EG

    # Cheek / nose row 11
    p[(10, 11)] = O
    p[(11, 11)] = O
    p[(12, 11)] = SK
    p[(13, 11)] = SB  # blush
    p[(14, 11)] = SK
    p[(15, 11)] = SK
    p[(16, 11)] = Os  # nose dot
    p[(17, 11)] = SK
    p[(18, 11)] = SB  # blush
    p[(19, 11)] = SK
    p[(20, 11)] = O
    p[(21, 11)] = HD
    p[(22, 11)] = O

    # Mouth row 12
    p[(10, 12)] = O
    p[(11, 12)] = HL
    p[(12, 12)] = O
    p[(13, 12)] = SK
    p[(14, 12)] = SK
    p[(15, 12)] = MO  # mouth
    p[(16, 12)] = MO
    p[(17, 12)] = SK
    p[(18, 12)] = SK
    p[(19, 12)] = O
    p[(20, 12)] = HL
    p[(21, 12)] = O

    # Chin row 13
    p[(11, 13)] = O
    p[(12, 13)] = HL
    p[(13, 13)] = O
    for x in range(14, 18):
        p[(x, 13)] = SS
    p[(18, 13)] = O
    p[(19, 13)] = HL
    p[(20, 13)] = O

    # Under chin row 14
    p[(12, 14)] = O
    p[(13, 14)] = HM
    p[(14, 14)] = O
    p[(15, 14)] = O
    p[(16, 14)] = O
    p[(17, 14)] = O
    p[(18, 14)] = HM
    p[(19, 14)] = O

    # === NECK & SHOULDERS (rows 14-16) ===
    # Neck
    p[(15, 14)] = SK
    p[(16, 14)] = SK
    p[(15, 15)] = O
    p[(16, 15)] = O

    # === PURPLE CAPE & WHITE ROBE (rows 15-25) ===
    # Shoulder line row 15
    for x in range(10, 15):
        p[(x, 15)] = O
    for x in range(17, 23):
        p[(x, 15)] = O

    # Cape & robe row 16
    p[(9, 16)] = O
    for x in range(10, 15):
        p[(x, 16)] = RP
    p[(15, 16)] = RW
    p[(16, 16)] = RW
    for x in range(17, 23):
        p[(x, 16)] = RP
    p[(23, 16)] = O

    # Robe row 17
    p[(8, 17)] = O
    p[(9, 17)] = RP
    p[(10, 17)] = RD
    for x in range(11, 15):
        p[(x, 17)] = RP
    for x in range(15, 18):
        p[(x, 17)] = RW
    for x in range(18, 23):
        p[(x, 17)] = RP
    p[(22, 17)] = RD
    p[(23, 17)] = O

    # Robe row 18
    p[(8, 18)] = O
    p[(9, 18)] = RA
    p[(10, 18)] = RP
    p[(11, 18)] = RD
    for x in range(12, 14):
        p[(x, 18)] = RP
    for x in range(14, 19):
        p[(x, 18)] = RW
    for x in range(19, 22):
        p[(x, 18)] = RP
    p[(22, 18)] = RD
    p[(23, 18)] = O

    # Robe body rows 19-22
    for row in range(19, 23):
        p[(8, row)] = O
        p[(9, row)] = RA if row < 21 else RP
        for x in range(10, 13):
            p[(x, row)] = RP
        for x in range(13, 20):
            p[(x, row)] = RW if (row + x) % 5 != 0 else RL
        for x in range(20, 23):
            p[(x, row)] = RP if row < 21 else RD
        p[(23, row)] = O

    # Robe lower / skirt rows 23-27
    for row in range(23, 28):
        spread = (row - 23)  # skirt widens
        left = 8 - spread
        right = 23 + spread
        p[(left, row)] = O
        for x in range(left + 1, right + 1):
            if x < 12:
                p[(x, row)] = RP if row % 2 == 0 else RD
            elif x > 20:
                p[(x, row)] = RP if row % 2 == 0 else RD
            else:
                p[(x, row)] = RW if (row + x) % 4 != 0 else RL
        p[(right, row)] = O

    # Bottom hem row 28
    for x in range(4, 28):
        p[(x, 28)] = O

    # === HAIR flowing down sides (rows 13-26) ===
    # Left hair strand
    for row in range(13, 27):
        hx = 10 - (row - 13) // 3
        p[(hx, row)] = HL if row % 2 == 0 else HM
        p[(hx - 1, row)] = O
        if row > 18:
            p[(hx + 1, row)] = HD

    # Right hair strand
    for row in range(13, 27):
        hx = 21 + (row - 13) // 4
        p[(hx, row)] = HL if row % 2 == 0 else HM
        p[(hx + 1, row)] = O

    # === STAFF (right side) ===
    # Staff shaft
    for row in range(4, 28):
        p[(26, row)] = SW
        if row % 3 == 0:
            p[(26, row)] = SDk

    # Staff gem at top
    p[(25, 2)] = O
    p[(26, 2)] = O
    p[(27, 2)] = O
    p[(25, 3)] = O
    p[(26, 3)] = SG
    p[(27, 3)] = O
    p[(25, 1)] = O
    p[(26, 1)] = SGG
    p[(27, 1)] = O
    p[(26, 0)] = O

    return p


def get_eye_open_pixels():
    """Eye pixels in open state."""
    return {
        (13, 9): O, (14, 9): EG,
        (17, 9): O, (18, 9): EG,
        (13, 10): O, (14, 10): ED,
        (17, 10): O, (18, 10): ED,
    }


def get_eye_closed_pixels():
    """Eye pixels in closed/blink state."""
    return {
        (13, 9): SK, (14, 9): SK,
        (17, 9): SK, (18, 9): SK,
        (13, 10): O, (14, 10): O,
        (17, 10): O, (18, 10): O,
    }


def get_eye_highlight_pixels():
    """Extra highlight pixels on eyes."""
    return {
        (14, 9): EH,  # left eye highlight
        (18, 9): EH,  # right eye highlight
    }


def get_happy_mouth():
    """Happy expression mouth pixels."""
    return {
        (15, 12): MO,
        (16, 12): MO,
        (14, 12): MO,
        (17, 12): MO,
        (15, 13): SK,
        (16, 13): SK,
    }
