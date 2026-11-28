#!/usr/bin/env python3
"""Writes the hangar / port hub scores to music/*.json. Single-layer seamless loops."""

import json
from pathlib import Path

from build_dogfight_scores import QUALITY, bars_of, join, name, pad, root, tones, voice

HERE = Path(__file__).resolve().parent
QUALITY.setdefault("maj7", (0, 4, 7, 11))


def walking_bass(bar, low=36):
    """Swung/straight walking quarter-note bass that lands on the chord's bass note at each change."""
    out = []
    if len(bar) == 1:
        r = root(bar[0], low)
        t = tones(bar[0], low)
        fifth = t[2] if len(t) > 2 else r + 7
        third = t[1] if len(t) > 1 else r + 4
        steps = [r, third, fifth, third]
        for i, p in enumerate(steps):
            out.append(f"{name(p)}:1{'!' if i == 0 else ''}")
    else:
        for chord in bar:
            r = root(chord, low)
            t = tones(chord, low)
            step = t[2] if len(t) > 2 else r + 7
            out += [f"{name(r)}:1!", f"{name(step)}:1"]
    return " ".join(out)


def half_bass(bar, low=36):
    """Warm half-note root/fifth bass."""
    out = []
    if len(bar) == 1:
        r = root(bar[0], low)
        t = tones(bar[0], low)
        fifth = t[2] if len(t) > 2 else r + 7
        out += [f"{name(r)}:2!", f"{name(fifth)}:2"]
    else:
        for chord in bar:
            out.append(f"{name(root(chord, low))}:2!")
    return " ".join(out)


def guitar_comp(bar, low=52):
    """Light swung jazz-folk guitar comping on 1, and-of-2, 3, 4."""
    out = []
    for chord in ([bar[0], bar[0]] if len(bar) == 1 else bar):
        t = tones(chord, low)[:3]
        voicing = "+".join(name(p) for p in t)
        out += [f"{voicing}:1/2.", "r:1/2", f"{voicing}:1/2.", "r:1/2"]
    return " ".join(out)


def harp_arpeggio(bar, low=52):
    """Flowing eighth-note broken-chord arpeggios."""
    out = []
    for chord in ([bar[0], bar[0]] if len(bar) == 1 else bar):
        t = tones(chord, low)[:3]
        seq = (t[0], t[1], t[2], t[1])
        out += [f"{name(p)}:1/2" for p in seq]
    return " ".join(out)


def guitar_pluck(bar, low=48):
    """Gentle Travis-style fingerpicking pattern."""
    out = []
    for chord in ([bar[0], bar[0]] if len(bar) == 1 else bar):
        r = root(chord, low)
        t = tones(chord, low + 5)[:3]
        seq = (r, t[0], t[1], t[2])
        out += [f"{name(p)}:1/2" for p in seq]
    return " ".join(out)


# ---- Hangar theme two: Brass and Blueprints. 114 BPM, 4/4 swung, D major workshop warmth. ----

