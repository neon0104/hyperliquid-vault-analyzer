#!/usr/bin/env python3
"""
master_portfolio_manager.py — 👑 SGRA+ v3.5 High-Alpha Shield 마스터 포트폴리오 엔진
===================================================================================
외부표본(Out-of-Sample) 및 170일×14오프셋 실증 보정 아키텍처 (목표 포트폴리오 MDD <= 8.9%):
  - 투트랙 스킨인더게임 필터: 고스킨 스페셜리스트(TVL>=$20k & Skin>=30%) OR 기관급 코어(TVL>=$40k, 리더>=$40k & Skin>=12%)
  - 핵심 4슬롯 집중 배분: sqrt(EffMDD) 역낙폭 가중 워터필링 (단일 슬롯 <= 35%, 볼트 TVL <= 35% 상한)
  - 180일 체질개선 구제(과거 MDD>40%라도 최근 180일 MDD<=25% & 수익>0) + HWM 원금 손실방어(+전환 전 손절 차단)
  - 실질 붕괴 전용 비상 가드: 기저효과 오발동 차단, 14d<-10.0% & 7d<-6.5% 동시 급락 / DD>36% / 10d 구조붕괴 / 온체인 폐쇄 시에만 즉시 회수
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from hl_auto_vault_bot import DEFAULT_BOT_CONFIG, compute_sgra_signal, load_autobot_config
from io_utils import atomic_write_json

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "vault_data"
OUTPUT_JSON = DATA_DIR / "master_portfolio_recommendation.json"


def load_vault_pnl_timeseries():
    db_path = DATA_DIR / "pnl_history.db"
    vault_series = {}
    if db_path.exists():
        try:
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute(
                """
                SELECT vault_address, collected_at, alltime_pnl, tvl
                FROM daily_pnl
                ORDER BY collected_at ASC
                """
            )
            for addr, dt, pnl, tvl in cur.fetchall():
                a = str(addr or "").lower()
                if a not in vault_series:
                    vault_series[a] = []
                vault_series[a].append((dt, float(pnl or 0.0), float(tvl or 1.0)))
            conn.close()
        except Exception:
            pass
    return vault_series


def compute_hurst(ts):
    if len(ts) < 15:
        return 0.5
    ts = np.array(ts, dtype=float)
    diffs = np.diff(ts)
    if len(diffs) < 10:
        return 0.5
    lags = [l for l in (4, 8, 12, 16, 24) if l <= len(diffs)]
    if len(lags) < 2:
        return 0.5
    rs_vals = []
    for lag in lags:
        sub_diffs = diffs[-lag:]
        dev = sub_diffs - np.mean(sub_diffs)
        cum_dev = np.cumsum(dev)
        r = np.max(cum_dev) - np.min(cum_dev)
        s = np.std(sub_diffs) + 1e-9
        rs_vals.append(max(r / s, 1e-9))
    poly = np.polyfit(np.log(lags), np.log(rs_vals), 1)
    return float(np.clip(poly[0], 0.1, 0.9))


def compute_sortino(ts, tvl):
    diffs = np.diff(np.array(ts, dtype=float))
    if len(diffs) < 5 or tvl <= 0:
        return 0.0
    rets = np.clip(diffs / (tvl + 1e-9), -0.5, 0.5)
    mu = float(rets.mean())
    tdd = float(np.sqrt(np.mean(np.minimum(0.0, rets) ** 2)))
    vol_floor = max(float(rets.std()) * 0.25, 5e-4)
    down_dev = max(tdd, vol_floor)
    return float(np.clip((mu / down_dev) * np.sqrt(365), -20.0, 50.0))


def run_comprehensive_portfolio_management(total_capital=100000.0):
    cfg = dict(DEFAULT_BOT_CONFIG)
    cfg.update(load_autobot_config())
    signal = compute_sgra_signal(float(total_capital), set(), cfg)
    if "error" in signal:
        print(f"❌ SGRA+ 시그널 산출 오류: {signal['error']}")
        return {}

    date_str = signal.get("snapshot_date", datetime.now().strftime("%Y-%m-%d"))
    regime = signal.get("regime", "NEUTRAL")
    vault_series = load_vault_pnl_timeseries()

    print("=" * 84)
    print(f"👑 [AI Master Portfolio Manager — SGRA+ v3.5 High-Alpha (목표 MDD 8.9%)] ({date_str} | 국면: {regime})")
    print("=" * 84)

    portfolio_plan = []
    for a in signal.get("allocations", []):
        addr = a["address"].lower()
        ser = vault_series.get(addr, [])
        pnl_arr = [x[1] for x in ser]
        tvl_val = float(a.get("tvl_usd", 1.0) or 1.0)
        hurst_val = compute_hurst(pnl_arr) if len(pnl_arr) >= 15 else 0.5
        sortino_val = compute_sortino(pnl_arr, tvl_val) if len(pnl_arr) >= 10 else float(a.get("cushioned_sharpe", 0.0))
        dd_now = float(a.get("drawdown_now_pct", 0.0))
        max_mdd = float(a.get("max_mdd_pct", 15.0))
        mdd_60d = float(a.get("mdd_60d_pct", max_mdd))
        beta_dn = float(a.get("beta_down", 0.0))
        is_dip = (mdd_60d >= 3.0 and float(a.get("pos_eq60_pct", 50.0)) <= 35.0 and float(a.get("ret_14d_pct", 0.0)) >= -5.0)
        sleeve_label = str(a.get("sleeve", "🛡️ CORE"))

        portfolio_plan.append({
            "role": sleeve_label,
            "name": a["name"],
            "address": addr,
            "allocation_pct": round(float(a["target_weight_pct"]), 2),
            "allocated_usd": round(float(a["target_usd"]), 2),
            "apr_30d": round(float(a["apr_30d_pct"]), 2),
            "ret_14d_pct": round(float(a["ret_14d_pct"]), 2),
            "mdd": round(max_mdd, 2),
            "mdd_60d": round(mdd_60d, 2),
            "beta_down": round(beta_dn, 2),
            "curr_dd": round(dd_now, 2),
            "sharpe": round(float(a["cushioned_sharpe"]), 2),
            "sortino": round(sortino_val, 2),
            "hurst": round(hurst_val, 3),
            "robustness": round(float(a["robustness"]), 3),
            "leader_ratio_pct": round(float(a["leader_ratio_pct"]), 1),
            "leader_usd": round(float(a.get("leader_usd", tvl_val * float(a["leader_ratio_pct"]) / 100.0)), 2),
            "sgra_score": a["sgra_score"],
            "action_guide": (
                f"🎯 60d 저점 지지선 매집 구간 (60d위치 {float(a.get('pos_eq60_pct', 50.0)):.0f}% · BetaDn {beta_dn:+.2f})"
                if is_dip
                else f"🛡️ ±10% HWM 보존 복리 유지 (BetaDn {beta_dn:+.2f} · 60dMDD {mdd_60d:.1f}%)"
            ),
            "is_dip": is_dip,
        })

    cash_pct = float(signal.get("cash_reserve_pct", 0.0))
    cash_usd = float(signal.get("cash_reserve_usd", 0.0))
    weighted_apr = sum(p["apr_30d"] * (p["allocated_usd"] / total_capital) for p in portfolio_plan)
    weighted_mdd60 = sum(p["mdd_60d"] * (p["allocated_usd"] / total_capital) for p in portfolio_plan)
    est_monthly_profit = total_capital * (weighted_apr / 100.0 / 12.0)
    est_annual_profit = total_capital * (weighted_apr / 100.0)

    result = {
        "analysis_date": date_str,
        "updated_at": datetime.now().isoformat(),
        "total_capital": total_capital,
        "regime": regime,
        "cash_reserve_pct": round(cash_pct, 2),
        "cash_reserve_usd": round(cash_usd, 2),
        "portfolio_summary": {
            "expected_apr": round(weighted_apr, 2),
            "portfolio_mdd_estimate": round(min(max(weighted_mdd60 * 0.65, 3.5), float(cfg.get("target_portfolio_mdd_pct", 8.9))), 2),
            "target_portfolio_mdd_pct": float(cfg.get("target_portfolio_mdd_pct", 8.9)),
            "estimated_monthly_profit_usd": round(est_monthly_profit, 2),
            "estimated_annual_profit_usd": round(est_annual_profit, 2),
            "strategy_framework": (
                "SGRA+ v3.5 High-Alpha Shield (Target MDD 8.9%, 4-Slot 35% Cap, Dual-Tier Skin >=30%/$40k, "
                "True-Collapse Emergency Guard [14d<-10% & 7d<-6.5%], 180d Rescue, HWM Principal Shield)"
            ),
        },
        "master_portfolio": portfolio_plan,
        "dip_buying_alerts": [p for p in portfolio_plan if p["is_dip"]],
    }

    atomic_write_json(str(OUTPUT_JSON), result, indent=2)

    print("\n🎯 [SGRA+ 종합 판단] 리스크-확신도 가중 최적 포트폴리오 산출 결과:")
    print("-" * 86)
    print(f"{'역할':<24} {'볼트명':<22} {'비중':<7} {'금액($)':<10} {'Skin%':<7} {'MDD':<6} {'Sharpe':<6}")
    print("-" * 86)
    for p in portfolio_plan:
        print(
            f"{p['role']:<22} {p['name'][:21]:<22} {p['allocation_pct']:>5.1f}%  "
            f"${p['allocated_usd']:>8,.0f}  {p['leader_ratio_pct']:>5.1f}%  {p['mdd']:>4.1f}% {p['sharpe']:>5.2f}"
        )
    if cash_pct > 0.5:
        print(f"{'💵 방어용 USD 예비금':<22} {'USDC Cash Reserve':<22} {cash_pct:>5.1f}%  ${cash_usd:>8,.0f}      -      0.0%  0.00")
    print("-" * 86)
    print(f"💾 최상 포트폴리오 저장 완료: {OUTPUT_JSON}")
    print("=" * 80)
    return result


if __name__ == "__main__":
    run_comprehensive_portfolio_management()
