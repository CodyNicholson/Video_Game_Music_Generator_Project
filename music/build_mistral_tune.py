#!/usr/bin/env python3
"""Writes Mistral's five-note tune from Lyra's campaign, in its four versions, to music/mistral_tune_*.json.

The tune is D B A E G. It is also a set of steering orders: a low note means hold steady, a high note means come round.
So the low notes are long and the high ones short. The fourth note hangs over the barline, and the last note lands
later than you expect. That is the note everyone in the story rushes. Without the fifth note the tune sounds unfinished.

The tune never changes, so the drama comes from what is under it: E minor makes the same five notes sound like danger, and
G major makes them sound like home. Each quiet version keeps its accompaniment on its own layer, so a cutscene can use the
tune alone.

Every version takes its notes from TUNE, so a change here changes them all.
"""

import json
from pathlib import Path

from build_dogfight_scores import (BEAT, FILL, WAR, bars_of, drive_332, gallop, harp_sweep, held_bass, join, pad,
                                   runs, stabs_332, tremolo, voice)

HERE = Path(__file__).resolve().parent
KEY = "E minor"


# (note, octave above the version's own, beats). The fourth note is split where it crosses the barline.
TUNE = [("D", 0, "3/2"), ("B", 0, "1/2"), ("A", 0, "1"), ("E", 0, "1&"), ("|", 0, ""), ("E", 0, "3/2"), ("G", 0, "5/2")]


def tune(octave, marks=("", "", "", "", ""), last="5/2", rest=""):
    """The tune in one octave. `marks` go on the five notes; `last` and `rest` share the final two and a half beats."""
    out, note = [], 0
    for index, (pitch, up, beats) in enumerate(TUNE):
        if pitch == "|":
            out.append("|")
            continue
        final = index == len(TUNE) - 1
        # The tied half of the fourth note keeps the fourth note's marks.
        mark = marks[min(note, 4)] if not (index and TUNE[index - 1][0] == "|") else marks[3].replace("^", "").replace("!", "")
        length = last if final else beats
        out.append(f"{pitch}{octave + up}:{length.rstrip('&')}{mark}{'&' if length.endswith('&') else ''}")
        if index and TUNE[index - 1][0] == "|":
            note = 4
        elif note < 3:
            note += 1
    return " ".join(out) + (f" r:{rest}" if rest else "")


def each(chords, part, *args):
    """One accompaniment pattern over every bar of a section."""
    return join(part(bar, *args) for bar in bars_of(chords))


# ---- The storm-horn: a full theme. The horn keeps calling the same five notes and the orchestra answers it. ----

LONG = ("!", "!", "!", "!", "!")
REST2 = "r:4 | r:4"


def horn_part(calls, octave, level=0.95):
    """The horn's calls, two bars each. A gap in `calls` is a two-bar rest."""
    return f"@{level} " + " | ".join(tune(octave, LONG, "2", "1/2") if call else REST2 for call in calls)


def engine(chords, power, low_brass=True, drums=BEAT):
    """The storm itself: galloping strings, a 3+3+2 bass and war drums. `power` is how hard it is played."""
    bars = bars_of(chords)
    parts = {
        "spiccato": f"@{power - 0.1:.2f} " + each(chords, gallop, 64),
        "celli": f"@{power:.2f} " + each(chords, drive_332, 40),
        "basses": f"@{power:.2f} " + each(chords, drive_332, 28),
        "strings": f"@{power - 0.25:.2f} " + each(chords, pad, 55),
        "timp": f"@{power:.2f} " + join(f"{held_bass(bar[:1], 40).split(':')[0]}:1! r:3" for bar in bars),
        "perc": f"@{power - 0.1:.2f} " + join([drums] * (len(bars) - 1) + [FILL]),
        "war": f"@{power:.2f} " + join([WAR] * len(bars)),
    }
    if low_brass:
        parts["bones"] = f"@{power:.2f} " + each(chords, stabs_332, 48)
    return parts