def brass_and_blueprints():
    voices = {
        "clarinet": voice("clarinet", 1.0, -0.15, echo=0.12),
        "flute": voice("flute", 1.0, 0.25, echo=0.15),
        "accordion": voice("accordion", 0.65, -0.30),
        "guitar": voice("guitar", 0.45, 0.35),
        "pizz": voice("pizz", 0.62, 0.18),
        "harp": voice("harp", 0.72, -0.38),
        "strings": voice("strings", 0.48, 0.0),
        "upright": voice("upright", 1.0, 0.0),
        "perc": voice("drums", 0.55, 0.0),
    }

    dock_chords = "D | A/C# | Bm | G | D | G | Em7 A7 | D"
    bars = bars_of(dock_chords)
    dockside = {
        "bars": 8, "chords": dock_chords,
        "parts": {
            "clarinet": "@0.88 A4:1! D5:1/2 E5:1/2 F#5:3/2 A5:1/2 | G5:1 E5:1 C#5:2 | "
                        "D5:1! F#5:1/2 G5:1/2 A5:3/2 F#5:1/2 | G5:1 B5:1/2 A5:1/2 G5:2 | "
                        "F#5:1! A5:1/2 F#5:1/2 D5:1 E5:1/2 F#5:1/2 | G5:1 B5:1/2 A5:1/2 G5:1 E5:1 | "
                        "G5:1 E5:1/2 G5:1/2 A5:1 C#5:1 | D5:3~ r:1",
            "accordion": "@0.55 F#4+A4:2 r:2 | E4+A4:2 r:2 | D4+F#4:2 r:2 | D4+G4:2 r:2 | "
                         "F#4+A4:2 r:2 | D4+G4:2 r:2 | E4+G4:2 E4+G4:2 | F#4+A4:3 r:1",
            "guitar": "@0.68 " + join(guitar_comp(bar) for bar in bars),
            "pizz": "@0.65 " + join(f"r:1 {name(tones(bar[0], 62)[1])}:1/2. r:1/2 r:1 {name(tones(bar[-1], 62)[2])}:1/2. r:1/2" for bar in bars),
            "upright": "@0.86 " + join(walking_bass(bar, 36) for bar in bars),
            "perc": "@0.62 " + join(["kick:1 brush:1 rim:1/2 kick:1/2 brush:1"] * 7 + ["kick:1 brush:1 rim:1/2 rim:1/2 brush:1"]),
        },
    }

    blueprints_chords = "D | A/C# | Bm | G | D | G | Em7 A7 | D"
    bars = bars_of(blueprints_chords)
    blueprints = {
        "bars": 8, "chords": blueprints_chords,
        "parts": {
            "flute": "@0.9 A5:1! D6:1/2 E6:1/2 F#6:3/2 A6:1/2 | G6:1 E6:1 C#6:2 | "
                     "D6:1! F#6:1/2 G6:1/2 A6:3/2 F#6:1/2 | G6:1 B6:1/2 A6:1/2 G6:2 | "
                     "F#6:1! A6:1/2 F#6:1/2 D6:1 E6:1/2 F#6:1/2 | G6:1 B6:1/2 A6:1/2 G6:1 E6:1 | "
                     "G6:1 E6:1/2 G6:1/2 A6:1 C#6:1 | D6:3~ r:1",
            "clarinet": "@0.65 F#4:2 A4:2 | E4:2 A4:2 | D4:2 F#4:2 | D4:2 G4:2 | F#4:2 A4:2 | G4:2 B4:2 | G4:2 G4:2 | F#4:3 r:1",
            "harp": "@0.66 " + join(harp_arpeggio(bar, 55) for bar in bars),
            "strings": "@0.5 " + join(pad(bar) for bar in bars),
            "guitar": "@0.64 " + join(guitar_comp(bar) for bar in bars),
            "upright": "@0.86 " + join(walking_bass(bar, 36) for bar in bars),
            "perc": "@0.64 " + join(["kick:1 shaker:1/2 brush:1/2 rim:1/2 kick:1/2 shaker:1/2 brush:1/2"] * 7 + ["kick:1 brush:1 rim:1/2 rim:1/2 brush:1"]),
        },
    }

    rigging_chords = "Bm | F#m | G | D | Em | Bm | G | A7"
    bars = bars_of(rigging_chords)
    rigging = {
        "bars": 8, "key": "B minor", "chords": rigging_chords,
        "parts": {
            "accordion": "@0.84 B4:3/2! D5:1/2 F#5:2 | C#5:1 A4:1/2 C#5:1/2 F#4:2 | "
                         "G4:3/2! B4:1/2 D5:2 | A4:1 F#4:1/2 A4:1/2 D5:2 | "
                         "E5:3/2! G5:1/2 B5:1 G5:1 | F#5:1 D5:1/2 B4:1/2 F#4:2 | "
                         "G4:1 B4:1 D5:1 G5:1 | E5:2~ C#5:1 A4:1",
            "clarinet": "@0.7 r:2 D5:1 F#5:1 | A4:2 r:2 | r:2 B4:1 D5:1 | F#4:2 r:2 | "
                        "r:2 G4:1 B4:1 | B4:2 r:2 | B4:2 D5:2 | C#5:2 G5:2",
            "strings": "@0.52 " + join(pad(bar) for bar in bars),
            "pizz": "@0.64 " + join(f"r:1 {name(tones(bar[0], 62)[1])}:1 r:1 {name(tones(bar[0], 62)[2])}:1" for bar in bars),
            "guitar": "@0.6 " + join(guitar_comp(bar) for bar in bars),
            "upright": "@0.84 " + join(walking_bass(bar, 36) for bar in bars),
            "perc": "@0.58 " + join(["kick:1 brush:1 rim:1/2 kick:1/2 brush:1"] * 7 + ["kick:1 brush:1 rim:1/2 rim:1/2 shaker:1/2 brush:1/2"]),
        },
    }

    deck_chords = "G | A | F#m | Bm | Em7 | A7 | D G | A7"
    bars = bars_of(deck_chords)
    sunlit_deck = {
        "bars": 8, "chords": deck_chords,
        "parts": {
            "flute": "@0.9 B5:1! D6:1/2 B5:1/2 G5:2 | C#6:1! E6:1/2 C#6:1/2 A5:2 | "
                     "A5:1! C#6:1/2 A5:1/2 F#5:2 | D6:1! F#6:1/2 D6:1/2 B5:2 | "
                     "G5:1 B5:1 E6:3/2 D6:1/2 | C#6:1 A5:1/2 C#6:1/2 E6:2 | "
                     "F#6:1 D6:1 G6:1 D6:1 | E6:3~ A5:1",
            "clarinet": "@0.68 G4:2 B4:2 | A4:2 C#5:2 | F#4:2 A4:2 | B4:2 D5:2 | G4:2 B4:2 | G4:2 C#5:2 | A4:2 B4:2 | C#5:2 G4:2",
            "harp": "@0.68 " + join(harp_arpeggio(bar, 55) for bar in bars),
            "strings": "@0.54 " + join(pad(bar) for bar in bars),
            "guitar": "@0.64 " + join(guitar_comp(bar) for bar in bars),
            "upright": "@0.86 " + join(walking_bass(bar, 36) for bar in bars),
            "perc": "@0.64 " + join(["kick:1 shaker:1/2 brush:1/2 rim:1/2 kick:1/2 shaker:1/2 brush:1/2"] * 7 + ["kick:1 brush:1 rim:1/2 kick:1/2 brush:1/2 rim:1/2"]),
        },
    }

    return {
        "title": "Brass and Blueprints", "bpm": 114, "meter": "4/4", "key": "D major", "swing": 0.6,
        "loop": True, "loop_from": 0, "voices": voices,
        "sections": {
            "dockside": dockside,
            "blueprints": blueprints,
            "rigging": rigging,
            "sunlit_deck": sunlit_deck,
        },
        "arrangement": ["dockside", "blueprints", "rigging", "sunlit_deck"],
    }


