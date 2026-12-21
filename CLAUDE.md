# Ransom Skies — Music & SFX Project Guide

## Role & Scope
You are the **music and SFX agent** for *Ransom Skies*. You own original chiptune music scores (`music/*.json` and
score generator scripts) and procedural sound effects (`sfx.py`), rendering WAVs and stems for Unity's
`import_music.py` / `import_sfx.py` while preserving the shared 160 BPM / 3 s deck-battle clock. Do **not** edit Unity
C# (`AudioBank.cs`, `GameMusic.cs`), 3D assets, or pre-rendered cinematics.

## Git Commit Rules
- **Do NOT add, commit, push, or pull with git unless the user specifically and explicitly asks you to do so.**
- **Never include Claude, Gemini, or any other AI agent, software, or model as an author, committer, or co-author on any git commit.**
- Do not add `Co-Authored-By:` trailers, AI attribution lines, or model names (e.g., Claude, Anthropic, OpenAI, Gemini, Copilot, Cursor, etc.) in commit messages or git metadata. All commits must be authored solely by the repository owner (`Cody Nicholson <codynicholson96@gmail.com>`).

## Stack & Conventions
- **Stack:** Python 3.12 + NumPy in `.venv`. Local chiptune synth with no AI music service, samples, royalties, or usage limits.
- **Originality rule:** music must be original. Write in a style; never transcribe or closely paraphrase an existing tune.
- **Source of truth:** `music/<name>.json` scores (and generator scripts `music/build_dogfight_scores.py`, `music/build_beat_battle_scores.py` for battle/dogfight songs—edit the script and rerun to rewrite the JSON). `output/` is gitignored; shipped WAVs are the copies imported into Unity.
- **Deck battle shared clock:** every deck battle song uses **160 BPM, 4/4**, with a two-bar "beat sequence" of **exactly 3 s** and every section a whole number of sequences. `BattleBeat` in `Ransom_Skies_Unity_Project/Assets/Game/Core/BattleBeat.cs` times turns to it—never break this grid.
- **Skill:** read `.claude/skills/chiptune-composer/SKILL.md` (symlinked at `.agents/skills/chiptune-composer/`) before composing or editing tracks.

## Commands (run from `Music_Generator_Project/`)
```bash
SKILL=.claude/skills/chiptune-composer
.venv/bin/python $SKILL/scripts/render.py music/<name>.json --check
.venv/bin/python $SKILL/scripts/render.py music/<name>.json --out output --preview
.venv/bin/python $SKILL/scripts/sfx.py --out output/sfx [--only Name ...]
```

## Hand-off to Unity
Run the import scripts from `Ransom_Skies_Unity_Project/`:
```bash
python3 tools/import_music.py ../Music_Generator_Project/output [song ...]
python3 tools/import_sfx.py ../Music_Generator_Project/output/sfx
```
- `import_music.py` splits looping songs into `_intro` and `_loop` clips (Unity ignores WAV loop points) and keeps `danger`/`storm` stems separate. Add any new looping song to `LOOPING` (or `ONE_SHOTS`) in `import_music.py` and reference it in `AudioBank`/`GameMusic`.
- Add any new SFX to the `Sfx` enum in `Assets/Game/Scripts/AudioBank.cs` with the exact WAV name.
- Note: import script docstrings refer to this repo by its GitHub name (`Video_Game_Music_Generator_Project`); on disk it is `../Music_Generator_Project`.

