"""Bounded synthetic fixture converter; not a restricted-source ingestion tool."""
import argparse
import json
from pathlib import Path

from .lfm_health import convert, validate_partitions

MAX_BYTES = 4 * 1024 * 1024
MAX_ROWS = 10_000


def _pairs(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def _nonfinite(_value):
    raise ValueError("nonfinite JSON constant")


def convert_file(source, destination):
    """Convert local synthetic JSONL; validate all records before writing exclusively."""
    with Path(source).open("rb") as handle:
        payload = handle.read(MAX_BYTES + 1)
    if not payload or len(payload) > MAX_BYTES:
        raise ValueError("empty or oversized fixture")
    result = []
    lines = payload.decode("utf-8").splitlines()
    if len(lines) > MAX_ROWS:
        raise ValueError("too many fixture rows")
    for line in lines:
        item = json.loads(line, object_pairs_hook=_pairs, parse_constant=_nonfinite)
        if not isinstance(item, dict) or set(item) != {"dataset", "split", "data_class", "row"}:
            raise ValueError("invalid fixture envelope")
        if not isinstance(item["row"], dict):
            raise ValueError("invalid fixture row")
        try:
            result.extend(convert(item["dataset"], item["row"], item["split"],
                                  data_class=item["data_class"]))
        except (TypeError, KeyError) as exc:
            raise ValueError("invalid fixture fields") from exc
    validate_partitions(result)
    encoded = "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n"
                      for row in result)
    with Path(destination).open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(encoded)
    return len(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic", action="store_true", required=True)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        count = convert_file(args.source, args.destination)
    except (OSError, ValueError, TypeError, KeyError):
        parser.exit(1, "Fixture conversion rejected; inspect local inputs.\n")
    print(f"Converted {count} synthetic decision records")


if __name__ == "__main__":
    main()