def storm_horn():
    """Mistral plays from the wreck as loud as the horn goes. The intro plays once, then it loops until the last mark."""
    squall_chords = "Em | C | Am | B7"
    squall = {"bars": 4, "chords": squall_chords, "parts": {
        "horn": horn_part([1, 0], 4), "horn_low": horn_part([1, 0], 3),
        "tremolo": "@0.6 E5+B5:4 | E5+C6:4 | E5+C6:4 | F#5+D#6:4",
        "winds": "@0.7 r:4 | r:4 | " + each("Am | B7", runs, 69),
        "bones": "@0.9 E2+B2+E3:4! | C3+G3:4 | A2+E3+A3:4! | B2+F#3+B3:4!",
        "basses": "@0.9 E1:4! | C2:4 | A1:4! | B1:4!",
        "timp": "@0.9 E2:1! r:3 | r:4 | A2:1! r:3 | {B2:1/4}*16",
        "perc": "@0.8 gong+bdrum:1! r:3 | r:4 | bdrum:1! r:1 snare_roll:2 | swell+bdrum:4",
    }}

    call_chords = "Em | C | Am | B7 | G/B | C | D | B7"
    call = {"bars": 8, "chords": call_chords, "parts": {
        **engine(call_chords, 0.72),
        "horn": horn_part([1, 0, 1, 0], 4), "horn_low": horn_part([1, 0, 1, 0], 3),
        "violins": "@0.8 r:4 | r:4 | E5:3/2! C6:1/2 B5:1 A5:1 | F#5:3/2 D#5:1/2 B5:2~ | r:4 | r:4 | F#5:1! A5:1/2 D6:3/2 C6:1 | B5:1 A5:1/2 F#5:1/2 D#6:2~",
        "trumpets": "@0.75 r:4 | r:4 | E4:3/2! C5:1/2 B4:1 A4:1 | F#4:3/2 D#4:1/2 B4:2 | r:4 | r:4 | F#4:1! A4:1/2 D5:3/2 C5:1 | B4:1 A4:1/2 F#4:1/2 D#5:2",
    }}

    # The theme that the tune has been asking for. The horn goes on calling underneath it.
    storm_chords = "Em | C | G | Am | D | Em | C | B7"
    theme = ("E5:1! G5:1/2 B5:1/2 E6:2~ | D6:1/2 C6:1/2 G5:1 E5:1 G5:1 | D6:3/2! B5:1/2 G5:1 D5:1 | E5:1 A5:1/2 C6:1/2 E6:2~ | "
             "F#6:3/2! E6:1/2 D6:1 A5:1 | G5:1 B5:1/2 E6:1/2 G6:2~ | E6:1! D6:1/2 C6:1/2 G5:1 C6:1 | B5:1 D#6:1/2 F#6:1/2 B5:2~")
    storm = {"bars": 8, "chords": storm_chords, "parts": {
        **engine(storm_chords, 0.8),
        "horn": horn_part([1, 1, 1, 0], 4, 0.9), "horn_low": horn_part([1, 1, 1, 0], 3, 0.9),
        "violins": "@0.88 " + theme, "tuba": "@0.7 " + each(storm_chords, held_bass, 28),
    }}

    eye_chords = "C | Am | G | Em | C | Am | D | B7"
    eye = {"bars": 8, "chords": eye_chords, "parts": {
        "horn": horn_part([1, 1, 1, 0], 4, 0.72),
        "violins": "@0.78 G5:3~ E5:1 | C6:2 B5:1 A5:1 | B5:3~ D6:1 | G5:2 E5:1 F#5:1 | G5:2 C6:2 | E6:3~ C6:1 | D6:2 A5:1 F#5:1 | D#5:1 F#5:1 B5:2",
        "harp": "@0.62 " + each(eye_chords, harp_sweep, 48), "strings": "@0.55 " + each(eye_chords, pad, 55),
        "choir": "@0.55 " + each(eye_chords, pad, 60), "celli": "@0.5 " + each(eye_chords, held_bass, 40),
        "basses": "@0.6 " + each(eye_chords, held_bass, 28),
        "timp": "@0.7 r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | {B2:1/4}*16",
        "perc": "@0.6 r:4 | r:4 | r:4 | r:4 | bdrum:1 r:3 | bdrum:1 r:3 | bdrum:1 r:1 bdrum:1 r:1 | snare_roll+swell:4",
    }}

    # Lightning. The harmony drops a half step from where the ear expects it and the horn is drowned out.
    strike_chords = "F | F | B7 | B7"
    strike = {"bars": 4, "chords": strike_chords, "parts": {
        **engine(strike_chords, 0.86, drums="bdrum:1/2! field_snare:1/4 field_snare:1/4 field_snare:1/2 bdrum:1/2! field_snare:1/4 field_snare:1/4 bdrum:1/2! field_snare:1/2 field_snare:1/2"),
        "trumpets": "@0.9 F4+A4+C5:3/2! F4+A4+C5:1/2! r:2 | C5:1/2! A4:1/2 F4:1/2 A4:1/2 C5:1! F5:1! | D#4+F#4+B4:3/2! D#4+F#4+B4:1/2! r:2 | B4:1/2! D#5:1/2 F#5:1/2 D#5:1/2 F#5:1! B5:1!",
        "winds": "@0.72 " + each(strike_chords, runs, 72), "tremolo": "@0.6 F5+C6:4 | F5+C6:4 | F#5+B5:4 | F#5+D#6:4",
        "tuba": "@0.8 F1:4! | F1:4 | B1:4! | B1:4",
    }}
    strike["parts"]["perc"] = strike["parts"]["perc"].replace("bdrum:1/2!", "bdrum+crash:1/2!", 1)

    full = {"bars": 8, "chords": storm_chords, "parts": {
        **engine(storm_chords, 0.88),
        "horn": horn_part([1, 1, 1, 0], 4, 1.0), "horn_low": horn_part([1, 1, 1, 0], 3, 1.0),
        "violins": "@0.96 " + theme,
        "trumpets": "@0.82 " + theme.replace("5:", "4:").replace("6:", "5:").replace("~", ""),
        "choir": "@0.75 " + each(storm_chords, pad, 60), "tuba": "@0.82 " + each(storm_chords, held_bass, 28),
        "winds": "@0.5 " + each(storm_chords, runs, 76), "tremolo": "@0.5 " + each(storm_chords, tremolo, 76),
    }}
    full["parts"]["perc"] = full["parts"]["perc"].replace("bdrum:1", "bdrum+cymbal:1!", 1)

    horn = {"index": 2.3, "index_attack": 0.1, "attack": 0.025, "release": 0.2, "cutoff": 3600, "sub": 0.1, "gate": 0.98}
    return {
        "title": "Mistral's Tune (Storm-Horn)", "bpm": 152, "meter": "4/4", "key": KEY, "loop": True, "loop_from": 1,
        "voices": {
            "horn": voice("horn", 0.68, reverb=0.32, echo=0.16, params=horn),
            "horn_low": voice("orch_trombones", 1.0, -0.1, reverb=0.3),
            "trumpets": voice("orch_trumpets", 1.6, 0.14), "violins": voice("orch_violins", 2.6, -0.16),
            "bones": voice("orch_trombones", 0.72, 0.28), "tuba": voice("orch_tuba", 0.7),
            "spiccato": voice("orch_spiccato", 1.2, 0.32), "celli": voice("orch_celli", 0.8, -0.24), "basses": voice("orch_basses", 0.75),
            "strings": voice("orch_strings", 0.95), "choir": voice("orch_choir", 1.1), "tremolo": voice("orch_tremolo", 1.3, -0.36),
            "winds": voice("orch_winds", 0.6, 0.4), "harp": voice("harp", 0.8, -0.4),
            "timp": voice("timpani", 0.4, -0.08), "perc": voice("drums", 0.62), "war": voice("drums", 0.48),
        },
        "sections": {"squall": squall, "call": call, "storm": storm, "eye": eye, "strike": strike, "full": full},
        "arrangement": ["squall", "call", "storm", "eye", "strike", "full"],
    }


