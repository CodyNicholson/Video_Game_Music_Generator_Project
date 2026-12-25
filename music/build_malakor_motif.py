#!/usr/bin/env python3
"""Writes Malakor's original Open the Floor motif in four versions to music/malakor_*.json.

The motif sits in D minor with dark Phrygian bII color (Eb): a heavy descending 4-note iron toll
(D - Eb - C - A) anchored by low brass, timpani, and anvil-like metallic rim hits.
All four pieces are original compositions reusing the local synth voices and, for the Warden Varek
duel theme, the exact shared 160 BPM / 3-second beat-battle clock.
"""

import json
from pathlib import Path

from build_beat_battle_scores import (BPM as BATTLE_BPM, PULSE_VOICES, cycle_drums, cycle_hits, cycle_riser,
                                      cycle_timp, cycle_war, sequences)
from build_dogfight_scores import (bars_of, danger_parts, drive_332, gallop, held_bass, join, pad,
                                   runs, stabs_332, tremolo, voice)

HERE = Path(__file__).resolve().parent
KEY = "D minor"


def each(chords, part, *args):
    return join(part(bar, *args) for bar in bars_of(chords))


def toll_line(octave=4, style="slow"):
    """Malakor's original descending D-Phrygian 4-note iron toll: D - Eb - C - A."""
    o = octave
    if style == "slow":
        return f"D{o}:2! Eb{o}:2 | C{o}:2! A{o-1}:2"
    if style == "march":
        return f"D{o}:3/2! Eb{o}:1/2 C{o}:1! A{o-1}:1 | D{o}:1! F{o}:1/2 Eb{o}:1/2 D{o}:2"
    if style == "fierce":
        return f"D{o}:1! Eb{o}:1/2 D{o}:1/2 C{o}:1! A{o-1}:1 | Bb{o-1}:1/2 A{o-1}:1/2 C{o}:1 Eb{o}:1 D{o}:1"
    return f"D{o}:1! r:1 Eb{o}:1! r:1 | C{o}:1! r:1 A{o-1}:2~"


def anvil_pulse(bars):
    return join(["kick:1! r:1 rim:1/2 r:1/2 kick:1"] * bars)


def motif_chains():
    """Stark one-shot jingle: Tartarus bilge chains and the four-note iron toll."""
    chords_a = "Dm | Eb | C | Am"
    chords_b = "Dm | Bb | A | Dm"
    return {
        "title": "Cold Iron Chains",
        "bpm": 108,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "bones": voice("orch_trombones", 1.15, -0.1, reverb=0.42),
            "celli": voice("orch_celli", 0.9, 0.2, reverb=0.38),
            "basses": voice("orch_basses", 0.95, -0.15, reverb=0.35),
            "choir": voice("orch_choir", 0.72, 0.0, reverb=0.48),
            "anvil": voice("drums", 0.72, 0.12),
        },
        "sections": {
            "toll": {
                "bars": 4,
                "chords": chords_a,
                "parts": {
                    "bones": "@0.86 " + toll_line(4, "slow") + " | " + toll_line(4, "toll"),
                    "celli": "@0.72 " + each(chords_a, held_bass, 38),
                    "basses": "@0.76 D2:4 | Eb2:4 | C2:4 | A1:4",
                    "choir": "@0.55 " + each(chords_a, pad, 50),
                    "anvil": "@0.62 " + anvil_pulse(4),
                },
            },
            "lock": {
                "bars": 4,
                "chords": chords_b,
                "parts": {
                    "bones": "@0.90 D4:2! Eb4:2 | D4:2 Bb3:2 | A3:2 C#4:2 | D4:4~",
                    "celli": "@0.74 D3:4 | Bb2:4 | A2:4 | D3:4!",
                    "basses": "@0.78 D2:4 | Bb1:4 | A1:4 | D2:4!",
                    "choir": "@0.58 " + each(chords_b, pad, 50),
                    "anvil": "@0.58 " + anvil_pulse(3) + " | kick:1! r:3",
                },
            },
        },
        "arrangement": ["toll", "lock"],
    }


