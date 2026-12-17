"""离线复算 README 中的两个演示项目数据（仅需 Python 3.9+ 标准库）。"""
import csv
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent


def read_table(path):
    """读取 UTF-8 编码的 CSV 表格。"""
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def pearson_r(xs, ys):
    """计算皮尔逊相关系数。"""
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def verify_ci_queue():
    """复算 examples/ci-queue 的批次视角、时钟占比、PR 等待与反事实拆解。"""
    cycles = read_table("ci-queue/cycles.csv")
    prs = read_table("ci-queue/pr_events.csv")

    summary = {}
    for ver in ("v1", "v2"):
        vc = [r for r in cycles if r["version"] == ver]
        vp = [r for r in prs if r["version"] == ver]

        # 核验连续时间线无缝衔接
        prev_end = 0.0
        by_id = {}
        for r in vc:
            s, d, e = float(r["start_min"]), float(r["duration_min"]), float(r["end_min"])
            if abs((s + d) - e) > 1e-6 or abs(s - prev_end) > 1e-6:
                raise ValueError(f"时间线不连续: {r['cycle_id']}")
            prev_end = e
            by_id[r["cycle_id"]] = (s, d, e, r["batch_type"])

        # 核验每条 PR 排队等待口径
        for p in vp:
            sub = float(p["submit_min"])
            wait = float(p["queue_wait_min"])
            s, _, e, btype = by_id[p["active_cycle_id"]]
            if not (s <= sub <= e) or abs((e - sub) - wait) > 1e-6 or btype != p["active_batch_type"]:
                raise ValueError(f"PR 记录口径异常: {p['pr_id']}")

        durs = [float(r["duration_min"]) for r in vc]
        std_d = [float(r["duration_min"]) for r in vc if r["batch_type"] == "standard"]
        full_d = [float(r["duration_min"]) for r in vc if r["batch_type"] == "full_suite"]
        waits = [float(p["queue_wait_min"]) for p in vp]
        hit_full = sum(1 for p in vp if p["active_batch_type"] == "full_suite")

        mean_d = mean(durs)
        exact_wait = sum(d * d for d in durs) / (2.0 * sum(durs))
        cv2 = (sum((d - mean_d) ** 2 for d in durs) / len(durs)) / (mean_d ** 2)

        summary[ver] = {
            "n_cycles": len(vc),
            "full_ratio": len(full_d) / len(vc),
            "std_mean": mean(std_d),
            "full_mean": mean(full_d),
            "mean_dur": mean_d,
            "med_dur": median(durs),
            "cv2": cv2,
            "full_clock_share": sum(full_d) / sum(durs),
            "pr_full_share": hit_full / len(vp),
            "exact_wait": exact_wait,
            "obs_mean_wait": mean(waits),
            "obs_med_wait": median(waits),
            "over_4m": sum(1 for w in waits if w > 4.0) / len(vp),
            "durs": durs,
            "std_d": std_d,
            "full_d": full_d,
        }

    # 反事实拆解：混合二阶矩精确计算 E[R] = E[S^2] / (2 E[S])
    def mix_wait(std_list, full_list):
        all_d = std_list + full_list
        return sum(d * d for d in all_d) / (2.0 * sum(all_d))

    v1_std, v1_full = summary["v1"]["std_d"], summary["v1"]["full_d"]
    v2_std, v2_full = summary["v2"]["std_d"], summary["v2"]["full_d"]
    scale_std = mean(v2_std) / mean(v1_std)
    scale_full = mean(v2_full) / mean(v1_full)

    cf_only_std = mix_wait([d * scale_std for d in v1_std], v1_full)
    cf_only_full = mix_wait(v1_std, [d * scale_full for d in v1_full])
    cf_full_8m = mix_wait(v1_std, [d * (8.0 / mean(v1_full)) for d in v1_full])
    cf_full_10m = mix_wait(v1_std, [d * (10.0 / mean(v1_full)) for d in v1_full])
    cf_std_lane = sum(d * d for d in v1_std) / (2.0 * sum(v1_std))

    # v2 在 t = 1.0m 与 t = 1.8m 处的条件剩余等待（验证进度条悬崖）
    v2_durs = summary["v2"]["durs"]
    rem_1_0 = mean(d - 1.0 for d in v2_durs if d > 1.0)
    rem_1_8 = mean(d - 1.8 for d in v2_durs if d > 1.8)

    return summary, {
        "only_std_faster": cf_only_std,
        "only_full_faster": cf_only_full,
        "full_compressed_10m": cf_full_10m,
        "full_compressed_8m": cf_full_8m,
        "isolated_std_lane": cf_std_lane,
        "v2_rem_at_1_0m": rem_1_0,
        "v2_rem_at_1_8m": rem_1_8,
    }


