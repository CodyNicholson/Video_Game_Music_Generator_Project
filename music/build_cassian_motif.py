#!/usr/bin/env python3
"""Writes Cassian's original One Last Job motif in four versions to music/cassian_*.json.

The Sash Motif sits in E minor: an ascending fifth leap resolving home (E - B - A - G - F# - E).
- cassian_motif_sash: warm one-shot whistle-and-strings jingle for the sash knot & unsent letters.
- cassian_parley_tension: looping low strings + brass clockwork pendulum with danger layer for ParleyScreen.
- cassian_iron_harbor: 160 BPM dockhand-corsair beat-battle score for Acts I-II (exact 3.0 s grid).
- cassian_gilded_leash: 160 BPM darker Imperial brass-and-choir beat-battle score for Acts III-IV (exact 3.0 s grid).
"""

import json
from pathlib import Path

from build_beat_battle_scores import (BPM as BATTLE_BPM, PULSE_VOICES, cycle_drums, cycle_hits, cycle_riser,
                                      cycle_timp, cycle_war, sequences)
from build_dogfight_scores import (bars_of, danger_parts, drive_332, gallop, harp_sweep, held_bass, join, pad,
                                   runs, stabs_332, tremolo, voice)

HERE = Path(__file__).resolve().parent
KEY = "E minor"


def each(chords, part, *args):
    return join(part(bar, *args) for bar in bars_of(chords))


def sash_line(octave=5, style="warm"):
    """Cassian's original E-minor ascending-fifth Sash Motif: E - B - A - G - F# - E."""
    o = octave
    if style == "warm":
        return f"E{o}:1 B{o}:1 A{o}:1 G{o}:1 | G{o}:3/2 E{o}:1/2 C{o}:2"
    if style == "corsair":
        return f"E{o}:1! B{o}:1/2 A{o}:1/2 G{o}:1 E{o}:1 | F#{o}:1 A{o}:1 D{o+1}:1 A{o}:1"
    if style == "twisted":
        return f"E{o}:2! B{o-1}:2 | A{o-1}:2 F{o-1}:2"
    return f"E{o}:1! B{o}:1/2 A{o}:1/2 G{o}:1 F#{o}:1 | E{o}:2! r:2"


def pendulum_tick(bars, dense=False):
    pat = "rim:1/2 r:1/2 rim:1/2 r:1/2 rim:1/2 r:1/2 rim:1/2 r:1/2" if dense else "rim:1 r:1 rim:1 r:1"
    return join([pat] * bars)


def motif_sash():
    """Short warm one-shot jingle: whistle, harp, and strings for the sash knot & unsent letters."""
    chords_a = "Em | C | G | D"
    chords_b = "Em | C | B7 | Em"
    return {
        "title": "The Sash Knot",
        "bpm": 104,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "whistle": voice("whistle", 1.18, -0.06, reverb=0.38, echo=0.16),
            "harp": voice("harp", 0.92, 0.22, reverb=0.40),
            "celli": voice("orch_celli", 0.85, -0.18, reverb=0.35),
            "strings": voice("orch_strings", 0.78, 0.05, reverb=0.44),
        },
        "sections": {
            "knot": {
                "bars": 4,
                "chords": chords_a,
                "parts": {
                    "whistle": "@0.86 " + sash_line(5, "warm") + " | D5:1! G5:1 B5:1 A5:1 | F#5:2 D5:2",
                    "harp": "@0.68 " + each(chords_a, harp_sweep, 52),
                    "celli": "@0.72 " + each(chords_a, held_bass, 40),
                    "strings": "@0.58 " + each(chords_a, pad, 52),
                },
            },
            "letter": {
                "bars": 4,
                "chords": chords_b,
                "parts": {
                    "whistle": "@0.90 E5:1! B5:1 A5:1 G5:1 | G5:1 E5:1 C5:1 E5:1 | F#5:1! D#5:1 B4:2 | E5:4~",
                    "harp": "@0.66 " + each("Em | C | B7", harp_sweep, 52) + " | E4:1 G4:1 B4:2",
                    "celli": "@0.74 E2:4 | C2:4 | B1:4 | E2:4!",
                    "strings": "@0.64 " + each(chords_b, pad, 52),
                },
            },
        },
        "arrangement": ["knot", "letter"],
    }


