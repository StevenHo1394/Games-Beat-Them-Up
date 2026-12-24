from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable


ROOT = Path(__file__).resolve().parent.parent
PATCHED_OPENBOR_FILES = (
    "engine/sdl/control.h",
    "engine/sdl/control.c",
    "engine/openbor.h",
    "engine/openbor.c",
    "engine/source/gamelib/spriteq.c",
)


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    line: int
    message: str


def _relative(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _lines(root: Path, relative: str, findings: list[Finding]) -> list[str]:
    path = root / relative
    if not path.is_file():
        findings.append(Finding("input-missing", relative, 1, "required project file is missing"))
        return []
    return path.read_text(encoding="utf-8").splitlines()


def _asset_path(root: Path, token: str, allow_wav_suffix: bool = False) -> bool:
    normalized = token.replace("\\", "/")
    candidate = root.joinpath(*PurePosixPath(normalized).parts)
    if candidate.is_file():
        return True
    return bool(
        allow_wav_suffix
        and not PurePosixPath(normalized).suffix
        and candidate.with_suffix(".wav").is_file()
    )


def _check_referenced_assets(root: Path, findings: list[Finding]) -> None:
    paths = [
        root / "data" / "models.txt",
        root / "data" / "levels.txt",
        *sorted((root / "data" / "levels").glob("*.txt")),
        *sorted((root / "data" / "chars").glob("*.txt")),
    ]
    path_directives = {
        "background": (1, False),
        "diesound": (1, False),
        "file": (1, False),
        "frame": (1, False),
        "hitfx": (1, False),
        "hitflash": (None, False),
        "know": (2, False),
        "load": (2, False),
        "music": (1, True),
        "panel": (None, False),
        "sound": (1, False),
    }

    for path in paths:
        relative = _relative(root, path)
        if not path.is_file():
            findings.append(Finding("input-missing", relative, 1, "required project file is missing"))
            continue
        for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            tokens = raw.split()
            if not tokens:
                continue
            directive = tokens[0].lower()
            if directive not in path_directives:
                continue
            index, allow_wav_suffix = path_directives[directive]
            if directive == "hitflash":
                continue
            if directive == "panel":
                asset_tokens = [
                    token for token in tokens[1:]
                    if token.lower() != "none" and token.replace("\\", "/").startswith("data/")
                ]
                if not asset_tokens:
                    findings.append(Finding(
                        "asset-path-missing", relative, line_number,
                        "panel directive has no asset path",
                    ))
            else:
                if index is None or len(tokens) <= index:
                    findings.append(Finding(
                        "asset-path-missing", relative, line_number,
                        f"{directive} directive has no asset path",
                    ))
                    continue
                asset_tokens = [tokens[index]]

            for token in asset_tokens:
                if token.lower() == "none":
                    continue
                if not _asset_path(root, token, allow_wav_suffix):
                    findings.append(Finding(
                        "asset-missing", relative, line_number,
                        f"referenced asset does not exist: {token}",
                    ))


def _check_models(root: Path, findings: list[Finding]) -> None:
    models_lines = _lines(root, "data/models.txt", findings)
    levels_lines = _lines(root, "data/levels.txt", findings)
    declarations: dict[str, tuple[int, str]] = {}
    players: set[str] = set()
    hitflashes: set[str] = set()
    spawned: set[str] = set()

    for line_number, raw in enumerate(models_lines, start=1):
        tokens = raw.split()
        if tokens and tokens[0].lower() in {"load", "know"}:
            if len(tokens) < 3:
                findings.append(Finding(
                    "model-declaration-invalid", "data/models.txt", line_number,
                    f"{tokens[0]} requires a name and a definition path",
                ))
                continue
            name = tokens[1]
            if name in declarations:
                findings.append(Finding(
                    "model-duplicate", "data/models.txt", line_number,
                    f"model {name} is registered more than once",
                ))
            declarations[name] = (line_number, tokens[2])

    for line_number, raw in enumerate(levels_lines, start=1):
        tokens = raw.split()
        if len(tokens) >= 2 and tokens[0].lower() == "skipselect":
            players.add(tokens[1])

    character_files = sorted((root / "data" / "chars").glob("*.txt"))
    for character_file in character_files:
        relative = _relative(root, character_file)
        char_name = None
        char_type = None
        for line_number, raw in enumerate(
            character_file.read_text(encoding="utf-8").splitlines(), start=1
        ):
            tokens = raw.split()
            if len(tokens) >= 2 and tokens[0].lower() == "hitflash":
                hitflashes.add(tokens[1])
            elif len(tokens) >= 2 and tokens[0].lower() == "name":
                char_name = tokens[1]
            elif len(tokens) >= 2 and tokens[0].lower() == "type":
                char_type = tokens[1].lower()
        if char_type == "player" and char_name:
            players.add(char_name)

    level_files = sorted((root / "data" / "levels").glob("*.txt"))
    for level_file in level_files:
        relative = _relative(root, level_file)
        for line_number, raw in enumerate(level_file.read_text(encoding="utf-8").splitlines(), start=1):
            tokens = raw.split()
            if len(tokens) >= 2 and tokens[0].lower() == "spawn":
                name = tokens[1]
                spawned.add(name)
                if name not in declarations:
                    findings.append(Finding(
                        "spawn-unregistered", relative, line_number,
                        f"spawned model {name} is not registered in data/models.txt",
                    ))

    for name, (line_number, _) in declarations.items():
        if name not in spawned and name not in players and name not in hitflashes:
            findings.append(Finding(
                "model-unused", "data/models.txt", line_number,
                f"registered model {name} is not spawned, selected as a player, or used as a hitflash",
            ))


def _check_stage_progression(root: Path, findings: list[Finding]) -> None:
    relative = "data/levels/night_run.txt"
    lines = _lines(root, relative, findings)
    at_values: list[tuple[int, int]] = []
    pending_spawn_lines: list[int] = []
    pending_wait_line: int | None = None
    spawn_times: dict[int, list[int]] = {}
    wait_times: dict[int, list[int]] = {}
    boss_lines: list[int] = []

    for line_number, raw in enumerate(lines, start=1):
        tokens = raw.split()
        if not tokens:
            continue
        directive = tokens[0].lower()
        if directive == "spawn" and len(tokens) >= 2:
            pending_spawn_lines.append(line_number)
        elif directive == "wait":
            if pending_wait_line is not None:
                findings.append(Finding(
                    "stage-wait-unpaired", relative, line_number,
                    "wait has no following at value",
                ))
            pending_wait_line = line_number
        elif directive == "boss" and len(tokens) >= 2 and tokens[1] == "1":
            boss_lines.append(line_number)
        elif directive == "at":
            if len(tokens) < 2:
                findings.append(Finding(
                    "stage-at-invalid", relative, line_number,
                    "at directive requires an integer time",
                ))
                continue
            try:
                value = int(tokens[1])
            except ValueError:
                findings.append(Finding(
                    "stage-at-invalid", relative, line_number,
                    f"at time is not an integer: {tokens[1]}",
                ))
                continue
            at_values.append((line_number, value))
            for spawn_line in pending_spawn_lines:
                spawn_times.setdefault(value, []).append(spawn_line)
            pending_spawn_lines.clear()
            if pending_wait_line is not None:
                wait_times.setdefault(value, []).append(pending_wait_line)
                pending_wait_line = None

    for previous, current in zip(at_values, at_values[1:]):
        if current[1] < previous[1]:
            findings.append(Finding(
                "stage-at-order", relative, current[0],
                f"at value {current[1]} decreases from {previous[1]}",
            ))
    if pending_spawn_lines:
        findings.append(Finding(
            "stage-spawn-missing-at", relative, pending_spawn_lines[-1],
            "spawn group has no following at value",
        ))
    if pending_wait_line is not None:
        findings.append(Finding(
            "stage-wait-unpaired", relative, pending_wait_line,
            "wait has no following at value",
        ))
    for value, spawn_lines in spawn_times.items():
        if value not in wait_times:
            findings.append(Finding(
                "stage-wave-missing-wait", relative, spawn_lines[-1],
                f"wave at time {value} is not followed by wait",
            ))
    if len(boss_lines) != 1:
        line_number = boss_lines[1] if len(boss_lines) > 1 else max(1, len(lines))
        findings.append(Finding(
            "stage-boss-count", relative, line_number,
            f"expected exactly one 'boss 1', found {len(boss_lines)}",
        ))

    levels_path = "data/levels.txt"
    levels = _lines(root, levels_path, findings)
    significant: list[tuple[int, list[str]]] = []
    for line_number, raw in enumerate(levels, start=1):
        tokens = raw.split()
        if tokens:
            significant.append((line_number, tokens))
    file_entries = [
        (line_number, tokens)
        for line_number, tokens in significant
        if tokens[0].lower() == "file"
    ]
    next_entries = [
        (line_number, tokens)
        for line_number, tokens in significant
        if tokens[0].lower() == "next"
    ]
    if len(file_entries) != 1:
        findings.append(Finding(
            "level-file-count", levels_path, file_entries[1][0] if len(file_entries) > 1 else 1,
            f"expected exactly one stage file, found {len(file_entries)}",
        ))
    if len(next_entries) != 1 or not significant or significant[-1][1][0].lower() != "next":
        line_number = significant[-1][0] if significant else 1
        findings.append(Finding(
            "level-next", levels_path, line_number,
            "single-stage set must end with next",
        ))
    if len(file_entries) == 1 and len(next_entries) == 1:
        file_index = significant.index(file_entries[0])
        next_index = significant.index(next_entries[0])
        if next_index != file_index + 1:
            findings.append(Finding(
                "level-next", levels_path, next_entries[0][0],
                "next must immediately follow the single stage file",
            ))


def _check_animations_and_death_sounds(root: Path, findings: list[Finding]) -> None:
    for path in sorted((root / "data" / "chars").glob("*.txt")):
        relative = _relative(root, path)
        lines = path.read_text(encoding="utf-8").splitlines()
        animations: dict[str, int] = {}
        death_sounds: list[tuple[int, str]] = []
        entity_death_sounds: list[tuple[int, str]] = []
        current_animation: str | None = None

        for line_number, raw in enumerate(lines, start=1):
            tokens = raw.split()
            if not tokens:
                continue
            directive = tokens[0].lower()
            if directive == "anim" and len(tokens) >= 2:
                animation = tokens[1].casefold()
                if animation in animations:
                    findings.append(Finding(
                        "animation-duplicate", relative, line_number,
                        f"animation {tokens[1]} is already declared on line {animations[animation]}",
                    ))
                else:
                    animations[animation] = line_number
                current_animation = animation
            elif directive == "diesound" and len(tokens) >= 2 and current_animation is None:
                entity_death_sounds.append((line_number, tokens[1].replace("\\", "/").casefold()))
            elif directive == "sound" and len(tokens) >= 2 and current_animation == "death":
                death_sounds.append((line_number, tokens[1].replace("\\", "/").casefold()))

        for death_line, death_path in death_sounds:
            if any(entity_path == death_path for _, entity_path in entity_death_sounds):
                findings.append(Finding(
                    "death-sound-duplicate", relative, death_line,
                    f"death animation repeats diesound path {death_path}",
                ))


def _check_asset_count(root: Path, findings: list[Finding]) -> None:
    assets_lines = _lines(root, "ASSETS.md", findings)
    matches: list[tuple[int, int]] = []
    pattern = re.compile(r"data/sounds/\*\.wav.*?\((\d+)\s+SFX files?\)")
    for line_number, raw in enumerate(assets_lines, start=1):
        match = pattern.search(raw)
        if match:
            matches.append((line_number, int(match.group(1))))
    if len(matches) != 1:
        findings.append(Finding(
            "docs-sfx-count", "ASSETS.md", matches[1][0] if len(matches) > 1 else 1,
            "expected one data/sounds SFX count in ASSETS.md",
        ))
        return
    actual_count = len(list((root / "data" / "sounds").glob("*.wav")))
    line_number, documented_count = matches[0]
    if documented_count != actual_count:
        findings.append(Finding(
            "docs-sfx-count", "ASSETS.md", line_number,
            f"documents {documented_count} SFX files, found {actual_count}",
        ))


def check_project(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    _check_referenced_assets(root, findings)
    _check_models(root, findings)
    _check_stage_progression(root, findings)
    _check_animations_and_death_sounds(root, findings)
    _check_asset_count(root, findings)
    return findings


def check_patcher_idempotency(source: Path) -> list[Finding]:
    findings: list[Finding] = []
    source = source.resolve()
    patcher = ROOT / "tools" / "patch_openbor_controls.py"

    with tempfile.TemporaryDirectory(prefix="openbor-patcher-smoke-") as temp_dir:
        copied_source = Path(temp_dir) / "openbor"
        for relative in PATCHED_OPENBOR_FILES:
            original = source / relative
            if not original.is_file():
                findings.append(Finding(
                    "patcher-source-missing", relative, 0,
                    f"source file not found under {source}",
                ))
                continue
            destination = copied_source / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, destination)
        if findings:
            return findings

        settings = Path(temp_dir) / "settings.cfg"
        settings.write_bytes(bytes(76))
        command = [sys.executable, str(patcher), str(copied_source), str(settings)]
        first = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
        if first.returncode:
            details = first.stderr.strip() or first.stdout.strip() or f"exit code {first.returncode}"
            return [Finding("patcher-first-run", "tools/patch_openbor_controls.py", 0, details)]

        before_second = {
            relative: (copied_source / relative).read_bytes()
            for relative in PATCHED_OPENBOR_FILES
        }
        before_second["settings.cfg"] = settings.read_bytes()
        second = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
        if second.returncode:
            details = second.stderr.strip() or second.stdout.strip() or f"exit code {second.returncode}"
            return [Finding("patcher-second-run", "tools/patch_openbor_controls.py", 0, details)]
        changed = [
            relative for relative in PATCHED_OPENBOR_FILES
            if (copied_source / relative).read_bytes() != before_second[relative]
        ]
        if settings.read_bytes() != before_second["settings.cfg"]:
            changed.append("settings.cfg")
        if changed:
            findings.append(Finding(
                "patcher-not-idempotent", "tools/patch_openbor_controls.py", 0,
                "second run changed files: " + ", ".join(changed),
            ))
        else:
            print("PASS: patcher idempotency; second run changed no bytes")
    return findings


def _write(root: Path, relative: str, contents: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def _make_fixture(root: Path) -> None:
    _write(
        root,
        "data/models.txt",
        "load KIRA data/chars/kira.txt\n"
        "load FLASH data/chars/flash.txt\n"
        "know RUNNER data/chars/runner.txt\n"
        "know WARLORD data/chars/warlord.txt\n",
    )
    _write(
        root,
        "data/levels.txt",
        "maxplayers 1\nskipselect KIRA\nfile data/levels/night_run.txt\nnext\n",
    )
    _write(
        root,
        "data/levels/night_run.txt",
        "name NIGHT_RUN\n"
        "music data/music/night_drive 0\n"
        "background data/bgs/night_district.png 0.5\n"
        "panel data/bgs/street_panel.png none none\n"
        "spawn RUNNER 0\ncoords 20 100 0\nat 0\nwait\nat 0\n"
        "spawn WARLORD 0\nboss 1\ncoords 30 100 0\nat 10\nwait\nat 10\n",
    )
    _write(root, "data/chars/kira.txt", "name KIRA\nanim idle\nframe data/chars/kira.png\n")
    _write(root, "data/chars/flash.txt", "name FLASH\nanim idle\nframe data/chars/flash.png\n")
    _write(
        root,
        "data/chars/runner.txt",
        "name RUNNER\ndiesound data/sounds/runner_ko.wav\nhitflash FLASH\n"
        "anim death\nframe data/chars/runner.png\n",
    )
    _write(
        root,
        "data/chars/warlord.txt",
        "name WARLORD\ndiesound data/sounds/warlord_ko.wav\n"
        "anim death\nframe data/chars/warlord.png\n",
    )
    for relative in (
        "data/chars/kira.png",
        "data/chars/flash.png",
        "data/chars/runner.png",
        "data/chars/warlord.png",
        "data/bgs/night_district.png",
        "data/bgs/street_panel.png",
        "data/music/night_drive.wav",
    ):
        _write(root, relative, "")
    sounds = root / "data" / "sounds"
    sounds.mkdir(parents=True, exist_ok=True)
    for name in ("runner_ko.wav", "bruiser_ko.wav", "enforcer_ko.wav", "warlord_ko.wav"):
        _write(root, f"data/sounds/{name}", "")
    for index in range(15):
        _write(root, f"data/sounds/test_{index:02}.wav", "")
    _write(
        root,
        "ASSETS.md",
        "| `data/sounds/*.wav` (19 SFX files) | 22050 Hz 16-bit mono WAV |\n",
    )


def _run_self_test(name: str, expected_code: str, mutate: Callable[[Path], None]) -> bool:
    with tempfile.TemporaryDirectory(prefix="metro-vice-smoke-test-") as temp_dir:
        fixture = Path(temp_dir)
        _make_fixture(fixture)
        mutate(fixture)
        findings = check_project(fixture)
    if any(finding.code == expected_code for finding in findings):
        print(f"PASS: self-test caught {name}")
        return True
    print(f"FAIL: self-test did not catch {name} ({expected_code})")
    for finding in findings:
        print(f"  {finding.path}:{finding.line}: {finding.message}")
    return False


def run_self_tests() -> bool:
    with tempfile.TemporaryDirectory(prefix="metro-vice-smoke-valid-") as temp_dir:
        fixture = Path(temp_dir)
        _make_fixture(fixture)
        findings = check_project(fixture)
    if findings:
        print("FAIL: valid self-test fixture did not pass")
        for finding in findings:
            print(f"  {finding.path}:{finding.line}: {finding.message}")
        return False
    print("PASS: self-test valid fixture")

    def remove_asset(root: Path) -> None:
        (root / "data" / "chars" / "kira.png").unlink()

    def add_unregistered_spawn(root: Path) -> None:
        path = root / "data" / "levels" / "night_run.txt"
        path.write_text(
            path.read_text(encoding="utf-8").replace("spawn RUNNER 0", "spawn UNKNOWN 0", 1),
            encoding="utf-8",
        )

    def add_unused_model(root: Path) -> None:
        with (root / "data" / "models.txt").open("a", encoding="utf-8") as file:
            file.write("know UNUSED data/chars/unused.txt\n")
        _write(root, "data/chars/unused.txt", "name UNUSED\nanim idle\n")

    def duplicate_animation(root: Path) -> None:
        path = root / "data" / "chars" / "kira.txt"
        with path.open("a", encoding="utf-8") as file:
            file.write("anim idle\n")

    def wrong_sfx_count(root: Path) -> None:
        path = root / "ASSETS.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("(19 SFX files)", "(18 SFX files)"),
            encoding="utf-8",
        )

    def break_stage_progression(root: Path) -> None:
        path = root / "data" / "levels" / "night_run.txt"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("at 0\nwait\nat 0", "at 0\nat 0", 1), encoding="utf-8")

    def duplicate_ko_sound(root: Path) -> None:
        path = root / "data" / "chars" / "runner.txt"
        with path.open("a", encoding="utf-8") as file:
            file.write("sound data/sounds/runner_ko.wav\n")

    cases = (
        ("missing asset", "asset-missing", remove_asset),
        ("unregistered spawn", "spawn-unregistered", add_unregistered_spawn),
        ("unused registered model", "model-unused", add_unused_model),
        ("duplicate animation", "animation-duplicate", duplicate_animation),
        ("wrong SFX count", "docs-sfx-count", wrong_sfx_count),
        ("stage wave missing wait", "stage-wave-missing-wait", break_stage_progression),
        ("duplicate KO audio", "death-sound-duplicate", duplicate_ko_sound),
    )
    results = [
        _run_self_test(name, code, mutate)
        for name, code, mutate in cases
    ]
    passed = sum(results)
    print(f"Self-test summary: {passed}/{len(results)} defects caught")
    return all(results)


def _print_findings(findings: list[Finding]) -> None:
    for finding in findings:
        location = f"{finding.path}:{finding.line}" if finding.line > 0 else finding.path
        print(f"FAIL: {location}: {finding.message}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Metro Vice game data without modifying it.")
    parser.add_argument("--self-test", action="store_true", help="run isolated checker fixtures")
    parser.add_argument(
        "--openbor-source",
        type=Path,
        help="also verify patcher idempotency using a copy of this OpenBOR source checkout",
    )
    args = parser.parse_args()

    if args.self_test:
        return 0 if run_self_tests() else 1

    findings = check_project(ROOT)
    if args.openbor_source:
        findings.extend(check_patcher_idempotency(args.openbor_source))
    else:
        print("SKIP: patcher idempotency (supply --openbor-source to run this check)")

    if findings:
        _print_findings(findings)
        print(f"FAIL: {len(findings)} issue(s)")
        return 1
    print("PASS: all project smoke checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
