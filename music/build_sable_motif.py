#!/usr/bin/env python3
"""Writes Sable's original Twelve Silvers motif in four versions to music/sable_*.json.

The motif sits in D minor and opens on a quiet knife-drop contour (D - A - F - E - C# - D),
paired with a crisp pocket-watch tick representing twelve silvers counted in two rows of six.
All four pieces are original compositions reusing the project's local synth voices and, for
the Veren duel theme, the exact shared 160 BPM / 3-second beat-battle clock.
"""

import json
from pathlib import Path

from build_beat_battle_scores import (BPM as BATTLE_BPM, PULSE_VOICES, cycle_drums, cycle_hits, cycle_riser,
                                      cycle_timp, cycle_war, sequences)
from build_dogfight_scores import (bars_of, danger_parts, drive_332, gallop, harp_sweep, held_bass, join, pad,
                                   runs, stabs_332, tremolo, voice)

HERE = Path(__file__).resolve().parent
KEY = "D minor"


def each(chords, part, *args):
    return join(part(bar, *args) for bar in bars_of(chords))


def motif_line(octave=5, style="sparse"):
    """Sable's original two-bar cellar motif in D minor."""
    o = octave
    if style == "sparse":
        return f"D{o}:1 A{o-1}:1 F{o}:3/2 E{o}:1/2 | C#{o}:2 D{o}:2"
    if style == "sharp":
        return f"D{o}:1! A{o-1}:1/2 F{o}:1/2 E{o}:1! C#{o}:1 | D{o}:1/2 F{o}:1/2 A{o}:1 G{o}:1 E{o}:1"
    return f"D{o}:3/2! A{o-1}:1/2 F{o}:1 E{o}:1 | C#{o}:3/2! D{o}:5/2~"


def watch_tick(bars):
    return join(["rim:1/2 r:1/2 rim:1/2 r:1/2 rim:1/2 r:1/2 rim:1/2 r:1/2"] * bars)


def cellar_jingle():
    """Quiet one-shot jingle: the second envelope and the twelve-silver count."""
    pluck = {"osc": "tri", "level": 0.55, "attack": 0.002, "decay": 0.9, "release": 0.4, "cutoff": 4200, "dark_cutoff": 1400, "dark_time": 0.25}
    intro_chords = "Dm | Bb | Gm | A7"
    outro_chords = "Dm | Gm | A7 | Dm"
    return {
        "title": "Twelve Silvers (Cellar Motif)",
        "bpm": 112,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "knife": voice("harp", 1.15, 0.08, reverb=0.35, echo=0.18, layer="motif", params=pluck),
            "cello": voice("orch_celli", 0.72, -0.2, reverb=0.3, layer="cellar"),
            "strings": voice("orch_strings", 0.65, 0.0, reverb=0.35, layer="cellar"),
            "tick": voice("drums", 0.55, 0.25, layer="cellar"),
        },
        "sections": {
            "count": {
                "bars": 4,
                "chords": intro_chords,
                "parts": {
                    "knife": "@0.85 " + motif_line(5, "sparse") + " | " + motif_line(5, "hold"),
                    "cello": "@0.62 " + each(intro_chords, held_bass, 38),
                    "strings": "@0.48 " + each(intro_chords, pad, 50),
                    "tick": "@0.45 " + watch_tick(4),
                },
            },
            "seal": {
                "bars": 4,
                "chords": outro_chords,
                "parts": {
                    "knife": "@0.92 D5:1! A4:1/2 F5:1/2 G5:1 F5:1 | E5:1 D5:1 A4:2 | C#5:1 E5:1 G5:1 E5:1 | D5:4~",
                    "cello": "@0.65 D2:4 | G2:4 | A2:4 | D2:4!",
                    "strings": "@0.55 " + each(outro_chords, pad, 50),
                    "tick": "@0.42 " + watch_tick(3) + " | rim:1! r:3",
                },
            },
        },
        "arrangement": ["count", "seal"],
    }


