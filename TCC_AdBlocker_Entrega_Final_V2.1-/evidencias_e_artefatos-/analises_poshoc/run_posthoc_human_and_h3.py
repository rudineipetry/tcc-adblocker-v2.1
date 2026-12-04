"""Analises pos-hoc exploratorias (a, b, c, d) sobre dados ja congelados da V2.

Regra 2 e 3: Nao modifica modelo congelado, gold_consensus.csv, eval_v2.lock,
eval_gold_v2.json nem vereditos H1/H2/H3. Tudo aqui e estritamente pos-hoc exploratorio.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_curve

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from eval.baselines import predict_b1_domain_list, predict_b2_regex  # noqa: E402
from eval.baselines_v2 import predict_b5_url_rules  # noqa: E402
from eval.eval_v2 import score_records_from_model_json  # noqa: E402
from eval.metrics import compute_binary_metrics  # noqa: E402
from eval.stats import (  # noqa: E402
    cluster_bootstrap_by_family,
    horvitz_thompson_binary_metrics,
    wilson_ci,
)
from labeling.kappa import cohens_kappa  # noqa: E402
from labeling.rules import load_domain_list, normalize_blocklist  # noqa: E402

OUT_DIR = REPO_ROOT / "analysis_posthoc" / "outputs"


def _load_frozen_inputs() -> dict[str, Any]:
    with (REPO_ROOT / "data" / "splits" / "gold_v2_sampling_meta.csv").open(
        "r", encoding="utf-8", newline=""
    ) as fh:
        meta_rows = list(csv.DictReader(fh))

    with (REPO_ROOT / "data" / "labels" / "gold_v2_sample_blind.csv").open(
        "r", encoding="utf-8", newline=""
    ) as fh:
        blind_map = {r["id"]: r for r in csv.DictReader(fh)}

    with (REPO_ROOT / "data" / "labels" / "labels_r1.csv").open(
        "r", encoding="utf-8", newline=""
    ) as fh:
        r1_map = {r["id"]: int(r["label"]) for r in csv.DictReader(fh)}

    with (REPO_ROOT / "data" / "labels" / "labels_r2.csv").open(
        "r", encoding="utf-8", newline=""
    ) as fh:
        r2_map = {r["id"]: int(r["label"]) for r in csv.DictReader(fh)}

    with (REPO_ROOT / "data" / "labels" / "gold_consensus.csv").open(
        "r", encoding="utf-8", newline=""
    ) as fh:
        cons_rows = {r["id"]: r for r in csv.DictReader(fh)}

    rec_by_eid: dict[str, dict[str, Any]] = {}
    with gzip.open(REPO_ROOT / "data" / "raw" / "crawl_v2.jsonl.gz", "rt", encoding="utf-8") as gz:
        for line in gz:
            rec = json.loads(line)
            rec_by_eid[str(rec["element_id"])] = rec

    ordered_records = [rec_by_eid[str(m["element_id"])] for m in meta_rows]
    model_data = json.loads((REPO_ROOT / "models" / "model.json").read_text(encoding="utf-8"))
    blocklist = normalize_blocklist(
        load_domain_list(REPO_ROOT / "data" / "labels" / "betting_domains.csv")
    )

    probs = score_records_from_model_json(ordered_records, model_data)
    threshold = float(model_data["classifier"]["threshold"])
    y_b1 = [predict_b1_domain_list(rec, blocklist) for rec in ordered_records]
    y_b2 = [predict_b2_regex(rec) for rec in ordered_records]
    y_b4_frozen = [1 if float(p) >= threshold else 0 for p in probs]
    y_b5 = [predict_b5_url_rules(rec) for rec in ordered_records]

    return {
        "meta_rows": meta_rows,
        "blind_map": blind_map,
        "r1_map": r1_map,
        "r2_map": r2_map,
        "cons_rows": cons_rows,
        "ordered_records": ordered_records,
        "probs": probs.tolist(),
        "frozen_threshold": threshold,
        "y_b1": y_b1,
        "y_b2": y_b2,
        "y_b4_frozen": y_b4_frozen,
        "y_b5": y_b5,
    }


def _eval_subset(
    *,
    y_true: list[int],
    y_pred: list[int],
    y_prob: list[float] | None,
    pi: list[float],
    families: list[str],
    compute_ht: bool = True,
    n_boot: int = 1000,
    seed: int = 42,
) -> dict[str, Any]:
    raw = compute_binary_metrics(y_true, y_pred, y_prob=y_prob)
    tp = int(raw["tp"])
    fp = int(raw["fp"])
    wil = wilson_ci(tp, tp + fp)
    out: dict[str, Any] = {
        "n": len(y_true),
        "positives": int(sum(y_true)),
        "negatives": int(len(y_true) - sum(y_true)),
        "prevalence": float(sum(y_true) / len(y_true)) if y_true else 0.0,
        "tp": tp,
        "fp": fp,
        "tn": int(raw["tn"]),
        "fn": int(raw["fn"]),
        "precision_defined": (tp + fp) > 0,
        "precision": float(tp / (tp + fp)) if (tp + fp) > 0 else None,
        "precision_wilson_ci95": [wil["low"], wil["high"]],
        "recall": float(raw["recall"]),
        "f1": float(raw["f1"]),
        "fpr": float(raw["fpr"]),
        "pr_auc": float(raw["pr_auc"]) if raw["pr_auc"] is not None else None,
        "cluster_bootstrap_unweighted": cluster_bootstrap_by_family(
            y_true, y_pred, families, inclusion_probs=None, n_boot=n_boot, seed=seed
        ),
    }
    if compute_ht:
        out["horvitz_thompson"] = horvitz_thompson_binary_metrics(y_true, y_pred, pi)
        out["cluster_bootstrap_weighted"] = cluster_bootstrap_by_family(
            y_true, y_pred, families, inclusion_probs=pi, n_boot=n_boot, seed=seed
        )
    return out


def _bootstrap_pr_auc_by_family(
    y_true: list[int],
    y_prob: list[float],
    families: list[str],
    n_boot: int = 1000,
    seed: int = 42,
) -> dict[str, Any]:
    fam_groups: dict[str, list[int]] = defaultdict(list)
    for idx, fam in enumerate(families):
        fam_groups[fam].append(idx)
    fam_names = sorted(fam_groups.keys())
    m = len(fam_names)
    yt_arr = np.asarray(y_true, dtype=int)
    yp_arr = np.asarray(y_prob, dtype=float)
    obs = float(average_precision_score(yt_arr, yp_arr)) if len(set(y_true)) > 1 else None

    rng = np.random.default_rng(seed)
    vals: list[float] = []
    for _ in range(n_boot):
        draw = rng.integers(0, m, size=m)
        idxs: list[int] = []
        for d in draw:
            idxs.extend(fam_groups[fam_names[int(d)]])
        yt_b = yt_arr[idxs]
        yp_b = yp_arr[idxs]
        if int(yt_b.sum()) == 0 or int(yt_b.sum()) == len(yt_b):
            continue
        vals.append(float(average_precision_score(yt_b, yp_b)))

    arr = np.asarray(vals, dtype=float)
    return {
        "estimate": obs,
        "mean": float(np.mean(arr)) if len(arr) else None,
        "low": float(np.percentile(arr, 2.5)) if len(arr) else None,
        "high": float(np.percentile(arr, 97.5)) if len(arr) else None,
        "valid_replicates": len(vals),
        "n_boot": n_boot,
        "n_families": m,
    }


def run_task_a_sensitivity(data: dict[str, Any]) -> dict[str, Any]:
    meta_rows = data["meta_rows"]
    r1_map = data["r1_map"]
    r2_map = data["r2_map"]
    cons_rows = data["cons_rows"]
    probs = data["probs"]
    y_b2 = data["y_b2"]
    y_b4_frz = data["y_b4_frozen"]
    y_b5 = data["y_b5"]

    ids = [m["id"] for m in meta_rows]
    pi_all = [float(m["pi"]) for m in meta_rows]
    fam_all = [str(m["family_id"]) for m in meta_rows]

    agreed_idx = [i for i, rid in enumerate(ids) if r1_map[rid] == r2_map[rid]]
    y_cons = [int(cons_rows[rid]["label"]) for rid in ids]
    y_r1 = [r1_map[rid] for rid in ids]
    y_r2 = [r2_map[rid] for rid in ids]
    # (iv) os 49 positivos originados da adjudicacao de divergencias tratados como negativos (0)
    y_adj49_neg = [y_cons[i] if r1_map[ids[i]] == r2_map[ids[i]] else 0 for i in range(len(ids))]

    scenarios = [
        (
            "i_agreed_only_227",
            "Somente 227 acordos (66 pos / 161 neg; exclui 73 divergencias)",
            agreed_idx,
            [y_cons[i] for i in agreed_idx],
            False,
        ),
        (
            "ii_r1_Rudinei_300",
            "Apenas R1 (Rudinei, N=300: 127 pos / 173 neg)",
            list(range(len(ids))),
            y_r1,
            True,
        ),
        (
            "ii_r2_joao_300",
            "Apenas R2 (Joao, N=300: 78 pos / 222 neg)",
            list(range(len(ids))),
            y_r2,
            True,
        ),
        (
            "iii_consensus_original_300",
            "Consenso original V2 (N=300: 115 pos / 185 neg)",
            list(range(len(ids))),
            y_cons,
            True,
        ),
        (
            "iv_adj49_as_neg_300",
            "49 positivos adjudicados tratados como negativos (N=300: 66 pos / 234 neg)",
            list(range(len(ids))),
            y_adj49_neg,
            True,
        ),
    ]

    # Pre-computar limiares exploratorios para contexto de B4 junto ao limiar congelado
    y_b4_t05 = [1 if p >= 0.50 else 0 for p in probs]
    y_b4_t095 = [1 if p >= 0.95 else 0 for p in probs]

    results: dict[str, Any] = {}
    csv_rows: list[dict[str, Any]] = []
    for key, desc, idxs, y_true, do_ht in scenarios:
        pi_s = [pi_all[i] for i in idxs]
        fam_s = [fam_all[i] for i in idxs]
        prob_s = [probs[i] for i in idxs]
        b2_s = [y_b2[i] for i in idxs]
        b4_frz_s = [y_b4_frz[i] for i in idxs]
        b4_05_s = [y_b4_t05[i] for i in idxs]
        b4_95_s = [y_b4_t095[i] for i in idxs]
        b5_s = [y_b5[i] for i in idxs]

        sc_out = {
            "description": desc,
            "n": len(idxs),
            "positives": int(sum(y_true)),
            "negatives": int(len(y_true) - sum(y_true)),
            "prevalence": float(sum(y_true) / len(y_true)),
            "B2": _eval_subset(
                y_true=y_true, y_pred=b2_s, y_prob=None, pi=pi_s, families=fam_s, compute_ht=do_ht
            ),
            "B4_frozen_0_999978": _eval_subset(
                y_true=y_true,
                y_pred=b4_frz_s,
                y_prob=prob_s,
                pi=pi_s,
                families=fam_s,
                compute_ht=do_ht,
            ),
            "B4_exploratory_0_95": _eval_subset(
                y_true=y_true,
                y_pred=b4_95_s,
                y_prob=prob_s,
                pi=pi_s,
                families=fam_s,
                compute_ht=do_ht,
            ),
            "B4_exploratory_0_50": _eval_subset(
                y_true=y_true,
                y_pred=b4_05_s,
                y_prob=prob_s,
                pi=pi_s,
                families=fam_s,
                compute_ht=do_ht,
            ),
            "B5": _eval_subset(
                y_true=y_true, y_pred=b5_s, y_prob=None, pi=pi_s, families=fam_s, compute_ht=do_ht
            ),
        }
        sc_out["B4_pr_auc_bootstrap_family"] = _bootstrap_pr_auc_by_family(
            y_true, prob_s, fam_s, n_boot=1000, seed=42
        )
        results[key] = sc_out

        for m_name in (
            "B2",
            "B4_frozen_0_999978",
            "B4_exploratory_0_95",
            "B4_exploratory_0_50",
            "B5",
        ):
            m = sc_out[m_name]
            csv_rows.append(
                {
                    "scenario": key,
                    "n": sc_out["n"],
                    "positives": sc_out["positives"],
                    "prevalence": round(sc_out["prevalence"], 6),
                    "model": m_name,
                    "tp": m["tp"],
                    "fp": m["fp"],
                    "tn": m["tn"],
                    "fn": m["fn"],
                    "precision": round(m["precision"], 6) if m["precision"] is not None else "",
                    "recall": round(m["recall"], 6),
                    "f1": round(m["f1"], 6),
                    "fpr": round(m["fpr"], 6),
                    "pr_auc": round(m["pr_auc"], 6) if m["pr_auc"] is not None else "",
                }
            )

    (OUT_DIR / "sensitivity_labels.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with (OUT_DIR / "sensitivity_labels.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    return results


def run_task_b_pr_and_thresholds(data: dict[str, Any]) -> dict[str, Any]:
    meta_rows = data["meta_rows"]
    cons_rows = data["cons_rows"]
    probs = data["probs"]
    y_b2 = data["y_b2"]
    y_b5 = data["y_b5"]

    ids = [m["id"] for m in meta_rows]
    y_true = [int(cons_rows[rid]["label"]) for rid in ids]
    pi = [float(m["pi"]) for m in meta_rows]
    families = [str(m["family_id"]) for m in meta_rows]
    strata = [str(m["stratum"]) for m in meta_rows]

    # 1. Curva PR completa
    prec_arr, rec_arr, thr_arr = precision_recall_curve(y_true, probs)
    curve_rows = []
    curve_exact: list[tuple[float, float, float, float]] = []
    for p, r, t in zip(prec_arr[:-1], rec_arr[:-1], thr_arr, strict=True):
        f1 = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
        curve_exact.append((float(f1), float(p), float(r), float(t)))
        curve_rows.append(
            {
                "threshold": round(float(t), 8),
                "precision": round(float(p), 6),
                "recall": round(float(r), 6),
                "f1": round(float(f1), 6),
            }
        )
    with (OUT_DIR / "b4_pr_curve.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["threshold", "precision", "recall", "f1"])
        w.writeheader()
        w.writerows(curve_rows)

    # 2. Chance baseline (prevalences) & PR-AUC by stratum + family bootstrap CI
    rand_idxs = [i for i, s in enumerate(strata) if s == "random"]
    tri_idxs = [i for i, s in enumerate(strata) if s == "neutral_triage"]

    pr_auc_global = _bootstrap_pr_auc_by_family(y_true, probs, families, n_boot=1000, seed=42)
    pr_auc_rand = _bootstrap_pr_auc_by_family(
        [y_true[i] for i in rand_idxs],
        [probs[i] for i in rand_idxs],
        [families[i] for i in rand_idxs],
        n_boot=1000,
        seed=42,
    )
    pr_auc_tri = _bootstrap_pr_auc_by_family(
        [y_true[i] for i in tri_idxs],
        [probs[i] for i in tri_idxs],
        [families[i] for i in tri_idxs],
        n_boot=1000,
        seed=42,
    )

    prev_global = sum(y_true) / len(y_true)
    prev_rand = sum(y_true[i] for i in rand_idxs) / len(rand_idxs)
    prev_tri = sum(y_true[i] for i in tri_idxs) / len(tri_idxs)
    ht_b4_base = horvitz_thompson_binary_metrics(y_true, data["y_b4_frozen"], pi)

    # 3. Limiares alternativos + pontos equivalentes a B2 e B5
    sorted_probs_desc = sorted(probs, reverse=True)
    # Limiares para igualar orcamento de disparos de B2 (k=8) e B5 (k=26)
    thr_k8 = sorted_probs_desc[7]  # 8o maior escore
    thr_k26 = sorted_probs_desc[25]  # 26o maior escore
    # Limiares para igualar revocacao de B2 (7 TP) e B5 (24 TP)
    pos_probs_desc = sorted([probs[i] for i in range(len(y_true)) if y_true[i] == 1], reverse=True)
    thr_rec_b2 = pos_probs_desc[6]  # 7o positivo
    thr_rec_b5 = pos_probs_desc[23]  # 24o positivo

    # Melhor F1 pos-hoc na curva (usando limiar exato em precisao dupla, apenas descritivo)
    best_f1_exact = max(curve_exact, key=lambda tup: (tup[0], tup[1]))
    thr_best_f1 = float(best_f1_exact[3])

    threshold_specs = [
        (
            "frozen_0_999978",
            float(data["frozen_threshold"]),
            "Limiar congelado oficial V2 (0 disparos)",
        ),
        (
            "match_B2_budget_k8",
            float(thr_k8),
            "Ponto equivalente ao orcamento de B2 (top-8 disparos de B4)",
        ),
        ("match_B2_recall_7tp", float(thr_rec_b2), "Ponto equivalente a revocacao de B2 (7 TP)"),
        ("thr_0_98", 0.98, "Limiar exploratorio 0,98"),
        ("thr_0_95", 0.95, "Limiar exploratorio 0,95"),
        (
            "match_B5_budget_k26",
            float(thr_k26),
            "Ponto equivalente ao orcamento de B5 (top-26 disparos de B4)",
        ),
        ("match_B5_recall_24tp", float(thr_rec_b5), "Ponto equivalente a revocacao de B5 (24 TP)"),
        ("thr_0_90", 0.90, "Limiar exploratorio 0,90"),
        ("thr_0_80", 0.80, "Limiar exploratorio 0,80"),
        ("thr_0_50", 0.50, "Limiar canonico 0,50"),
        (
            "max_f1_oracle_descriptive",
            thr_best_f1,
            "Maximo F1 descritivo na amostra (nao selecionavel)",
        ),
        ("thr_0_20", 0.20, "Limiar exploratorio 0,20"),
    ]

    thresholds_eval: list[dict[str, Any]] = []
    for name, thr, label_desc in threshold_specs:
        preds = [1 if p >= thr else 0 for p in probs]
        ev = _eval_subset(
            y_true=y_true,
            y_pred=preds,
            y_prob=probs,
            pi=pi,
            families=families,
            compute_ht=True,
            n_boot=1000,
            seed=42,
        )
        thresholds_eval.append({"id": name, "threshold": thr, "description": label_desc, **ev})

    baselines_ref = {
        "B2": _eval_subset(
            y_true=y_true,
            y_pred=y_b2,
            y_prob=None,
            pi=pi,
            families=families,
            compute_ht=True,
            n_boot=1000,
            seed=42,
        ),
        "B5": _eval_subset(
            y_true=y_true,
            y_pred=y_b5,
            y_prob=None,
            pi=pi,
            families=families,
            compute_ht=True,
            n_boot=1000,
            seed=42,
        ),
    }

    # Plot figura exploratoria da curva PR
    fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=160)
    ax.plot(
        rec_arr,
        prec_arr,
        color="#1d4ed8",
        linewidth=2.0,
        label=f"B4 (M3) | PR-AUC = {pr_auc_global['estimate']:.4f}".replace(".", ","),
    )
    ax.axhline(
        prev_global,
        color="#64748b",
        linestyle="--",
        linewidth=1.2,
        label=f"Acaso (prevalência amostra = {prev_global:.4f})".replace(".", ","),
    )
    b2_m = baselines_ref["B2"]
    b5_m = baselines_ref["B5"]
    ax.scatter(
        [b2_m["recall"]],
        [b2_m["precision"]],
        color="#d97706",
        s=70,
        marker="s",
        zorder=5,
        label=f"B2 (R={b2_m['recall']:.4f}, P={b2_m['precision']:.4f})".replace(".", ","),
    )
    ax.scatter(
        [b5_m["recall"]],
        [b5_m["precision"]],
        color="#059669",
        s=80,
        marker="^",
        zorder=5,
        label=f"B5 (R={b5_m['recall']:.4f}, P={b5_m['precision']:.4f})".replace(".", ","),
    )
    t05_m = next(x for x in thresholds_eval if x["id"] == "thr_0_50")
    ax.scatter(
        [t05_m["recall"]],
        [t05_m["precision"]],
        color="#dc2626",
        s=65,
        marker="o",
        zorder=5,
        label=f"B4 @ 0,50 (R={t05_m['recall']:.4f}, P={t05_m['precision']:.4f})".replace(".", ","),
    )
    from matplotlib.ticker import FuncFormatter

    _pt_dec1 = FuncFormatter(lambda val, _pos: f"{val:.1f}".replace(".", ","))
    ax.xaxis.set_major_formatter(_pt_dec1)
    ax.yaxis.set_major_formatter(_pt_dec1)
    ax.set_xlim(0.0, 1.02)
    ax.set_ylim(0.0, 1.05)
    ax.set_xlabel("Revocação (conjunto consensual humano, N = 300)")
    ax.set_ylabel("Precisão")
    ax.set_title("Análise Pós-Hoc Exploratória: Curva Precisão-Revocação de B4 vs. B2 e B5")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper right", fontsize=8, frameon=True)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_posthoc_pr_curve.png")
    plt.close(fig)

    out = {
        "chance_baselines": {
            "sample_300_prevalence": prev_global,
            "random_stratum_100_prevalence": prev_rand,
            "neutral_triage_200_prevalence": prev_tri,
            "horvitz_thompson_pool_prevalence": ht_b4_base["estimated_prevalence"],
            "dev_weak_prevalence": 515.0 / 25844.0,
        },
        "pr_auc_with_family_bootstrap_1000": {
            "global_300": {
                **pr_auc_global,
                "gain_over_chance": (pr_auc_global["estimate"] - prev_global)
                if pr_auc_global["estimate"] is not None
                else None,
            },
            "random_stratum_100": {
                **pr_auc_rand,
                "gain_over_chance": (pr_auc_rand["estimate"] - prev_rand)
                if pr_auc_rand["estimate"] is not None
                else None,
            },
            "neutral_triage_200": {
                **pr_auc_tri,
                "gain_over_chance": (pr_auc_tri["estimate"] - prev_tri)
                if pr_auc_tri["estimate"] is not None
                else None,
            },
        },
        "baselines_comparison": baselines_ref,
        "b4_alternative_thresholds": thresholds_eval,
        "tie_notes": {
            "match_B5_budget_k26_vs_match_B5_recall_24tp": {
                "thr_k26": float(thr_k26),
                "thr_rec_b5_24tp": float(thr_rec_b5),
                "exact_tie": abs(float(thr_k26) - float(thr_rec_b5)) < 1e-15,
                "tied_item_ids": [
                    ids[i] for i, p in enumerate(probs) if abs(float(p) - float(thr_k26)) < 1e-12
                ],
                "tied_item_labels": [
                    int(y_true[i])
                    for i, p in enumerate(probs)
                    if abs(float(p) - float(thr_k26)) < 1e-12
                ],
            }
        },
    }
    (OUT_DIR / "b4_pr_and_thresholds.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out


def run_task_c_duplicates(data: dict[str, Any]) -> dict[str, Any]:
    meta_rows = data["meta_rows"]
    blind_map = data["blind_map"]
    r1_map = data["r1_map"]
    r2_map = data["r2_map"]
    cons_rows = data["cons_rows"]
    probs = data["probs"]
    y_b2 = data["y_b2"]
    y_b5 = data["y_b5"]

    ids = [m["id"] for m in meta_rows]
    y_cons = [int(cons_rows[rid]["label"]) for rid in ids]
    y_r1 = [r1_map[rid] for rid in ids]
    y_r2 = [r2_map[rid] for rid in ids]
    families = [str(m["family_id"]) for m in meta_rows]
    pi = [float(m["pi"]) for m in meta_rows]

    # Contagens de duplicatas
    eids = [m["element_id"] for m in meta_rows]
    nd_groups = [m["near_dup_group_id"] for m in meta_rows]
    dom_text = [(m["page_domain"], blind_map[m["id"]]["visible_text"]) for m in meta_rows]
    dom_text_nonempty = [
        (m["page_domain"], blind_map[m["id"]]["visible_text"])
        if blind_map[m["id"]]["visible_text"].strip()
        else ("__UNIQUE_EMPTY__", m["id"])
        for m in meta_rows
    ]
    exact_func = [
        (
            m["page_domain"],
            blind_map[m["id"]]["visible_text"],
            blind_map[m["id"]]["dest_host"],
            blind_map[m["id"]]["dest_path"],
        )
        for m in meta_rows
    ]

    def _group_stats(keys: list[Any], name: str) -> dict[str, Any]:
        by_k: dict[Any, list[int]] = defaultdict(list)
        for i, k in enumerate(keys):
            by_k[k].append(i)
        multi = {k: idxs for k, idxs in by_k.items() if len(idxs) > 1}
        conflicting = {}
        for k, idxs in multi.items():
            lbls = [y_cons[i] for i in idxs]
            if len(set(lbls)) > 1:
                conflicting[str(k)] = [
                    {
                        "id": ids[i],
                        "label_cons": y_cons[i],
                        "r1": y_r1[i],
                        "r2": y_r2[i],
                        "domain": meta_rows[i]["page_domain"],
                        "text": blind_map[ids[i]]["visible_text"][:80],
                        "dest_host": blind_map[ids[i]]["dest_host"],
                        "dest_path": blind_map[ids[i]]["dest_path"][:80],
                    }
                    for i in idxs
                ]
        return {
            "definition": name,
            "total_items": len(keys),
            "unique_groups": len(by_k),
            "redundant_items": len(keys) - len(by_k),
            "groups_with_ge2_items": len(multi),
            "conflicting_consensus_groups": conflicting,
        }

    dup_summary = {
        "element_id": _group_stats(eids, "element_id exato"),
        "near_dup_group_id": _group_stats(nd_groups, "near_dup_group_id (corpus_v2_weak_dedup)"),
        "domain_visible_text_all": _group_stats(
            dom_text, "(page_domain, visible_text) incluindo texto vazio"
        ),
        "domain_visible_text_nonempty": _group_stats(
            dom_text_nonempty, "(page_domain, visible_text) apenas texto nao vazio"
        ),
        "exact_functional": _group_stats(
            exact_func, "(page_domain, visible_text, dest_host, dest_path)"
        ),
    }

    # Exportar lista detalhada de todos os grupos near_dup duplicados + conflitos de (domain, text)
    dup_csv_rows: list[dict[str, Any]] = []
    by_nd: dict[str, list[int]] = defaultdict(list)
    for i, g in enumerate(nd_groups):
        by_nd[g].append(i)
    for g, idxs in sorted(by_nd.items(), key=lambda x: (-len(x[1]), x[0])):
        if len(idxs) > 1:
            conflict = len({y_cons[i] for i in idxs}) > 1
            for i in idxs:
                dup_csv_rows.append(
                    {
                        "group_type": "near_dup_group_id",
                        "group_key": g,
                        "group_size": len(idxs),
                        "has_label_conflict": int(conflict),
                        "id": ids[i],
                        "page_domain": meta_rows[i]["page_domain"],
                        "stratum": meta_rows[i]["stratum"],
                        "label_r1": y_r1[i],
                        "label_r2": y_r2[i],
                        "label_consensus": y_cons[i],
                        "b2_pred": y_b2[i],
                        "b5_pred": y_b5[i],
                        "b4_prob": round(probs[i], 6),
                        "visible_text": blind_map[ids[i]]["visible_text"][:100],
                        "dest_host": blind_map[ids[i]]["dest_host"],
                        "dest_path": blind_map[ids[i]]["dest_path"][:100],
                    }
                )
    with (OUT_DIR / "duplicates_details.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dup_csv_rows[0].keys()))
        w.writeheader()
        w.writerows(dup_csv_rows)

    # Impacto nas metricas sob 4 esquemas de desduplicacao
    def _eval_view(
        label_list: list[int], keep_idxs: list[int], name: str, desc: str
    ) -> dict[str, Any]:
        yt = [label_list[i] for i in keep_idxs]
        yr1 = [y_r1[i] for i in keep_idxs]
        yr2 = [y_r2[i] for i in keep_idxs]
        pr = [probs[i] for i in keep_idxs]
        b2 = [y_b2[i] for i in keep_idxs]
        b5 = [y_b5[i] for i in keep_idxs]
        fam = [families[i] for i in keep_idxs]
        pi_s = [pi[i] for i in keep_idxs]
        kres = cohens_kappa(yr1, yr2)
        b4_05 = [1 if p >= 0.50 else 0 for p in pr]
        b4_95 = [1 if p >= 0.95 else 0 for p in pr]
        return {
            "id": name,
            "description": desc,
            "n": len(keep_idxs),
            "positives": int(sum(yt)),
            "negatives": int(len(yt) - sum(yt)),
            "prevalence": float(sum(yt) / len(yt)),
            "kappa": float(kres["kappa"]),
            "observed_agreement": float(kres["observed_agreement"]),
            "B2": _eval_subset(
                y_true=yt, y_pred=b2, y_prob=None, pi=pi_s, families=fam, compute_ht=False
            ),
            "B4_pr_auc": _bootstrap_pr_auc_by_family(yt, pr, fam, n_boot=1000, seed=42),
            "B4_exploratory_0_95": _eval_subset(
                y_true=yt, y_pred=b4_95, y_prob=pr, pi=pi_s, families=fam, compute_ht=False
            ),
            "B4_exploratory_0_50": _eval_subset(
                y_true=yt, y_pred=b4_05, y_prob=pr, pi=pi_s, families=fam, compute_ht=False
            ),
            "B5": _eval_subset(
                y_true=yt, y_pred=b5, y_prob=None, pi=pi_s, families=fam, compute_ht=False
            ),
        }

    # Indices keep_first para near_dup_group_id (ordem V2_001..V2_300)
    seen_nd: dict[str, int] = {}
    keep_nd_first: list[int] = []
    for i, g in enumerate(nd_groups):
        if g not in seen_nd:
            seen_nd[g] = i
            keep_nd_first.append(i)

    # Versao conservadora (0 se grupo conflita) e permissiva (1 se grupo conflita)
    y_cons_min = list(y_cons)
    y_cons_max = list(y_cons)
    for _g, idxs in by_nd.items():
        if len(idxs) > 1:
            mn = min(y_cons[i] for i in idxs)
            mx = max(y_cons[i] for i in idxs)
            for i in idxs:
                y_cons_min[i] = mn
                y_cons_max[i] = mx

    seen_ne: set[Any] = set()
    keep_nonempty_dom_txt: list[int] = []
    for i, k in enumerate(dom_text_nonempty):
        if k not in seen_ne:
            seen_ne.add(k)
            keep_nonempty_dom_txt.append(i)

    seen_dt: set[Any] = set()
    keep_all_dom_txt: list[int] = []
    for i, k in enumerate(dom_text):
        if k not in seen_dt:
            seen_dt.add(k)
            keep_all_dom_txt.append(i)

    impact = [
        _eval_view(y_cons, list(range(len(ids))), "full_300", "Amostra completa original (N=300)"),
        _eval_view(
            y_cons,
            keep_nd_first,
            "dedup_near_dup_first_284",
            "Um item por near_dup_group_id mantendo 1a ocorrencia (N=284)",
        ),
        _eval_view(
            y_cons_min,
            keep_nd_first,
            "dedup_near_dup_conservative_284",
            "Um item por near_dup_group_id com conflito resolvido para 0 (N=284)",
        ),
        _eval_view(
            y_cons_max,
            keep_nd_first,
            "dedup_near_dup_inclusive_284",
            "Um item por near_dup_group_id com conflito resolvido para 1 (N=284)",
        ),
        _eval_view(
            y_cons,
            keep_nonempty_dom_txt,
            "dedup_nonempty_domain_text",
            "Remove duplicatas exatas (page_domain, visible_text) com texto nao vazio",
        ),
        _eval_view(
            y_cons,
            keep_all_dom_txt,
            "dedup_all_domain_text_247",
            "Remove todas duplicatas (page_domain, visible_text) incluindo vazios (N=247)",
        ),
    ]

    out = {"duplicate_counts": dup_summary, "metrics_impact": impact}
    (OUT_DIR / "duplicates_impact.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out


def run_task_d_h3_arithmetic() -> dict[str, Any]:
    bench = json.loads(
        (REPO_ROOT / "results" / "v2" / "bench_realistic.json").read_text(encoding="utf-8")
    )
    scales = [100, 300, 800, 1300]
    scan_meds = []
    ov_meds = []
    scan_meds_b = []
    ov_meds_b = []
    elem_means_a = []
    elem_p95s_a = []

    scale_rows = []
    for s in scales:
        sc = bench["reconstructed_scales"][str(s)]
        sa = sc["strategy_a"]
        sb = sc["strategy_b"]
        scan_meds.append(float(sa["scan_total_ms"]["median"]))
        ov_meds.append(float(sa["overhead_vs_baseline"]["overhead_abs_ms"]["median"]))
        scan_meds_b.append(float(sb["scan_total_ms"]["median"]))
        ov_meds_b.append(float(sb["overhead_vs_baseline"]["overhead_abs_ms"]["median"]))
        elem_means_a.append(float(sa["element_latency_ms"]["mean"]))
        elem_p95s_a.append(float(sa["element_latency_ms"]["p95"]))
        scale_rows.append(
            {
                "n_candidates": s,
                "a_scan_median_ms": scan_meds[-1],
                "a_overhead_median_ms": ov_meds[-1],
                "a_elem_mean_ms": elem_means_a[-1],
                "a_elem_p95_ms": elem_p95s_a[-1],
                "b_scan_median_ms": scan_meds_b[-1],
                "b_overhead_median_ms": ov_meds_b[-1],
                "b_elem_mean_ms": float(sb["element_latency_ms"]["mean"]),
                "b_elem_p95_ms": float(sb["element_latency_ms"]["p95"]),
            }
        )

    # Regressao linear OLS: tempo = intercept + slope * N
    x = np.asarray(scales, dtype=float)
    slope_a_ov, int_a_ov = np.polyfit(x, np.asarray(ov_meds), 1)
    slope_a_sc, int_a_sc = np.polyfit(x, np.asarray(scan_meds), 1)
    slope_b_ov, int_b_ov = np.polyfit(x, np.asarray(ov_meds_b), 1)
    slope_b_sc, int_b_sc = np.polyfit(x, np.asarray(scan_meds_b), 1)

    n_break_a_ov = (200.0 - float(int_a_ov)) / float(slope_a_ov)
    n_break_a_sc = (200.0 - float(int_a_sc)) / float(slope_a_sc)
    n_break_b_ov = (200.0 - float(int_b_ov)) / float(slope_b_ov)
    n_break_b_sc = (200.0 - float(int_b_sc)) / float(slope_b_sc)

    live_a = bench["live_portals_pooled"]["strategy_a"]
    live_b = bench["live_portals_pooled"]["strategy_b"]
    terra_a_p95 = float(
        bench["live_portals_by_domain"]["terra.com.br"]["strategy_a"]["element_latency_ms"]["p95"]
    )

    # Aritmetica pura N * latency <= 200 ms -> excede em floor(200 / L) + 1
    def _pure_threshold(ms_per_elem: float) -> dict[str, Any]:
        exact_n = 200.0 / ms_per_elem
        first_exceed = math.floor(exact_n) + 1
        return {
            "ms_per_elem": ms_per_elem,
            "exact_200_div_ms": round(exact_n, 2),
            "first_integer_n_exceeding_200ms": int(first_exceed),
            "cost_at_first_exceed_ms": round(first_exceed * ms_per_elem, 2),
        }

    out = {
        "h3_criteria": {
            "element_p95_limit_ms": 10.0,
            "page_median_overhead_limit_ms": 200.0,
        },
        "pure_arithmetic_200ms_budget": {
            "theoretical_h3_ceiling_10_0ms": _pure_threshold(10.0),
            "empirical_strategy_a_p95_scale100_3_20ms": _pure_threshold(3.20),
            "empirical_strategy_a_p95_scale1300_2_90ms": _pure_threshold(2.90),
            "empirical_strategy_a_p95_live_pooled_3_70ms": _pure_threshold(
                float(live_a["element_latency_ms"]["p95"])
            ),
            "empirical_strategy_a_p95_terra_4_04ms": _pure_threshold(terra_a_p95),
            "empirical_strategy_a_mean_scale100_2_288ms": _pure_threshold(float(elem_means_a[0])),
            "empirical_strategy_a_mean_scale1300_2_124ms": _pure_threshold(float(elem_means_a[-1])),
            "empirical_strategy_a_mean_live_2_448ms": _pure_threshold(
                float(live_a["element_latency_ms"]["mean"])
            ),
            "empirical_strategy_b_p95_live_pooled_13_53ms": _pure_threshold(
                float(live_b["element_latency_ms"]["p95"])
            ),
        },
        "empirical_ols_scaling_100_to_1300": {
            "strategy_a_overhead_ms": {
                "intercept_ms": round(float(int_a_ov), 2),
                "slope_ms_per_candidate": round(float(slope_a_ov), 4),
                "projected_n_crossing_200ms": round(n_break_a_ov, 1),
                "first_integer_n_exceeding_200ms": math.ceil(n_break_a_ov),
            },
            "strategy_a_scan_total_ms": {
                "intercept_ms": round(float(int_a_sc), 2),
                "slope_ms_per_candidate": round(float(slope_a_sc), 4),
                "projected_n_crossing_200ms": round(n_break_a_sc, 1),
                "first_integer_n_exceeding_200ms": math.ceil(n_break_a_sc),
            },
            "strategy_b_overhead_ms": {
                "intercept_ms": round(float(int_b_ov), 2),
                "slope_ms_per_candidate": round(float(slope_b_ov), 4),
                "projected_n_crossing_200ms": round(n_break_b_ov, 1),
                "first_integer_n_exceeding_200ms": math.ceil(n_break_b_ov),
            },
            "strategy_b_scan_total_ms": {
                "intercept_ms": round(float(int_b_sc), 2),
                "slope_ms_per_candidate": round(float(slope_b_sc), 4),
                "projected_n_crossing_200ms": round(n_break_b_sc, 1),
                "first_integer_n_exceeding_200ms": math.ceil(n_break_b_sc),
            },
        },
        "observed_scales": scale_rows,
        "live_portals_candidate_counts": {
            dom: int(
                (
                    Decimal(
                        bench["live_portals_by_domain"][dom]["strategy_a"]["element_latency_ms"][
                            "n"
                        ]
                    )
                    / Decimal(bench["live_portals_by_domain"][dom]["strategy_a"]["n_runs"])
                ).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            )
            for dom in bench["selected_live_portals"]
        },
        "live_portals_candidate_mean_per_run": {
            dom: float(
                (
                    Decimal(
                        bench["live_portals_by_domain"][dom]["strategy_a"]["element_latency_ms"][
                            "n"
                        ]
                    )
                    / Decimal(bench["live_portals_by_domain"][dom]["strategy_a"]["n_runs"])
                ).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            )
            for dom in bench["selected_live_portals"]
        },
    }
    (OUT_DIR / "h3_arithmetic.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = _load_frozen_inputs()
    res_a = run_task_a_sensitivity(data)
    res_b = run_task_b_pr_and_thresholds(data)
    res_c = run_task_c_duplicates(data)
    res_d = run_task_d_h3_arithmetic()
    summary = {
        "a_scenarios": list(res_a.keys()),
        "b_pr_auc_global": res_b["pr_auc_with_family_bootstrap_1000"]["global_300"],
        "c_unique_near_dup": res_c["duplicate_counts"]["near_dup_group_id"]["unique_groups"],
        "d_break_even_a_ov": res_d["empirical_ols_scaling_100_to_1300"]["strategy_a_overhead_ms"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
