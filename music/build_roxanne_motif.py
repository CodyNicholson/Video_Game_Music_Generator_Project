#!/usr/bin/env python3
"""Writes Roxanne's original Full Burn motif in four versions to music/roxanne_*.json.

The motif sits in E minor with heroic G-major lift (E - B - F# - G - B - A - E),
evoking wind shear, brass racing horns, and twin turbines pushing past redline.
All four pieces are original compositions reusing the project's local synth voices and,
for roxanne_redline_duel, the exact shared 160 BPM / 3-second beat-battle clock.
"""

import json
from pathlib import Path

from build_beat_battle_scores import (BPM as BATTLE_BPM, PULSE_VOICES, cycle_drums, cycle_hits, cycle_riser,
                                      cycle_timp, cycle_war, sequences)
from build_dogfight_scores import (bars_of, danger_parts, drive_332, gallop, harp_sweep, held_bass, join, pad,
                                   runs, stabs_332, voice)

HERE = Path(__file__).resolve().parent
KEY = "E minor"


def each(chords, part, *args):
    return join(part(bar, *args) for bar in bars_of(chords))


def ring_motif(octave=5, style="soar"):
    """Roxanne's original two-bar Cloud-Ring motif in E minor."""
    o = octave
    if style == "soar":
        return f"E{o}:1! B{o-1}:1/2 F#{o}:1/2 G{o}:1 B{o}:1 | A{o}:3/2 G{o}:1/2 E{o}:2"
    if style == "burn":
        return f"E{o}:1/2! G{o}:1/2 B{o}:1! A{o}:1/2 G{o}:1/2 F#{o}:1 | G{o}:1/2 A{o}:1/2 B{o}:1! D{o+1}:1 E{o+1}:1"
    return f"E{o}:3/2 B{o-1}:1/2 G{o}:1 F#{o}:1 | E{o}:2 B{o-1}:2~"


def motif_ring_jingle():
    """Bright one-shot brass-and-harp fanfare for Roxanne's Cloud-Ring wins and reveals."""
    chords_a = "Em | G | C | B7"
    chords_b = "Em | D | C | Em"
    return {
        "title": "First Through the Ring",
        "bpm": 128,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "trumpets": voice("orch_trumpets", 1.55, 0.10, reverb=0.30),
            "violins": voice("orch_violins", 1.80, -0.14, reverb=0.28),
            "harp": voice("harp", 0.95, -0.25, reverb=0.35),
            "celli": voice("orch_celli", 0.85, -0.20, reverb=0.25),
            "perc": voice("drums", 0.72, 0.0),
        },
        "sections": {
            "flare": {
                "bars": 4,
                "chords": chords_a,
                "parts": {
                    "trumpets": "@0.90 " + ring_motif(5, "soar") + " | C5:1 E5:1 G5:1 F#5:1 | B5:2! F#5:2",
                    "violins": "@0.85 " + ring_motif(5, "soar") + " | E5:1 G5:1 B5:1 A5:1 | F#5:4~",
                    "harp": "@0.68 " + each(chords_a, harp_sweep, 52),
                    "celli": "@0.72 " + each(chords_a, held_bass, 40),
                    "perc": "@0.68 kick:1 r:1 snare:1 r:1 | kick:1 r:1 snare:1 kick:1 | kick:1 r:1 snare:1 r:1 | snare:1/2 snare:1/2 snare:1! crash:2",
                },
            },
            "crest": {
                "bars": 4,
                "chords": chords_b,
                "parts": {
                    "trumpets": "@0.96 " + ring_motif(5, "burn") + " | C5:1! D5:1 E5:1 G5:1 | E5:4~",
                    "violins": "@0.92 E5:1 G5:1 B5:2 | D5:1 F#5:1 A5:2 | G5:1 E5:1 C5:1 D5:1 | E5:4~",
                    "harp": "@0.72 " + each(chords_b, harp_sweep, 52),
                    "celli": "@0.78 E2:4 | D2:4 | C2:4 | E2:4!",
                    "perc": "@0.76 kick:1 snare:1 kick:1 snare:1 | kick:1 snare:1 kick:1 snare:1 | kick:1/2 kick:1/2 snare:1 kick:1 snare:1 | crash:1! r:3",
                },
            },
        },
        "arrangement": ["flare", "crest"],
    }