def verdict_sting():
    """Ominous one-shot verdict sting for WardenVerdictScreen."""
    chords = "Dm | Eb | A | Dm"
    return {
        "title": "The Floor Drops",
        "bpm": 88,
        "meter": "4/4",
        "key": KEY,
        "loop": False,
        "voices": {
            "bones": voice("orch_trombones", 1.25, 0.0, reverb=0.45),
            "trumpets": voice("orch_trumpets", 0.92, 0.22, reverb=0.4),
            "basses": voice("orch_basses", 1.0, -0.1, reverb=0.38),
            "choir": voice("orch_choir", 0.85, 0.0, reverb=0.52),
            "timp": voice("timpani", 0.95, 0.0, reverb=0.4),
        },
        "sections": {
            "drop": {
                "bars": 4,
                "chords": chords,
                "parts": {
                    "bones": "@0.95 D3:2! Eb3:2 | C3:2 A2:2 | A2:4! | D3:4~",
                    "trumpets": "@0.72 r:4 | Eb4:2 C4:2 | E4:2 C#4:2 | D4:4~",
                    "basses": "@0.86 D2:4! | Eb2:4 | A1:4! | D2:4~",
                    "choir": "@0.72 " + each(chords, pad, 50),
                    "timp": "@0.90 D2:1! r:3 | Eb2:1! r:3 | {A2:1/4}*16 | D2:1! r:3",
                },
            },
        },
        "arrangement": ["drop"],
    }


def march_bastion():
    """Heavy industrial sky-battle march for The Bastion with a danger layer."""
    intro_chords = "Dm | Eb | Dm | A"
    march_chords = "Dm | Eb | C | Dm | Bb | A | Gm | A"
    siege_chords = "Dm | Bb | Eb | A | Gm | Dm | Eb | A"

    def stomp(chords, level=0.72):
        return {
            "basses": f"@{level:.2f} " + each(chords, drive_332, 38),
            "celli": f"@{level:.2f} " + each(chords, drive_332, 50),
            "strings": f"@{level - 0.16:.2f} " + each(chords, pad, 50),
            "anvil": f"@{level - 0.06:.2f} " + anvil_pulse(len(bars_of(chords))),
        }

    return {
        "title": "Iron Bastion March",
        "bpm": 120,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": {
            "trumpets": voice("orch_trumpets", 1.35, -0.12, reverb=0.26),
            "bones": voice("orch_trombones", 1.1, 0.18, reverb=0.28),
            "winds": voice("orch_winds", 0.68, 0.25, reverb=0.22),
            "basses": voice("orch_basses", 0.85, -0.15),
            "celli": voice("orch_celli", 0.82, 0.15),
            "strings": voice("orch_strings", 0.7),
            "anvil": voice("drums", 0.78, 0.0),
            "timp": voice("timpani", 0.72, -0.08, layer="danger"),
            "tremolo": voice("orch_tremolo", 1.15, -0.28, layer="danger"),
            "x_bones": voice("orch_trombones", 0.82, 0.28, layer="danger"),
        },
        "sections": {
            "horn": {
                "bars": 4,
                "chords": intro_chords,
                "parts": {
                    **stomp(intro_chords, 0.66),
                    "bones": "@0.86 " + toll_line(4, "slow") + " | D4:2! A3:2 | E4:2 C#4:2",
                },
            },
            "march": {
                "bars": 8,
                "chords": march_chords,
                "parts": {
                    **stomp(march_chords, 0.74),
                    "trumpets": "@0.86 " + toll_line(4, "march") + " | " + toll_line(4, "toll") + " | Bb4:1! D5:1 C5:1 A4:1 | G4:1 Bb4:1 D5:1 Bb4:1 | A4:2! C#5:2 | C#5:2! A4:2",
                    "bones": "@0.78 " + each(march_chords, stabs_332, 48),
                    "winds": "@0.50 " + each(march_chords, runs, 62),
                    "timp": "@0.78 " + each(march_chords, lambda b: held_bass(b, 38).replace(":4", ":1! r:3")),
                    "tremolo": "@0.58 " + each(march_chords, tremolo, 64),
                    "x_bones": "@0.70 " + each(march_chords, stabs_332, 36),
                },
            },
            "siege": {
                "bars": 8,
                "chords": siege_chords,
                "parts": {
                    **stomp(siege_chords, 0.82),
                    "trumpets": "@0.94 " + toll_line(5, "fierce") + " | " + toll_line(5, "slow") + " | Eb5:1! G5:1 F5:1 Eb5:1 | D5:1 C5:1 Bb4:1 A4:1 | G4:1 Bb4:1 D5:1 F5:1 | E5:2! A5:2",
                    "bones": "@0.86 " + each(siege_chords, stabs_332, 48),
                    "winds": "@0.62 " + each(siege_chords, runs, 64),
                    "timp": "@0.88 " + each(siege_chords, lambda b: held_bass(b, 38).replace(":4", ":1! r:1 ") + "r:2"),
                    "tremolo": "@0.70 " + each(siege_chords, tremolo, 67),
                    "x_bones": "@0.80 " + each(siege_chords, stabs_332, 38),
                },
            },
        },
        "arrangement": ["horn", "march", "siege"],
    }


