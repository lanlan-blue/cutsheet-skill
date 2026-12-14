# CutSheet JSON

Write one UTF-8 JSON object. All times are integer milliseconds. Intervals include the start and exclude the end. Use plain text in cues.

| Field | Rule |
| --- | --- |
| `title` | Nonblank string |
| `duration_ms` | Positive total runtime |
| `assets` | Nonempty map of nonblank IDs to objects with `kind` set to `video`, `still` or `title`. Only videos may have a known positive `duration_ms`. |
| `shots` | Nonempty ordered array. Start at 0, join each pair exactly and finish at the total runtime. |
| `checks` | Array of nonblank strings. Use `[]` if nothing remains to confirm. |

Each shot has `start_ms`, a strictly later `end_ms`, an `asset` ID, and nonblank `visual` and `audio` strings. Specify silence explicitly. Use `title` for a standalone card. Describe text over footage in `visual`.

For a verified video trim, supply both `source_in_ms` and `source_out_ms`. Start at or after zero, stay within any known video length, and match the shot length at normal speed. Omit both if unverified. Reusing an asset is allowed. Each shot must fit the known duration independently. Extra fields are ignored.

## Worked example

This fictional five-second edit assumes a confirmed trim. The first shot uses seconds 1–4 of a six-second clip, placed at seconds 0–3 of the final cut.

```json
{
  "title": "First light",
  "duration_ms": 5000,
  "assets": {
    "window": {"kind": "video", "duration_ms": 6000},
    "end": {"kind": "title"}
  },
  "shots": [
    {
      "start_ms": 0, "end_ms": 3000, "asset": "window",
      "source_in_ms": 1000, "source_out_ms": 4000,
      "visual": "Hold on the window as the curtain lifts.",
      "audio": "Let the room tone fade in the last half second."
    },
    {
      "start_ms": 3000, "end_ms": 5000, "asset": "end",
      "visual": "Cut to white text on black reading First light.",
      "audio": "Silence."
    }
  ],
  "checks": ["Check the title size on a phone."]
}
```
