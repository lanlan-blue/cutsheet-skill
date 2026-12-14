"""Structural validation of a CutSheet editing plan."""
import argparse
import html
import json
import re
import sys
from pathlib import Path


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def milliseconds(value):
    return type(value) is int and value >= 0


def validate(plan):
    if not isinstance(plan, dict):
        return ["plan must be an object"]
    errors = []
    duration, assets, shots = (plan.get(k) for k in ("duration_ms", "assets", "shots"))
    if not nonempty(plan.get("title")):
        errors.append("title must not be empty")
    if not milliseconds(duration) or duration == 0:
        errors.append("duration_ms must be a positive integer")
    if not isinstance(assets, dict) or not assets:
        return errors + ["assets must be a nonempty object"]
    for key, info in assets.items():
        if (not nonempty(key) or not isinstance(info, dict)
                or info.get("kind") not in ("video", "still", "title")):
            errors.append(f"invalid asset: {key}")
        elif "duration_ms" in info and (
            info["kind"] != "video" or not milliseconds(info["duration_ms"])
            or info["duration_ms"] == 0
        ):
            errors.append(f"invalid asset duration: {key}")
    if not isinstance(shots, list) or not shots:
        return errors + ["shots must be a nonempty array"]
    cursor = 0
    for i, shot in enumerate(shots, 1):
        label = f"shot {i}"
        if not isinstance(shot, dict):
            errors.append(f"{label}: must be an object")
            continue
        start, end, name = (shot.get(k) for k in ("start_ms", "end_ms", "asset"))
        valid_range = milliseconds(start) and milliseconds(end) and end > start
        if not valid_range:
            errors.append(f"{label}: invalid timeline interval")
        else:
            if start != cursor:
                problem = "gap" if start > cursor else "overlap or wrong order"
                errors.append(f"{label}: {problem} at {cursor} ms, got {start} ms")
            cursor = end
        asset = assets.get(name) if isinstance(name, str) else None
        if not isinstance(asset, dict):
            errors.append(f"{label}: unknown asset {name!r}")
        elif valid_range and asset.get("kind") == "video":
            limit = asset.get("duration_ms")
            if milliseconds(limit) and end - start > limit:
                errors.append(f"{label}: shot exceeds video length ({limit} ms)")
        if not nonempty(shot.get("visual")) or not nonempty(shot.get("audio")):
            errors.append(f"{label}: needs visual and audio cues (use silence if intended)")
        if "source_in_ms" in shot or "source_out_ms" in shot:
            a, b = shot.get("source_in_ms"), shot.get("source_out_ms")
            if not isinstance(asset, dict) or asset.get("kind") != "video":
                errors.append(f"{label}: source range requires a video asset")
            elif not milliseconds(a) or not milliseconds(b) or b <= a:
                errors.append(f"{label}: invalid source range")
            else:
                limit = asset.get("duration_ms")
                if milliseconds(limit) and b > limit:
                    errors.append(f"{label}: source range exceeds video length")
                if valid_range and b - a != end - start:
                    errors.append(f"{label}: source and timeline duration differ")
    if duration != cursor:
        errors.append(f"timeline ends at {cursor} ms, expected {duration}")
    checks = plan.get("checks")
    if not isinstance(checks, list) or not all(nonempty(x) for x in checks):
        errors.append("checks must be an array of nonempty strings")
    return errors


def cell(value):
    """Keep plain-text cues inside their Markdown cell."""
    escaped = re.sub(r"([\\|`*_~\[\]])", r"\\\1", html.escape(value, quote=False))
    return "<br>".join(escaped.splitlines())


def markdown(plan, lang="en"):
    """Format a validated plan without inferring missing trims."""
    if lang == "zh":
        header = "| 开始（毫秒） | 结束（毫秒） | 素材 | 源片取段（毫秒） | 画面 | 声音 |"
        checks = "待确认"
    else:
        header = "| Start (ms) | End (ms) | Asset | Source (ms) | Visual | Audio |"
        checks = "Checks"
    lines = [
        f"# {cell(plan['title'])}", "",
        header,
        "| ---: | ---: | --- | --- | --- | --- |",
    ]
    for shot in plan["shots"]:
        source = "—"
        if "source_in_ms" in shot:
            source = f"{shot['source_in_ms']}–{shot['source_out_ms']}"
        lines.append(
            f"| {shot['start_ms']} | {shot['end_ms']} | {cell(shot['asset'])} "
            f"| {source} | {cell(shot['visual'])} | {cell(shot['audio'])} |"
        )
    if plan["checks"]:
        lines.extend(["", f"## {checks}", ""])
        lines.extend(f"- [ ] {cell(item)}" for item in plan["checks"])
    return "\n".join(lines) + "\n"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def reject_constant(token):
    raise ValueError(f"invalid JSON number: {token}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="UTF-8 CutSheet JSON file")
    parser.add_argument("--markdown", action="store_true",
                        help="export the validated Markdown shot list")
    parser.add_argument("--lang", choices=("en", "zh"),
                        help="Markdown heading language (default: en)")
    parser.add_argument("-o", "--output", type=Path,
                        help="write Markdown to a new UTF-8 file without overwriting")
    args = parser.parse_args()
    if (args.output or args.lang) and not args.markdown:
        parser.error("--output and --lang require --markdown")
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_object, parse_constant=reject_constant)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    errors = validate(plan)
    if errors:
        parser.exit(1, "\n".join(f"ERROR: {x}" for x in errors) + "\n")
    if args.markdown:
        data = markdown(plan, args.lang or "en").encode("utf-8", errors="replace")
        if args.output:
            try:
                with args.output.open("xb") as stream:
                    stream.write(data)
            except FileExistsError:
                parser.exit(2, f"ERROR: output already exists: {args.output}\n")
            except OSError as exc:
                parser.exit(2, f"ERROR: {exc}\n")
        else:
            sys.stdout.buffer.write(data)
    else:
        print(f"OK: {len(plan['shots'])} shots, {plan['duration_ms']} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
