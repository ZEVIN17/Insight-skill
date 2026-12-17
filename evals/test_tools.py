"""Offline regression tests. No personal data, connector, network or model required."""
import csv
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
TOOLS = Path(os.environ.get("INSIGHT_ROOT", HERE.parent / "insight")) / "scripts"
PAIR = TOOLS / "compare_outcomes.py"
INDEX = TOOLS / "index_materials.py"


class ToolTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, name, data=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        return path

    def run_tool(self, *params, error=None, raw=False):
        before = {p.relative_to(self.root): (p.stat().st_size, p.stat().st_mtime_ns)
                  for p in self.root.rglob("*") if p.is_file()}
        result = subprocess.run([sys.executable, "-B", *map(str, params)], cwd=self.root,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(before, {p.relative_to(self.root): (p.stat().st_size, p.stat().st_mtime_ns)
                                  for p in self.root.rglob("*") if p.is_file()})
        if error is not None:
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn(error, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout if raw else json.loads(result.stdout)

    def test_project_fixture(self):
        report = self.run_tool(PAIR, HERE / "case/outcomes.csv", "--id", "qid",
                               "--group", "kind", "--columns", "lex", "rank", "section")
        overall = report["overall"]
        self.assertEqual(overall["hits"], {"lex": 6, "rank": 6, "section": 8})
        self.assertEqual(overall["exclusive_hits"], {"lex": 0, "rank": 2, "section": 3})
        self.assertEqual(report["by_group"]["scoped"]["exclusive_hits"],
                         {"lex": 0, "rank": 0, "section": 2})
        self.assertEqual(overall["oracle_union_hits"], 11)
        self.assertEqual(overall["pairs"][0]["net"], 0)
        self.assertEqual(overall["pairs"][0]["lost"], 2)
        self.assertEqual(report["by_group"]["simple"]["pairs"][0]["net"], 2)
        self.assertEqual(report["by_group"]["scoped"]["pairs"][0]["net"], -2)

    def test_brief_distinguishes_equal_and_opposite_changes(self):
        args = [PAIR, HERE / "case/outcomes.csv", "--id", "qid",
                "--group", "kind", "--columns", "lex", "rank"]
        counts = self.run_tool(*args)
        lines = self.run_tool(*args, "--brief", raw=True).splitlines()
        self.assertEqual(len(lines), 3)
        for line, (name, data) in zip(lines, [("总体", counts["overall"]),
                                             *counts["by_group"].items()]):
            self.assertIn(name, line)
            self.assertIn(f"共{data['n']}项", line)
            for column, hits in data["hits"].items():
                self.assertIn(f"{column}命中{hits}", line)
            pair = data["pairs"][0]
            self.assertIn(f"改对{pair['gained']}，改错{pair['lost']}，净变化{pair['net']:+}", line)
            self.assertIn(f"都对{pair['both_hit']}，都错{pair['both_miss']}", line)

    def test_brief_multifile_order_and_rejected_mismatch(self):
        left = self.put("a.csv", "id,hit\nx,1\ny,0")
        right = self.put("b.csv", "id,hit\ny,1\nx,1")
        third = self.put("c.csv", "id,hit\nx,0\ny,0")
        out = self.run_tool(PAIR, left, right, third, "--brief", raw=True)
        self.assertIn("a.csv改用b.csv，改对1，改错0，净变化+1", out)
        self.assertIn("b.csv改用c.csv，改对0，改错2，净变化-2", out)
        self.assertIn("a.csv改用c.csv，改对0，改错1，净变化-1", out)
        bad = self.put("bad.csv", "id,hit\nx,1\nz,0")
        self.run_tool(PAIR, left, bad, "--brief", error="ID mismatch")

    def test_reordered_ids_mixed_formats(self):
        left = self.put("a.csv", "\ufeffid,hit,split\n01,true,A\n1,0,A\nb,false,B\n")
        right = self.put("b.jsonl", '\n{"id":"b","hit":true,"split":"B"}\n'
                         '{"id":1,"hit":true,"split":"A"}\n'
                         '{"id":"01","hit":true,"split":"A"}\n')
        report = self.run_tool(PAIR, left, right, "--check", "split")["overall"]
        self.assertEqual(report["patterns"], {"01": 2, "11": 1})
        self.assertAlmostEqual(report["pairs"][0]["delta_pp"], 200 / 3, places=5)

    def test_randomized_matching(self):
        rng = random.Random(42)
        rows = [[rng.randrange(2) for _ in range(5)] for _ in range(431)]
        files = []
        for col in range(5):
            indices = list(range(len(rows)))
            rng.shuffle(indices)
            path = self.root / f"{col}/run.tsv"
            path.parent.mkdir()
            with path.open("w", newline="", encoding="utf-8") as stream:
                w = csv.writer(stream, delimiter="\t")
                w.writerow(["item", "ok"])
                w.writerows((i, rows[i][col]) for i in indices)
            files.append(path)
        report = self.run_tool(PAIR, *files, "--id", "item", "--hit", "ok")
        self.assertEqual(report["order"], [f"file{i+1}" for i in range(5)])
        summary = report["overall"]
        self.assertEqual(summary["oracle_union_hits"], sum(any(x) for x in rows))
        for i, name in enumerate(report["order"]):
            self.assertEqual(summary["exclusive_hits"][name],
                             sum(x[i] and sum(x) == 1 for x in rows))
        self.assertEqual(sum(summary["patterns"].values()), len(rows))
        self.assertEqual(len(summary["pairs"]), 10)
        for pair in summary["pairs"]:
            i, j = [report["order"].index(pair[k]) for k in ("from", "to")]
            for field, a, b in [("gained", 0, 1), ("lost", 1, 0),
                                ("both_hit", 1, 1), ("both_miss", 0, 0)]:
                self.assertEqual(pair[field], sum((r[i], r[j]) == (a, b) for r in rows))
            self.assertEqual(pair["net"], sum(r[j] - r[i] for r in rows))

    def test_missing_ids_no_implicit_intersection(self):
        a = self.put("a.csv", "id,hit\nx,1\ny,0\n")
        b = self.put("b.tsv", "id\thit\nx\t0\nz\t1\n")
        self.run_tool(PAIR, a, b, error="ID mismatch (1 missing, 1 extra)")

    def test_fail_closed_on_invalid_data(self):
        for rows, msg in [("a,1,0\na,0,1", "duplicate ID"), (",1,0", "invalid id"),
                          ("a,yes,1", "must be"), ("a,1,", "must be"), ("a,2,1", "must be"),
                          ("a,0,1,0", "column count"), ("", "no observations")]:
            with self.subTest(rows=rows):
                data = self.put("test.csv", "id,left,right\n"+rows)
                self.run_tool(PAIR, data, "--columns", "left", "right", error=msg)

    def test_bad_header_and_json(self):
        for name, content, msg in [
            ("bad.csv", "id,a,a,b\nx,1,0,1", "duplicate column"),
            ("bad.jsonl", '{"id":"x","a":0,"a":1,"b":0}', "invalid JSON"),
            ("bad.ndjson", "[1,0]", "non-object"),
            ("bad.jsonl", '{"id":false,"a":0,"b":true}', "invalid id"),
            ("bad.jsonl", '{"id":"x","a":null,"b":1}', "must be")]:
            with self.subTest(content=content):
                self.run_tool(PAIR, self.put(name, content), "--columns", "a", "b", error=msg)

    def test_group_and_metadata_mismatch(self):
        a = self.put("a.csv", "id,hit,g\nx,1,X\ny,0,Y\n")
        b = self.put("b.csv", "id,hit,g\ny,1,X\nx,0,X\n")
        for flag in ("--check", "--group"):
            self.run_tool(PAIR, a, b, flag, "g", error="inconsistent")
        self.run_tool(PAIR, a, a, "--group", "g", "--max-groups", "1", error="group limit")
        self.run_tool(PAIR, a, b, "--group", "hit", error="outcome fields")

    def test_index_filters(self):
        self.put("项目/设计.md", "contents-must-not-be-printed")
        self.put("项目/进展.md")
        self.put("项目/分数.csv")
        self.put(".env")
        self.put("secret.json")
        self.put("credentials.yaml")
        self.put("node_modules/a.js")
        self.put(".git/old.md")
        (self.root / "sub").symlink_to(self.root / "项目", target_is_directory=True)
        (self.root / "mirror.csv").symlink_to(self.root / "项目/分数.csv")
        data = self.run_tool(INDEX, self.root)
        self.assertEqual(data["matched_per_kind"], {"design": 1, "history": 1, "data": 1})
        self.assertEqual(data["skipped"]["link_or_special"], 2)
        self.assertNotIn("contents-must-not-be-printed", str(data))
        self.assertNotIn(str(self.root), str(data))
        self.assertFalse(data["scan_cut_short"])
        filtered = self.run_tool(INDEX, self.root, "--match", "设计", "--match", "分数")
        self.assertEqual(filtered["matched_per_kind"], {"design": 1, "data": 1})
        self.run_tool(INDEX, self.root / "sub", error="existing directory")

    def test_exclusive_depends_on_comparison_set(self):
        f = self.put("pairs.csv", "id,a,b,c\n1,1,0,1\n2,0,1,0")
        two = self.run_tool(PAIR, f, "--columns", "a", "b")
        self.assertEqual(two["overall"]["exclusive_hits"], {"a": 1, "b": 1})
        three = self.run_tool(PAIR, f, "--columns", "a", "b", "c", "--brief", raw=True)
        self.assertIn("a为0，b为1，c为0", three)

    def test_optional_outline(self):
        page = self.put("final.htm", "<title>New &amp; Old</title><script>'<h1>hidden</h1>'</script>"
                       "<h1>New &amp; Old</h1><h2>验证<b>条件</b></h2><p>private</p>")
        self.put("初稿.md", "\ufeff# 旧计划\n```py\n# hidden\n```\n## 变化\nprivate")
        self.put("totals.csv", 'id,"type,name",hit\nprivate,private,1')
        self.put("secret.md", "# hidden")
        (self.root / "copy.html").symlink_to(page)
        self.assertNotIn("headings", str(self.run_tool(INDEX, self.root)))
        d = self.run_tool(INDEX, self.root, "--outline")
        rows = {r["path"]: r for group in d["files"].values() for r in group}
        self.assertEqual(set(rows), {"final.htm", "初稿.md", "totals.csv"})
        self.assertEqual(rows["final.htm"]["headings"], ["New & Old", "验证条件"])
        self.assertEqual(rows["初稿.md"]["headings"], ["旧计划", "变化"])
        self.assertEqual(rows["totals.csv"]["columns"], ["id", "type,name", "hit"])
        self.assertNotIn("private", str(d))

    def test_outline_limits(self):
        self.put("long.md", "# 方案\n" + "x"*65536 + "\n# outside")
        self.put("broken.csv", '"unfinished,header\nprivate,1')
        self.put("data.tsv", "a\tb\nprivate\t1")
        d = self.run_tool(INDEX, self.root, "--outline")
        rows = {r["path"]: r for group in d["files"].values() for r in group}
        self.assertTrue(rows["long.md"]["partial_outline"])
        self.assertEqual(rows["long.md"]["headings"], ["方案"])
        self.assertTrue(rows["broken.csv"]["outline_unavailable"])
        self.assertEqual(rows["data.tsv"]["columns"], ["a", "b"])
        self.assertNotIn("private", str(d))

    def test_index_limits(self):
        for i in range(12):
            p = self.put(f"file{i}.md")
            os.utime(p, (1700000000+i, 1700000000+i))
        data = self.run_tool(INDEX, self.root, "--limit", "3")
        self.assertEqual(data["omitted_per_kind"]["notes"], 9)
        self.assertEqual([r["path"] for r in data["files"]["notes"]],
                         ["file0.md", "file10.md", "file11.md"])
        data = self.run_tool(INDEX, self.root, "--budget", "2")
        self.assertTrue(data["scan_cut_short"])
        self.assertEqual(data["entries_seen"], 2)
        self.run_tool(INDEX, self.root, "--limit", "0", error="positive")


if __name__ == "__main__":
    unittest.main()