def parley_tension():
    """Looping low strings and ticking brass pendulum under Cassian's Captain's Parley scenes."""
    intro_chords = "Em | Em | C | B7"
    ledger_chords = "Em | C | Am | B7 | Em | G | C | B7"
    ultimatum_chords = "Em | F | C | B7 | Am | Em | C | B7"

    def bed(chords, level=0.62, dense=False, use_drive=False):
        return {
            "celli": f"@{level:.2f} " + each(chords, drive_332 if use_drive else held_bass, 40),
            "basses": f"@{level:.2f} " + each(chords, held_bass, 28),
            "strings": f"@{level - 0.14:.2f} " + each(chords, pad, 52),
            "pendulum": f"@{level - 0.08:.2f} " + pendulum_tick(len(bars_of(chords)), dense=dense),
        }

    def timp_roots(chords, pat="hit"):
        bars = bars_of(chords)
        out = []
        for i, bar in enumerate(bars):
            note = held_bass(bar[:1], 40).split(":")[0]
            if pat == "hit":
                out.append(f"{note}:1! r:3" if i % 2 == 0 else "r:4")
            else:
                out.append(f"{note}:1! r:1 {note}:1/2 r:3/2" if i % 2 == 0 else f"r:2 {note}:1/2 r:3/2")
        return join(out)

    return {
        "title": "Parley at the Rail",
        "bpm": 112,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": {
            "horns": voice("orch_horns", 1.25, -0.10, reverb=0.34),
            "chime": voice("bell", 0.62, 0.24, reverb=0.40, echo=0.14),
            "celli": voice("orch_celli", 0.88, -0.18, reverb=0.30),
            "basses": voice("orch_basses", 0.84, 0.12, reverb=0.28),
            "strings": voice("orch_strings", 0.72, 0.0, reverb=0.34),
            "pendulum": voice("drums", 0.64, 0.14),
            "timp": voice("timpani", 0.66, -0.08, layer="danger"),
            "tremolo": voice("orch_tremolo", 1.15, -0.28, layer="danger"),
            "x_bones": voice("orch_trombones", 0.82, 0.28, layer="danger"),
        },
        "sections": {
            "stance": {
                "bars": 4,
                "chords": intro_chords,
                "parts": {
                    **bed(intro_chords, 0.56, dense=False, use_drive=False),
                    "chime": "@0.58 B5:1 r:3 | r:4 | G5:1 r:3 | F#5:1 r:3",
                    "horns": "@0.78 r:4 | E4:1! B4:1 A4:1 G4:1 | G4:2 E4:2 | F#4:2 D#4:2",
                },
            },
            "ledger": {
                "bars": 8,
                "chords": ledger_chords,
                "parts": {
                    **bed(ledger_chords, 0.66, dense=False, use_drive=True),
                    "chime": "@0.56 B5:1 r:3 | r:4 | E5:1 r:3 | r:4 | B5:1 r:3 | r:4 | C5:1 r:3 | F#5:1 r:3",
                    "horns": "@0.86 E4:3/2! B4:1/2 A4:1 G4:1 | G4:2 E4:2 | C4:1 E4:1 A4:1 G4:1 | F#4:2 D#4:2 "
                             "| B4:1! G4:1 E4:1 G4:1 | D4:1 G4:1 B4:1 A4:1 | G4:2 E4:1 C4:1 | B4:3/2! A4:1/2 F#4:2",
                    "timp": "@0.74 " + timp_roots(ledger_chords, "hit"),
                    "tremolo": "@0.56 " + each(ledger_chords, tremolo, 64),
                    "x_bones": "@0.70 " + each(ledger_chords, stabs_332, 48),
                },
            },
            "ultimatum": {
                "bars": 8,
                "chords": ultimatum_chords,
                "parts": {
                    **bed(ultimatum_chords, 0.74, dense=True, use_drive=True),
                    "chime": "@0.62 B5:1 r:1 B5:1/2 r:3/2 | C6:1 r:3 | G5:1 r:3 | F#5:1 r:3 "
                             "| A5:1 r:3 | G5:1 r:3 | C6:1 r:3 | B5:1! r:3",
                    "horns": "@0.92 E4:1! B4:1 G4:1 E4:1 | F4:3/2! A4:1/2 C5:1 A4:1 | G4:1! E4:1 C4:1 G4:1 | F#4:2! D#4:2 "
                             "| A4:1! E4:1 C4:1 E4:1 | G4:1 B4:1 E4:1 G4:1 | C4:1! E4:1 G4:1 C5:1 | D#4:1 F#4:1 B4:1! r:1",
                    "timp": "@0.86 " + timp_roots(ultimatum_chords, "drive"),
                    "tremolo": "@0.68 " + each(ultimatum_chords, tremolo, 67),
                    "x_bones": "@0.80 " + each(ultimatum_chords, stabs_332, 50),
                },
            },
        },
        "arrangement": ["stance", "ledger", "ultimatum"],
    }