def full_burn_race():
    """High-octane looping sky-racing anthem (152 BPM) with an intense redline/combat danger stem."""
    intro_chords = "Em | Em | C | B7"
    lap_chords = "Em | D | C | B7 | Em | G | A | B7"
    sprint_chords = "Em | G | D | A | C | G | F# | B7"

    def race_drums(bars, heavy=False):
        bar = "kick:1/2 hat:1/2 snare:1/2 kick:1/2 kick:1/2 hat:1/2 snare:1/2 hat:1/2" if heavy else "kick:1 hat:1/2 snare:1/2 kick:1 snare:1"
        return join([bar] * bars)

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            "perc": "@0.82 " + race_drums(4, False),
            "spiccato": "@0.80 " + each(intro_chords, gallop, 64),
            "celli": "@0.78 " + each(intro_chords, drive_332, 40),
            "basses": "@0.78 " + each(intro_chords, drive_332, 28),
            "bones": "@0.74 " + each(intro_chords, stabs_332, 50),
            "trumpets": "@0.84 " + ring_motif(5, "soar") + " | C5:1! E5:1 G5:1 E5:1 | F#5:2! B4:2",
        },
    }

    lap = {
        "bars": 8,
        "chords": lap_chords,
        "parts": {
            "perc": "@0.88 " + race_drums(8, False),
            "spiccato": "@0.84 " + each(lap_chords, gallop, 64),
            "celli": "@0.82 " + each(lap_chords, drive_332, 40),
            "basses": "@0.82 " + each(lap_chords, drive_332, 28),
            "strings": "@0.62 " + each(lap_chords, pad, 52),
            "bones": "@0.78 " + each(lap_chords, stabs_332, 50),
            "violins": "@0.92 " + ring_motif(5, "soar") + " | C5:1 E5:1 G5:1 F#5:1 | B5:2! F#5:2"
                       + " | " + ring_motif(5, "burn") + " | A5:1 E5:1 C#5:1 E5:1 | B5:2! F#5:2",
            "trumpets": "@0.80 E4:2 B4:2 | D5:2 A4:2 | C5:2 G4:2 | F#4:2 B4:2"
                        + " | " + ring_motif(5, "soar") + " | A4:2 E5:2 | F#5:2! B4:2",
            "winds": "@0.58 " + each(lap_chords, runs, 68),
            **danger_parts(lap_chords, 64),
        },
    }

    sprint = {
        "bars": 8,
        "chords": sprint_chords,
        "parts": {
            "perc": "@0.94 " + race_drums(8, True),
            "spiccato": "@0.88 " + each(sprint_chords, gallop, 66),
            "celli": "@0.86 " + each(sprint_chords, drive_332, 40),
            "basses": "@0.86 " + each(sprint_chords, drive_332, 28),
            "strings": "@0.70 " + each(sprint_chords, pad, 52),
            "bones": "@0.86 " + each(sprint_chords, stabs_332, 52),
            "violins": "@0.96 " + ring_motif(5, "burn") + " | D6:1! A5:1/2 F#5:1/2 D5:2 | E5:1 A5:1 C#6:1 A5:1"
                       + " | G5:1! C6:1/2 E6:1/2 G5:2 | B5:1 D6:1 G5:2 | F#5:1! A#5:1 C#6:1 F#5:1 | B5:2! E6:2",
            "trumpets": "@0.90 E5:1! G5:1 B5:2 | G5:1 B5:1 D6:2 | F#5:1 A5:1 D5:2 | E5:2 A4:2"
                        + " | C5:1! E5:1 G5:2 | B4:1 D5:1 G5:2 | F#4:1 C#5:1 F#5:2 | B4:1! D#5:1 F#5:1 B5:1",
            "harp": "@0.54 " + each(sprint_chords, harp_sweep, 52),
            "winds": "@0.64 " + each(sprint_chords, runs, 70),
            **danger_parts(sprint_chords, 66),
        },
    }

    voices = {
        "perc": voice("drums", 0.92, 0.0),
        "violins": voice("orch_violins", 2.35, -0.14),
        "trumpets": voice("orch_trumpets", 1.50, 0.16),
        "bones": voice("orch_trombones", 0.78, 0.28),
        "spiccato": voice("orch_spiccato", 1.22, 0.30),
        "celli": voice("orch_celli", 0.88, -0.22),
        "basses": voice("orch_basses", 0.82),
        "strings": voice("orch_strings", 0.88),
        "harp": voice("harp", 0.72, -0.35),
        "winds": voice("orch_winds", 0.66, 0.36),
        "x_tremolo": voice("orch_tremolo", 1.25, -0.32, layer="danger"),
        "x_bones": voice("orch_trombones", 0.78, 0.28, layer="danger"),
        "x_war": voice("drums", 0.82, 0.0, layer="danger"),
    }

    return {
        "title": "Full Burn",
        "bpm": 152,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": voices,
        "sections": {"intro": intro, "lap": lap, "sprint": sprint},
        "arrangement": ["intro", "lap", "sprint"],
    }


