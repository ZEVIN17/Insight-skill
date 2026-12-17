"""List project metadata. Optionally preview headings and table headers locally."""
import argparse
from collections import Counter, deque
import csv
from datetime import datetime, timezone
from html.parser import HTMLParser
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
    "notes": set(".md .txt .rst .org .mdx .tex .docx .pptx .html .htm .rtf".split()),
}
DESIGN = re.compile("readme|overview|objective|proposal|architecture|design|roadmap|plan|立项|规划|方案|架构|设计|目标|总览")
HISTORY = re.compile("history|conversation|meeting|decision|handoff|changelog|review|progress|纪要|对话|进展|回顾|交接|复盘|记录|周报")
RESULTS = re.compile("result|report|metric|score|benchmark|evaluation|评测|结果|报告|指标")
PREFIX_BYTES = 65536


class Headings(HTMLParser):
    """Only completed title and heading elements. No network or script execution."""
    def __init__(self):
        super().__init__()
        self.items = []
        self.tag = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("title", "h1", "h2", "h3"):
            self.tag, self.parts = tag, []

    def handle_data(self, data):
        if self.tag:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if self.tag == tag:
            self.items.append("".join(self.parts))
            self.tag = None


def markdown_headings(text):
    fence = None
    for line in text.splitlines():
        if fence:
            if fence.fullmatch(line):
                fence = None
            continue
        marker = re.match(r" {0,3}(```+|~~~+)", line)
        if marker:
            run = marker[1]
            fence = re.compile(r" {0,3}%s{%d,}\s*" % (run[0], len(run)))
            continue
        heading = re.match(r" {0,3}#{1,3}[ \t]+(.+)", line)
        if heading:
            yield heading[1]


def add_outline(root, row):
    path = root / row["path"]
    ext = path.suffix.casefold()
    if ext not in (".md", ".mdx", ".html", ".htm", ".csv", ".tsv") and path.name.casefold() != "readme":
        return
    try:
        if path.is_symlink() or not path.is_file() or root not in path.resolve().parents:
            raise ValueError("path changed")
        with path.open("rb") as stream:
            raw = stream.read(PREFIX_BYTES + 1)
        partial = len(raw) > PREFIX_BYTES
        text = raw[:PREFIX_BYTES].decode("utf-8-sig", errors="replace")
        if "\x00" in text:
            raise ValueError("binary input")
        if ext in (".csv", ".tsv"):
            # Never return a data row. The caller must know these tables have headers.
            line, newline, _ = text.partition("\n")
            if partial and not newline:
                raise ValueError("incomplete header")
            cells = next(csv.reader([line], delimiter="\t" if ext == ".tsv" else ",", strict=True))
            row["columns"] = [cell[:64] for cell in cells[:16]]
            row["column_count"] = len(cells)
            return
        if ext in (".html", ".htm"):
            parser = Headings()
            parser.feed(text)
            values = parser.items
        else:
            values = markdown_headings(text.rpartition("\n")[0] if partial else text)
        titles = dict.fromkeys(" ".join(value.split())[:100] for value in values if value.strip())
        row["headings"] = list(titles)[:6]
        row["partial_outline"] = partial or len(titles) > 6
    except (OSError, ValueError, RuntimeError, AssertionError, csv.Error):
        row["outline_unavailable"] = True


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
    cli.add_argument("--outline", action="store_true",
                     help="read selected local Markdown/HTML headings and CSV/TSV first rows (assumes headers)")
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
    if args.outline:
        for rows in result["files"].values():
            for row in rows:
                add_outline(root.resolve(), row)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