# ---- The small versions. ----

def hum():
    """Mistral at the wheel, swinging it and showing off a little. The `band` layer is a ship's-deck guitar and bass."""
    singer = {"unison": 1, "spread": 0.0, "detune": 0.0, "attack": 0.05, "release": 0.12, "gate": 0.95, "cutoff": 1100,
              "body": [[270, 7.0, 0.8], [1000, 4.0, 0.6]], "breath": 0.012, "breath_clock": 9000, "drift_cents": 8,
              "vibrato_cents": 15, "vibrato_rate": 5.3, "vibrato_delay": 0.28, "scoop_cents": 130, "scoop_time": 0.12, "level": 0.5}
    first, second = "Em | C | G | B7", "Em | C | D | G"

    def band(chords, last=False):
        strum = lambda bar: " ".join(f"r:1/2 {pad([bar[0]], 52).split(':')[0]}:1/2." for _ in range(4))
        step = lambda bar: f"{held_bass([bar[0]], 40).split(':')[0]}:1! r:1/2 {held_bass([bar[0]], 40).split(':')[0]}:1/2 {held_bass([bar[0]], 40).split(':')[0]}:1 r:1"
        bars = bars_of(chords)
        tap = ["rim:1/2 shaker:1/2 brush:1/2 shaker:1/2 rim:1/2 shaker:1/2 brush:1/2 shaker:1/2"] * len(bars)
        guitar, bass = [strum(bar) for bar in bars], [step(bar) for bar in bars]
        if last:
            guitar[-1], bass[-1], tap[-1] = "G3+B3+D4+G4:4!", "G2:4!", "rim:1! r:3"
        return {"guitar": "@0.62 " + join(guitar), "bass": "@0.7 " + join(bass), "tap": "@0.6 " + join(tap)}

    return {
        "title": "Mistral's Tune (Hummed)", "bpm": 126, "meter": "4/4", "key": KEY, "loop": False,
        "voices": {
            "hum": voice("orch_choir", 1.25, reverb=0.14, layer="hum", params=singer),
            "guitar": voice("guitar", 0.6, 0.25, layer="band"), "bass": voice("upright", 0.6, -0.1, layer="band"),
            "tap": voice("drums", 2.0, layer="band"),
        },
        "sections": {
            "first": {"bars": 4, "chords": first, "parts": {
                "hum": "@0.78 " + tune(4, ("^", "", "", "", ""), "2", "1/2") + " | B4:1/2 A4:1/2 B4:1/2 D5:3/2^ B4:1 | A4:1/2 B4:1/2 A4:1/2 F#4:3/2 D#4:1", **band(first)}},
            "second": {"bars": 4, "chords": second, "parts": {
                "hum": "@0.88 " + tune(4, ("^", "!", "", "", ""), "2", "1/2") + " | A4:1/2 B4:1/2 D5:1 E5:1^ D5:1/2 B4:1/2 | G4:4~", **band(second, True)}},
        },
        "arrangement": ["first", "second"],
    }