def redline_duel():
    """Roxanne deck-battle theme (Garrow & Mirage duel). Strictly 160 BPM, 4/4, 2-bar (3.0 s) beat grid."""
    intro_chords = "Em | C | Am | B7"
    verse_chords = "Em | D | C | B7 | Am | Em | C | B7"
    chorus_chords = "Em | G | D | C | Am | Em | F# | B7"

    def pulse(chords, style="march"):
        bars = len(bars_of(chords))
        sequences(bars)
        return {
            "perc": "@0.88 " + cycle_drums(bars, style),
            "war": "@0.76 " + cycle_war(bars),
            "riser": "@0.72 " + cycle_riser(bars),
            "timp": "@0.76 " + cycle_timp(chords),
            "hit": "@0.82 " + cycle_hits(chords, 50),
            "hit_brass": "@0.74 " + cycle_hits(chords, 62),
        }

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "celli": "@0.76 " + each(intro_chords, drive_332, 40),
            "basses": "@0.76 " + each(intro_chords, drive_332, 28),
            "violins": "@0.88 " + ring_motif(5, "burn") + " | " + ring_motif(5, "soar"),
            "bones": "@0.76 " + each(intro_chords, stabs_332, 50),
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "spiccato": "@0.76 " + each(verse_chords, gallop, 64),
            "celli": "@0.80 " + each(verse_chords, drive_332, 40),
            "basses": "@0.80 " + each(verse_chords, drive_332, 28),
            "strings": "@0.60 " + each(verse_chords, pad, 52),
            "bones": "@0.78 " + each(verse_chords, stabs_332, 50),
            "violins": "@0.92 " + ring_motif(5, "burn") + " | " + ring_motif(5, "soar")
                       + " | A5:1! G5:1/2 F#5:1/2 E5:1 C5:1 | E5:1 B4:1 E5:2 | C5:1 E5:1 G5:1 C6:1 | B5:2! F#5:2",
            "trumpets": "@0.74 r:4 | r:4 | r:4 | r:4 | A4:1! C5:1 E5:1 A5:1 | G5:1 F#5:1 E5:2 | G4:1 C5:1 E5:1 G5:1 | F#5:2! D#5:2",
            **danger_parts(verse_chords, 64),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "spiccato": "@0.82 " + each(chorus_chords, gallop, 66),
            "celli": "@0.84 " + each(chorus_chords, drive_332, 40),
            "basses": "@0.84 " + each(chorus_chords, drive_332, 28),
            "strings": "@0.68 " + each(chorus_chords, pad, 52),
            "bones": "@0.84 " + each(chorus_chords, stabs_332, 52),
            "violins": "@0.96 " + ring_motif(5, "burn") + " | D6:1! B5:1/2 A5:1/2 F#5:2 | G5:1! E5:1 C5:1 G5:1"
                       + " | A5:1! G5:1/2 F#5:1/2 E5:1 C5:1 | B5:1 G5:1/2 E5:1/2 B4:2 | F#5:1 A#5:1 C#6:1 F#5:1 | B5:1! F#5:1 D#5:1 B5:1",
            "trumpets": "@0.84 E4:1! G4:1/2 B4:1/2 E5:2 | G4:1 B4:1 D5:2 | F#5:3/2! D5:1/2 A4:1 D5:1 | E5:2 C5:2"
                        + " | A4:1! C5:1 E5:1 A5:1 | G5:1 E5:1 B4:2 | F#4:1 A#4:1 C#5:1 F#5:1 | B4:1! D#5:1 F#5:1 B5:1",
            "harp": "@0.52 " + each(chorus_chords, harp_sweep, 52),
            "winds": "@0.56 " + each(chorus_chords, runs, 70),
            **danger_parts(chorus_chords, 66),
        },
    }

    voices = {
        **PULSE_VOICES,
        "violins": voice("orch_violins", 2.4, -0.14),
        "trumpets": voice("orch_trumpets", 1.48, 0.16),
        "bones": voice("orch_trombones", 0.76, 0.28),
        "spiccato": voice("orch_spiccato", 1.18, 0.30),
        "celli": voice("orch_celli", 0.86, -0.22),
        "basses": voice("orch_basses", 0.80),
        "strings": voice("orch_strings", 0.90),
        "harp": voice("harp", 0.72, -0.36),
        "winds": voice("orch_winds", 0.62, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.22, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.76, 0.28, layer="danger"),
        "x_war": voice("drums", 0.80, 0.0, layer="danger"),
    }

    return {
        "title": "Redline Lance",
        "bpm": BATTLE_BPM,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": voices,
        "sections": {"intro": intro, "verse": verse, "chorus": chorus},
        "arrangement": ["intro", "verse", "chorus"],
    }


