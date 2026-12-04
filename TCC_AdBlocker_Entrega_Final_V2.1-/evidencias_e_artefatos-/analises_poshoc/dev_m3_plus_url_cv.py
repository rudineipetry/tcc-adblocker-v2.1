"""Analise pos-hoc exploratoria (e) estritamente em dev: M3 + features de URL (dest_path, rel).

NUNCA acessa reference_pool nem altera models/model.json ou results/v2/*.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from crawl.collector import read_snapshots_gz  # noqa: E402
from eval.baselines_v2 import B5_AFFILIATE_PATH_RE  # noqa: E402
from features.modes_v2 import build_feature_text_for_mode  # noqa: E402
from labeling.rules import load_domain_list, normalize_blocklist  # noqa: E402
from labeling.weak_audit import label_dev_with_weak_supervision  # noqa: E402
from train.nested_cv_v2 import (  # noqa: E402
    V2_C_GRID,
    _build_outer_folds,
    _summarize_predictions_by_family,
    select_threshold_v2,
)
from train.train_model import DEFAULT_SEED, make_pipeline  # noqa: E402

OUT_DIR = REPO_ROOT / "analysis_posthoc" / "outputs"

_WORKER_CTX: dict[str, Any] = {}


def _init_worker(ctx: dict[str, Any]) -> None:
    _WORKER_CTX.clear()
    _WORKER_CTX.update(ctx)


def _make_blocks_prep() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            (
                "m3_text",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    max_features=20000,
                    sublinear_tf=True,
                    strip_accents="unicode",
                    lowercase=True,
                    norm="l2",
                    smooth_idf=True,
                    use_idf=True,
                ),
                "m3_text",
            ),
            (
                "dest_path",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    max_features=5000,
                    sublinear_tf=True,
                    strip_accents="unicode",
                    lowercase=True,
                    norm="l2",
                    smooth_idf=True,
                    use_idf=True,
                ),
                "dest_path",
            ),
            (
                "rel",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=(1, 2),
                    max_features=500,
                    lowercase=True,
                    norm="l2",
                ),
                "rel",
            ),
            ("url_flags", "passthrough", ["has_affiliate_path", "has_sponsored_rel"]),
        ],
        remainder="drop",
    )


def _run_single_candidate_fold(fold: dict[str, Any]) -> dict[str, Any]:
    df_text: pd.DataFrame = _WORKER_CTX["df_x"]
    y: np.ndarray = _WORKER_CTX["y"]
    families_arr: np.ndarray = _WORKER_CTX["families_arr"]
    c_grid: tuple[float, ...] = _WORKER_CTX["c_grid"]
    seed: int = _WORKER_CTX["seed"]

    tr = fold["train_idx"]
    te = fold["test_idx"]
    y_tr = y[tr]
    fam_tr = families_arr[tr]
    df_tr = df_text.iloc[tr]

    inner_cv = StratifiedGroupKFold(n_splits=5)
    inner_splits = list(inner_cv.split(df_tr, y_tr, fam_tr))

    precomputed_inner: list[tuple[Any, Any, np.ndarray, np.ndarray]] = []
    for in_tr, in_va in inner_splits:
        base_pipe = make_pipeline(
            model_type="logistic_regression",
            c_value=1.0,
            alpha=1.0,
            use_structural=False,
            max_features=20000,
            seed=seed,
        )
        prep = base_pipe.named_steps["prep"]
        x_in_tr = prep.fit_transform(df_tr.iloc[in_tr], y_tr[in_tr])
        x_in_va = prep.transform(df_tr.iloc[in_va])
        precomputed_inner.append((x_in_tr, x_in_va, y_tr[in_tr], in_va))

    best_rank = (-1, -1.0, -1.0)
    best_c = float(c_grid[0])
    best_thr = 0.5
    best_inner_stats: dict[str, Any] = {}

    for c_val in c_grid:
        inner_oof = np.zeros(len(tr), dtype=float)
        for x_in_tr, x_in_va, y_in_tr, in_va in precomputed_inner:
            clf = make_pipeline(
                model_type="logistic_regression",
                c_value=float(c_val),
                alpha=float(c_val),
                use_structural=False,
                max_features=20000,
                seed=seed,
            ).named_steps["clf"]
            clf.fit(x_in_tr, y_in_tr)
            inner_oof[in_va] = clf.predict_proba(x_in_va)[:, 1]

        thr, st = select_threshold_v2(y_tr, inner_oof, target_precision=0.90, min_recall=0.05)
        feasible_flag = 1 if st["reached_target"] else 0
        primary = st["oof_f1"] if st["reached_target"] else st["oof_precision"]
        rank = (feasible_flag, round(float(primary), 6), float(st["oof_precision"]))
        if rank > best_rank:
            best_rank = rank
            best_c = float(c_val)
            best_thr = float(thr)
            best_inner_stats = st

    outer_pipe = make_pipeline(
        model_type="logistic_regression",
        c_value=best_c,
        alpha=best_c,
        use_structural=False,
        max_features=20000,
        seed=seed,
    )
    outer_pipe.fit(df_tr, y_tr)
    te_probs = outer_pipe.predict_proba(df_text.iloc[te])[:, 1]
    te_preds = (te_probs >= best_thr).astype(int)
    return {
        "fold": fold["fold"],
        "held_out_positive_family": fold["held_out_positive_family"],
        "te": te,
        "te_probs": te_probs,
        "te_preds": te_preds,
        "best_c": best_c,
        "best_thr": best_thr,
        "best_inner_stats": best_inner_stats,
    }


def _run_single_blocks_fold(fold: dict[str, Any]) -> dict[str, Any]:
    df_x: pd.DataFrame = _WORKER_CTX["df_x"]
    y: np.ndarray = _WORKER_CTX["y"]
    families_arr: np.ndarray = _WORKER_CTX["families_arr"]
    c_grid: tuple[float, ...] = _WORKER_CTX["c_grid"]
    seed: int = _WORKER_CTX["seed"]

    tr = fold["train_idx"]
    te = fold["test_idx"]
    y_tr = y[tr]
    fam_tr = families_arr[tr]
    df_tr = df_x.iloc[tr]

    inner_cv = StratifiedGroupKFold(n_splits=5)
    inner_splits = list(inner_cv.split(df_tr, y_tr, fam_tr))

    precomputed_inner: list[tuple[Any, Any, np.ndarray, np.ndarray]] = []
    for in_tr, in_va in inner_splits:
        prep = _make_blocks_prep()
        x_in_tr = prep.fit_transform(df_tr.iloc[in_tr], y_tr[in_tr])
        x_in_va = prep.transform(df_tr.iloc[in_va])
        precomputed_inner.append((x_in_tr, x_in_va, y_tr[in_tr], in_va))

    best_rank = (-1, -1.0, -1.0)
    best_c = float(c_grid[0])
    best_thr = 0.5
    best_inner_stats: dict[str, Any] = {}

    for c_val in c_grid:
        inner_oof = np.zeros(len(tr), dtype=float)
        for x_in_tr, x_in_va, y_in_tr, in_va in precomputed_inner:
            clf = LogisticRegression(
                C=float(c_val),
                class_weight="balanced",
                max_iter=1000,
                random_state=seed,
            )
            clf.fit(x_in_tr, y_in_tr)
            inner_oof[in_va] = clf.predict_proba(x_in_va)[:, 1]

        thr, st = select_threshold_v2(y_tr, inner_oof, target_precision=0.90, min_recall=0.05)
        feasible_flag = 1 if st["reached_target"] else 0
        primary = st["oof_f1"] if st["reached_target"] else st["oof_precision"]
        rank = (feasible_flag, round(float(primary), 6), float(st["oof_precision"]))
        if rank > best_rank:
            best_rank = rank
            best_c = float(c_val)
            best_thr = float(thr)
            best_inner_stats = st

    outer_pipe = Pipeline(
        [
            ("prep", _make_blocks_prep()),
            (
                "clf",
                LogisticRegression(
                    C=best_c,
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=seed,
                ),
            ),
        ]
    )
    outer_pipe.fit(df_tr, y_tr)
    te_probs = outer_pipe.predict_proba(df_x.iloc[te])[:, 1]
    te_preds = (te_probs >= best_thr).astype(int)
    return {
        "fold": fold["fold"],
        "held_out_positive_family": fold["held_out_positive_family"],
        "te": te,
        "te_probs": te_probs,
        "te_preds": te_preds,
        "best_c": best_c,
        "best_thr": best_thr,
        "best_inner_stats": best_inner_stats,
    }


def _evaluate_parallel_nested_cv(
    df_x: pd.DataFrame,
    y: np.ndarray,
    families_arr: np.ndarray,
    outer_folds: list[dict[str, Any]],
    c_grid: tuple[float, ...],
    seed: int,
    worker_fn: Any,
    max_workers: int,
) -> dict[str, Any]:
    oof_probs = np.zeros(len(y), dtype=float)
    oof_preds = np.zeros(len(y), dtype=int)
    fold_meta_by_pos_fam: dict[str, dict[str, Any]] = {}
    chosen_c_counts: Counter[float] = Counter()
    chosen_thresholds: list[float] = []

    ctx = {
        "df_x": df_x,
        "y": y,
        "families_arr": families_arr,
        "c_grid": c_grid,
        "seed": seed,
    }
    with ProcessPoolExecutor(
        max_workers=max_workers, initializer=_init_worker, initargs=(ctx,)
    ) as pool:
        results = list(pool.map(worker_fn, outer_folds))

    results.sort(key=lambda item: item["fold"])
    for r in results:
        te = r["te"]
        oof_probs[te] = r["te_probs"]
        oof_preds[te] = r["te_preds"]
        chosen_c_counts[r["best_c"]] += 1
        chosen_thresholds.append(r["best_thr"])
        best_inner_stats = r["best_inner_stats"]
        fold_meta_by_pos_fam[r["held_out_positive_family"]] = {
            "outer_fold": r["fold"],
            "selected_C": r["best_c"],
            "selected_threshold": round(r["best_thr"], 6),
            "inner_reached_target": best_inner_stats.get("reached_target", False),
            "inner_oof_precision": best_inner_stats.get("oof_precision", 0.0),
            "inner_oof_recall": best_inner_stats.get("oof_recall", 0.0),
            "inner_oof_f1": best_inner_stats.get("oof_f1", 0.0),
        }

    summary = _summarize_predictions_by_family(
        y=y,
        preds=oof_preds,
        probs=oof_probs,
        families=families_arr.tolist(),
        fold_metadata_by_pos_fam=fold_meta_by_pos_fam,
    )
    summary["hyperparameters_across_folds"] = {
        "c_counts": {str(k): v for k, v in sorted(chosen_c_counts.items())},
        "threshold_median": round(float(np.median(chosen_thresholds)), 6),
        "threshold_min": round(float(np.min(chosen_thresholds)), 6),
        "threshold_max": round(float(np.max(chosen_thresholds)), 6),
    }
    return summary


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    max_workers = max(1, min(6, (os.cpu_count() or 2) - 1))

    records = read_snapshots_gz(REPO_ROOT / "data" / "raw" / "crawl_v2.jsonl.gz")
    elem_index = json.loads(
        (REPO_ROOT / "data" / "splits" / "corpus_v2_weak_dedup.json").read_text(encoding="utf-8")
    )

    dev_records = [
        r
        for r in sorted(records, key=lambda rec: str(rec["element_id"]))
        if elem_index[str(r["element_id"])]["split"] == "dev"
    ]
    assert all(elem_index[str(r["element_id"])]["split"] == "dev" for r in dev_records)
    assert len(dev_records) == 25844

    y = np.asarray(
        [int(elem_index[str(r["element_id"])]["weak_label"]) for r in dev_records],
        dtype=int,
    )
    families = [str(elem_index[str(r["element_id"])]["family_id"]) for r in dev_records]
    families_arr = np.asarray(families, dtype=object)
    assert len(set(families)) == 59

    domains = normalize_blocklist(
        load_domain_list(REPO_ROOT / "data" / "labels" / "betting_domains.csv")
    )
    _, dev_audit = label_dev_with_weak_supervision(dev_records, domains)
    reason_counts = dev_audit["reason_counts"]
    n_dev_pos = int(y.sum())
    n_aff = int(reason_counts.get("lf_affiliate_cloak", 0))
    n_promo = int(reason_counts.get("lf_promotional_bet_cta", 0))
    n_b1 = int(reason_counts.get("lf_b1_domain", 0))
    pct_aff = f"{(100.0 * n_aff / n_dev_pos):.1f}".replace(".", ",") if n_dev_pos else "0,0"

    outer_folds = _build_outer_folds(families, y)

    # 1. M3 baseline oficial congelado em dev (lido de results/v2/cv_nested.json, zero recomputacao redundante)
    cv_nested_official = json.loads(
        (REPO_ROOT / "results" / "v2" / "cv_nested.json").read_text(encoding="utf-8")
    )
    res_m3 = {
        k: v for k, v in cv_nested_official["candidates"]["M3"].items() if k != "by_positive_family"
    }

    # 2. M3 + dest_path + rel concatenados no mesmo TF-IDF char_wb
    df_concat = pd.DataFrame(
        [
            {
                "text": " ".join(
                    p
                    for p in (
                        build_feature_text_for_mode(r, mode="M3"),
                        str(r.get("dest_path", "") or "")[:200],
                        str(r.get("rel", "") or "")[:60],
                    )
                    if p
                ).strip()
            }
            for r in dev_records
        ]
    )
    t_c0 = time.perf_counter()
    res_concat = _evaluate_parallel_nested_cv(
        df_x=df_concat,
        y=y,
        families_arr=families_arr,
        outer_folds=outer_folds,
        c_grid=V2_C_GRID,
        seed=DEFAULT_SEED,
        worker_fn=_run_single_candidate_fold,
        max_workers=max_workers,
    )
    print(
        f"M3_plus_url_concat finished in {time.perf_counter() - t_c0:.1f}s (workers={max_workers})"
    )

    # 3. M3 + blocos separados (m3_text char_wb + dest_path char_wb + rel word + flags B5 de rota/rel)
    block_rows = []
    for r in dev_records:
        dest_path = str(r.get("dest_path", "") or "")[:200]
        rel = str(r.get("rel", "") or "")[:60]
        rel_tokens = set(rel.lower().split())
        block_rows.append(
            {
                "m3_text": build_feature_text_for_mode(r, mode="M3"),
                "dest_path": dest_path,
                "rel": rel,
                "has_affiliate_path": 1.0 if B5_AFFILIATE_PATH_RE.search(dest_path) else 0.0,
                "has_sponsored_rel": 1.0 if "sponsored" in rel_tokens else 0.0,
            }
        )
    df_blocks = pd.DataFrame(block_rows)
    t_b0 = time.perf_counter()
    res_blocks = _evaluate_parallel_nested_cv(
        df_x=df_blocks,
        y=y,
        families_arr=families_arr,
        outer_folds=outer_folds,
        c_grid=V2_C_GRID,
        seed=DEFAULT_SEED,
        worker_fn=_run_single_blocks_fold,
        max_workers=max_workers,
    )
    print(
        f"M3_plus_url_blocks finished in {time.perf_counter() - t_b0:.1f}s (workers={max_workers})"
    )

    payload = {
        "scope_warning": "ANALISE POS-HOC EXPLORATORIA ESTRITA A dev (N=25.844, 59 familias, weak_label). Zero contato com reference_pool. Nao altera modelo congelado nem seleciona hiperparametro.",
        "leakage_methodological_note": (
            f"Em dev, parte de weak_label ({n_aff}/{n_dev_pos} positivos fracos, {pct_aff}%, "
            f"oriundos de lf_affiliate_cloak; alem de {n_promo} de lf_promotional_bet_cta e "
            f"{n_b1} de lf_b1_domain) foi gerada inspecionando rotas de dest_path e rel='sponsored'. "
            "Portanto, ganhos ao adicionar dest_path/rel em dev incluem recuperacao parcial da regra de rotulagem fraca."
        ),
        "m3_baseline_source": "results/v2/cv_nested.json (candidates.M3, mesmas 24 dobras externas LOFO e 59 familias em dev)",
        "n_dev_elements": len(dev_records),
        "n_dev_weak_positives": n_dev_pos,
        "n_dev_families": len(set(families)),
        "dev_weak_label_reason_counts": reason_counts,
        "models": {
            "M3_baseline": res_m3,
            "M3_plus_url_concat": {
                k: v for k, v in res_concat.items() if k != "by_positive_family"
            },
            "M3_plus_url_blocks": {
                k: v for k, v in res_blocks.items() if k != "by_positive_family"
            },
        },
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "dev_m3_plus_url_cv.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                k: {
                    "micro_oof": v["micro_oof"],
                    "neg_fps": v["negative_families_summary"]["total_false_positives"],
                }
                for k, v in payload["models"].items()
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