def lyre():
    """Lyra finds the notes one at a time, then takes off with them. The `glow` layer is strings joining in."""
    string = {"osc": "saw", "level": 0.5, "attack": 0.001, "decay": 1.1, "release": 0.5, "cutoff": 6000, "dark_cutoff": 1500, "dark_time": 0.2}
    away, home = "Em | C | G | D", "Em | C | Am | B7"

    def flying(chords):
        return "@0.55 " + each(chords, harp_sweep, 40)

    return {
        "title": "Mistral's Tune (Lyre)", "bpm": 132, "meter": "4/4", "key": KEY, "loop": False,
        "voices": {
            "melody": voice("harp", 1.35, 0.08, reverb=0.3, echo=0.12, layer="lyre", params=string),
            "low": voice("harp", 0.7, -0.2, reverb=0.3, layer="lyre", params=string),
            "strings": voice("orch_strings", 1.7, layer="glow"), "violins": voice("orch_violins", 2.2, -0.15, layer="glow"),
            "celli": voice("orch_celli", 0.7, 0.2, layer="glow"),
        },
        "sections": {
            "finding_it": {"bars": 2, "bpm": 92, "chords": "Em | C", "parts": {"melody": "@0.66 " + tune(4)}},
            "away": {"bars": 4, "chords": away, "parts": {
                "melody": "@0.85 " + tune(5, ("!", "", "", "!", "")) + " | B5:1/2! D6:1/2 B5:1/2 A5:1/2 G5:1 D5:1 | F#5:1/2 A5:1/2 D6:1/2 A5:1/2 F#5:1 A5:1", "low": flying(away)}},
            "higher": {"bars": 4, "chords": home, "parts": {
                "melody": "@0.95 " + tune(5, ("!", "!", "", "!", "")) + " | C6:1/2! E6:1/2 C6:1/2 A5:1/2 E5:1/2 A5:1/2 C6:1 | B5:1/2! D#6:1/2 F#6:1/2 D#6:1/2 B5:1/2 A5:1/2 F#5:1/2 D#5:1/2",
                "low": flying(home), "strings": "@0.6 " + each(home, pad, 55), "celli": "@0.6 " + each(home, held_bass, 40),
                "violins": "@0.55 B4:4 | C5:4 | E5:4 | F#5:4"}},
            "landing": {"bars": 3, "chords": "Em | C | G", "parts": {
                "melody": "@1.0 " + tune(5, ("!", "!", "!", "!", "!")) + " | G4:1/4 B4:1/4 D5:1/4 G5:1/4 B5:1/4 D6:1/4 G6:5/2!",
                "low": "@0.62 " + each("Em | C", harp_sweep, 40) + " | G2+D3+G3:4!", "strings": "@0.68 " + each("Em | C | G", pad, 55),
                "celli": "@0.68 " + each("Em | C | G", held_bass, 40), "violins": "@0.65 G5:4 | E5:2 G5:2 | B5:4"}},
        },
        "arrangement": ["finding_it", "away", "higher", "landing"],
    }


