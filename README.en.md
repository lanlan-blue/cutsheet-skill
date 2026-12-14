# CutSheet

[中文](README.md) · [Shot list](examples/night-walk-12s.md) · [JSON reference and worked example](skills/cutsheet/references/format.md)

Turn a clip inventory and a story into a timed edit. The Codex skill plans picture cuts, voiceover and sound cues. Its offline Python checker validates the JSON and exports an editable Markdown shot list. No media files, model or third-party packages are needed to run the checker.

## Try the checker

From the extracted repository root, use Python 3.9+ (`py -3` on Windows).

```sh
python3 cutcheck.py examples/night-walk.json
# OK: 3 shots, 15000 ms
python3 cutcheck.py examples/night-walk-12s.json
# OK: 3 shots, 12000 ms
python3 cutcheck.py --markdown examples/night-walk-12s.json
```

Both fictional edits use the same platform clip and streetlight still. Compare the [original](examples/night-walk.json) with the [shorter cut](examples/night-walk-12s.json) to see how the narration bridges the first cut. Save experiments under `output/` to keep the originals intact.

The checker exits with 0 for a valid timeline, 1 for structural errors or 2 for argument, file or JSON errors. Diagnostics go to stderr. Markdown goes to stdout after validation. Add `--output my-walk.md` to create a UTF-8 file in an existing directory. Existing files are never overwritten by this option. For Chinese headings, add `--lang zh`.

## Use in Codex

If you have the standalone `cutsheet.zip`, place it at the root of a fresh project. Run `unzip -n cutsheet.zip -d .agents/skills` on macOS/Linux (create `.agents/skills` first) or `Expand-Archive -LiteralPath .\cutsheet.zip -DestinationPath .\.agents\skills` in PowerShell. The archive already includes the `cutsheet/` folder. Open the project in Codex.

If you have the full repository, open it and ask Codex to follow [SKILL.md](skills/cutsheet/SKILL.md), or copy the entire `skills/cutsheet` folder into your project's `.agents/skills/` or your personal `~/.agents/skills/` directory. Check for existing copies first. The resulting path should end in `.agents/skills/cutsheet/SKILL.md`. Restart Codex if the skill does not appear. See [Codex skill locations](https://developers.openai.com/codex/skills/).

Try this prompt after installation.

> Use $cutsheet to plan a 12-second walk home after missing the last train. Use only a fictional 9-second platform clip and a streetlight still. Start the voiceover before the first cut and end with a title over the photo. No music. Save output/walk.json and output/walk.md, validate the plan, and flag unverified trims.

The installed checker lives at `scripts/cutcheck.py` inside the skill. Times are integer milliseconds on a single continuous picture track. Verified video trims play at normal speed. Check footage, sound transitions and rights yourself. CutSheet does not render or upload video.

Run `python3 -m unittest discover -v` before contributing. Use fictional inputs in reports. See [contribution guidelines](CONTRIBUTING.md) and the [MIT license](LICENSE).