def broken_pair():
    """Tense, bittersweet Act III underscore for the Tartarus corridor, Mirage fracture, and midnight reunion."""
    intro_chords = "Em | C | Am | B7"
    drift_chords = "Em | G | C | B7 | Am | Em | F# | B7"
    return {
        "title": "The Broken Pair",
        "bpm": 108,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": {
            "violins": voice("orch_violins", 1.75, -0.18, reverb=0.35),
            "trumpets": voice("orch_trumpets", 1.05, 0.20, reverb=0.38),
            "celli": voice("orch_celli", 0.95, -0.22, reverb=0.30),
            "basses": voice("orch_basses", 0.80, 0.0, reverb=0.28),
            "strings": voice("orch_strings", 0.92, 0.0, reverb=0.38),
            "harp": voice("harp", 0.75, -0.30, reverb=0.35),
            "perc": voice("drums", 0.55, 0.0),
            "x_tremolo": voice("orch_tremolo", 1.10, -0.30, layer="danger"),
            "x_bones": voice("orch_trombones", 0.70, 0.24, layer="danger"),
            "x_war": voice("drums", 0.72, 0.0, layer="danger"),
        },
        "sections": {
            "intro": {
                "bars": 4,
                "chords": intro_chords,
                "parts": {
                    "strings": "@0.62 " + each(intro_chords, pad, 52),
                    "celli": "@0.72 " + each(intro_chords, held_bass, 40),
                    "basses": "@0.66 " + each(intro_chords, held_bass, 28),
                    "harp": "@0.65 " + each(intro_chords, harp_sweep, 52),
                    "trumpets": "@0.68 " + ring_motif(4, "hush") + " | A4:2 G4:2 | F#4:4~",
                },
            },
            "drift": {
                "bars": 8,
                "chords": drift_chords,
                "parts": {
                    "strings": "@0.70 " + each(drift_chords, pad, 52),
                    "celli": "@0.78 " + each(drift_chords, held_bass, 40),
                    "basses": "@0.72 " + each(drift_chords, held_bass, 28),
                    "harp": "@0.68 " + each(drift_chords, harp_sweep, 52),
                    "violins": "@0.82 " + ring_motif(5, "hush") + " | C5:2 B4:2 | F#4:2 B4:2"
                               + " | A4:1 C5:1 E5:2 | G5:3/2 F#5:1/2 E5:2 | F#5:2 C#5:2 | B4:4~",
                    "trumpets": "@0.66 r:4 | r:4 | r:4 | r:4 | " + ring_motif(4, "hush") + " | C#5:2 F#4:2 | B4:4~",
                    "perc": "@0.50 " + join(["kick:1 r:1 rim:1 r:1"] * 8),
                    **danger_parts(drift_chords, 60),
                },
            },
        },
        "arrangement": ["intro", "drift"],
    }


SONGS = {
    "roxanne_motif_ring": motif_ring_jingle,
    "roxanne_full_burn": full_burn_race,
    "roxanne_redline_duel": redline_duel,
    "roxanne_broken_pair": broken_pair,
}


def main():
    for slug, build in SONGS.items():
        path = HERE / f"{slug}.json"
        path.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