def duel_varek():
    """Malakor vs. Warden Varek deck-battle theme. Strictly 160 BPM, 4/4, 2-bar (3.0 s) sequences."""
    intro_chords = "Dm | Eb | C | A"
    verse_chords = "Dm | Eb | C | A | Bb | Dm | Eb | A"
    chorus_chords = "Dm | Bb | Eb | C | Gm | Dm | Eb | A"

    def pulse(chords, style="march"):
        bars = len(bars_of(chords))
        sequences(bars)
        return {
            "perc": "@0.90 " + cycle_drums(bars, style),
            "war": "@0.78 " + cycle_war(bars),
            "riser": "@0.74 " + cycle_riser(bars),
            "timp": "@0.80 " + cycle_timp(chords),
            "hit": "@0.84 " + cycle_hits(chords, 48),
            "hit_brass": "@0.74 " + cycle_hits(chords, 60),
        }

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "celli": "@0.74 " + each(intro_chords, drive_332, 38),
            "basses": "@0.76 " + each(intro_chords, drive_332, 26),
            "bones": "@0.82 " + toll_line(4, "march") + " | " + toll_line(4, "toll"),
            "violins": "@0.84 " + toll_line(5, "slow") + " | " + toll_line(5, "fierce"),
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "spiccato": "@0.74 " + each(verse_chords, gallop, 62),
            "celli": "@0.80 " + each(verse_chords, drive_332, 38),
            "basses": "@0.82 " + each(verse_chords, drive_332, 26),
            "strings": "@0.58 " + each(verse_chords, pad, 50),
            "bones": "@0.78 " + each(verse_chords, stabs_332, 48),
            "violins": "@0.90 " + toll_line(5, "fierce") + " | " + toll_line(5, "march")
                       + " | Bb4:1! D5:1 F5:1 D5:1 | A4:1 D5:1 F5:1 D5:1 | G4:1 Bb4:1 Eb5:1 G5:1 | E5:2! C#5:2",
            "trumpets": "@0.76 r:4 | r:4 | r:4 | r:4 | D4:1! F4:1 Bb4:1 D5:1 | D4:1 F4:1 A4:1 D5:1 | Eb4:1 G4:1 Bb4:1 Eb5:1 | E5:2! A4:2",
            **danger_parts(verse_chords, 62),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "spiccato": "@0.82 " + each(chorus_chords, gallop, 64),
            "celli": "@0.86 " + each(chorus_chords, drive_332, 38),
            "basses": "@0.86 " + each(chorus_chords, drive_332, 26),
            "strings": "@0.68 " + each(chorus_chords, pad, 50),
            "bones": "@0.86 " + each(chorus_chords, stabs_332, 50),
            "violins": "@0.96 D5:1! F5:1/2 A5:1/2 D6:2~ | D6:1/2 Bb5:1/2 F5:1 D5:1 Bb4:1 | Eb6:3/2! D6:1/2 Bb5:1 G5:1 | C6:1 G5:1/2 E5:1/2 C5:2 "
                       "| Bb5:1! G5:1/2 D5:1/2 G5:1 Bb5:1 | A5:1 F5:1/2 D5:1/2 A4:2 | G5:1! Eb5:1/2 Bb4:1/2 Eb5:1 G5:1 | A5:1! E5:1 C#5:1 E5:1",
            "trumpets": "@0.86 D4:1! F4:1/2 A4:1/2 D5:2 | Bb4:1 F4:1 D4:2 | Eb5:3/2! Bb4:1/2 G4:1 Eb4:1 | C5:2 G4:2 "
                        "| G4:1! Bb4:1 D5:1 G5:1 | F5:1 D5:1 A4:2 | Eb4:1 G4:1 Bb4:1 Eb5:1 | A4:1! C#5:1 E5:1 A5:1",
            "winds": "@0.56 " + each(chorus_chords, runs, 67),
            **danger_parts(chorus_chords, 66),
        },
    }

    voices = {
        **PULSE_VOICES,
        "violins": voice("orch_violins", 2.35, -0.14),
        "trumpets": voice("orch_trumpets", 1.48, 0.16),
        "bones": voice("orch_trombones", 0.80, 0.28),
        "spiccato": voice("orch_spiccato", 1.15, 0.3),
        "celli": voice("orch_celli", 0.86, -0.22),
        "basses": voice("orch_basses", 0.84),
        "strings": voice("orch_strings", 0.88),
        "winds": voice("orch_winds", 0.62, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.2, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.78, 0.28, layer="danger"),
        "x_war": voice("drums", 0.78, 0.0, layer="danger"),
    }

    return {
        "title": "Warden's Verdict",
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
    "malakor_motif_chains": motif_chains,
    "malakor_verdict_sting": verdict_sting,
    "malakor_march_bastion": march_bastion,
    "malakor_duel_varek": duel_varek,
}


def main():
    for slug, build in SONGS.items():
        path = HERE / f"{slug}.json"
        path.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