def stealth_loop():
    """Tense night-infiltration loop with a danger stem when spotted by searchlights."""
    intro_chords = "Dm | Dm | Bb | A7"
    prowl_chords = "Dm | C | Bb | A7 | Gm | F | E | A7"
    tight_chords = "Dm | Bb | Gm | A7 | Dm | C | Bb | A7"

    def prowl_bed(chords, level=0.6):
        return {
            "spiccato": f"@{level:.2f} " + each(chords, gallop, 50),
            "basses": f"@{level:.2f} " + each(chords, held_bass, 38),
            "strings": f"@{level - 0.14:.2f} " + each(chords, pad, 50),
            "tick": f"@{level - 0.1:.2f} " + watch_tick(len(bars_of(chords))),
        }

    def timp_roots(chords, pat="hit"):
        bars = bars_of(chords)
        out = []
        for i, bar in enumerate(bars):
            note = held_bass(bar[:1], 38).split(":")[0]
            if pat == "hit":
                out.append(f"{note}:1! r:3" if i % 2 == 0 else "r:4")
            else:
                out.append(f"{note}:1! r:1 {note}:1/2 r:3/2" if i % 2 == 0 else f"r:2 {note}:1/2 r:3/2")
        return join(out)

    return {
        "title": "Under the Searchlights",
        "bpm": 124,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": {
            "lead": voice("harp", 1.15, -0.08, reverb=0.28, echo=0.18),
            "winds": voice("orch_winds", 0.72, 0.25, reverb=0.22),
            "spiccato": voice("orch_spiccato", 0.85, 0.2),
            "basses": voice("orch_basses", 0.78, -0.1),
            "strings": voice("orch_strings", 0.68, 0.0),
            "tick": voice("drums", 0.62, 0.12),
            "timp": voice("timpani", 0.58, -0.1, layer="danger"),
            "tremolo": voice("orch_tremolo", 1.15, -0.25, layer="danger"),
            "bones": voice("orch_trombones", 0.78, 0.28, layer="danger"),
        },
        "sections": {
            "approach": {
                "bars": 4,
                "chords": intro_chords,
                "parts": {
                    **prowl_bed(intro_chords, 0.5),
                    "lead": "@0.72 r:4 | " + motif_line(5, "sparse") + " | r:4",
                },
            },
            "prowl": {
                "bars": 8,
                "chords": prowl_chords,
                "parts": {
                    **prowl_bed(prowl_chords, 0.62),
                    "lead": "@0.86 " + motif_line(5, "sparse").replace("C#5:2", "C5:2") + " | " + motif_line(5, "sharp") + " | G5:1! A5:1/2 Bb5:1/2 A5:1 G5:1 | F5:2 E5:2 | C#5:2 E5:2 | A5:2~ r:2",
                    "winds": "@0.52 r:4 | r:4 | r:4 | r:4 | " + each("Gm | F | E | A7", runs, 62),
                    "timp": "@0.72 " + timp_roots(prowl_chords, "hit"),
                    "tremolo": "@0.55 " + each(prowl_chords, tremolo, 64),
                    "bones": "@0.68 " + each(prowl_chords, stabs_332, 48),
                },
            },
            "sweep": {
                "bars": 8,
                "chords": tight_chords,
                "parts": {
                    **prowl_bed(tight_chords, 0.7),
                    "lead": "@0.92 " + motif_line(5, "sharp") + " | " + motif_line(5, "hold") + " | F5:1! A5:1/2 G5:1/2 F5:1 E5:1 | D5:1 C5:1 Bb4:2 | Bb4:1 D5:1 F5:1 Bb5:1 | A4:2! r:2",
                    "winds": "@0.62 " + each(tight_chords, runs, 64),
                    "timp": "@0.84 " + timp_roots(tight_chords, "drive"),
                    "tremolo": "@0.66 " + each(tight_chords, tremolo, 67),
                    "bones": "@0.78 " + each(tight_chords, stabs_332, 50),
                },
            },
        },
        "arrangement": ["approach", "prowl", "sweep"],
    }


def silk_burn():
    """Stark one-shot cue for Burn #1 (Lark) and Burn #2 (Sable's guild seal)."""
    chords_a = "Dm | Bb | Gm | A7"
    chords_b = "Dm | Gm | A7 | Dm"
    return {
        "title": "Burning Silk",
        "bpm": 92,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "strings": voice("orch_strings", 1.15, 0.0, reverb=0.45),
            "tremolo": voice("orch_tremolo", 1.05, -0.25, reverb=0.45),
            "celli": voice("orch_celli", 0.95, 0.18, reverb=0.4),
            "basses": voice("orch_basses", 0.85, -0.1, reverb=0.4),
            "choir": voice("orch_choir", 0.85, 0.0, reverb=0.5),
            "harp": voice("harp", 0.92, 0.12, reverb=0.45),
            "timp": voice("timpani", 0.68, 0.0, reverb=0.35),
        },
        "sections": {
            "smoke": {
                "bars": 4,
                "chords": chords_a,
                "parts": {
                    "strings": "@0.62 " + each(chords_a, pad, 50),
                    "tremolo": "@0.58 A5:4 | Bb5:4 | G5:4 | A5:4",
                    "celli": "@0.78 D3:4 | Bb2:4 | G2:4 | A2:4",
                    "basses": "@0.72 " + each(chords_a, held_bass, 38),
                    "harp": "@0.72 " + motif_line(5, "sparse") + " | r:4 | r:4",
                    "timp": "@0.55 D2:1! r:3 | r:4 | G2:1! r:3 | r:4",
                },
            },
            "ash": {
                "bars": 4,
                "chords": chords_b,
                "parts": {
                    "strings": "@0.72 " + each(chords_b, pad, 50),
                    "tremolo": "@0.66 A5:4 | Bb5:4 | C#6:4 | D5:4",
                    "choir": "@0.62 " + each(chords_b, pad, 55),
                    "celli": "@0.82 D3:2! F3:2 | G3:2 Bb3:2 | A3:4! | D3:4~",
                    "basses": "@0.78 D2:4 | G2:4 | A2:4 | D2:4!",
                    "harp": "@0.76 " + motif_line(5, "hold") + " | A4:1 C#5:1 E5:2 | D5:4~",
                    "timp": "@0.68 D2:1! r:3 | r:4 | {A2:1/4}*16 | D2:1! r:3",
                },
            },
        },
        "arrangement": ["smoke", "ash"],
    }