def verify_study_flow():
    """复算 examples/study-flow 的总看板、2x2 积压拆解、相关系数反转与新手分层。"""
    rows = read_table("study-flow/learner_outcomes.csv")

    def stats(subset):
        return {
            "n": len(subset),
            "placement": mean(float(r["placement_score"]) for r in subset),
            "sess_acc": mean(float(r["session_accuracy_pct"]) for r in subset),
            "complete": 100.0 * mean(int(r["session_completed"]) for r in subset),
            "rating": mean(float(r["post_session_rating"]) for r in subset),
            "day7": mean(float(r["day7_mixed_quiz_pct"]) for r in subset),
            "d14_ret": 100.0 * mean(int(r["day14_retained"]) for r in subset),
        }

    v1 = [r for r in rows if r["version"] == "v1"]
    v2 = [r for r in rows if r["version"] == "v2"]
    v1_nb = [r for r in v1 if int(r["overdue_backlog_cards"]) == 0]
    v1_bg = [r for r in v1 if int(r["overdue_backlog_cards"]) > 0]
    v2_nb = [r for r in v2 if int(r["overdue_backlog_cards"]) == 0]
    v2_bg = [r for r in v2 if int(r["overdue_backlog_cards"]) > 0]

    r_all = pearson_r(
        [float(r["session_accuracy_pct"]) for r in rows],
        [float(r["day7_mixed_quiz_pct"]) for r in rows],
    )
    r_v2 = pearson_r(
        [float(r["session_accuracy_pct"]) for r in v2],
        [float(r["day7_mixed_quiz_pct"]) for r in v2],
    )
    r_v2_nb = pearson_r(
        [float(r["session_accuracy_pct"]) for r in v2_nb],
        [float(r["day7_mixed_quiz_pct"]) for r in v2_nb],
    )

    novice_v1_nb = [r for r in v1_nb if float(r["placement_score"]) < 50.0]
    novice_v2_nb = [r for r in v2_nb if float(r["placement_score"]) < 50.0]
    novice_v2_bg = [r for r in v2_bg if float(r["placement_score"]) < 50.0]

    return {
        "v1_all": stats(v1),
        "v2_all": stats(v2),
        "v1_no_backlog": stats(v1_nb),
        "v1_backlog": stats(v1_bg),
        "v2_no_backlog": stats(v2_nb),
        "v2_backlog": stats(v2_bg),
        "r_all": r_all,
        "r_v2": r_v2,
        "r_v2_no_backlog": r_v2_nb,
        "v2_nb_max_day7": max(float(r["day7_mixed_quiz_pct"]) for r in v2_nb),
        "novice_v1_nb": stats(novice_v1_nb),
        "novice_v2_nb": stats(novice_v2_nb),
        "novice_v2_bg": stats(novice_v2_bg),
    }


if __name__ == "__main__":
    ci, cf = verify_ci_queue()
    print("=== Example 1: CI Build Queue (examples/ci-queue) ===")
    for ver in ("v1", "v2"):
        s = ci[ver]
        print(
            f"{ver}: cycles={s['n_cycles']} (full={s['full_ratio']*100:.1f}%), "
            f"dashboard mean={s['mean_dur']:.2f}m / median={s['med_dur']:.2f}m, "
            f"std={s['std_mean']:.2f}m, full={s['full_mean']:.2f}m, "
            f"full_clock_share={s['full_clock_share']*100:.1f}%, "
            f"PR_hit_full={s['pr_full_share']*100:.1f}%, "
            f"PR_wait exact={s['exact_wait']:.2f}m / obs_mean={s['obs_mean_wait']:.2f}m / obs_med={s['obs_med_wait']:.2f}m"
        )
    print(
        f"Counterfactual E[wait]: v1={ci['v1']['exact_wait']:.2f}m -> "
        f"only standard -25%={cf['only_std_faster']:.2f}m (WORSE!), "
        f"only full -5%={cf['only_full_faster']:.2f}m, "
        f"full->10m (8-core)={cf['full_compressed_10m']:.2f}m, "
        f"full->8m (8-core)={cf['full_compressed_8m']:.2f}m, "
        f"isolated standard lane={cf['isolated_std_lane']:.2f}m"
    )
    print(
        f"v2 progress-bar cliff: E[remaining | t=1.0m]={cf['v2_rem_at_1_0m']:.2f}m -> "
        f"E[remaining | t=1.8m]={cf['v2_rem_at_1_8m']:.2f}m"
    )

    sf = verify_study_flow()
    print("\n=== Example 2: Study Flow App (examples/study-flow) ===")
    for key in ("v1_all", "v2_all", "v1_no_backlog", "v1_backlog", "v2_no_backlog", "v2_backlog"):
        s = sf[key]
        print(
            f"{key:14s} (n={s['n']:3d}): placement={s['placement']:4.1f}, "
            f"sess_acc={s['sess_acc']:4.1f}%, complete={s['complete']:4.1f}%, "
            f"rating={s['rating']:.2f}, day7={s['day7']:4.1f}%, d14_ret={s['d14_ret']:4.1f}%"
        )
    print(
        f"Correlation(session_acc, day7): overall r={sf['r_all']:+.3f}, "
        f"v2 all r={sf['r_v2']:+.3f}, within v2_no_backlog r={sf['r_v2_no_backlog']:+.3f}"
    )
    print(f"Max Day-7 score in v2_no_backlog (n=90): {sf['v2_nb_max_day7']:.1f}%")
    print(
        f"Novices (placement<50) D14 retention: "
        f"v1_no_backlog={sf['novice_v1_nb']['d14_ret']:.1f}% (n={sf['novice_v1_nb']['n']}), "
        f"v2_no_backlog={sf['novice_v2_nb']['d14_ret']:.1f}% (n={sf['novice_v2_nb']['n']}), "
        f"v2_backlog={sf['novice_v2_bg']['d14_ret']:.1f}% (n={sf['novice_v2_bg']['n']})"
    )
