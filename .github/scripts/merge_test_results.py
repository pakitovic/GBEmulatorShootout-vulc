"""Merge the selected tests without replacing unrelated results or full-run dates."""

import json
from pathlib import Path
import sys


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent="  "), encoding="utf-8")


def merge_test_results(artifacts, pages):
    selected = {test["name"]: test for test in read_json(Path("tests.json"))}
    catalog = read_json(Path("emulators.json"))
    emulators_path = pages / "emulators.json"
    published_emulators = read_json(emulators_path)
    new_emulators = {}
    filenames = {spec["file"]: emulator for emulator, spec in catalog.items()}

    for artifact in artifacts.glob("*.json"):
        emulator = filenames[artifact.name]
        incoming = read_json(artifact)
        # Some emulators support only a subset of models or features.
        if not incoming["tests"] or not incoming["tests"].keys() <= selected.keys():
            raise ValueError(f"{artifact.name} must contain only selected tests")

        # The file-level date belongs to the last full suite, if one has run.
        date = incoming.pop("date")
        for result in incoming["tests"].values():
            result["date"] = date
        destination = pages / artifact.name
        if destination.exists():
            published = read_json(destination)
            published["tests"].update(incoming["tests"])
            write_json(destination, published)
        else:
            write_json(destination, incoming)
        if emulator not in published_emulators:
            new_emulators[emulator] = catalog[emulator]

    if new_emulators:
        published_emulators.update(new_emulators)
        write_json(emulators_path, published_emulators)

    tests_path = pages / "tests.json"
    tests = read_json(tests_path)
    by_name = {test["name"]: test for test in tests}
    by_name.update(selected)
    merged = list(by_name.values())
    if merged != tests:
        write_json(tests_path, merged)


def sync_upstream(upstream, pages):
    """Refresh shared results without dropping tests that only the fork runs."""
    source = read_json(upstream / "emulators.json")
    shared = {test["name"] for test in read_json(upstream / "tests.json")}
    added = {test["name"] for test in read_json(pages / "tests.json")} - shared
    for emulator, spec in read_json(pages / "emulators.json").items():
        if emulator == "vibeEmu" or emulator not in source:
            continue
        filename = spec["file"]
        if source[emulator]["file"] != filename:
            raise ValueError(f"Result filename mismatch for {emulator}")
        incoming = read_json(upstream / filename)
        destination = pages / filename
        if destination.exists():
            published = read_json(destination)
            for name, result in published["tests"].items():
                if name in added:
                    if "date" in published:
                        result.setdefault("date", published["date"])
                    incoming["tests"][name] = result
        write_json(destination, incoming)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sync-upstream"]:
        sync_upstream(Path("upstream-results"), Path("pages"))
    else:
        merge_test_results(Path("artifacts"), Path("pages"))
