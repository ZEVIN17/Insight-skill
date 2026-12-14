"""List research materials without opening them. Only print file metadata to stdout."""
import argparse
from collections import Counter, deque
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat

SKIP = {"node_modules", "venv", "__pycache__", "dist", "build", "target", "vendor",
        "site-packages", "checkpoints", "weights", "cache", "wandb", "secrets",
        "credentials", "private_keys", "keychain"}
PRIVATE = re.compile(r"(^|[._-])(secrets?|credentials?|passwords?|api[_-]?keys?|id_rsa|"
                     r"keys?|cookies?|auth|access_token|private_key)([._-]|$)", re.I)
TYPES = {
    "reading": set(".pdf .bib .ris .nbib .caj .epub".split()),
    "data": set(".csv .tsv .json .jsonl .ndjson .parquet .xlsx .xls .log .arrow .feather".split()),
    "code": set(".py .ipynb .r .jl .m .sh .rs .c .cc .cpp .js .ts .sql .swift .java .go .cu".split()),
    "config": set(".toml .yaml .yml .ini .cfg".split()),
    "notes": set(".md .txt .rst .org .mdx .tex .docx .pptx .html .rtf".split()),
}
DESIGN = re.compile("readme|overview|objective|proposal|architecture|design|roadmap|plan|立项|规划|方案|架构|设计|目标|总览")
HISTORY = re.compile("history|conversation|meeting|decision|handoff|changelog|review|progress|纪要|对话|进展|回顾|交接|复盘|记录|周报")
RESULTS = re.compile("result|report|metric|score|benchmark|evaluation|评测|结果|报告|指标")


def kind(path):
    extension = path.suffix.casefold()
    group = next((k for k, suffixes in TYPES.items() if extension in suffixes), None)
    stem = path.stem.casefold()
    if group == "notes" or (not extension and stem == "readme"):
        if DESIGN.search(stem):
            return "design"
        if HISTORY.search(stem):
            return "history"
        if RESULTS.search(stem):
            return "results"
    return group


def inventory(root, terms, limit, budget):
    """Breadth first so that a deep run directory cannot hide top-level design notes."""
    queue = deque([root])
    counts, skipped = Counter(), Counter()
    selected = {}
    visited = 0
    truncated = False
    while queue:
        folder = queue.popleft()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if visited >= budget:
                        truncated = True
                        break
                    visited += 1
                    name = entry.name.casefold()
                    if name.startswith(".") or name in SKIP or PRIVATE.search(name):
                        skipped["filtered"] += 1
                        continue
                    try:
                        info = entry.stat(follow_symlinks=False)
                        path = Path(entry.path)
                        if stat.S_ISDIR(info.st_mode):
                            queue.append(path)
                            continue
                        if not stat.S_ISREG(info.st_mode):
                            skipped["link_or_special"] += 1
                            continue
                        group = kind(path)
                        if not group:
                            skipped["other_format"] += 1
                            continue
                        rel = path.relative_to(root).as_posix()
                        if terms and not any(t in rel.casefold() for t in terms):
                            skipped["unmatched"] += 1
                            continue
                        row = dict(path=rel, bytes=info.st_size,
                                   modified_utc=datetime.fromtimestamp(
                                       info.st_mtime, timezone.utc).isoformat(timespec="seconds"))
                    except (OSError, ValueError, OverflowError):
                        skipped["unreadable"] += 1
                        continue
                    counts[group] += 1
                    bucket = selected.setdefault(group, [])
                    bucket.append(row)
                    # Keep both older context and recent activity, bounded even on large trees.
                    if len(bucket) > limit:
                        bucket.sort(key=lambda x: (x["modified_utc"], x["path"]))
                        bucket.pop(limit // 3)
        except OSError:
            if folder == root:
                raise
            skipped["unreadable"] += 1
        if truncated:
            break
    for values in selected.values():
        values.sort(key=lambda x: (x["modified_utc"], x["path"]))
    return {"entries_seen": visited, "scan_cut_short": truncated,
            "skipped": dict(skipped), "matched_per_kind": dict(counts),
            "omitted_per_kind": {k: v-len(selected[k]) for k, v in counts.items()},
            "files": selected}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path, help="authorized project directory")
    cli.add_argument("--match", action="append", default=[], help="path substring, repeat for OR")
    cli.add_argument("--limit", type=int, default=8, help="examples per file category")
    cli.add_argument("--budget", type=int, default=20000, help="maximum entries visited")
    args = cli.parse_args()
    root = args.root.expanduser()
    if root.is_symlink() or not root.is_dir():
        cli.error("root must be an existing directory, not a symlink")
    if args.limit < 1 or args.budget < 1:
        cli.error("limit and budget must be positive")
    try:
        result = inventory(root.resolve(), [t.casefold() for t in args.match],
                           args.limit, args.budget)
    except OSError as exc:
        cli.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