def duel_veren():
    """Master Veren mirror-duel theme. Strictly 160 BPM, 4/4, 2-bar (3.0 s) beat sequences."""
    intro_chords = "Dm | Bb | Gm | A7"
    verse_chords = "Dm | C | Bb | A7 | Gm | Dm | Bb | A7"
    chorus_chords = "Dm | Bb | C | F | Gm | Dm | E | A7"

    def pulse(chords, style="march"):
        bars = len(bars_of(chords))
        sequences(bars)
        return {
            "perc": "@0.88 " + cycle_drums(bars, style),
            "war": "@0.74 " + cycle_war(bars),
            "riser": "@0.72 " + cycle_riser(bars),
            "timp": "@0.76 " + cycle_timp(chords),
            "hit": "@0.82 " + cycle_hits(chords, 48),
            "hit_brass": "@0.72 " + cycle_hits(chords, 60),
        }

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "celli": "@0.72 " + each(intro_chords, drive_332, 38),
            "basses": "@0.72 " + each(intro_chords, drive_332, 26),
            "violins": "@0.86 " + motif_line(5, "sharp") + " | " + motif_line(5, "hold"),
            "bones": "@0.74 " + each(intro_chords, stabs_332, 48),
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "spiccato": "@0.72 " + each(verse_chords, gallop, 62),
            "celli": "@0.78 " + each(verse_chords, drive_332, 38),
            "basses": "@0.78 " + each(verse_chords, drive_332, 26),
            "strings": "@0.58 " + each(verse_chords, pad, 50),
            "bones": "@0.76 " + each(verse_chords, stabs_332, 48),
            "violins": "@0.90 " + motif_line(5, "sharp") + " | " + motif_line(5, "sharp")
                       + " | Bb5:1! A5:1/2 G5:1/2 F5:1 D5:1 | F5:1 E5:1 D5:2 | Bb4:1 D5:1 F5:1 Bb5:1 | A5:2! E5:2",
            "trumpets": "@0.72 r:4 | r:4 | r:4 | r:4 | G4:1! Bb4:1 D5:1 G5:1 | F5:1 E5:1 D5:2 | F4:1 Bb4:1 D5:1 F5:1 | E5:2! C#5:2",
            **danger_parts(verse_chords, 62),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "spiccato": "@0.80 " + each(chorus_chords, gallop, 64),
            "celli": "@0.84 " + each(chorus_chords, drive_332, 38),
            "basses": "@0.84 " + each(chorus_chords, drive_332, 26),
            "strings": "@0.68 " + each(chorus_chords, pad, 50),
            "bones": "@0.84 " + each(chorus_chords, stabs_332, 50),
            "violins": "@0.96 D5:1! F5:1/2 A5:1/2 D6:2~ | D6:1/2 C6:1/2 Bb5:1 F5:1 D5:1 | E6:3/2! D6:1/2 C6:1 G5:1 | A5:1 C6:1/2 F6:1/2 A5:2~ "
                       "| Bb5:1! A5:1/2 G5:1/2 D5:1 G5:1 | A5:1 F5:1/2 D5:1/2 A4:2 | B4:1 E5:1/2 G#5:1/2 B5:1 E6:1 | C#6:1! A5:1 E5:1 A5:1",
            "trumpets": "@0.84 D4:1! F4:1/2 A4:1/2 D5:2 | Bb4:1 F4:1 D4:2 | C5:3/2! G4:1/2 E4:1 C5:1 | F5:2 C5:2 "
                        "| G4:1! Bb4:1 D5:1 G5:1 | F5:1 D5:1 A4:2 | E4:1 G#4:1 B4:1 E5:1 | A4:1! C#5:1 E5:1 A5:1",
            "harp": "@0.52 " + each(chorus_chords, harp_sweep, 50),
            "winds": "@0.55 " + each(chorus_chords, runs, 69),
            **danger_parts(chorus_chords, 66),
        },
    }

    voices = {
        **PULSE_VOICES,
        "violins": voice("orch_violins", 2.4, -0.14),
        "trumpets": voice("orch_trumpets", 1.45, 0.16),
        "bones": voice("orch_trombones", 0.74, 0.28),
        "spiccato": voice("orch_spiccato", 1.15, 0.3),
        "celli": voice("orch_celli", 0.85, -0.22),
        "basses": voice("orch_basses", 0.8),
        "strings": voice("orch_strings", 0.9),
        "harp": voice("harp", 0.72, -0.36),
        "winds": voice("orch_winds", 0.62, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.2, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.74, 0.28, layer="danger"),
        "x_war": voice("drums", 0.78, 0.0, layer="danger"),
    }

    return {
        "title": "Tailor's Shears",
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
    "sable_motif_cellar": cellar_jingle,
    "sable_stealth_loop": stealth_loop,
    "sable_silk_burn": silk_burn,
    "sable_duel_veren": duel_veren,
}


def main():
    for slug, build in SONGS.items():
        path = HERE / f"{slug}.json"
        path.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