def calf():
    """The calf calls the tune across the dark and leaps on the last note. The `deep` layer is the sky round it."""
    song = {"attack": 0.05, "decay": 0.3, "sustain": 0.9, "release": 0.45, "gate": 1.0, "breath": 0.008,
            "vibrato_cents": 15, "vibrato_rate": 4.4, "vibrato_delay": 0.4, "scoop_cents": 420, "scoop_time": 0.17, "fall_cents": 700}
    slide = ("^", "^", "^", "^", "^~")
    first, play, second = "Em | C", "Am | B7", "Em | C | G"
    calls = {"call": tune(5, slide), "play": "E5:1/2^ C6:1/2^ E6:1^ C6:1/2 A5:3/2v | F#5:1/2^ B5:1/2^ D#6:1^ F#6:2^v", "leap": tune(5, slide) + " | G5:1^ D6:1^ G6:2^~"}
    chords = {"call": first, "play": play, "leap": second}
    high = {"call": "B5:4 | C6:4", "play": "C6:4 | D#6:4", "leap": "E6:4 | E6:4 | D6:4"}
    sections = {}
    for name, power in (("call", 0.5), ("play", 0.62), ("leap", 0.8)):
        bars = len(bars_of(chords[name]))
        sections[name] = {"bars": bars, "chords": chords[name], "parts": {
            "calf": f"@{power + 0.2:.2f} " + calls[name], "body": f"@{power + 0.15:.2f} " + calls[name].replace("v", ""),
            "choir": f"@{power:.2f} " + each(chords[name], pad, 55), "tremolo": f"@{power:.2f} " + high[name],
            "harp": f"@{power:.2f} " + each(chords[name], harp_sweep, 52), "basses": f"@{power:.2f} " + each(chords[name], held_bass, 28),
            "drum": f"@{power:.2f} " + join(["bdrum:1! r:1/2 bdrum:1/2 r:2"] * (bars - 1) + ["bdrum:1! r:1 swell:2" if name != "leap" else "bdrum+gong:1! r:3"]),
        }}
    return {
        "title": "Mistral's Tune (Whale Calf)", "bpm": 96, "meter": "4/4", "key": KEY, "loop": False,
        "voices": {
            "calf": voice("whistle", 1.0, -0.1, reverb=0.5, echo=0.25, layer="calf", params=song),
            "body": voice("whistle", 0.45, 0.1, reverb=0.6, octave=-1, layer="calf", params={**song, "osc": "tri", "cutoff": 1600, "range": [48, 100]}),
            "choir": voice("orch_choir", 2.4, layer="deep"), "tremolo": voice("orch_tremolo", 2.6, 0.3, layer="deep"),
            "harp": voice("harp", 0.8, -0.35, layer="deep"), "basses": voice("orch_basses", 1.1, layer="deep"), "drum": voice("drums", 0.9, layer="deep"),
        },
        "sections": sections, "arrangement": ["call", "play", "leap"],
    }


SONGS = {"mistral_tune_hum": hum, "mistral_tune_lyre": lyre, "mistral_tune_storm_horn": storm_horn, "mistral_tune_calf": calf}


def main():
    for slug, build in SONGS.items():
        (HERE / f"{slug}.json").write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
        print("wrote", slug)


if __name__ == "__main__":
    main()