def iron_harbor():
    """Acts I-II dockhand-corsair deck-battle theme. Strictly 160 BPM, 4/4, 2-bar (3.0 s) sequences."""
    intro_chords = "Em | D | C | B7"
    verse_chords = "Em | D | C | B7 | Am | Em | D | B7"
    chorus_chords = "Em | C | G | D | Am | Em | C | B7"

    def pulse(chords, style="march"):
        bars = len(bars_of(chords))
        sequences(bars)
        return {
            "perc": "@0.88 " + cycle_drums(bars, style),
            "war": "@0.76 " + cycle_war(bars),
            "riser": "@0.72 " + cycle_riser(bars),
            "timp": "@0.78 " + cycle_timp(chords),
            "hit": "@0.82 " + cycle_hits(chords, 52),
            "hit_brass": "@0.72 " + cycle_hits(chords, 64),
        }

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "celli": "@0.74 " + each(intro_chords, drive_332, 40),
            "basses": "@0.76 " + each(intro_chords, drive_332, 28),
            "whistle": "@0.86 " + sash_line(5, "corsair") + " | C5:1! E5:1 G5:1 E5:1 | F#5:2! B4:2",
            "violins": "@0.80 E5:2! G5:2 | F#5:2 A5:2 | G5:2 E5:2 | D#5:2 B4:2",
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "spiccato": "@0.74 " + each(verse_chords, gallop, 64),
            "celli": "@0.80 " + each(verse_chords, drive_332, 40),
            "basses": "@0.80 " + each(verse_chords, drive_332, 28),
            "strings": "@0.58 " + each(verse_chords, pad, 52),
            "horns": "@0.78 " + each(verse_chords, stabs_332, 50),
            "whistle": "@0.90 " + sash_line(5, "corsair")
                       + " | G5:1! E5:1/2 G5:1/2 C6:1 G5:1 | F#5:2! D#5:2"
                       + " | A5:1! E5:1/2 C5:1/2 E5:1 A5:1 | G5:1 B5:1 E5:2"
                       + " | F#5:1! A5:1 D6:1 F#5:1 | B5:1! F#5:1 D#5:1 B4:1",
            "violins": "@0.76 r:4 | r:4 | r:4 | r:4"
                       + " | C5:1! E5:1 A5:1 E5:1 | E5:1 G5:1 B5:2 | D5:1! F#5:1 A5:1 D5:1 | F#5:2! D#5:2",
            **danger_parts(verse_chords, 64),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "spiccato": "@0.80 " + each(chorus_chords, gallop, 66),
            "celli": "@0.84 " + each(chorus_chords, drive_332, 40),
            "basses": "@0.84 " + each(chorus_chords, drive_332, 28),
            "strings": "@0.66 " + each(chorus_chords, pad, 52),
            "horns": "@0.84 " + each(chorus_chords, stabs_332, 52),
            "whistle": "@0.96 E5:1! B5:1/2 A5:1/2 G5:1! B5:1 | C6:3/2! B5:1/2 G5:1 E5:1"
                       + " | G5:1! B5:1/2 D6:1/2 B5:1 G5:1 | A5:1 F#5:1/2 D5:1/2 A5:2"
                       + " | A5:1! C6:1/2 B5:1/2 A5:1 E5:1 | G5:1! B5:1/2 E6:1/2 B5:2"
                       + " | C6:1! G5:1/2 E5:1/2 G5:1 C6:1 | B5:1! F#5:1 D#5:1 F#5:1",
            "violins": "@0.88 E5:1! G5:1/2 B5:1/2 E6:2~ | E6:1/2 C6:1/2 G5:1 E5:1 C5:1"
                       + " | G5:1! B5:1 D6:1 B5:1 | F#5:2! D5:2"
                       + " | C6:1! A5:1 E5:1 C5:1 | B5:1! G5:1 E5:2"
                       + " | E5:1! G5:1 C6:1 G5:1 | F#5:1! D#5:1 B4:1 F#5:1",
            "trumpets": "@0.82 E4:1! G4:1 B4:1 E5:1 | C5:2 G4:2 | G4:1! B4:1 D5:1 B4:1 | A4:2! F#4:2"
                        + " | A4:1! C5:1 E5:1 C5:1 | B4:1! G4:1 E4:2 | C5:1! E5:1 G5:1 E5:1 | D#5:1! B4:1 F#4:1 B4:1",
            "winds": "@0.56 " + each(chorus_chords, runs, 64),
            **danger_parts(chorus_chords, 68),
        },
    }

    voices = {
        **PULSE_VOICES,
        "whistle": voice("whistle", 1.38, -0.06, reverb=0.22, echo=0.12),
        "violins": voice("orch_violins", 2.05, -0.18),
        "trumpets": voice("orch_trumpets", 1.38, 0.16),
        "horns": voice("orch_horns", 0.92, 0.24),
        "spiccato": voice("orch_spiccato", 1.15, 0.30),
        "celli": voice("orch_celli", 0.86, -0.22),
        "basses": voice("orch_basses", 0.82),
        "strings": voice("orch_strings", 0.84),
        "winds": voice("orch_winds", 0.60, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.2, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.78, 0.28, layer="danger"),
        "x_war": voice("drums", 0.78, 0.0, layer="danger"),
    }

    return {
        "title": "Iron Harbor",
        "bpm": BATTLE_BPM,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": voices,
        "sections": {"intro": intro, "verse": verse, "chorus": chorus},
        "arrangement": ["intro", "verse", "chorus"],
    }


