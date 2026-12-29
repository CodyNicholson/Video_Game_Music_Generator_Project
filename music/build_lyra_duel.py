#!/usr/bin/env python3
"""Writes Orla's Storm-Harp duel theme ("Stop Asking", Mission 5 of Lyra's campaign) to music/lyra_duel_orla.json.

Original composition in E minor built strictly on the game's shared deck-battle clock:
  * 160 BPM, 4/4, two-bar beat sequence of exactly 3.0 s.
  * Every section is an even number of bars, carrying the full PULSE_VOICES grid.

Orla's leitmotif flips Mistral's five-note storm tune (D B A E G): instead of letting the fourth note hang
patiently over the barline, Orla rushes it sharply on beat 4 with jagged storm-harp sweeps, slashing
violins, and crackling brass — directly echoing her line "You're rushing the fourth note."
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


def orla_rushed(octave=5):
    """Two-bar aggressive twist on D B A E G: the fourth note (E) rushes in early on beat 4."""
    o = octave
    return f"D{o}:1! B{o}:1/2 A{o}:1/2 E{o}:1! G{o}:1/2 F#{o}:1/2 | E{o}:3/2! B{o-1}:1/2 G{o}:1 E{o}:1"


def orla_strike(octave=5):
    """Two-bar rising lightning answer figure."""
    o = octave
    return f"B{o-1}:1/2 D{o}:1/2 E{o}:1! G{o}:1/2 A{o}:1/2 B{o}:1! | C{o+1}:1/2 B{o}:1/2 A{o}:1/2 G{o}:1/2 F#{o}:2!"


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


def lyra_duel_orla():
    intro_chords = "Em | C | Am | B7"
    verse_chords = "Em | C | Am | B7 | G | C | Am | B7"
    chorus_chords = "Em | D | C | B7 | Em | G | Am | B7"
    bridge_chords = "Am | Em | F# | B7 | C | G | D | B7"

    intro = {
        "bars": 4,
        "chords": intro_chords,
        "parts": {
            **pulse(intro_chords, "march"),
            "harp": "@0.86 " + each(intro_chords, harp_sweep, 52),
            "celli": "@0.76 " + each(intro_chords, drive_332, 40),
            "basses": "@0.76 " + each(intro_chords, drive_332, 28),
            "bones": "@0.74 " + each(intro_chords, stabs_332, 50),
            "violins": "@0.88 " + orla_rushed(5) + " | " + orla_strike(5),
        },
    }

    verse = {
        "bars": 8,
        "chords": verse_chords,
        "parts": {
            **pulse(verse_chords, "march"),
            "harp": "@0.84 " + each(verse_chords, harp_sweep, 52),
            "spiccato": "@0.74 " + each(verse_chords, gallop, 64),
            "celli": "@0.80 " + each(verse_chords, drive_332, 40),
            "basses": "@0.80 " + each(verse_chords, drive_332, 28),
            "strings": "@0.58 " + each(verse_chords, pad, 52),
            "bones": "@0.76 " + each(verse_chords, stabs_332, 50),
            "violins": "@0.92 " + orla_rushed(5) + " | A5:1/2! C6:1/2 E6:1! D6:1/2 C6:1/2 B5:1 | F#5:3/2! D#5:1/2 B5:2"
                       + " | B5:1! G5:1/2 D5:1/2 G5:1 B5:1 | C6:1! G5:1/2 E5:1/2 C6:2 | A5:1/2 C6:1/2 E6:1 D6:1/2 C6:1/2 A5:1 | B5:1! D#5:1/2 F#5:1/2 B5:2",
            "trumpets": "@0.70 r:4 | r:4 | A4:1! E5:1 C5:2 | B4:2! F#4:2"
                        + " | G4:1! B4:1 D5:2 | E5:1 C5:1 G4:2 | A4:1 C5:1 E5:2 | B4:1! D#5:1 F#5:1 B5:1",
            "winds": "@0.54 " + each(verse_chords, runs, 69),
            **danger_parts(verse_chords, 64),
        },
    }

    chorus = {
        "bars": 8,
        "chords": chorus_chords,
        "parts": {
            **pulse(chorus_chords, "full"),
            "harp": "@0.88 " + each(chorus_chords, harp_sweep, 55),
            "spiccato": "@0.80 " + each(chorus_chords, gallop, 66),
            "celli": "@0.84 " + each(chorus_chords, drive_332, 40),
            "basses": "@0.84 " + each(chorus_chords, drive_332, 28),
            "strings": "@0.66 " + each(chorus_chords, pad, 55),
            "bones": "@0.82 " + each(chorus_chords, stabs_332, 52),
            "violins": "@0.98 " + orla_rushed(5) + " | " + orla_strike(5)
                       + " | E5:1! G5:1/2 B5:1/2 E6:2! | D6:1! B5:1/2 G5:1/2 D6:2 | C6:1! A5:1/2 E5:1/2 A5:1 C6:1 | B5:1! D#6:1/2 F#6:1/2 B5:2!",
            "trumpets": "@0.84 E4:1! G4:1/2 B4:1/2 E5:2 | F#5:3/2! D5:1/2 A4:2 | G4:1 C5:1 E5:2 | F#4:1! B4:1 D#5:2"
                        + " | E5:1 G5:1 B5:2 | D5:1 B4:1 G4:2 | A4:1! C5:1 E5:2 | B4:1! D#5:1 F#5:1 B5:1",
            "winds": "@0.60 " + each(chorus_chords, runs, 72),
            **danger_parts(chorus_chords, 66),
        },
    }

    bridge = {
        "bars": 8,
        "chords": bridge_chords,
        "parts": {
            **pulse(bridge_chords, "lift"),
            "harp": "@0.92 " + each(bridge_chords, harp_sweep, 57),
            "tremolo": "@0.62 " + each(bridge_chords, tremolo, 72),
            "celli": "@0.76 " + each(bridge_chords, held_bass, 40),
            "basses": "@0.76 " + each(bridge_chords, held_bass, 28),
            "strings": "@0.68 " + each(bridge_chords, pad, 55),
            "choir": "@0.64 " + each(bridge_chords, pad, 60),
            "bones": "@0.72 " + each(bridge_chords, stabs_332, 48),
            # Lyra answers Orla with a broad, unhurried contour before the storm slams back in.
            "violins": "@0.94 A5:3/2! C6:1/2 E6:2 | B5:3/2 G5:1/2 E5:2 | F#5:1 A#5:1 C#6:2 | B5:2! F#5:2"
                       + " | C6:3/2! G5:1/2 E5:1 G5:1 | D6:2 B5:1 G5:1 | A5:1 D6:1 F#6:2 | D#6:1! F#6:1 B5:2!",
            "trumpets": "@0.76 A4:2 E5:2 | G4:2 E4:2 | F#4:2 C#5:2 | D#4:2 B4:2"
                        + " | E4:2 C5:2 | G4:2 D5:2 | F#4:2 A4:2 | B4:1! D#5:1 F#5:2",
            "winds": "@0.58 " + each(bridge_chords, runs, 70),
            **danger_parts(bridge_chords, 64),
        },
    }

    voices = {
        **PULSE_VOICES,
        "violins": voice("orch_violins", 2.45, -0.14),
        "trumpets": voice("orch_trumpets", 1.50, 0.16),
        "bones": voice("orch_trombones", 0.78, 0.28),
        "spiccato": voice("orch_spiccato", 1.20, 0.30),
        "celli": voice("orch_celli", 0.86, -0.22),
        "basses": voice("orch_basses", 0.80),
        "strings": voice("orch_strings", 0.90),
        "choir": voice("orch_choir", 0.85, 0.0, reverb=0.35),
        "tremolo": voice("orch_tremolo", 1.15, -0.34),
        "harp": voice("harp", 0.96, -0.32, reverb=0.30, echo=0.14),
        "winds": voice("orch_winds", 0.64, 0.38),
        "x_tremolo": voice("orch_tremolo", 1.24, -0.34, layer="danger"),
        "x_bones": voice("orch_trombones", 0.78, 0.28, layer="danger"),
        "x_war": voice("drums", 0.82, 0.0, layer="danger"),
    }

    return {
        "title": "Stop Asking (Orla's Duel)",
        "bpm": BATTLE_BPM,
        "meter": "4/4",
        "key": KEY,
        "loop": True,
        "loop_from": 1,
        "voices": voices,
        "sections": {"intro": intro, "verse": verse, "chorus": chorus, "bridge": bridge},
        "arrangement": ["intro", "verse", "chorus", "bridge"],
    }


def main():
    path = HERE / "lyra_duel_orla.json"
    path.write_text(json.dumps(lyra_duel_orla(), indent=2) + "\n", encoding="utf-8")
    print("wrote", path.name)


if __name__ == "__main__":
    main()
