<h1 align="center"><img src="docs/assets/cutsheet.jpg" alt="CutSheet" width="100%"></h1>

<p align="center">
  <a href="README.md">简体中文</a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/releases/latest/download/cutsheet.zip"><strong>Download the Codex skill</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/archive/refs/heads/main.zip">Download source & examples</a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/releases/latest">Release notes</a>
</p>

**Plan every cut from a clip list and a short brief.** CutSheet is a Codex skill for timing picture cuts, voiceover and sound cues. It produces an editable Markdown shot list and a JSON timeline you can check offline with Python.

[Install in Codex](#use-in-codex) · [Try the checker](#try-the-checker) · [JSON format](skills/cutsheet/references/format.md)

## One platform clip, one streetlight photo, twelve seconds

> Shorten *After the Last Train* from 15 seconds to 12. Keep three shots. Let us hear “The last train is gone” before we see the streetlight. Save the title for the end.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/night-walk-en.png">
  <img src="docs/assets/night-walk-en.gif" alt="Voiceover starts at 3 seconds. Cut from the platform to the streetlight at 3.5 seconds. Fade in the title at 8.5 seconds. End at 12 seconds." width="100%">
</picture>

[Original shot list](examples/night-walk.md) · [12-second edit](examples/night-walk-12s.md) · [Source JSON](examples/night-walk-12s.json) · [Static timeline](docs/assets/night-walk-en.png)

The voiceover starts **half a second before the picture changes**. That small overlap connects the platform to the street. The animation illustrates the fictional plan using its JSON cut points. CutSheet does not render or upload video.

## Try the checker

[Download the repository](https://github.com/lanlan-blue/cutsheet-skill/archive/refs/heads/main.zip) and extract it. From the repository root, use Python 3.9+ (`py -3` on Windows).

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

Download [`cutsheet.zip`](https://github.com/lanlan-blue/cutsheet-skill/releases/latest/download/cutsheet.zip) and place it at the root of a fresh project. Run `unzip -n cutsheet.zip -d .agents/skills` on macOS/Linux (create `.agents/skills` first) or `Expand-Archive -LiteralPath .\cutsheet.zip -DestinationPath .\.agents\skills` in PowerShell. The archive already includes the `cutsheet/` folder. Open the project in Codex.

If you have the full repository, open it and ask Codex to follow [SKILL.md](skills/cutsheet/SKILL.md), or copy the entire `skills/cutsheet` folder into your project's `.agents/skills/` or your personal `~/.agents/skills/` directory. Check for existing copies first. The resulting path should end in `.agents/skills/cutsheet/SKILL.md`. Restart Codex if the skill does not appear. See [Codex skill locations](https://developers.openai.com/codex/skills/).

Try this prompt after installation.

> Use $cutsheet to plan a 12-second walk home after missing the last train. Use only a fictional 9-second platform clip and a streetlight still. Start the voiceover before the first cut and end with a title over the photo. No music. Save output/walk.json and output/walk.md, validate the plan, and flag unverified trims.

The installed checker lives at `scripts/cutcheck.py` inside the skill. Times are integer milliseconds on a single continuous picture track. Verified video trims play at normal speed. Check footage, sound transitions and rights yourself. CutSheet does not render or upload video.

Run `python3 -m unittest discover -v` before contributing. Use fictional inputs in reports. See [contribution guidelines](CONTRIBUTING.md) and the [MIT license](LICENSE).