def gilded_leash():
    """Acts III-IV Imperial minor brass-and-choir deck-battle theme. Strictly 160 BPM, 4/4, 2-bar (3.0 s) sequences."""
    intro_chords = "Em | F | C | B7"
    verse_chords = "Em | F | Em | B7 | C | Am | F | B7"
    chorus_chords = "Em | C | F | B7 | Am | Em | F | B7"

    def pulse(chords, style="march"):
        bars = len(bars_of(chords))
        sequences(bars)
        return {
            "perc": "@0.90 " + cycle_drums(bars, style),
            "war": "@0.78 " + cycle_war(bars),
            "riser": "@0.74 " + cycle_riser(bars),
            "timp": "@0.82 " + cycle_timp(chords),
            "hit": "@0.84 " + cycle_hits(chords, 52),
            "hit_brass": "@0.76 " + cycle_hits(chords, 64),
        }

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "celli": "@0.76 " + each(intro_chords, drive_332, 40),
            "basses": "@0.78 " + each(intro_chords, drive_332, 28),
            "choir": "@0.68 " + each(intro_chords, pad, 52),
            "trumpets": "@0.86 " + sash_line(5, "twisted") + " | G4:2! E4:2 | F#4:2! D#4:2",
            "bones": "@0.82 E3:2! B3:2 | F3:2 C4:2 | E3:2 G3:2 | D#3:2 B3:2",
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "spiccato": "@0.76 " + each(verse_chords, gallop, 64),
            "celli": "@0.82 " + each(verse_chords, drive_332, 40),
            "basses": "@0.82 " + each(verse_chords, drive_332, 28),
            "choir": "@0.66 " + each(verse_chords, pad, 52),
            "strings": "@0.60 " + each(verse_chords, pad, 52),
            "bones": "@0.80 " + each(verse_chords, stabs_332, 48),
            "trumpets": "@0.90 E5:1! B4:1/2 A4:1/2 G4:1 E4:1 | F4:1! A4:1/2 C5:1/2 A4:1 F4:1"
                        + " | G4:1 B4:1 E5:2 | D#5:2! B4:2"
                        + " | C5:1! G4:1/2 E4:1/2 G4:1 C5:1 | A4:1! C5:1/2 E5:1/2 C5:1 A4:1"
                        + " | A4:1! C5:1 F4:1 A4:1 | B4:1! F#4:1 D#4:1 F#4:1",
            "violins": "@0.82 E5:2! G5:2 | A5:2 F5:2 | G5:2 E5:2 | F#5:2 D#5:2"
                       + " | E5:2! C5:2 | C5:2 E5:2 | F5:2! C5:2 | D#5:2! B4:2",
            **danger_parts(verse_chords, 64),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "spiccato": "@0.82 " + each(chorus_chords, gallop, 66),
            "celli": "@0.86 " + each(chorus_chords, drive_332, 40),
            "basses": "@0.86 " + each(chorus_chords, drive_332, 28),
            "choir": "@0.76 " + each(chorus_chords, pad, 55),
            "strings": "@0.68 " + each(chorus_chords, pad, 52),
            "bones": "@0.86 " + each(chorus_chords, stabs_332, 50),
            "trumpets": "@0.94 E5:1! B4:1/2 A4:1/2 G4:1! B4:1 | C5:3/2! B4:1/2 G4:1 E4:1"
                        + " | F4:1! A4:1/2 C5:1/2 F5:1 C5:1 | D#5:2! B4:2"
                        + " | A4:1! C5:1/2 E5:1/2 C5:1 A4:1 | B4:1! G4:1/2 E4:1/2 G4:1 B4:1"
                        + " | A4:1! F4:1 C5:1 A4:1 | B4:1! F#4:1 D#4:1 F#4:1",
            "violins": "@0.94 E5:1! G5:1/2 B5:1/2 E6:2~ | E6:1/2 C6:1/2 G5:1 E5:1 C5:1"
                       + " | F5:1! A5:1/2 C6:1/2 F6:1 C6:1 | F#5:1! D#5:1/2 B4:1/2 F#5:2"
                       + " | E5:1! A5:1/2 C6:1/2 A5:1 E5:1 | G5:1! B5:1/2 E6:1/2 B5:2"
                       + " | F5:1! A5:1 C6:1 A5:1 | D#5:1! F#5:1 B5:1 F#5:1",
            "winds": "@0.58 " + each(chorus_chords, runs, 64),
            **danger_parts(chorus_chords, 68),
        },
    }

    voices = {
        **PULSE_VOICES,
        "trumpets": voice("orch_trumpets", 1.52, -0.10),
        "violins": voice("orch_violins", 2.25, 0.14),
        "bones": voice("orch_trombones", 0.84, 0.28),
        "choir": voice("orch_choir", 0.90, 0.0, reverb=0.40),
        "spiccato": voice("orch_spiccato", 1.15, 0.30),
        "celli": voice("orch_celli", 0.86, -0.22),
        "basses": voice("orch_basses", 0.84),
        "strings": voice("orch_strings", 0.84),
        "winds": voice("orch_winds", 0.60, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.2, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.80, 0.28, layer="danger"),
        "x_war": voice("drums", 0.78, 0.0, layer="danger"),
    }

    return {
        "title": "The Gilded Leash",
        "bpm": BATTLE_BPM,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": voices,
        "sections": {"intro": intro, "verse": verse, "chorus": chorus},
        "arrangement": ["intro", "verse", "chorus"],
    }


SONGS = {
    "cassian_motif_sash": motif_sash,
    "cassian_parley_tension": parley_tension,
    "cassian_iron_harbor": iron_harbor,
    "cassian_gilded_leash": gilded_leash,
}


def main():
    for slug, build in SONGS.items():
        path = HERE / f"{slug}.json"
        path.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