# ---- Hangar theme three: Tradewinds at Dusk. 104 BPM, 4/4 straight, F major golden-hour calm. ----

def tradewinds_at_dusk():
    voices = {
        "flute": voice("flute", 1.05, 0.15, echo=0.18),
        "oboe": voice("oboe", 0.95, -0.18, echo=0.12),
        "horn": voice("horn", 0.78, -0.32),
        "harp": voice("harp", 0.80, 0.36),
        "guitar": voice("guitar", 0.45, -0.36),
        "strings": voice("strings", 0.58, 0.0),
        "bell": voice("bell", 0.46, 0.42),
        "upright": voice("upright", 0.95, 0.0),
        "perc": voice("drums", 0.45, 0.0),
    }

    balcony_chords = "F | C/E | Dm | Bb | F | Bb | Gm7 C7 | F"
    bars = bars_of(balcony_chords)
    balcony = {
        "bars": 8, "chords": balcony_chords,
        "parts": {
            "flute": "@0.86 C5:1! F5:1/2 G5:1/2 A5:2~ | G5:1 E5:1/2 G5:1/2 C5:2 | "
                     "D5:1! F5:1/2 A5:1/2 D6:2~ | Bb5:1 F5:1/2 D5:1/2 Bb4:2 | "
                     "C5:1! F5:1/2 A5:1/2 C6:2~ | D6:1 Bb5:1/2 G5:1/2 F5:2 | "
                     "G5:1 Bb5:1 A5:1 E5:1 | F5:3~ r:1",
            "harp": "@0.68 " + join(harp_arpeggio(bar, 53) for bar in bars),
            "guitar": "@0.62 " + join(guitar_pluck(bar, 48) for bar in bars),
            "upright": "@0.82 " + join(half_bass(bar, 36) for bar in bars),
            "perc": "@0.52 " + join(["kick:1 shaker:1/2 tamb:1/2 brush:1 shaker:1/2 tamb:1/2"] * 8),
        },
    }

    cloudsea_chords = "F | C/E | Dm | Bb | Gm7 | C7 | F Bb | C7"
    bars = bars_of(cloudsea_chords)
    cloudsea = {
        "bars": 8, "chords": cloudsea_chords,
        "parts": {
            "flute": "@0.9 C6:1! A5:1/2 C6:1/2 F6:2~ | E6:1 C6:1/2 G5:1/2 E5:2 | "
                     "F5:1! A5:1/2 D6:1/2 F6:2~ | D6:1 Bb5:1/2 F5:1/2 D5:2 | "
                     "G5:1! Bb5:1/2 D6:1/2 F6:2~ | E6:1 C6:1/2 G5:1/2 E5:2 | "
                     "F5:1 A5:1 Bb5:1 D6:1 | C6:3~ r:1",
            "horn": "@0.66 A3:2 C4:2 | G3:2 C4:2 | F3:2 A3:2 | F3:2 Bb3:2 | G3:2 Bb3:2 | G3:2 Bb3:2 | A3:2 Bb3:2 | G3:2 Bb3:2",
            "harp": "@0.64 " + join(harp_arpeggio(bar, 53) for bar in bars),
            "strings": "@0.52 " + join(pad(bar) for bar in bars),
            "bell": "@0.5 F6:2 r:2 | E6:2 r:2 | F6:2 r:2 | D6:2 r:2 | D6:2 r:2 | E6:2 r:2 | F6:2 r:2 | E6:2 r:2",
            "upright": "@0.82 " + join(half_bass(bar, 36) for bar in bars),
            "perc": "@0.55 " + join(["kick:1 shaker:1/2 tamb:1/2 brush:1 shaker:1/2 brush:1/2"] * 8),
        },
    }

    lantern_chords = "Dm | Bb | C | F | Gm | Dm | Bb | C7"
    bars = bars_of(lantern_chords)
    lantern_glow = {
        "bars": 8, "key": "D minor", "chords": lantern_chords,
        "parts": {
            "oboe": "@0.86 A4:3/2! F4:1/2 D4:2 | F4:1 Bb4:1/2 D5:1/2 Bb4:2 | "
                    "G4:3/2! E4:1/2 C4:2 | A4:1 C5:1/2 A4:1/2 F4:2 | "
                    "G4:3/2! Bb4:1/2 D5:2~ | A4:1 F4:1/2 E4:1/2 D4:2 | "
                    "D5:1 Bb4:1/2 F4:1/2 Bb4:2 | G4:2~ E4:1 C4:1",
            "horn": "@0.62 F3:2 A3:2 | F3:2 Bb3:2 | E3:2 G3:2 | F3:2 A3:2 | G3:2 Bb3:2 | F3:2 A3:2 | F3:2 D4:2 | E3:2 G3:2",
            "harp": "@0.62 " + join(harp_arpeggio(bar, 53) for bar in bars),
            "strings": "@0.54 " + join(pad(bar) for bar in bars),
            "guitar": "@0.58 " + join(guitar_pluck(bar, 48) for bar in bars),
            "upright": "@0.8 " + join(half_bass(bar, 36) for bar in bars),
            "perc": "@0.48 " + join(["shaker:1/2 tamb:1/2 brush:1 shaker:1/2 tamb:1/2 brush:1"] * 8),
        },
    }

    breeze_chords = "Bb | C | Am | Dm | Gm7 | C7 | F Bb | C7"
    bars = bars_of(breeze_chords)
    evening_breeze = {
        "bars": 8, "chords": breeze_chords,
        "parts": {
            "flute": "@0.88 D5:1! F5:1/2 Bb5:1/2 D6:2~ | C6:1 G5:1/2 E5:1/2 G5:2 | "
                     "E5:1! A5:1/2 C6:1/2 E6:2~ | D6:1 A5:1/2 F5:1/2 D5:2 | "
                     "G5:1 Bb5:1 D6:3/2 C6:1/2 | E6:1 C6:1/2 G5:1/2 E5:2 | "
                     "F5:1 A5:1 Bb5:1 D6:1 | C6:2~ G5:1 E5:1",
            "horn": "@0.64 F3:2 Bb3:2 | G3:2 C4:2 | E3:2 A3:2 | F3:2 D4:2 | G3:2 Bb3:2 | G3:2 Bb3:2 | A3:2 Bb3:2 | G3:2 Bb3:2",
            "oboe": "@0.62 Bb4:2 D5:2 | C5:2 E5:2 | C5:2 E5:2 | A4:2 D5:2 | Bb4:2 D5:2 | Bb4:2 E5:2 | A4:2 D5:2 | G4:2 Bb4:2",
            "harp": "@0.66 " + join(harp_arpeggio(bar, 53) for bar in bars),
            "strings": "@0.54 " + join(pad(bar) for bar in bars),
            "bell": "@0.48 F6:2 r:2 | E6:2 r:2 | E6:2 r:2 | F6:2 r:2 | D6:2 r:2 | E6:2 r:2 | F6:2 r:2 | E6:2 r:2",
            "upright": "@0.82 " + join(half_bass(bar, 36) for bar in bars),
            "perc": "@0.52 " + join(["kick:1 shaker:1/2 tamb:1/2 brush:1 shaker:1/2 tamb:1/2"] * 8),
        },
    }

    return {
        "title": "Tradewinds at Dusk", "bpm": 104, "meter": "4/4", "key": "F major", "swing": 0,
        "loop": True, "loop_from": 0, "voices": voices,
        "sections": {
            "balcony": balcony,
            "cloudsea": cloudsea,
            "lantern_glow": lantern_glow,
            "evening_breeze": evening_breeze,
        },
        "arrangement": ["balcony", "cloudsea", "lantern_glow", "evening_breeze"],
    }


SONGS = {
    "brass_and_blueprints": brass_and_blueprints,
    "tradewinds_at_dusk": tradewinds_at_dusk,
}


def main():
    for slug, build in SONGS.items():
        (HERE / f"{slug}.json").write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", slug)


if __name__ == "__main__":
    main()
