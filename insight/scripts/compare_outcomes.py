"""Compare binary outcomes on exactly matched IDs in CSV, TSV or JSON Lines files."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations
import json
from pathlib import Path


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON field")
        obj[key] = value
    return obj


def read_rows(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular, non-symlink file")
    ext = path.suffix.lower()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if ext in (".jsonl", ".ndjson"):
            for line_no, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line, object_pairs_hook=unique_object)
                except ValueError as exc:
                    raise ValueError(f"invalid JSON object at line {line_no}") from exc
                if not isinstance(row, dict):
                    raise ValueError(f"non-object at line {line_no}")
                yield line_no, row
        elif ext in (".csv", ".tsv"):
            rows = csv.reader(stream, delimiter="\t" if ext == ".tsv" else ",", strict=True)
            names = next(rows, [])
            if not names or len(names) != len(set(names)) or any(not x.strip() for x in names):
                raise ValueError("empty or duplicate column name")
            for row in rows:
                if not row:
                    continue
                if len(row) != len(names):
                    raise ValueError(f"column count differs at line {rows.line_num}")
                yield rows.line_num, dict(zip(names, row))
        else:
            raise ValueError("use .csv, .tsv, .jsonl or .ndjson")


def outcome(value, line, column):
    if isinstance(value, (int, float)) and value in (0, 1):
        return int(value)
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("1", "true"):
            return 1
        if text in ("0", "false"):
            return 0
    raise ValueError(f"{column} must be 0/1 or true/false at line {line}")


def key(value, line, column):
    # Preserve leading zeroes and whitespace. Never join by row position.
    if type(value) not in (str, int) or not str(value).strip():
        raise ValueError(f"missing or invalid {column} at line {line}")
    return str(value)


def load(path, names, options):
    metadata = options.check + ([options.group] if options.group else [])
    if set(metadata + [options.id]) & set(names):
        raise ValueError("outcome fields cannot also be IDs, groups or check fields")
    data = {}
    for line, row in read_rows(path):
        ident = key(row.get(options.id), line, options.id)
        if ident in data:
            raise ValueError(f"duplicate ID at line {line}")
        attrs = tuple(key(row.get(col), line, col) for col in metadata)
        values = tuple(outcome(row.get(col), line, col) for col in names)
        data[ident] = (attrs, values)
    if not data:
        raise ValueError("no observations")
    return data


def summarize(patterns, names):
    n = sum(patterns.values())
    wins = [sum(count * bits[i] for bits, count in patterns.items()) for i in range(len(names))]
    pairs = []
    for a, b in combinations(range(len(names)), 2):
        saved = sum(c for bits, c in patterns.items() if not bits[a] and bits[b])
        lost = sum(c for bits, c in patterns.items() if bits[a] and not bits[b])
        pairs.append({"from": names[a], "to": names[b], "gained": saved, "lost": lost,
                      "both_hit": wins[a]-lost, "both_miss": n-wins[a]-saved,
                      "net": saved-lost, "delta_pp": round(100*(saved-lost)/n, 6)})
    exclusive = dict.fromkeys(names, 0)
    for bits, count in patterns.items():
        if sum(bits) == 1:
            exclusive[names[bits.index(1)]] += count
    return {"n": n, "hits": dict(zip(names, wins)), "exclusive_hits": exclusive, "pairs": pairs,
            "patterns": {"".join(map(str, k)): v for k, v in sorted(patterns.items())},
            "oracle_union_hits": n-patterns[(0,) * len(names)]}


def compare(opts):
    if len(opts.files) == 1:
        names = opts.columns or []
        if opts.hit:
            raise ValueError("for a single table use --columns, not --hit")
    else:
        if opts.columns:
            raise ValueError("--columns is for one wide table only")
        names = [p.name for p in opts.files]
        if len(set(names)) != len(names):
            names = [f"file{i+1}" for i in range(len(names))]
    if not 2 <= len(names) <= 12 or len(set(names)) != len(names):
        raise ValueError("supply 2 to 12 distinct outcome columns or prediction files")
    metadata = [opts.id] + opts.check + ([opts.group] if opts.group else [])
    if len(set(metadata)) != len(metadata):
        raise ValueError("ID, check and group fields must be distinct")
    if opts.max_groups <= 0:
        raise ValueError("--max-groups must be positive")
    data = None
    for index, path in enumerate(opts.files, 1):
        try:
            extra = load(path, opts.columns or [opts.hit or "hit"], opts)
        except (OSError, csv.Error, ValueError) as exc:
            raise ValueError(f"input {index}: {exc}") from exc
        if data is None:
            data = extra
            continue
        missing = len(data.keys() - extra.keys())
        added = len(extra.keys() - data.keys())
        if missing or added:
            raise ValueError(f"input {index}: ID mismatch ({missing} missing, {added} extra)")
        for ident, (attrs, values) in extra.items():
            prev, bits = data[ident]
            if prev != attrs:
                raise ValueError(f"input {index}: inconsistent group or check fields for matched ID")
            data[ident] = (prev, bits+values)
    counts = Counter()
    groups = defaultdict(Counter)
    for attrs, bits in data.values():
        counts[bits] += 1
        if opts.group:
            groups[attrs[-1]][bits] += 1
            if len(groups) > opts.max_groups:
                raise ValueError("group limit exceeded; choose a coarser grouping or omit --group")
    result = {"order": names, "id": opts.id, "checked": opts.check,
              "overall": summarize(counts, names)}
    if opts.group:
        result["group"] = opts.group
        result["by_group"] = {k: summarize(groups[k], names) for k in sorted(groups)}
    return result


def brief(report):
    """Render the same checked counts in a compact form for the reader."""
    def label(value):
        return json.dumps(value, ensure_ascii=False)[1:-1]

    def section(title, data):
        totals = "，".join(f"{label(k)}命中{v}" for k, v in data["hits"].items())
        lines = [f"{title}共{data['n']}项，{totals}。"]
        if len(data["hits"]) > 2:
            unique = "，".join(f"{label(k)}为{v}" for k, v in data["exclusive_hits"].items())
            lines.append(f"本次比较中只有该方案命中的项数，{unique}。")
        for pair in data["pairs"]:
            lines.append(
                f"{label(pair['from'])}改用{label(pair['to'])}，"
                f"改对{pair['gained']}，改错{pair['lost']}，净变化{pair['net']:+}。"
                f"两者都对{pair['both_hit']}，都错{pair['both_miss']}。"
            )
        return "".join(lines)

    yield section("总体", report["overall"])
    for group, data in report.get("by_group", {}).items():
        yield section(f"分组「{label(group)}」", data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", type=Path, nargs="+")
    cli.add_argument("--id", default="id", help="unique row ID field")
    cli.add_argument("--hit", help="binary field in each file, default hit")
    cli.add_argument("--columns", nargs="+", help="binary columns in one wide table")
    cli.add_argument("--check", action="append", default=[], help="metadata required to match by ID")
    cli.add_argument("--group", help="summarize by a matching categorical field")
    cli.add_argument("--max-groups", type=int, default=50)
    cli.add_argument("--brief", action="store_true",
                     help="print a compact Chinese comparison instead of JSON")
    opts = cli.parse_args()
    try:
        result = compare(opts)
    except ValueError as exc:
        cli.error(str(exc))
    if opts.brief:
        print("\n".join(brief(result)))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
