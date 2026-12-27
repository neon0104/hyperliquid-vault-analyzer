#!/usr/bin/env python3
"""
hl_auto_vault_bot.py — Hyperliquid SGRA+ v3 All-Weather Shield Automated Vault Executor
=======================================================================================
Features:
  1. Empirically validated SGRA+ v3 All-Weather Shield Signal Engine (Out-of-Sample Proven):
     - Dual-Tier Skin-in-the-Game: Specialist (`TVL >= $20k & Skin >= 30%`) OR Institutional Core (`TVL >= $40k, Leader >= $40k & Skin >= 12%`)
     - Low-Beta Crisis-Alpha Anchors (`60d MDD <= 8.5%` & `Downside Beta <= 0.40`, min 2 slots) + Downside Beta Cap (`<= 1.00`)
     - Pairwise Return Correlation Penalty (`corr_45d > 0.45`) + Inverse Downside-Risk Parity Weighting
     - 180-Day Reformed Vault Rescue (`All-time MDD > 40%` rescued if `180d MDD <= 25%` & `180d Ret > 0`)
     - HWM / Principal Loss Protection (`equity < principal * 0.998` held until break-even unless emergency exit)
     - Non-Liquidating Bear Guard: preserves healthy held winners in BEAR while holding intraday emergency-rescued cash in USDC
  2. Two-Phase On-Chain Hyperliquid `vaultTransfer` Execution:
     - Phase 1: Withdrawals / trims (`is_deposit=False`), respecting 24h post-deposit lockups (`lockedUntilTimestamp`)
       and queuing any locked withdrawals for automatic retry on the next 4h cycle.
     - Optional Spot -> Perps USDC auto-transfer (`usd_class_transfer`) or Unified Account direct pool handling.
     - Phase 2: Deposits (`is_deposit=True`) scaled strictly to verified free USDC.
  3. Institutional Safety Guardrails:
     - NEVER exposes, logs, or transmits private keys; zero external L1 withdrawal (`withdraw3` / `usdSend`) code paths.
     - Live on-chain `vaultDetails` double-check before `allowDeposits=False` emergency exits to prevent stale-snapshot false alarms.
"""
import argparse
import contextlib
import json
import math
import os
import sqlite3
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from dotenv import load_dotenv
from hyperliquid.info import Info
from hyperliquid.utils import constants

from io_utils import atomic_write_json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "vault_data"
SNAP_DIR = DATA_DIR / "snapshots"
CONFIG_JSON = BASE_DIR / "config.json"
ENV_FILE = BASE_DIR / ".env"
DISCORD_CFG = BASE_DIR / "discord_config.json"
TELEGRAM_CFG = BASE_DIR / "telegram_config.json"
MY_PORTFOLIO_FILE = BASE_DIR / "my_portfolio.json"
VIRTUAL_PORTFOLIOS_FILE = DATA_DIR / "virtual_portfolios.json"

AUTOBOT_CONFIG_FILE = DATA_DIR / "autobot_config.json"
AUTOBOT_STATE_FILE = DATA_DIR / "autobot_state.json"
AUTOBOT_LOG_FILE = DATA_DIR / "autobot_exec_log.json"
AUTOBOT_LOCK_FILE = DATA_DIR / "autobot.lock"


@contextlib.contextmanager
def _autobot_process_lock(timeout_sec: float = 45.0):
    """Cross-process exclusive lock to prevent duplicate simultaneous execution."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fh = open(AUTOBOT_LOCK_FILE, "a+b")
    locked = False
    deadline = time.time() + timeout_sec
    try:
        while True:
            try:
                if sys.platform == "win32":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
                break
            except OSError:
                if time.time() >= deadline:
                    break
                time.sleep(0.25)
        yield locked
    finally:
        if locked:
            try:
                if sys.platform == "win32":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except Exception:
                pass
        fh.close()

# Protocol vault HLP has a 4-day lockup and different mechanics; keep standard user-leader vaults cleanly separated
EXCLUDED_ADDRESSES = frozenset({
    "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303",  # HLP protocol vault (4-day lockup)
})

DEFAULT_BOT_CONFIG: Dict[str, Any] = {
    "enabled": False,                   # 입금 전 기본 일시정지(대기) — 사용자가 입금 후 [자동운용 재개] 시 즉시 가동
    "mode": "LIVE",                     # "LIVE" (실전 지갑 연동 기본) or "DRY_RUN" (모의 테스트용)
    "target_capital_usd": 20000.0,      # 기준 운용 원금 ($20,000 — 입금 전 예상 배분 미리보기 기준)
    "target_portfolio_mdd_pct": 8.9,    # 목표 포트폴리오 실현 MDD 상한 (8.9% — 최고복리 최적점 8.8% <= 8.9%)
    "min_deploy_equity_usd": 100.0,     # 실전 자동진입 최소 지갑 총자산 기준 ($100 이상 입금 감지 시 운용)
    "compound_profits": True,           # 입금액 및 수익금 전액 자동 복리 재투자 여부
    "rebalance_interval_days": 14,      # 최적 검증 주기: 14일
    "no_trade_band_rel": 0.10,          # 10% 상대 비중 불감대 (HWM 성과보수 크레딧 보존)
    "max_core_slots": 4,                # 고확신 코어 슬롯 수 (4슬롯 집중 · 단일 최대 35%)
    "rank_buffer": 0,                   # B2 실증 최적: HWM 보호와 이중잠금 해소(Top-4 즉시 교체, 163d CAGR +81.4%, Sh 3.42)
    "min_vault_tvl_usd": 20000.0,       # 고스킨 스페셜리스트 최소 TVL ($20,000, 리더 지분율 >= 30%)
    "min_specialist_skin_ratio": 0.30,  # 고스킨 스페셜리스트 최소 리더 지분율 (30%)
    "min_leader_equity_usd": 40000.0,   # 기관급 코어 트랙 최소 리더 자기자본 ($40,000, TVL >= $40,000)
    "min_leader_equity_ratio": 0.12,    # 기관급 코어 트랙 최소 리더 지분율 (12%)
    "min_robustness": 0.22,             # 최소 수익 일관성(Robustness >= 0.22) 필터
    "max_historical_mdd_pct": 40.0,     # 공식 All-time MDD(Jce) 40% 이하 기본 상한
    "reformed_mdd_180d_pct": 25.0,      # 체질개선 구제(Rule 1): 과거 MDD>40%라도 최근 180일 단독 MDD<=25% & 180d 수익>0 이면 인정
    "max_mdd_60d_pct": 42.0,            # 최근 60일 MDD 상한 (8.9% 포트폴리오 목표 맞춤 42%)
    "max_downside_beta": 99.0,          # 하락베타 상한 (8.9% 최고수익 목표 시 상방 알파 개방)
    "anchor_slots": 0,                  # 저베타 앵커 의무 슬롯 수 (8.9% 최고수익 모드 0, 초방어 모드 1~2)
    "bear_entry_guard_enabled": False,  # 하락장 신규진입 제한 여부 (8.9% 최고수익 모드는 V자 반등 포착을 위해 개방)
    "corr_penalty_enabled": False,      # 상관계수 페널티 활성 여부
    "max_pairwise_corr": 0.45,          # 45일 수익률 상관계수 > 0.45 중복 포지션 페널티
    "twin_corr_block_threshold": 0.85,  # 극고상관(>=0.85) 동일 전략 쌍둥이 볼트 중복 편입 차단 (#3)
    "max_entry_drawdown_pct": 38.0,     # 신규 편입 시 최대 허용 현재낙폭(DD<=38%)
    "min_active_mdd_pct": 2.2,          # 초저변동 무거래 파킹형(Max MDD < 2.2% & 저수익) 배제 필터
    "hwm_loss_protection_enabled": True,# 원금/HWM 손실방어(Rule 2): 실질 붕괴 없는 마이너스 보유분은 원금(+) 전환 전 손절 차단
    "hwm_exempt_stagnant_vaults": True, # 저속·저탄력 배제(실험 3) 판정 볼트(acat.work 유형)는 HWM 잠금 예외 → 정기 리밸런싱 시 정상 교체 (#2)
    "hwm_exempt_tvl_exodus_enabled": True, # 리더 대량 출금(7일 TVL <= -50%) 또는 TVL < $20k 소형화 볼트 HWM 잠금 예외 (#3)
    "principal_floors_usd": {},         # 재진입 볼트 등의 원금 회복 기준 하한선 (예: Loop Fund $1,969.94)
    "bear_hold_emergency_cash": True,   # 비정기 비상회수/대기 현금은 다음 정기 리밸런싱 전까지 임의 재매수 보류
    "max_mdd_expansion_10d_pct": 6.5,   # 최근 10일간 역사적 MDD 급확장(+6.5%p 초과) 신저점 붕괴 볼트 진입 차단
    "min_entry_apr_30d_pct": -130.0,    # 최근 30일 APR 급붕괴(-130% 미만) 추락 볼트 진입 차단
    "min_depth_reference_usd": 50000.0, # 소액 운용 시에도 소형 볼트 과집중을 막는 기관급 유동성 깊이 기준($50,000)
    "score_risk_weighting": False,      # False: 아래 core_weight_mode 기준 적용
    "core_weight_mode": "equal",        # "equal": C1 코어 4슬롯 25% 균등배분 (177d 실증 CAGR +105.7%, OffMDD 7.0%) / "inverse_mdd": 기존 역위험 비중
    "max_vault_tvl_share": 0.35,        # 단일 볼트 TVL의 최대 35% 이내 진입
    "max_single_slot_weight": 0.35,     # 포트폴리오 내 단일 볼트 최대 35% 상한
    "min_trade_usd": 50.0,              # $50 미만 미세 주문 생략
    "cash_buffer_usd": 2.0,             # 소수점 반올림 오차 방지용 최소 여유 USDC
    "auto_spot_to_perp": True,          # Spot 계정에 있는 USDC를 Perps 계정으로 자동 이체
    "emergency_guard_enabled": True,    # 4시간 주기 실질 붕괴 감시 (기저효과 오작동 차단 + 실시간 온체인 더블체크)
    "emergency_true_collapse_only": True,# 실질 구조적 붕괴(14d & 7d 동시 급락 / DD>36% / 온체인 폐쇄 / 뱅크런)일 때만 비상 탈출
    "emergency_ret14_floor": -0.10,     # 실질 붕괴 조건 1: 14일 수익률 -10.0% 미만 (단독 발동 금지, 7일 급락 동반 필수)
    "emergency_ret7_floor": -0.065,     # 실질 붕괴 조건 2: 최근 7일 수익률 -6.5% 미만 동시 충족 시에만 탈출
    "emergency_dd_ceiling": 36.0,       # 실질 붕괴 조건 3: 현재 낙폭(DD) 36.0% 초과 파열 시 탈출
    "institutional_em_relax_enabled": True, # 초대형 기관 볼트(TVL>=$1M, 180d+, Rob>=0.55)는 -18%/-12% 또는 DD>32% 구조 파열 시에만 비상손절
    "emergency_reentry_cooldown_days": 14, # 비상회수 후 14일 재진입 쿨다운 (데드캣 바운스 이중손절 차단 · 177d 실증 CAGR +105.7%, MDD 7.0%)
    "emergency_cooldown_block_twins": True,# 쿨다운 볼트와 동일 리더 지갑 또는 45d 상관>=0.85 쌍둥이 볼트 우회 편입 차단 (Sentiment Edge↔Symphony)
    "dd_rat_danger_decay_enabled": True,   # SGRA+ v3.6-Alpha (C1): 역사적 MDD 경계(dd_rat>0.80) 파열위험 볼트 underval 감쇄 (CAGR +89.7%, Sh 3.90, OffMDD 5.35%)
    "dd_rat_danger_threshold": 0.80,       # dd_rat 감쇄 시작 경계 (0.80 = 역사적 MDD의 80%)
    "dd_rat_danger_slope": 3.0,            # 0.80 초과 구간 감쇄 기울기
    "dd_rat_danger_floor": 0.20,           # 0.80 초과 구간 dd_eff 하한선
    "core_onchain_entry_guard_enabled": True, # 코어 신규 편입 후보 실시간 온체인 포지션 리스크 가드
    "core_max_unhedged_single_coin_x": 0.80,  # 단일 코인 무헤지 집중 노출 상한 (0.80x 이상 & 헤지비율<20% 차단)
    "core_bear_max_net_long_x": 0.60,         # BEAR 하락장 신규 편입 시 순롱 레버리지 상한 (+0.60x 초과 차단)
    "core_min_entry_upnl_pct": -5.0,          # 신규 편입 시 볼트 온체인 미실현 손실 하한 (-5.0% 미만 물림 차단)
    "exclude_stagnant_low_velocity": True, # 실험 3: 스킨 비율만 높고 수익 탄력·샤프지수(<2.0)가 떨어지는 저속 볼트(acat.work 유형) 배제
    "ban_early_falling_dip_enabled": True, # 역사적 MDD 도달 전 20~40% 초기 하락 눌림(ret7<0) 신규진입 차단 (182d 실증 최악오프셋 +17.6%->+23.7%)
    "dip_turnaround_bonus_enabled": True,  # 급락 우량주 바닥 확인(7d 플러스 전환) 구제 및 가산점 활성
    "dip_turnaround_bonus_weight": 0.02,   # 저점 반등 확인 우량주 가산 가중치 (0.02 * underval)
    "tier3_watchlist_enabled": True,    # 기관급 저낙폭(PF1·Growi HF·HyperGrowth 등) 5단계 저점·턴어라운드 자율 감시 및 동적 위성 편입
    "tier3_max_slot_weight": 0.12,      # 워치리스트 조건 충족 시 최대 편입 비중 상한 (12% 위성 한도)
    "watchlist_addresses": [
        "0xa1b6d8efbcb2fb750a84dbc05649fa4968034f04",  # PF1
        "0x1e37a337ed460039d1b15bd3bc489de789768d5e",  # Growi HF
        "0xd6e56265890b76413d1d527eb9b75e334c0c5b42",  # [ Systemic Strategies ] HyperGrowth
    ],
    "notify_on_dry_run": False,         # 모의운용(DRY_RUN) 중에는 텔레그램/디스코드 알림 생략 (LIVE 전환 시 자동 발송)
}


# ==============================================================================
# 1. Config, Credentials & Notification Helpers
# ==============================================================================
def load_autobot_config() -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cfg = dict(DEFAULT_BOT_CONFIG)
    if AUTOBOT_CONFIG_FILE.exists():
        try:
            saved = json.loads(AUTOBOT_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass
    else:
        atomic_write_json(AUTOBOT_CONFIG_FILE, cfg, indent=2)
    return cfg


def save_autobot_config(patch: Dict[str, Any]) -> Dict[str, Any]:
    cfg = load_autobot_config()
    allowed_keys = set(DEFAULT_BOT_CONFIG.keys())
    for k, v in patch.items():
        if k not in allowed_keys:
            continue
        if k == "mode":
            cfg[k] = "LIVE" if str(v).upper() == "LIVE" else "DRY_RUN"
        elif isinstance(DEFAULT_BOT_CONFIG[k], bool):
            cfg[k] = bool(v)
        elif isinstance(DEFAULT_BOT_CONFIG[k], int):
            cfg[k] = max(0 if k in ("rank_buffer", "anchor_slots") else 1, int(v))
        elif isinstance(DEFAULT_BOT_CONFIG[k], float):
            cfg[k] = float(v)
        elif isinstance(DEFAULT_BOT_CONFIG[k], dict) and isinstance(v, dict):
            cfg[k] = {str(dk).lower(): float(dv) for dk, dv in v.items() if dv is not None}
        elif isinstance(DEFAULT_BOT_CONFIG[k], list) and isinstance(v, list):
            cfg[k] = [str(item).strip().lower() for item in v if str(item).strip()]
    atomic_write_json(AUTOBOT_CONFIG_FILE, cfg, indent=2)
    return cfg


def reset_autobot_virtual_book() -> Dict[str, Any]:
    cfg = load_autobot_config()
    state = load_autobot_state()
    state["virtual_positions"] = {}
    state["virtual_cash_usd"] = float(cfg.get("target_capital_usd", 20000.0))
    state["last_rebalance_at"] = None
    atomic_write_json(AUTOBOT_STATE_FILE, state, indent=2)
    return run_autobot_cycle(force_rebalance=False)


def load_autobot_state() -> Dict[str, Any]:
    if AUTOBOT_STATE_FILE.exists():
        try:
            return json.loads(AUTOBOT_STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "last_checked_at": None,
        "last_rebalance_at": None,
        "last_signal_type": "INIT",
        "pending_locked_withdrawals": {},
        "virtual_positions": {},
        "virtual_cash_usd": None,
    }


def load_exec_logs(limit: int = 100) -> List[Dict[str, Any]]:
    if AUTOBOT_LOG_FILE.exists():
        try:
            rows = json.loads(AUTOBOT_LOG_FILE.read_text(encoding="utf-8"))
            if isinstance(rows, list):
                return rows[:limit]
        except Exception:
            pass
    return []


def append_exec_logs(new_entries: List[Dict[str, Any]], max_keep: int = 250) -> None:
    if not new_entries:
        return
    existing = load_exec_logs(limit=max_keep)
    combined = list(reversed(new_entries)) + existing
    atomic_write_json(AUTOBOT_LOG_FILE, combined[:max_keep], indent=2)


def get_wallet_credentials_meta() -> Tuple[Optional[str], Optional[str], Dict[str, Any]]:
    """
    Loads HL_ACCOUNT_ADDRESS & HL_BOT_PRIVATE_KEY from .env safely.
    Returns (account_address, private_key_or_None, safe_public_metadata).
    NEVER exposes or logs private key characters.
    """
    load_dotenv(dotenv_path=ENV_FILE, override=True)
    env_addr = (os.environ.get("HL_ACCOUNT_ADDRESS") or "").strip()
    env_pk = (os.environ.get("HL_BOT_PRIVATE_KEY") or "").strip()

    cfg_addr = ""
    if CONFIG_JSON.exists():
        try:
            c = json.loads(CONFIG_JSON.read_text(encoding="utf-8"))
            cfg_addr = (c.get("account_address") or "").strip()
        except Exception:
            pass

    signer_addr = None
    key_valid = False
    if env_pk:
        try:
            import eth_account
            pk_norm = env_pk if env_pk.startswith("0x") else ("0x" + env_pk)
            acct = eth_account.Account.from_key(pk_norm)
            signer_addr = acct.address
            key_valid = True
        except Exception:
            key_valid = False

    account_address = env_addr or signer_addr or cfg_addr
    meta = {
        "env_file_exists": ENV_FILE.exists(),
        "account_address": account_address or None,
        "key_configured": key_valid,
        "signer_address": signer_addr,
        "is_direct_master_key": bool(
            key_valid and account_address and signer_addr and signer_addr.lower() == account_address.lower()
        ),
        "is_delegated_agent_key": bool(
            key_valid and account_address and signer_addr and signer_addr.lower() != account_address.lower()
        ),
    }
    return (account_address or None), (env_pk if key_valid else None), meta


def send_alert_notifications(title: str, lines: List[str]) -> None:
    text_plain = f"🤖 [{title}]\n" + "\n".join(lines)
    text_html = f"🤖 <b>{title}</b>\n" + "\n".join(lines)

    # Telegram
    if TELEGRAM_CFG.exists():
        try:
            tcfg = json.loads(TELEGRAM_CFG.read_text(encoding="utf-8"))
            if tcfg.get("enabled", True) and tcfg.get("bot_token") and tcfg.get("chat_id"):
                url = f"https://api.telegram.org/bot{tcfg['bot_token']}/sendMessage"
                payload = json.dumps({
                    "chat_id": tcfg["chat_id"],
                    "text": text_html,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                }).encode("utf-8")
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
                urllib.request.urlopen(req, timeout=5).read()
        except Exception:
            pass

    # Discord
    if DISCORD_CFG.exists():
        try:
            dcfg = json.loads(DISCORD_CFG.read_text(encoding="utf-8"))
            wh = (dcfg.get("webhook_url") or "").strip()
            if wh:
                payload = json.dumps({"content": text_plain[:1950]}).encode("utf-8")
                req = urllib.request.Request(
                    wh, data=payload, headers={"Content-Type": "application/json", "User-Agent": "HLAutoBot/1.0"}
                )
                urllib.request.urlopen(req, timeout=5).read()
        except Exception:
            pass


# ==============================================================================
# 2. Live On-Chain Account Telemetry (Read-Only via Hyperliquid Info API)
# ==============================================================================
def fetch_onchain_account_state(account_address: Optional[str]) -> Dict[str, Any]:
    if not account_address or not account_address.startswith("0x") or len(account_address) != 42:
        return {
            "connected": False,
            "account_address": account_address,
            "perp_account_value_usd": 0.0,
            "perp_withdrawable_usd": 0.0,
            "spot_usdc_usd": 0.0,
            "vault_total_equity_usd": 0.0,
            "total_equity_usd": 0.0,
            "vault_positions": {},
            "error": "유효한 지갑 주소가 설정되지 않았습니다.",
        }

    try:
        def _post_info(pl: dict) -> Any:
            rq = urllib.request.Request(
                constants.MAINNET_API_URL + "/info",
                data=json.dumps(pl).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(rq, timeout=6) as rp:
                return json.loads(rp.read().decode("utf-8"))

        now_ms = int(time.time() * 1000)

        # 1) Perp Clearinghouse State
        ch = _post_info({"type": "clearinghouseState", "user": account_address}) or {}
        ms = ch.get("marginSummary") or {}
        perp_acct_val = float(ms.get("accountValue", 0.0) or 0.0)
        perp_withdrawable = float(ch.get("withdrawable", 0.0) or 0.0)

        # 2) Spot Clearinghouse State & Unified Account Detection
        spot_usdc = 0.0
        is_unified_account = False
        try:
            u_abs = _post_info({"type": "userAbstraction", "user": account_address})
            if isinstance(u_abs, str) and "unified" in u_abs.lower():
                is_unified_account = True
        except Exception:
            pass

        try:
            sp = _post_info({"type": "spotClearinghouseState", "user": account_address}) or {}
            avail_after_maint = None
            for pair in sp.get("tokenToAvailableAfterMaintenance", []) or []:
                if isinstance(pair, list) and len(pair) == 2 and int(pair[0]) == 0:
                    avail_after_maint = float(pair[1] or 0.0)
                    break
            for b in sp.get("balances", []):
                if str(b.get("coin", "")).upper() == "USDC":
                    spot_usdc = float(b.get("total", 0.0) or 0.0) - float(b.get("hold", 0.0) or 0.0)
                    if avail_after_maint is not None:
                        spot_usdc = min(spot_usdc, avail_after_maint)
                    break
        except Exception:
            pass

        # 3) User Vault Equities + Lockup Timestamps
        raw_veq = _post_info({"type": "userVaultEquities", "user": account_address})
        vault_positions: Dict[str, Dict[str, Any]] = {}
        vault_total = 0.0
        if isinstance(raw_veq, list):
            for item in raw_veq:
                vaddr = str(item.get("vaultAddress", "")).lower()
                eq = float(item.get("equity", 0.0) or 0.0)
                if not vaddr or eq <= 0.01:
                    continue
                locked_ms = int(item.get("lockedUntilTimestamp", 0) or 0)
                is_locked = locked_ms > (now_ms + 30_000)
                locked_until_str = (
                    datetime.fromtimestamp(locked_ms / 1000.0).strftime("%Y-%m-%d %H:%M")
                    if locked_ms > 0 else None
                )
                vault_positions[vaddr] = {
                    "address": vaddr,
                    "equity_usd": round(eq, 4),
                    "locked_until_ms": locked_ms,
                    "locked_until": locked_until_str,
                    "is_locked": is_locked,
                }
                vault_total += eq

        perp_wd_floor = math.floor(max(0.0, perp_withdrawable) * 100.0) / 100.0
        spot_usdc_floor = math.floor(max(0.0, spot_usdc) * 100.0) / 100.0
        total_eq = perp_wd_floor + spot_usdc_floor + vault_total
        return {
            "connected": True,
            "account_address": account_address,
            "is_unified_account": is_unified_account,
            "perp_account_value_usd": round(perp_acct_val, 2),
            "perp_withdrawable_usd": perp_wd_floor,
            "spot_usdc_usd": spot_usdc_floor,
            "vault_total_equity_usd": round(vault_total, 2),
            "total_equity_usd": round(total_eq, 2),
            "vault_positions": vault_positions,
            "fetched_at": datetime.now().isoformat(timespec="seconds"),
        }
    except Exception as e:
        return {
            "connected": False,
            "account_address": account_address,
            "perp_account_value_usd": 0.0,
            "perp_withdrawable_usd": 0.0,
            "spot_usdc_usd": 0.0,
            "vault_total_equity_usd": 0.0,
            "total_equity_usd": 0.0,
            "vault_positions": {},
            "error": str(e),
        }


def fetch_live_vault_follower_details(
    account_address: Optional[str],
    vault_addresses: List[str],
) -> Dict[str, Dict[str, Any]]:
    """
    Fetches real-time Hyperliquid `vaultDetails(vaultAddress, user)` in parallel
    so our dashboard matches Hyperliquid UI (`Your Deposits`, `All-time Earned`,
    `Past Month Return APR`, and exact invested principal `basis = vaultEquity - pnl`) 100%.
    """
    if not account_address or not vault_addresses:
        return {}
    from concurrent.futures import ThreadPoolExecutor

    addrs_clean = sorted({str(a).strip().lower() for a in vault_addresses if a})

    def _hl_post_fast(payload: dict) -> Any:
        req = urllib.request.Request(
            constants.MAINNET_API_URL + "/info",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _fetch_one(vaddr: str) -> Tuple[str, Optional[Dict[str, Any]]]:
        try:
            vd = _hl_post_fast({"type": "vaultDetails", "vaultAddress": vaddr, "user": account_address}) or {}
            fs = vd.get("followerState") or {}
            eq = float(fs.get("vaultEquity", 0.0) or 0.0)
            cur_pnl = float(fs.get("pnl", 0.0) or 0.0)
            all_pnl = float(fs.get("allTimePnl", cur_pnl) or 0.0)
            principal = round(max(0.0, eq - cur_pnl), 2)
            hl_apr_pct = round(float(vd.get("apr", 0.0) or 0.0) * 100.0, 2)
            comm = float(vd.get("leaderCommission", 0.10) or 0.10)
            return vaddr, {
                "address": vaddr,
                "name": str(vd.get("name") or vaddr[:12]),
                "vault_equity_usd": eq,
                "pnl_usd": cur_pnl,
                "all_time_pnl_usd": all_pnl,
                "principal_usd": principal,
                "hl_apr_pct": hl_apr_pct,
                "leader_commission": comm,
                "tvl_usd": float(vd.get("tvl", 0.0) or 0.0) if vd.get("tvl") is not None else None,
                "allow_deposits": bool(vd.get("allowDeposits", True)),
                "entry_time_ms": int(fs.get("vaultEntryTime", 0) or 0),
                "lockup_until_ms": int(fs.get("lockupUntil", 0) or 0),
            }
        except Exception:
            return vaddr, None

    out: Dict[str, Dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=min(8, max(1, len(addrs_clean)))) as pool:
        for k, val in pool.map(_fetch_one, addrs_clean):
            if val is not None:
                out[k] = val
    return out


_LEDGER_CACHE_LOCK = threading.Lock() if "threading" in globals() else __import__("threading").Lock()
_LEDGER_RAW_CACHE: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}


def _fetch_raw_wallet_ledger(account_address: str, ttl_sec: float = 10.0) -> List[Dict[str, Any]]:
    addr_low = (account_address or "").strip().lower()
    if not addr_low.startswith("0x"):
        return []
    now_t = time.time()
    if ttl_sec > 0:
        with _LEDGER_CACHE_LOCK:
            cached = _LEDGER_RAW_CACHE.get(addr_low)
            if cached and (now_t - cached[0]) < ttl_sec:
                return cached[1]

    req = urllib.request.Request(
        constants.MAINNET_API_URL + "/info",
        data=json.dumps({
            "type": "userNonFundingLedgerUpdates",
            "user": account_address,
            "startTime": 0,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        led = json.loads(resp.read().decode("utf-8"))
    if not isinstance(led, list):
        return []
    led_sorted = sorted(
        [e for e in led if isinstance(e, dict)],
        key=lambda x: int(x.get("time", 0) or 0),
    )
    with _LEDGER_CACHE_LOCK:
        _LEDGER_RAW_CACHE[addr_low] = (now_t, led_sorted)
    return led_sorted


def _resolve_vault_names_helper(extra_names: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    names: Dict[str, str] = {}
    # 1. Latest snapshot names
    try:
        snap_files = sorted([f for f in SNAP_DIR.glob("*.json") if not f.name.endswith(".bak")])
        if snap_files:
            rows = json.loads(snap_files[-1].read_text(encoding="utf-8"))
            if isinstance(rows, list):
                for r in rows:
                    a = str(r.get("address", "")).strip().lower()
                    nm = str(r.get("name", "")).strip()
                    if a and nm:
                        names[a] = nm
    except Exception:
        pass
    # 2. Execution log names (captures exited vaults like pakhom, Akka Hyper AI, Quant Mirror)
    try:
        if AUTOBOT_LOG_FILE.exists():
            logs = json.loads(AUTOBOT_LOG_FILE.read_text(encoding="utf-8"))
            if isinstance(logs, list):
                for entry in reversed(logs):
                    a = str(entry.get("address", "")).strip().lower()
                    nm = str(entry.get("vault", "")).strip()
                    if a and nm and a != nm.lower() and "perps account" not in nm.lower():
                        names[a] = nm
    except Exception:
        pass
    # 3. Caller-supplied live names
    if extra_names:
        for k, v in extra_names.items():
            if k and v:
                names[str(k).strip().lower()] = str(v).strip()
    return names


def fetch_wallet_vault_ledger_summary(
    account_address: Optional[str],
    vault_name_map: Optional[Dict[str, str]] = None,
    live_holdings_map: Optional[Dict[str, Dict[str, Any]]] = None,
    snapshots: Optional[Dict[str, Dict[str, Any]]] = None,
    ttl_sec: float = 10.0,
) -> Dict[str, Any]:
    """
    Reconstructs the active portfolio session directly from Hyperliquid L1
    `userNonFundingLedgerUpdates(startTime=0)`:
      1) Detects exact active deployment session start (`invest_date = '2026-11-02'`),
         preventing stale `followerState.vaultEntryTime` (e.g. Jan test deposits) from polluting start dates.
      2) Computes exact external capital (`net_capital_usd = $7,881.78`).
      3) Groups all `vaultWithdraw` & `vaultDeposit` transactions into chronological rebalance batches
         with exact realized PnL (`netWithdrawnUsd - basis`) and follow-up live unrealized PnL per lot.
    """
    if not account_address or not account_address.startswith("0x"):
        return {"ok": False}
    try:
        led = _fetch_raw_wallet_ledger(account_address, ttl_sec=ttl_sec)
    except Exception:
        return {"ok": False}
    if not led:
        return {"ok": False}

    addr_low = account_address.strip().lower()
    name_map = _resolve_vault_names_helper(vault_name_map)

    vault_basis_map: Dict[str, float] = {}
    wallet_cash_est = 0.0
    session_started = False
    session_start_ms = 0
    session_net_capital = 0.0
    session_vault_events: List[Dict[str, Any]] = []
    session_funding_events: List[Dict[str, Any]] = []

    for ev in led:
        t_ms = int(ev.get("time", 0) or 0)
        dt_obj = datetime.fromtimestamp(t_ms / 1000.0) if t_ms > 0 else datetime.now()
        ts_str = dt_obj.strftime("%Y-%m-%d %H:%M:%S")
        date_str = dt_obj.strftime("%Y-%m-%d")
        d = ev.get("delta") or {}
        dtype = str(d.get("type", ""))

        total_vault_basis = sum(v for v in vault_basis_map.values() if v > 0.01)

        if dtype == "deposit":
            amt = float(d.get("usdc", 0.0) or 0.0)
            wallet_cash_est += amt
            if session_started and total_vault_basis > 1.0:
                session_net_capital += amt
                session_funding_events.append({"time_ms": t_ms, "date": date_str, "ts": ts_str, "delta_usd": amt})
        elif dtype == "withdraw":
            amt = float(d.get("usdc", 0.0) or 0.0)
            wallet_cash_est = max(0.0, wallet_cash_est - amt)
            if session_started and total_vault_basis > 1.0:
                session_net_capital = max(0.0, session_net_capital - amt)
                session_funding_events.append({"time_ms": t_ms, "date": date_str, "ts": ts_str, "delta_usd": -amt})
        elif dtype == "send":
            amt = float(d.get("usdcValue", d.get("amount", 0.0)) or 0.0)
            src = str(d.get("user", "")).lower()
            dst = str(d.get("destination", "")).lower()
            if dst == addr_low and src != addr_low:
                wallet_cash_est += amt
                if session_started and total_vault_basis > 1.0:
                    session_net_capital += amt
                    session_funding_events.append({"time_ms": t_ms, "date": date_str, "ts": ts_str, "delta_usd": amt})
            elif src == addr_low and dst != addr_low:
                wallet_cash_est = max(0.0, wallet_cash_est - amt)
                if session_started and total_vault_basis > 1.0:
                    session_net_capital = max(0.0, session_net_capital - amt)
                    session_funding_events.append({"time_ms": t_ms, "date": date_str, "ts": ts_str, "delta_usd": -amt})
        elif dtype == "vaultDeposit":
            vaddr = str(d.get("vault", "")).strip().lower()
            amt = float(d.get("usdc", 0.0) or 0.0)
            if amt <= 0 or not vaddr:
                continue
            # Start a fresh active session whenever prior vault basis was fully exited (<= $1.00)
            if total_vault_basis <= 1.0:
                session_started = True
                session_start_ms = t_ms
                session_net_capital = max(wallet_cash_est, amt)
                session_vault_events = []
                session_funding_events = []
            session_vault_events.append({
                "time_ms": t_ms,
                "ts": ts_str,
                "date": date_str,
                "kind": "DEPOSIT",
                "vault": vaddr,
                "name": name_map.get(vaddr, vaddr[:12] + "..."),
                "usdc": round(amt, 6),
                "hash": str(ev.get("hash", "")),
            })
            vault_basis_map[vaddr] = vault_basis_map.get(vaddr, 0.0) + amt
            wallet_cash_est = max(0.0, wallet_cash_est - amt)
        elif dtype == "vaultWithdraw":
            vaddr = str(d.get("vault", "")).strip().lower()
            if not vaddr:
                continue
            basis = float(d.get("basis", 0.0) or 0.0)
            net_out = float(d.get("netWithdrawnUsd", 0.0) or 0.0)
            req_usd = float(d.get("requestedUsd", net_out) or net_out)
            comm = float(d.get("commission", 0.0) or 0.0)
            closing_cost = float(d.get("closingCost", 0.0) or 0.0)
            prev_b = vault_basis_map.get(vaddr, basis)
            eff_basis = basis if basis > 0.0 else prev_b
            rem_b = max(0.0, prev_b - eff_basis)
            realized_pnl = net_out - eff_basis
            realized_pct = (realized_pnl / eff_basis * 100.0) if eff_basis > 0 else 0.0
            if session_started:
                session_vault_events.append({
                    "time_ms": t_ms,
                    "ts": ts_str,
                    "date": date_str,
                    "kind": "WITHDRAW",
                    "vault": vaddr,
                    "name": name_map.get(vaddr, vaddr[:12] + "..."),
                    "basis_usd": round(eff_basis, 6),
                    "net_withdrawn_usd": round(net_out, 6),
                    "requested_usd": round(req_usd, 6),
                    "commission_usd": round(comm, 6),
                    "closing_cost_usd": round(closing_cost, 6),
                    "realized_pnl_usd": round(realized_pnl, 6),
                    "realized_pnl_pct": round(realized_pct, 2),
                    "is_full_exit": rem_b <= 1.0,
                    "hash": str(ev.get("hash", "")),
                })
            vault_basis_map[vaddr] = rem_b
            wallet_cash_est += net_out

    if not session_started or session_start_ms <= 0:
        return {"ok": False}

    invest_dt = datetime.fromtimestamp(session_start_ms / 1000.0)
    invest_date = invest_dt.strftime("%Y-%m-%d")

    # Match execution logs by timestamp for trigger labeling
    exec_triggers: List[Tuple[float, str]] = []
    try:
        if AUTOBOT_LOG_FILE.exists():
            logs = json.loads(AUTOBOT_LOG_FILE.read_text(encoding="utf-8"))
            if isinstance(logs, list):
                for l_item in logs:
                    if l_item.get("status") != "OK":
                        continue
                    act = str(l_item.get("action", ""))
                    if act not in ("DEPOSIT", "WITHDRAW_FULL", "WITHDRAW_TRIM", "WITHDRAW_PARTIAL"):
                        continue
                    t_s = str(l_item.get("ts", ""))
                    trig = str(l_item.get("trigger", ""))
                    if t_s and trig:
                        exec_triggers.append((datetime.fromisoformat(t_s).timestamp() * 1000.0, trig))
    except Exception:
        pass

    # Pair DEPOSIT lots with subsequent WITHDRAW events (FIFO) and live unrealized PnL
    dep_lots_by_vault: Dict[str, List[Dict[str, Any]]] = {}
    for sev in session_vault_events:
        vaddr = sev["vault"]
        if sev["kind"] == "DEPOSIT":
            lot = {
                "event": sev,
                "orig_usd": float(sev["usdc"]),
                "rem_usd": float(sev["usdc"]),
                "closed_net_usd": 0.0,
                "closed_basis_usd": 0.0,
                "closed_at": None,
            }
            sev["_lot"] = lot
            dep_lots_by_vault.setdefault(vaddr, []).append(lot)
        elif sev["kind"] == "WITHDRAW":
            w_basis = float(sev["basis_usd"])
            w_net = float(sev["net_withdrawn_usd"])
            w_ts = sev["ts"][:16]
            lots = dep_lots_by_vault.get(vaddr, [])
            rem_to_match = w_basis
            for lot in lots:
                if lot["rem_usd"] <= 1e-6 or rem_to_match <= 1e-6:
                    continue
                take_b = min(lot["rem_usd"], rem_to_match)
                share_ratio = (take_b / w_basis) if w_basis > 0 else 0.0
                lot["rem_usd"] = max(0.0, lot["rem_usd"] - take_b)
                lot["closed_basis_usd"] += take_b
                lot["closed_net_usd"] += w_net * share_ratio
                lot["closed_at"] = w_ts
                rem_to_match -= take_b

    # Allocate exact live unrealized PnL across currently open lots per vault
    snap_dates = sorted(snapshots.keys()) if snapshots else []
    latest_snap_d = snap_dates[-1] if snap_dates else None
    live_map = live_holdings_map or {}

    for vaddr, lots in dep_lots_by_vault.items():
        open_lots = [lt for lt in lots if lt["rem_usd"] > 0.5]
        live_info = live_map.get(vaddr)
        if open_lots and live_info is not None:
            target_live_pnl = float(live_info.get("pnl", 0.0) or 0.0)
            if len(open_lots) == 1:
                open_lots[0]["open_pnl_usd"] = target_live_pnl
            else:
                # Estimate relative PnL per lot from snapshot curve since each lot's deposit date,
                # then shift residual proportionally to lot principal so sum == exact live PnL
                est_pnls: List[float] = []
                total_open_rem = sum(lt["rem_usd"] for lt in open_lots)
                for lt in open_lots:
                    l_date = lt["event"]["date"]
                    est_p = 0.0
                    if snapshots and latest_snap_d:
                        ref_d = next((sd for sd in snap_dates if sd >= l_date and vaddr in snapshots[sd]), None)
                        if ref_d and vaddr in snapshots.get(latest_snap_d, {}):
                            s0 = snapshots[ref_d][vaddr]
                            s1 = snapshots[latest_snap_d][vaddr]
                            if s0.get("alltime_pnl") and s1.get("alltime_pnl"):
                                p_diff = float(s1["alltime_pnl"][-1]) - float(s0["alltime_pnl"][-1])
                                tvl0 = max(float(s0.get("tvl", 1.0) or 1.0), 1.0)
                                est_p = p_diff * (lt["rem_usd"] / tvl0)
                    est_pnls.append(est_p)
                residual = target_live_pnl - sum(est_pnls)
                running_alloc = 0.0
                for idx_l, lt in enumerate(open_lots):
                    if idx_l == len(open_lots) - 1:
                        lt["open_pnl_usd"] = target_live_pnl - running_alloc
                    else:
                        w = (lt["rem_usd"] / total_open_rem) if total_open_rem > 0 else (1.0 / len(open_lots))
                        val_p = round(est_pnls[idx_l] + residual * w, 2)
                        lt["open_pnl_usd"] = val_p
                        running_alloc += val_p
        else:
            for lt in open_lots:
                lt["open_pnl_usd"] = 0.0

    # Group events into execution batches (5-minute window)
    raw_batches: List[List[Dict[str, Any]]] = []
    for sev in session_vault_events:
        if not raw_batches or (sev["time_ms"] - raw_batches[-1][-1]["time_ms"]) > 300_000:
            raw_batches.append([sev])
        else:
            raw_batches[-1].append(sev)

    rebalance_history: List[Dict[str, Any]] = []
    rebalance_seq = 0
    cum_realized_pnl = 0.0
    total_withdrawn_basis = 0.0
    total_withdrawn_net = 0.0
    total_commission_paid = 0.0

    for b_idx, batch_evs in enumerate(raw_batches):
        b_start_ms = batch_evs[0]["time_ms"]
        b_end_ms = batch_evs[-1]["time_ms"]
        b_ts = batch_evs[0]["ts"][:16]
        b_date = batch_evs[0]["date"]

        withdraws_raw = [e for e in batch_evs if e["kind"] == "WITHDRAW"]
        deposits_raw = [e for e in batch_evs if e["kind"] == "DEPOSIT"]

        # Match trigger code from autobot_exec_log.json
        matched_trig = ""
        best_gap = 600_000.0
        for e_ms, trig in exec_triggers:
            gap = abs(e_ms - b_start_ms)
            if gap <= best_gap:
                best_gap = gap
                matched_trig = trig

        if b_idx == 0 and not withdraws_raw:
            event_kind = "INITIAL_DEPLOY"
            title_ko = "최초 포트폴리오 구축"
            badge_ko = "🚀 최초 진입"
            reason_ko = "SGRA+ 챔피언 전략 최초 자금 분산 예치"
        elif withdraws_raw and deposits_raw:
            rebalance_seq += 1
            event_kind = "REBALANCE"
            if matched_trig == "EMERGENCY_EXIT":
                title_ko = f"{rebalance_seq}차 리밸런싱"
                badge_ko = "⚡ 비상 방어 교체"
                reason_ko = "위험·낙폭 임계치 도달 볼트 전액 청산 후 우량 코어 볼트 재투입"
            elif matched_trig == "SCHEDULED_14D":
                title_ko = f"{rebalance_seq}차 리밸런싱"
                badge_ko = "📅 14일 정기 교체"
                reason_ko = "14일 주기 SGRA+ 정기 스코어 재산정 및 비중 리밸런싱"
            elif matched_trig == "MANUAL_FORCE":
                title_ko = f"{rebalance_seq}차 리밸런싱"
                badge_ko = "🛠️ 수동 즉시 리밸런싱"
                reason_ko = "사용자 수동 실행에 따른 즉시 포트폴리오 교체"
            else:
                title_ko = f"{rebalance_seq}차 리밸런싱"
                badge_ko = "🔄 포트폴리오 교체"
                reason_ko = "온체인 볼트 출금 및 신규 볼트 재배치"
        elif withdraws_raw:
            rebalance_seq += 1
            event_kind = "WITHDRAW_ONLY"
            title_ko = f"{rebalance_seq}차 리밸런싱 (출금)"
            badge_ko = "📤 볼트 회수"
            reason_ko = "보유 볼트 자금 회수"
        else:
            event_kind = "DEPOSIT_ADD"
            title_ko = "추가 분산 예치"
            badge_ko = "📥 추가 투입"
            reason_ko = "유휴 현금 볼트 추가 예치"

        w_items = []
        b_w_basis = 0.0
        b_w_net = 0.0
        b_realized = 0.0
        b_comm = 0.0
        for w in withdraws_raw:
            wb = round(float(w["basis_usd"]), 2)
            wn = round(float(w["net_withdrawn_usd"]), 2)
            wp = round(float(w["realized_pnl_usd"]), 2)
            wc = round(float(w["commission_usd"]), 2)
            b_w_basis += wb
            b_w_net += wn
            b_realized += wp
            b_comm += wc
            w_items.append({
                "vault": w["vault"],
                "name": name_map.get(w["vault"], w["name"]),
                "basis_usd": wb,
                "net_withdrawn_usd": wn,
                "realized_pnl_usd": wp,
                "realized_pnl_pct": round((wp / wb * 100.0) if wb > 0 else 0.0, 2),
                "commission_usd": wc,
                "is_full_exit": bool(w["is_full_exit"]),
            })

        cum_realized_pnl = round(cum_realized_pnl + b_realized, 2)
        total_withdrawn_basis = round(total_withdrawn_basis + b_w_basis, 2)
        total_withdrawn_net = round(total_withdrawn_net + b_w_net, 2)
        total_commission_paid = round(total_commission_paid + b_comm, 2)

        d_items = []
        b_dep_sum = 0.0
        b_dep_followup_pnl = 0.0
        for dep in deposits_raw:
            lt = dep.get("_lot") or {}
            orig_u = round(float(dep["usdc"]), 2)
            b_dep_sum += orig_u
            if lt.get("rem_usd", 0.0) <= 0.5 and lt.get("closed_basis_usd", 0.0) > 0:
                lot_status = "CLOSED"
                lot_pnl = round(float(lt["closed_net_usd"] - lt["closed_basis_usd"]), 2)
                lot_cur_val = round(float(lt["closed_net_usd"]), 2)
                closed_at_str = lt.get("closed_at")
            else:
                lot_status = "ACTIVE"
                open_pnl = float(lt.get("open_pnl_usd", 0.0) or 0.0)
                partial_closed_pnl = float(lt.get("closed_net_usd", 0.0) - lt.get("closed_basis_usd", 0.0))
                lot_pnl = round(open_pnl + partial_closed_pnl, 2)
                lot_cur_val = round(orig_u + lot_pnl, 2)
                closed_at_str = None
            lot_pct = round((lot_pnl / orig_u * 100.0) if orig_u > 0 else 0.0, 2)
            b_dep_followup_pnl += lot_pnl
            d_items.append({
                "vault": dep["vault"],
                "name": name_map.get(dep["vault"], dep["name"]),
                "amount_usd": orig_u,
                "lot_status": lot_status,
                "closed_at": closed_at_str,
                "followup_value_usd": lot_cur_val,
                "followup_pnl_usd": lot_pnl,
                "followup_pnl_pct": lot_pct,
            })

        d_items.sort(key=lambda x: x["amount_usd"], reverse=True)
        b_dep_sum = round(b_dep_sum, 2)
        b_dep_followup_pnl = round(b_dep_followup_pnl, 2)

        rebalance_history.append({
            "seq": rebalance_seq if event_kind != "INITIAL_DEPLOY" else 0,
            "event_kind": event_kind,
            "trigger": matched_trig or event_kind,
            "title": title_ko,
            "badge": badge_ko,
            "reason": reason_ko,
            "ts": b_ts,
            "date": b_date,
            "time_ms": b_start_ms,
            "end_time_ms": b_end_ms,
            "withdrawals": w_items,
            "deposits": d_items,
            "withdrawn_basis_usd": round(b_w_basis, 2),
            "withdrawn_net_usd": round(b_w_net, 2),
            "realized_pnl_usd": round(b_realized, 2),
            "realized_pnl_pct": round((b_realized / b_w_basis * 100.0) if b_w_basis > 0 else 0.0, 2),
            "cumulative_realized_pnl_usd": cum_realized_pnl,
            "commission_usd": round(b_comm, 2),
            "deposited_total_usd": b_dep_sum,
            "deposits_followup_pnl_usd": b_dep_followup_pnl,
            "deposits_followup_pnl_pct": round((b_dep_followup_pnl / b_dep_sum * 100.0) if b_dep_sum > 0 else 0.0, 2),
        })

    # Reverse chronological order (most recent rebalance at top) for UI display
    rebalance_history_desc = list(reversed(rebalance_history))
    last_reb_ts = next((r["ts"] for r in rebalance_history_desc if r["event_kind"] != "INITIAL_DEPLOY"), None)

    return {
        "ok": True,
        "invest_date": invest_date,
        "session_start_ms": session_start_ms,
        "session_start_ts": invest_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "net_capital_usd": round(session_net_capital, 2),
        "rebalance_count": rebalance_seq,
        "last_rebalance_ts": last_reb_ts,
        "total_withdrawn_basis_usd": total_withdrawn_basis,
        "total_withdrawn_net_usd": total_withdrawn_net,
        "realized_pnl_usd": cum_realized_pnl,
        "realized_pnl_pct_on_exited": round(
            (cum_realized_pnl / total_withdrawn_basis * 100.0) if total_withdrawn_basis > 0 else 0.0, 2
        ),
        "total_commission_usd": total_commission_paid,
        "session_vault_events": session_vault_events,
        "session_funding_events": session_funding_events,
        "rebalance_history": rebalance_history_desc,
    }


def compute_net_wallet_capital(account_address: Optional[str], fallback_capital: float = 0.0) -> float:
    """
    Computes the exact net external USDC capital funded into the active portfolio session
    from Hyperliquid L1 `userNonFundingLedgerUpdates`.
    """
    if not account_address or not account_address.startswith("0x"):
        return round(fallback_capital, 2)
    summary = fetch_wallet_vault_ledger_summary(account_address, ttl_sec=10.0)
    if summary.get("ok") and float(summary.get("net_capital_usd", 0.0) or 0.0) >= 100.0:
        return round(float(summary["net_capital_usd"]), 2)
    return round(fallback_capital, 2)


# ==============================================================================
# 3. Point-in-Time SGRA+ v3 All-Weather Shield Signal Engine
#    (Dual-Tier Skin + Low-Beta Anchors + Corr-Filtered Risk Parity + Bear Guard + HWM Shield)
# ==============================================================================
def _pairwise_corr_vec(v1: Dict[str, Any], v2: Dict[str, Any]) -> float:
    a, b = v1.get("r45_vec"), v2.get("r45_vec")
    if a is None or b is None:
        return 0.0
    m = min(len(a), len(b))
    if m < 10:
        return 0.0
    x, y = a[-m:], b[-m:]
    sx, sy = float(np.std(x)), float(np.std(y))
    if sx < 1e-6 or sy < 1e-6:
        return 0.0
    return float(np.mean((x - np.mean(x)) * (y - np.mean(y))) / (sx * sy))


def _verify_live_vault_allow_status(vault_addr: str) -> Optional[bool]:
    """Double-checks live Hyperliquid `/info` `vaultDetails` before declaring an `allow=False` emergency exit."""
    try:
        rq = urllib.request.Request(
            constants.MAINNET_API_URL + "/info",
            data=json.dumps({"type": "vaultDetails", "vaultAddress": vault_addr}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(rq, timeout=4.5) as rp:
            d = json.loads(rp.read().decode("utf-8")) or {}
        if "allowDeposits" in d or "isClosed" in d:
            return bool(d.get("allowDeposits", True)) and not bool(d.get("isClosed", False))
    except Exception:
        pass
    return None


def _verify_live_vault_mdd(vault_addr: str) -> Optional[Tuple[float, float, int]]:
    """
    Double-checks live Hyperliquid `/info` `vaultDetails` and computes exact official
    Hyperliquid `Jce` All-time Max Drawdown (%) and current drawdown_now (%) before
    firing any MDD/drawdown-triggered `EMERGENCY_EXIT`.
    Prevents 1-day stale/legacy snapshot glitches (e.g. 11-point thumbnail MDD=90.37%)
    from falsely liquidating healthy holdings.
    Returns (max_dd_pct, drawdown_now_pct, n_points) or None on network error.
    """
    try:
        rq = urllib.request.Request(
            constants.MAINNET_API_URL + "/info",
            data=json.dumps({"type": "vaultDetails", "vaultAddress": vault_addr}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(rq, timeout=5.0) as rp:
            d = json.loads(rp.read().decode("utf-8")) or {}
        portfolio = d.get("portfolio") or []
        pnl_hist, av_hist = [], []
        for entry in portfolio:
            if isinstance(entry, (list, tuple)) and len(entry) >= 2 and entry[0] == "allTime":
                pinfo = entry[1] if isinstance(entry[1], dict) else {}
                pnl_hist = pinfo.get("pnlHistory") or []
                av_hist = pinfo.get("accountValueHistory") or []
                break
        if len(pnl_hist) < 3 or len(av_hist) < 3:
            return None

        n_peak = 0.0
        r_peak_av = 0.0
        max_dd_ratio = 0.0
        last_c = 0.0
        min_c = 0.0
        max_av = 0.0
        pts = 0
        for idx, p_item in enumerate(pnl_hist):
            if not (isinstance(p_item, (list, tuple)) and len(p_item) >= 2):
                continue
            c = float(p_item[1] or 0.0)
            av = (
                float(av_hist[idx][1] or 0.0)
                if idx < len(av_hist) and isinstance(av_hist[idx], (list, tuple)) and len(av_hist[idx]) >= 2
                else 0.0
            )
            pts += 1
            last_c = c
            if c < min_c:
                min_c = c
            if av > max_av:
                max_av = av
            dd_ratio = 0.0 if r_peak_av <= 0.0 else ((n_peak - c) / r_peak_av)
            if dd_ratio > max_dd_ratio:
                max_dd_ratio = dd_ratio
            if c >= n_peak:
                n_peak = c
                r_peak_av = av

        if pts < 3:
            return None
        if max_dd_ratio == 0.0 and min_c < 0.0 and max_av > 0.0:
            max_dd_ratio = abs(min_c) / max_av
        if r_peak_av > 0.0 and n_peak > last_c:
            dd_now_pct = (n_peak - last_c) / r_peak_av * 100.0
        elif r_peak_av <= 0.0 and last_c < 0.0 and max_av > 0.0:
            dd_now_pct = abs(last_c) / max_av * 100.0
        else:
            dd_now_pct = 0.0
        return round(max(0.0, max_dd_ratio * 100.0), 2), round(max(0.0, dd_now_pct), 2), pts
    except Exception:
        return None


_WATCHLIST_POS_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}


def _fetch_live_vault_position_risk(vault_addrs: List[str], ttl_sec: float = 60.0) -> Dict[str, Dict[str, Any]]:
    """
    Fetches live Hyperliquid `clearinghouseState` for watched institutional vaults (e.g. PF1, Growi HF)
    to inspect open position unrealized PnL drag, long/short directionality, and effective leverage.
    """
    addrs_clean = sorted({str(a).strip().lower() for a in (vault_addrs or []) if str(a).strip().startswith("0x")})
    if not addrs_clean:
        return {}
    now_t = time.time()
    out: Dict[str, Dict[str, Any]] = {}
    to_query: List[str] = []
    for a in addrs_clean:
        cached = _WATCHLIST_POS_CACHE.get(a)
        if cached and (now_t - cached[0]) < ttl_sec:
            out[a] = cached[1]
        else:
            to_query.append(a)
    if not to_query:
        return out

    def _query_one(vaddr: str) -> Tuple[str, Optional[Dict[str, Any]]]:
        try:
            rq = urllib.request.Request(
                constants.MAINNET_API_URL + "/info",
                data=json.dumps({"type": "clearinghouseState", "user": vaddr}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(rq, timeout=4.5) as rp:
                ch = json.loads(rp.read().decode("utf-8")) or {}
            ms = ch.get("marginSummary") or {}
            av = float(ms.get("accountValue", 0.0) or 0.0)
            aps = ch.get("assetPositions") or []
            long_cnt, short_cnt = 0, 0
            long_ntl, short_ntl, upnl_sum = 0.0, 0.0, 0.0
            worst_coin, worst_upnl = None, 0.0
            max_coin, max_coin_side, max_coin_ntl = None, None, 0.0
            for ap in aps:
                pos = ap.get("position") or {}
                szi = float(pos.get("szi", 0.0) or 0.0)
                if abs(szi) <= 1e-12:
                    continue
                pval = abs(float(pos.get("positionValue", 0.0) or 0.0))
                upnl = float(pos.get("unrealizedPnl", 0.0) or 0.0)
                upnl_sum += upnl
                if szi > 0:
                    long_cnt += 1
                    long_ntl += pval
                else:
                    short_cnt += 1
                    short_ntl += pval
                if pval > max_coin_ntl:
                    max_coin_ntl = pval
                    max_coin = str(pos.get("coin") or "")
                    max_coin_side = "LONG" if szi > 0 else "SHORT"
                if upnl < worst_upnl:
                    worst_upnl = upnl
                    worst_coin = str(pos.get("coin") or "")
            denom = max(av, 1.0)
            gross_ntl = long_ntl + short_ntl
            hedge_ratio = (min(long_ntl, short_ntl) / gross_ntl) if gross_ntl > 1e-6 else 1.0
            info_obj = {
                "ok": True,
                "account_value_usd": round(av, 2),
                "open_positions": long_cnt + short_cnt,
                "long_count": long_cnt,
                "short_count": short_cnt,
                "net_exposure_ratio": round((long_ntl - short_ntl) / denom, 3),
                "gross_leverage": round(gross_ntl / denom, 3),
                "hedge_ratio": round(hedge_ratio, 3),
                "max_single_coin": max_coin,
                "max_single_coin_side": max_coin_side,
                "max_single_coin_ratio": round(max_coin_ntl / denom, 3) if av > 100.0 else 0.0,
                "unrealized_pnl_usd": round(upnl_sum, 2),
                "unrealized_pnl_pct": round((upnl_sum / denom) * 100.0, 2) if av > 100.0 else 0.0,
                "worst_coin": worst_coin,
                "worst_upnl_usd": round(worst_upnl, 2),
            }
            return vaddr, info_obj
        except Exception:
            return vaddr, None

    with ThreadPoolExecutor(max_workers=min(4, max(1, len(to_query)))) as pool:
        for k, val in pool.map(_query_one, to_query):
            if val is not None:
                _WATCHLIST_POS_CACHE[k] = (now_t, val)
                out[k] = val
    return out


def _get_emergency_cooldown_map(cooldown_days: float, now_dt: Optional[datetime] = None) -> Dict[str, Dict[str, Any]]:
    """
    Returns addresses currently inside the post-EMERGENCY_EXIT re-entry cooldown window
    based on confirmed LIVE/DRY_RUN `WITHDRAW_FULL` execution logs.
    """
    if cooldown_days <= 0.0:
        return {}
    ref_now = now_dt or datetime.now()
    out: Dict[str, Dict[str, Any]] = {}
    for row in load_exec_logs(limit=250):
        if not isinstance(row, dict):
            continue
        if str(row.get("trigger") or "").upper() != "EMERGENCY_EXIT":
            continue
        if str(row.get("action") or "").upper() != "WITHDRAW_FULL":
            continue
        if str(row.get("status") or "").upper() != "OK":
            continue
        addr = str(row.get("address") or "").strip().lower()
        ts_str = str(row.get("ts") or "").strip()
        if not addr or not ts_str or addr in out:
            continue
        try:
            dt_ev = datetime.fromisoformat(ts_str)
            if dt_ev.tzinfo is not None and ref_now.tzinfo is None:
                dt_ev = dt_ev.replace(tzinfo=None)
            elapsed_days = (ref_now - dt_ev).total_seconds() / 86400.0
        except Exception:
            continue
        if 0.0 <= elapsed_days < cooldown_days:
            out[addr] = {
                "address": addr,
                "name": str(row.get("vault") or addr[:12]),
                "exited_at": ts_str,
                "elapsed_days": round(elapsed_days, 1),
                "remaining_days": round(cooldown_days - elapsed_days, 1),
            }
    return out


def compute_sgra_signal(
    deploy_capital_usd: float,
    held_addresses: set,
    cfg: Dict[str, Any],
    held_principals: Optional[Dict[str, float]] = None,
    held_live_equities: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Computes the out-of-sample validated SGRA+ v3 All-Weather Shield target portfolio:
      - Dual-Tier Skin Alignment: High-Skin Specialist (TVL >= $20k & Skin >= 30%)
        OR Institutional Dollar Skin (TVL >= $40k & Leader USD >= $40k & Skin >= 12%).
      - Tail-Risk & Beta Filter: Official All-time MDD <= 40% (or Rule 1 180d Reformed MDD <= 25% & ret180 > 0),
        60d MDD <= 26%, Downside Crash Beta <= 1.00, 10d MDD expansion <= 6.5%p, 14d return >= -5%.
      - Crisis-Alpha Barbell & Correlation Control: Prioritizes at least 2 Low-Beta Crisis-Alpha Anchors
        (MDD60 <= 8.5%, BetaDn <= 0.40), retains Top-8 held compounders without HWM tax churn,
        penalizes 45d pairwise correlation > 0.45, and applies Non-Liquidating Bear Entry Guard.
      - Inverse Downside-Risk Allocation & Rule 2 HWM Principal Protection: weights proportional to
        SGRA_Score / sqrt(0.40*EffMDD + 0.35*MDD60 + 0.25*DownsideVol60), protecting non-emergency
        underwater holdings until break-even (+).
    """
    all_snap_files = sorted([f for f in SNAP_DIR.glob("*.json") if not f.name.endswith(".bak")])
    valid_snap_files = [f for f in all_snap_files if f.stat().st_size > 30000]
    snap_files = valid_snap_files if len(valid_snap_files) >= 5 else all_snap_files
    if len(snap_files) < 5:
        return {"error": "스냅샷 데이터가 부족합니다 (최소 5일 필요). analyze_top_vaults.py를 먼저 실행하세요."}

    recent_files = snap_files[-195:]
    panel_dates = [f.stem for f in recent_files]
    snaps_by_date = {}
    for f in recent_files:
        try:
            snaps_by_date[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            snaps_by_date[f.stem] = []

    latest_date = panel_dates[-1]
    latest_list = snaps_by_date[latest_date]
    if not latest_list:
        return {"error": f"최신 스냅샷({latest_date})이 비어 있습니다."}

    all_addrs = sorted({v["address"].lower() for d in panel_dates for v in snaps_by_date[d] if "address" in v})
    addr_idx = {a: i for i, a in enumerate(all_addrs)}
    T = len(panel_dates)
    N = len(all_addrs)

    pnl_mat = np.full((T, N), np.nan)
    tvl_mat = np.full((T, N), np.nan)
    mdd_mat = np.full((T, N), np.nan)
    allow_mat = np.zeros((T, N), dtype=bool)

    db_path = DATA_DIR / "pnl_history.db"
    if db_path.exists():
        try:
            conn = sqlite3.connect(str(db_path))
            cur = conn.cursor()
            cur.execute(
                "SELECT vault_address, collected_at, tvl, alltime_pnl FROM daily_pnl WHERE collected_at >= ?",
                (panel_dates[0],),
            )
            date_idx = {d: idx for idx, d in enumerate(panel_dates)}
            for addr, dt, tvl_db, apnl_db in cur.fetchall():
                a = str(addr or "").lower()
                if a in addr_idx and dt in date_idx:
                    ti, ai = date_idx[dt], addr_idx[a]
                    tvl_mat[ti, ai] = float(tvl_db or 0.0)
                    pnl_mat[ti, ai] = float(apnl_db or 0.0)
            conn.close()
        except Exception:
            pass

    for t, d in enumerate(panel_dates):
        for v in snaps_by_date[d]:
            a = str(v.get("address", "")).lower()
            if a not in addr_idx:
                continue
            i = addr_idx[a]
            p_arr = v.get("alltime_pnl", [])
            n_pts = len(p_arr) if isinstance(p_arr, list) else 0
            if isinstance(p_arr, list) and p_arr:
                pnl_mat[t, i] = float(p_arr[-1])
            elif v.get("pnl_alltime") is not None:
                pnl_mat[t, i] = float(v.get("pnl_alltime", 0.0) or 0.0)
            tvl_mat[t, i] = float(v.get("tvl", 0.0) or 0.0)
            raw_mdd_val = float(v.get("max_drawdown", 15.0) or 15.0)
            # Guard against legacy 11-12pt thumbnail snapshots (e.g. stale CI commit) poisoning mdd_mat
            if n_pts <= 15 and t > 0 and not np.isnan(mdd_mat[t - 1, i]) and raw_mdd_val > mdd_mat[t - 1, i] + 20.0:
                mdd_mat[t, i] = mdd_mat[t - 1, i]
            else:
                mdd_mat[t, i] = raw_mdd_val
            allow_mat[t, i] = bool(v.get("allow_deposits", True))

    ret_mat = np.full((T, N), np.nan)
    for t in range(1, T):
        valid = (~np.isnan(pnl_mat[t])) & (~np.isnan(pnl_mat[t - 1])) & (tvl_mat[t - 1] >= 5000.0)
        dpnl = pnl_mat[t, valid] - pnl_mat[t - 1, valid]
        ret_mat[t, valid] = np.clip(dpnl / tvl_mat[t - 1, valid], -0.35, 0.35)

    mkt_ret = np.zeros(T)
    for t in range(1, T):
        elig = (~np.isnan(ret_mat[t])) & (tvl_mat[t - 1] >= 15000.0) & allow_mat[t - 1]
        if np.any(elig):
            mkt_ret[t] = float(np.mean(ret_mat[t, elig]))

    mkt_eq_all = np.cumprod(1.0 + mkt_ret)
    m_sub30 = mkt_eq_all[max(0, T - 30):]
    m_r14 = mkt_ret[-min(14, T - 1):]
    m_r7 = mkt_ret[-min(7, T - 1):]
    mkt_cum14 = float(np.prod(1.0 + m_r14) - 1.0) if len(m_r14) else 0.0
    mkt_cum7 = float(np.prod(1.0 + m_r7) - 1.0) if len(m_r7) else 0.0
    mkt_dd30 = float((np.max(m_sub30) - m_sub30[-1]) / max(float(np.max(m_sub30)), 1e-9))

    m_win45 = mkt_ret[max(1, T - 45):]
    neg_mask = m_win45 < -0.0005
    m_neg_sq = float(np.sum(m_win45[neg_mask] ** 2)) + 1e-8

    v_feats: Dict[str, Dict[str, Any]] = {}
    pos14, elig_cnt = 0, 0

    for v in latest_list:
        addr = str(v.get("address", "")).lower()
        if not addr or addr in EXCLUDED_ADDRESSES or addr not in addr_idx:
            continue
        i = addr_idx[addr]
        r_series_raw = ret_mat[1:, i]
        vdays = int(np.sum(~np.isnan(r_series_raw)))
        r_clean = np.where(np.isnan(r_series_raw), 0.0, r_series_raw)
        r14 = r_clean[-14:] if len(r_clean) >= 14 else r_clean
        r7 = r_clean[-7:] if len(r_clean) >= 7 else r_clean
        r45 = r_clean[-len(m_win45):] if len(r_clean) >= len(m_win45) else r_clean
        ret14 = float(np.prod(1.0 + r14) - 1.0)
        ret7 = float(np.prod(1.0 + r7) - 1.0)

        r30 = r_clean[-30:] if len(r_clean) >= 30 else r_clean
        eq30 = np.cumprod(1.0 + np.concatenate([[0.0], r30]))
        pk30 = np.maximum.accumulate(eq30)
        dd30_now = float((pk30[-1] - eq30[-1]) / max(float(pk30[-1]), 1e-9)) * 100.0

        r60 = r_clean[-60:] if len(r_clean) >= 60 else r_clean
        eq60 = np.cumprod(1.0 + np.concatenate([[0.0], r60]))
        pk60 = np.maximum.accumulate(eq60)
        mdd60 = float(np.max((pk60 - eq60) / np.maximum(pk60, 1e-9))) * 100.0
        tdd60_ann = float(np.sqrt(np.mean(np.minimum(0.0, r60) ** 2)) * math.sqrt(365)) * 100.0
        mn60, mx60 = float(np.min(eq60)), float(np.max(eq60))
        pos_eq60 = (float(eq60[-1]) - mn60) / (mx60 - mn60) if (mx60 - mn60) > 1e-6 else 0.5
        ret60 = float(eq60[-1] - 1.0)

        if len(r45) == len(m_win45) and np.any(neg_mask):
            beta_down = float(np.sum(r45[neg_mask] * m_win45[neg_mask]) / m_neg_sq)
        else:
            beta_down = 0.5

        r180 = r_clean[-180:] if len(r_clean) >= 180 else r_clean
        eq180 = np.cumprod(1.0 + np.concatenate([[0.0], r180]))
        pk180 = np.maximum.accumulate(eq180)
        mdd_180d = float(np.max((pk180 - eq180) / np.maximum(pk180, 1e-9))) * 100.0
        ret180 = float(eq180[-1] - 1.0)

        tvl_now = float(v.get("tvl", 0.0) or 0.0)
        tvl_7d_ago = float(tvl_mat[max(0, T - 8), i]) if not np.isnan(tvl_mat[max(0, T - 8), i]) else tvl_now
        tvl_chg_7d = ((tvl_now - tvl_7d_ago) / max(tvl_7d_ago, 1.0)) * 100.0

        allow = bool(v.get("allow_deposits", True))
        if allow and tvl_now >= 15000.0 and vdays >= 10:
            elig_cnt += 1
            if ret14 > 0:
                pos14 += 1

        p_arr = v.get("alltime_pnl", [])
        n_pts_now = len(p_arr) if isinstance(p_arr, list) else 0
        pnl_alltime = float(p_arr[-1]) if (isinstance(p_arr, list) and p_arr) else float(v.get("pnl_alltime", 0.0) or 0.0)
        snap_mdd_now = float(v.get("max_drawdown", 15.0) or 15.0)
        mdd_win_10 = mdd_mat[max(0, T - 12):max(1, T - 9), i]
        mdd_win_10_valid = mdd_win_10[~np.isnan(mdd_win_10)]
        mdd_10d_ago = float(np.median(mdd_win_10_valid)) if len(mdd_win_10_valid) > 0 else snap_mdd_now
        mdd_exp_10d = snap_mdd_now - mdd_10d_ago

        v_feats[addr] = {
            "address": addr,
            "name": v.get("name", addr[:12]),
            "leader": str(v.get("leader", "") or "").strip().lower(),
            "allow": allow,
            "tvl": tvl_now,
            "tvl_chg_7d": round(tvl_chg_7d, 2),
            "vdays": vdays,
            "data_points": n_pts_now,
            "dd30_now": round(dd30_now, 2),
            "mdd_10d_ago": round(mdd_10d_ago, 2),
            "leader_ratio": float(v.get("leader_equity_ratio", 0.0) or 0.0),
            "leader_usd": float(v.get("leader_equity_usd", 0.0) or 0.0),
            "snap_sharpe": float(np.clip(float(v.get("sharpe_ratio", 0.0) or 0.0), -20.0, 50.0)),
            "robustness": float(v.get("robustness_score", 0.0) or 0.0),
            "snap_mdd": snap_mdd_now,
            "mdd60": round(mdd60, 2),
            "tdd60_ann": round(tdd60_ann, 2),
            "beta_down": round(beta_down, 3),
            "mdd_180d": round(mdd_180d, 2),
            "ret180": ret180,
            "pos_eq60": pos_eq60,
            "ret60": ret60,
            "mdd_exp_10d": round(mdd_exp_10d, 2),
            "drawdown_now": max(dd30_now, float(v.get("drawdown_now", 0.0) or 0.0)),
            "apr_30d": float(v.get("apr_30d", 0.0) or 0.0),
            "hl_apr_pct": float(v.get("apr_pct", 0.0) or 0.0),
            "pnl_alltime": pnl_alltime,
            "ret7": ret7,
            "ret14": ret14,
            "r45_vec": r45,
        }

    breadth14 = (pos14 / elig_cnt) if elig_cnt > 0 else 0.5
    is_bull = (mkt_cum14 > 0.010 and breadth14 >= 0.50 and mkt_cum7 > 0.0)
    is_bear = (not is_bull) and (
        mkt_cum14 < -0.015 or breadth14 < 0.40 or (mkt_dd30 > 0.040 and mkt_cum7 < 0.0)
    )
    regime = "BULL" if is_bull else ("BEAR" if is_bear else "NEUTRAL")

    # SGRA+ v3.5 High-Conviction 8.9% MDD & True-Collapse Guard Parameters
    max_slots = max(1, int(cfg.get("max_core_slots", 4)))
    min_spec_tvl = float(cfg.get("min_vault_tvl_usd", 20000.0))
    min_spec_skin = float(cfg.get("min_specialist_skin_ratio", 0.30))
    min_inst_usd = float(cfg.get("min_leader_equity_usd", 40000.0))
    min_inst_skin = float(cfg.get("min_leader_equity_ratio", 0.12))
    min_rob = float(cfg.get("min_robustness", 0.22))
    max_hist_mdd = float(cfg.get("max_historical_mdd_pct", 40.0))
    reformed_mdd_180 = float(cfg.get("reformed_mdd_180d_pct", 25.0))
    max_mdd60 = float(cfg.get("max_mdd_60d_pct", 42.0))
    max_beta_dn = float(cfg.get("max_downside_beta", 99.0))
    anchor_slots = int(cfg.get("anchor_slots", 0))
    bear_entry_guard = bool(cfg.get("bear_entry_guard_enabled", False))
    corr_pen_enabled = bool(cfg.get("corr_penalty_enabled", False))
    max_corr = float(cfg.get("max_pairwise_corr", 0.45))
    twin_corr_block = float(cfg.get("twin_corr_block_threshold", 0.85))
    rank_buf = int(cfg.get("rank_buffer", 2))
    max_entry_dd = float(cfg.get("max_entry_drawdown_pct", 38.0))
    min_active_mdd = float(cfg.get("min_active_mdd_pct", 2.2))
    hwm_prot_enabled = bool(cfg.get("hwm_loss_protection_enabled", True))
    hwm_exempt_stagnant = bool(cfg.get("hwm_exempt_stagnant_vaults", True))
    hwm_exempt_tvl_exodus = bool(cfg.get("hwm_exempt_tvl_exodus_enabled", True))
    max_mdd_exp10 = float(cfg.get("max_mdd_expansion_10d_pct", 6.5))
    min_apr30 = float(cfg.get("min_entry_apr_30d_pct", -130.0))
    true_collapse_only = bool(cfg.get("emergency_true_collapse_only", True))
    r14_floor = float(cfg.get("emergency_ret14_floor", -0.10))
    r7_floor = float(cfg.get("emergency_ret7_floor", -0.065))
    dd_ceil = float(cfg.get("emergency_dd_ceiling", 36.0))
    inst_em_relax = bool(cfg.get("institutional_em_relax_enabled", True))
    em_cooldown_days = float(cfg.get("emergency_reentry_cooldown_days", 14.0))
    em_cd_block_twins = bool(cfg.get("emergency_cooldown_block_twins", True))
    dd_danger_decay = bool(cfg.get("dd_rat_danger_decay_enabled", True))
    dd_danger_thr = float(cfg.get("dd_rat_danger_threshold", 0.80))
    dd_danger_slope = float(cfg.get("dd_rat_danger_slope", 3.0))
    dd_danger_fl = float(cfg.get("dd_rat_danger_floor", 0.20))
    core_onchain_guard_on = bool(cfg.get("core_onchain_entry_guard_enabled", True))
    core_max_unhedged_single_x = float(cfg.get("core_max_unhedged_single_coin_x", 0.80))
    core_bear_max_net_long_x = float(cfg.get("core_bear_max_net_long_x", 0.60))
    core_min_entry_upnl_pct = float(cfg.get("core_min_entry_upnl_pct", -5.0))
    min_depth_ref = float(cfg.get("min_depth_reference_usd", 50000.0))
    use_risk_w = bool(cfg.get("score_risk_weighting", False))
    core_weight_mode = str(cfg.get("core_weight_mode", "equal")).strip().lower()
    max_tvl_share = float(cfg.get("max_vault_tvl_share", 0.35))
    max_slot_w = float(cfg.get("max_single_slot_weight", 0.35))
    exclude_stagnant = bool(cfg.get("exclude_stagnant_low_velocity", True))
    ban_early_falling_dip = bool(cfg.get("ban_early_falling_dip_enabled", True))
    dip_turn_enabled = bool(cfg.get("dip_turnaround_bonus_enabled", True))
    dip_turn_weight = float(cfg.get("dip_turnaround_bonus_weight", 0.02))
    cap_ref = max(float(deploy_capital_usd), min_depth_ref, 1000.0)
    held_norm = {a.lower() for a in held_addresses}
    em_cooldown_map = _get_emergency_cooldown_map(em_cooldown_days)
    if em_cd_block_twins and em_cooldown_map:
        base_cd_items = list(em_cooldown_map.items())
        for c_addr, c_vf in v_feats.items():
            if c_addr in em_cooldown_map:
                continue
            for cd_addr, cd_meta in base_cd_items:
                cd_vf = v_feats.get(cd_addr)
                if not cd_vf:
                    continue
                same_ldr = bool(c_vf.get("leader") and cd_vf.get("leader") and c_vf["leader"] == cd_vf["leader"])
                corr_val = _pairwise_corr_vec(c_vf, cd_vf)
                is_twin_corr = bool(twin_corr_block > 0.0 and corr_val >= twin_corr_block)
                if same_ldr or is_twin_corr:
                    why = "동일 리더 지갑" if same_ldr else f"쌍둥이 상관 {corr_val:+.2f}"
                    em_cooldown_map[c_addr] = {
                        "address": c_addr,
                        "name": c_vf["name"],
                        "exited_at": cd_meta["exited_at"],
                        "elapsed_days": cd_meta["elapsed_days"],
                        "remaining_days": cd_meta["remaining_days"],
                        "twin_of": cd_meta["name"],
                        "reason": f"{cd_meta['name']} 쿨다운 연동 차단 ({why})",
                    }
                    break

    def _is_stagnant_low_velocity(v_obj: Dict[str, Any]) -> bool:
        hist_pnl_r = float(v_obj.get("pnl_alltime", 0.0)) / max(float(v_obj.get("tvl", 0.0)), 10000.0)
        is_crisis_shield = (
            (float(v_obj.get("mdd60", 99.0)) <= 2.5 and float(v_obj.get("beta_down", 1.0)) <= 0.10 and float(v_obj.get("robustness", 0.0)) >= 0.70)
            or (float(v_obj.get("snap_mdd", 99.0)) <= 6.0 and float(v_obj.get("beta_down", 1.0)) <= 0.05 and float(v_obj.get("robustness", 0.0)) >= 0.68)
        )
        return (
            (not is_crisis_shield)
            and int(v_obj.get("vdays", 0)) >= 90
            and hist_pnl_r < 0.14
            and float(v_obj.get("ret180", 0.0)) < 0.10
            and float(v_obj.get("ret60", 0.0)) < 0.03
            and float(v_obj.get("snap_sharpe", 0.0)) < 2.0
        )

    core_pool: Dict[str, Dict[str, Any]] = {}
    scored_list: List[Dict[str, Any]] = []
    for v in v_feats.values():
        if v["address"] in em_cooldown_map and v["address"] not in held_norm:
            continue
        if not v["allow"] or v["pnl_alltime"] <= 0.0 or v["vdays"] < 10:
            continue
        ok_skin = (
            (v["tvl"] >= min_spec_tvl and v["leader_ratio"] >= min_spec_skin)
            or (v["tvl"] >= max(40000.0, min_spec_tvl) and v["leader_usd"] >= min_inst_usd and v["leader_ratio"] >= min_inst_skin)
        )
        if not ok_skin or v["robustness"] < min_rob:
            continue

        is_reformed = (
            v["snap_mdd"] > max_hist_mdd
            and v["vdays"] >= 90
            and v["mdd_180d"] <= reformed_mdd_180
            and v["ret180"] > 0.0
        )

        # Turnaround-confirmed sharp-dip rescue:
        # Permits proven high-alpha compounders during a -5% ~ -9% 14d pullback ONLY once 7d momentum turns positive (>= +0.05%)!
        is_sharp_dip_turnaround = (
            dip_turn_enabled
            and (-0.090 <= v["ret14"] < -0.05)
            and (v["ret7"] >= 0.0005)
            and (v["robustness"] >= 0.45)
            and (v["snap_sharpe"] >= 2.5)
            and (v["ret180"] >= 0.08)
            and (v["mdd_exp_10d"] <= 2.5)
        )
        if v["ret14"] < -0.05 and not is_sharp_dip_turnaround:
            continue

        if min_active_mdd > 0.0 and v["snap_mdd"] < min_active_mdd and v["apr_30d"] < 20.0 and v["ret14"] < 0.015:
            continue
        if (v["snap_mdd"] > max_hist_mdd and not is_reformed) or v["drawdown_now"] > max_entry_dd:
            continue
        if v["mdd_exp_10d"] > max_mdd_exp10 or v["apr_30d"] < min_apr30:
            continue
        if v["mdd60"] > max_mdd60 or v["beta_down"] > max_beta_dn:
            continue

        # Experiment 3: Exclude low-velocity / stagnant high-skin vaults (e.g. acat.work)
        # Preserves genuine ultra-low-MDD crisis anchors (e.g. 22Cap, Akka Hyper AI)
        hist_pnl_ratio = v["pnl_alltime"] / max(v["tvl"], 10000.0)
        if exclude_stagnant and _is_stagnant_low_velocity(v):
            continue

        eff_mdd = v["mdd_180d"] if is_reformed else v["snap_mdd"]
        dd_rat_core = float(np.clip(v["drawdown_now"] / max(eff_mdd, 5.0), 0.0, 1.0))
        if (
            ban_early_falling_dip
            and v["address"] not in held_norm
            and (0.20 <= dd_rat_core < 0.40)
            and v["ret7"] < 0.0
        ):
            continue
        dd_eff_core = (
            dd_rat_core
            if (not dd_danger_decay or dd_rat_core <= dd_danger_thr)
            else max(dd_danger_fl, dd_danger_thr - dd_danger_slope * (dd_rat_core - dd_danger_thr))
        )
        underval = (
            0.65 * dd_eff_core
            + 0.35 * (1.0 - float(np.clip(v["pos_eq60"], 0.0, 1.0)))
        )
        skin_term = max(
            min(v["leader_ratio"] / 0.40, 1.0),
            0.85 * min(math.log10(max(v["leader_usd"], 10000.0) / 10000.0) / 1.5, 1.0)
            if v["leader_usd"] >= min_inst_usd else 0.0,
        )
        score = (
            v["robustness"] * 0.30
            + (v["snap_sharpe"] / 50.0) * 0.20
            + underval * 0.20
            + skin_term * 0.30
        )

        # Turnaround-confirmed dip bonus for proven compounders rebounding off a discount
        if dip_turn_enabled and dip_turn_weight > 0.0:
            is_bottoming_turn = (
                (dd_rat_core >= 0.45 or v["pos_eq60"] <= 0.30)
                and v["ret7"] >= 0.0005
                and (v["ret7"] > v["ret14"] * 0.5)
                and v["robustness"] >= 0.40
                and (v["ret180"] >= 0.06 or hist_pnl_ratio >= 0.18)
            )
            if is_bottoming_turn:
                score += dip_turn_weight * underval

        if max_beta_dn <= 1.5 and v["beta_down"] > 0.55:
            score *= max(0.75, 1.0 - 0.30 * (v["beta_down"] - 0.55))

        is_anchor = (
            v["mdd60"] <= 8.5
            and v["beta_down"] <= 0.40
            and v["ret14"] >= -0.015
            and v["snap_sharpe"] >= 2.0
        )
        v_copy = dict(v)
        v_copy["is_reformed"] = is_reformed
        v_copy["eff_mdd"] = eff_mdd
        v_copy["is_anchor"] = is_anchor
        v_copy["hwm_protected"] = False
        if is_sharp_dip_turnaround and eff_mdd > 15.0:
            v_copy["slot_cap_override"] = min(max_slot_w, 0.20)
        v_copy["sgra_score"] = round(score, 4)
        core_pool[v["address"]] = v_copy
        scored_list.append(v_copy)

    scored_list.sort(key=lambda x: x["sgra_score"], reverse=True)
    core_cutoff_score = (
        float(scored_list[min(max_slots - 1, len(scored_list) - 1)]["sgra_score"])
        if scored_list else 0.55
    )

    principals_map = {str(k).lower(): float(val) for k, val in (held_principals or {}).items()}
    equities_map = {str(k).lower(): float(val) for k, val in (held_live_equities or {}).items()}
    principal_floors = {str(k).lower(): float(val) for k, val in (cfg.get("principal_floors_usd") or {}).items()}
    for h_addr, fl_val in principal_floors.items():
        if h_addr in equities_map and equities_map[h_addr] < (fl_val - 1.0):
            principals_map[h_addr] = max(principals_map.get(h_addr, 0.0), fl_val)

    # Autonomous Tier-3 Institutional Watchlist & 5-Gate Dynamic Inclusion Engine (e.g. PF1, Growi HF)
    tier3_enabled = bool(cfg.get("tier3_watchlist_enabled", True))
    tier3_max_w = float(np.clip(float(cfg.get("tier3_max_slot_weight", 0.12)), 0.05, 0.25))
    explicit_watch_list = [
        str(x).strip().lower()
        for x in (cfg.get("watchlist_addresses") or [])
        if str(x).strip().startswith("0x")
    ]
    explicit_watch_rank = {addr_x: idx_x for idx_x, addr_x in enumerate(explicit_watch_list)}
    explicit_watch_set = set(explicit_watch_list)
    watchlist_cands: List[Dict[str, Any]] = []
    for a_w, v_w in v_feats.items():
        if a_w in EXCLUDED_ADDRESSES:
            continue
        is_auto_t3 = (
            a_w not in core_pool
            and v_w["allow"]
            and v_w["pnl_alltime"] > 0.0
            and v_w["tvl"] >= 200000.0
            and v_w["leader_usd"] >= 50000.0
            and v_w["leader_ratio"] >= 0.05
            and v_w["robustness"] >= 0.70
            and 2.2 <= v_w["snap_mdd"] <= 15.0
        )
        if (a_w in explicit_watch_set) or is_auto_t3:
            watchlist_cands.append(v_w)
    watchlist_cands.sort(key=lambda x: (explicit_watch_rank.get(x["address"], 999), -float(x["tvl"])))

    live_pos_risk_map = _fetch_live_vault_position_risk([x["address"] for x in watchlist_cands]) if watchlist_cands else {}
    watchlist_monitors: List[Dict[str, Any]] = []
    approved_t3_count = 0

    for vw in watchlist_cands:
        aw = vw["address"]
        already_in_core = aw in core_pool
        is_ref_w = (
            vw["snap_mdd"] > max_hist_mdd
            and vw["vdays"] >= 90
            and vw["mdd_180d"] <= 20.0
            and vw["ret180"] > 0.05
        )
        eff_mdd_w = vw["mdd_180d"] if is_ref_w else vw["snap_mdd"]
        dd_rat = float(vw["drawdown_now"]) / max(float(eff_mdd_w), 3.0)
        underval_w = (
            0.65 * float(np.clip(dd_rat, 0.0, 1.0))
            + 0.35 * (1.0 - float(np.clip(vw["pos_eq60"], 0.0, 1.0)))
        )
        skin_usd_w = max(
            min(vw["leader_ratio"] / 0.40, 1.0),
            0.75 * min(math.log10(max(vw["leader_usd"], 10000.0) / 10000.0) / 1.5, 1.0)
            if vw["leader_usd"] >= 40000.0 else 0.0,
        )
        t3_score = round(
            vw["robustness"] * 0.30
            + (vw["snap_sharpe"] / 50.0) * 0.20
            + underval_w * 0.20
            + skin_usd_w * 0.30,
            4,
        )
        prisk = live_pos_risk_map.get(aw) or {}
        upnl_pct = float(prisk.get("unrealized_pnl_pct", 0.0))
        upnl_usd = float(prisk.get("unrealized_pnl_usd", 0.0))
        net_exp = float(prisk.get("net_exposure_ratio", 0.0))
        long_cnt = int(prisk.get("long_count", 0))
        short_cnt = int(prisk.get("short_count", 0))
        worst_coin = prisk.get("worst_coin")
        worst_upnl = float(prisk.get("worst_upnl_usd", 0.0))

        is_mega_inst_w = (
            vw["tvl"] >= 1000000.0
            and vw["vdays"] >= 180
            and vw["robustness"] >= 0.55
            and vw["snap_mdd"] <= 25.0
        )
        g1_safety = (
            bool(vw["allow"])
            and vw["pnl_alltime"] > 0.0
            and vw["tvl"] >= 150000.0
            and vw["leader_usd"] >= 40000.0
            and vw["leader_ratio"] >= 0.05
            and (
                (vw["robustness"] >= 0.70 and vw["snap_mdd"] <= 15.0 and vw["mdd_exp_10d"] <= 3.0)
                or (is_mega_inst_w and vw["mdd_exp_10d"] <= 12.0)
                or (is_ref_w and vw["robustness"] >= 0.45 and vw["leader_ratio"] >= 0.12 and vw["snap_sharpe"] >= 2.5 and vw["mdd_exp_10d"] <= 3.0)
            )
        )
        g2_dip = (dd_rat >= 0.50) or (vw["drawdown_now"] >= 3.8 and vw["pos_eq60"] <= 0.25) or (vw["ret14"] <= -0.05 and vw["drawdown_now"] >= 5.0)
        g3_turnaround = (vw["ret7"] >= 0.0005) and (vw["ret14"] >= -0.090)
        g4_bag_ok = upnl_pct >= -2.5
        g4_regime_ok = (abs(net_exp) <= 0.25) or (not is_bear) or (mkt_cum7 >= 0.002)
        g4_onchain = g4_bag_ok and g4_regime_ok
        g5_alpha = t3_score >= core_cutoff_score

        opt_w = float(np.clip(
            0.06 + 0.06 * min(max(0.0, t3_score - core_cutoff_score) / 0.05 + 0.40 * min(dd_rat, 1.0), 1.0),
            0.06,
            tier3_max_w,
        ))
        in_em_cd = (aw in em_cooldown_map) and (aw not in held_norm)
        all_gates_pass = bool(tier3_enabled and (not in_em_cd) and g1_safety and g2_dip and g3_turnaround and g4_onchain and g5_alpha)

        if all_gates_pass and not already_in_core:
            vc_t3 = dict(vw)
            vc_t3["is_reformed"] = False
            vc_t3["eff_mdd"] = vw["snap_mdd"]
            vc_t3["is_anchor"] = (vw["mdd60"] <= 8.5 and vw["beta_down"] <= 0.40)
            vc_t3["hwm_protected"] = False
            vc_t3["is_tier3_satellite"] = True
            vc_t3["slot_cap_override"] = opt_w
            vc_t3["sgra_score"] = t3_score
            core_pool[aw] = vc_t3
            scored_list.append(vc_t3)
            approved_t3_count += 1

        passed_cnt = sum([g1_safety, g2_dip, g3_turnaround, g4_onchain, g5_alpha])
        wait_reasons: List[str] = []
        if not tier3_enabled:
            wait_reasons.append("워치리스트 자율편입 OFF (모니터링 전용)")
        if not g1_safety:
            wait_reasons.append("기관급 안전기준 미달")
        if not g2_dip:
            wait_reasons.append(f"저점 할인 부족(현재 DD {vw['drawdown_now']:.2f}% / Max {vw['snap_mdd']:.2f}%)")
        if not g3_turnaround:
            wait_reasons.append(f"7일 수익률 바닥 미확인(7d {vw['ret7']*100:+.2f}% < +0.05%)")
        if not g4_bag_ok:
            w_tag = f" · {worst_coin} ${worst_upnl:,.0f}" if worst_coin else ""
            wait_reasons.append(f"온체인 미실현물림 과다({upnl_pct:+.2f}% < -2.5%{w_tag})")
        elif not g4_regime_ok:
            wait_reasons.append(f"BEAR 하락장 알트 롱 노출({net_exp:+.2f}x) 역풍")
        if not g5_alpha:
            wait_reasons.append(f"코어 4위 대비 기대점수 열위({t3_score:.3f} < {core_cutoff_score:.3f})")

        cur_held_u = round(equities_map.get(aw, 0.0), 2)
        watchlist_monitors.append({
            "address": aw,
            "name": vw["name"],
            "tvl_usd": round(vw["tvl"], 0),
            "leader_usd": round(vw["leader_usd"], 0),
            "leader_ratio_pct": round(vw["leader_ratio"] * 100.0, 2),
            "robustness": round(vw["robustness"], 3),
            "sharpe": round(vw["snap_sharpe"], 2),
            "drawdown_now_pct": round(vw["drawdown_now"], 2),
            "max_mdd_pct": round(vw["snap_mdd"], 2),
            "dd_ratio_pct": round(dd_rat * 100.0, 1),
            "pos_eq60_pct": round(vw["pos_eq60"] * 100.0, 1),
            "ret_7d_pct": round(vw["ret7"] * 100.0, 2),
            "ret_14d_pct": round(vw["ret14"] * 100.0, 2),
            "apr_30d_pct": round(vw["apr_30d"], 1),
            "sgra_score": t3_score,
            "core_cutoff_score": round(core_cutoff_score, 4),
            "long_count": long_cnt,
            "short_count": short_cnt,
            "net_exposure_ratio": net_exp,
            "unrealized_pnl_usd": upnl_usd,
            "unrealized_pnl_pct": upnl_pct,
            "worst_coin": worst_coin,
            "worst_upnl_usd": worst_upnl,
            "held_usd": cur_held_u,
            "gates_passed": passed_cnt,
            "gates_total": 5,
            "gate_flags": {
                "safety": g1_safety,
                "deep_dip": g2_dip,
                "turnaround_7d": g3_turnaround,
                "onchain_health": g4_onchain,
                "alpha_score": g5_alpha,
            },
            "decision": (
                "INCLUDE"
                if all_gates_pass
                else ("CORE_POOL_WAIT" if already_in_core else "WATCH_HOLD")
            ),
            "recommended_weight_pct": round(opt_w * 100.0, 1) if all_gates_pass else 0.0,
            "potential_weight_pct": round(opt_w * 100.0, 1),
            "potential_usd": round(opt_w * deploy_capital_usd, 2),
            "reason_summary": (
                f"5대 관문 전원 통과 → 동적 위성 {opt_w*100:.1f}% 자동 편입 승인"
                if all_gates_pass
                else (
                    "코어 풀 후보(순위 대기) · " + " / ".join(wait_reasons)
                    if (already_in_core and wait_reasons)
                    else (" / ".join(wait_reasons) if wait_reasons else "코어 풀 편입 중")
                )
            ),
        })

    if approved_t3_count > 0:
        scored_list.sort(key=lambda x: x["sgra_score"], reverse=True)
    eff_max_slots = max_slots + (1 if approved_t3_count > 0 else 0)
    keep_set = {v["address"] for v in scored_list[: eff_max_slots + max(0, rank_buf)]}

    # Emergency Guardrail Inspection on Held Vaults:
    # When `emergency_true_collapse_only` is True, blocks 14-day base-effect cliffs and triggers ONLY on genuine structural collapse!
    emergency_exits: List[Dict[str, Any]] = []
    if cfg.get("emergency_guard_enabled", True):
        for h_addr in held_norm:
            vf = v_feats.get(h_addr)
            if not vf:
                continue
            reasons = []
            if true_collapse_only:
                is_mega_inst_em = (
                    inst_em_relax
                    and vf["tvl"] >= 1000000.0
                    and vf["vdays"] >= 180
                    and vf["robustness"] >= 0.55
                )
                eff_r14_fl = min(r14_floor, -0.18) if is_mega_inst_em else r14_floor
                eff_r7_fl = min(r7_floor, -0.12) if is_mega_inst_em else r7_floor
                eff_dd_ceil = 32.0 if is_mega_inst_em else max(dd_ceil, 36.0)
                eff_mdd_exp = max(max_mdd_exp10, 12.0) if is_mega_inst_em else max_mdd_exp10
                eff_mdd_exp_r7 = -0.08 if is_mega_inst_em else -0.03
                if vf["ret14"] < eff_r14_fl and vf["ret7"] < eff_r7_fl:
                    reasons.append(
                        f"실질 다중기간 급락 붕괴 (14d {vf['ret14']*100:+.1f}% < {eff_r14_fl*100:.1f}% & 7d {vf['ret7']*100:+.1f}% < {eff_r7_fl*100:.1f}%)"
                    )
                live_mdd_check: Optional[Tuple[float, float, int]] = None
                need_mdd_check = (vf["drawdown_now"] > eff_dd_ceil) or (
                    vf["mdd_exp_10d"] > eff_mdd_exp and vf["ret7"] < eff_mdd_exp_r7
                )
                if need_mdd_check:
                    live_mdd_check = _verify_live_vault_mdd(h_addr)
                if vf["drawdown_now"] > eff_dd_ceil:
                    if live_mdd_check is not None:
                        _, live_dd_now, _ = live_mdd_check
                        if live_dd_now > eff_dd_ceil:
                            reasons.append(
                                f"현재 낙폭 파열 한도 초과 (온체인 실측 DD {live_dd_now:.1f}% > {eff_dd_ceil:.1f}%)"
                            )
                    else:
                        # Live API fallback: block 1-day legacy thumbnail glitches unless real returns/dd30 confirm
                        if (
                            vf.get("dd30_now", 0.0) > eff_dd_ceil
                            or (vf.get("data_points", 0) >= 20 and (vf["ret14"] < -0.06 or vf["ret7"] < -0.04))
                        ):
                            reasons.append(f"현재 낙폭 파열 한도 초과 (DD {vf['drawdown_now']:.1f}% > {eff_dd_ceil:.1f}%)")
                if vf["mdd_exp_10d"] > eff_mdd_exp and vf["ret7"] < eff_mdd_exp_r7:
                    if live_mdd_check is not None:
                        live_mdd_pct, _, _ = live_mdd_check
                        live_exp_10d = live_mdd_pct - float(vf.get("mdd_10d_ago", live_mdd_pct))
                        if live_exp_10d > eff_mdd_exp:
                            reasons.append(
                                f"10일 역사적 MDD 구조 붕괴 (온체인 실측 +{live_exp_10d:.1f}%p & 7d {vf['ret7']*100:+.1f}%)"
                            )
                    elif vf.get("data_points", 0) >= 20:
                        reasons.append(f"10일 역사적 MDD 구조 붕괴 (+{vf['mdd_exp_10d']:.1f}%p & 7d {vf['ret7']*100:+.1f}%)")
                if vf["tvl_chg_7d"] <= -45.0 and 0.001 < vf["leader_ratio"] < 0.30:
                    reasons.append(f"저스킨 볼트 7일 뱅크런 TVL 급유출 ({vf['tvl_chg_7d']:.1f}%)")
                if not vf["allow"] and vf["apr_30d"] < -10.0:
                    live_allow = _verify_live_vault_allow_status(h_addr)
                    if live_allow is False or live_allow is None:
                        reasons.append("온체인 입금 폐쇄 및 마이너스 수익 전환")
            else:
                if vf["ret14"] < r14_floor:
                    reasons.append(f"14일 수익률 급락 ({vf['ret14']*100:+.1f}% < {r14_floor*100:.1f}%)")
                if vf["drawdown_now"] > 36.0 or vf["mdd60"] > 30.0:
                    reasons.append(f"단기 낙폭 한도 초과 (DD {vf['drawdown_now']:.1f}% / 60dMDD {vf['mdd60']:.1f}%)")
                elif h_addr not in core_pool and vf["drawdown_now"] > dd_ceil and not hwm_prot_enabled:
                    reasons.append(f"목표 외 편출 및 낙폭 한도 초과 ({vf['drawdown_now']:.1f}% > {dd_ceil:.0f}%)")
                if vf["mdd_exp_10d"] > max_mdd_exp10 and vf["ret14"] < -0.02:
                    reasons.append(f"최근 10일 역사적 MDD 급확장 붕괴 (+{vf['mdd_exp_10d']:.1f}%p)")
                if vf["tvl_chg_7d"] <= -40.0 and 0.001 < vf["leader_ratio"] < 0.30:
                    reasons.append(f"7일 TVL 급유출 ({vf['tvl_chg_7d']:.1f}%)")
                if not vf["allow"] and vf["apr_30d"] < -10.0:
                    live_allow = _verify_live_vault_allow_status(h_addr)
                    if live_allow is False or live_allow is None:
                        reasons.append("온체인 입금 중단 및 마이너스 수익 전환")
            if reasons:
                emergency_exits.append({
                    "address": h_addr,
                    "name": vf["name"],
                    "reason": " / ".join(reasons),
                })
    emergency_set = {e["address"] for e in emergency_exits}

    # Rule 2: HWM Principal Loss Protection on non-emergency underwater holdings outside Top-8 Keep Set
    locked_hwm_weights: Dict[str, float] = {}
    locked_hwm_meta: Dict[str, Dict[str, Any]] = {}
    if hwm_prot_enabled and deploy_capital_usd > 0.0 and principals_map:
        for h_addr in sorted(held_norm):
            if h_addr in emergency_set:
                continue
            cur_eq = equities_map.get(h_addr, 0.0)
            prin = principals_map.get(h_addr, cur_eq)
            if cur_eq > 7.0 and cur_eq < (prin - 1.0):
                vf_chk = v_feats.get(h_addr)
                if exclude_stagnant and hwm_exempt_stagnant and vf_chk is not None and _is_stagnant_low_velocity(vf_chk):
                    continue
                if hwm_exempt_tvl_exodus and vf_chk is not None and (
                    float(vf_chk.get("tvl", 0.0)) < 20000.0
                    or float(vf_chk.get("tvl_chg_7d", 0.0)) <= -50.0
                ):
                    continue
                in_active_keep = (h_addr in core_pool) and (h_addr in keep_set)
                if not in_active_keep:
                    w_lk = min(cur_eq / deploy_capital_usd, 1.0)
                    vf_base = dict(v_feats.get(h_addr) or {
                        "address": h_addr, "name": h_addr[:12], "allow": True, "tvl": cur_eq,
                        "tvl_chg_7d": 0.0, "vdays": 30, "leader_ratio": 0.0, "leader_usd": 0.0,
                        "snap_sharpe": 0.0, "robustness": 0.0, "snap_mdd": 20.0, "mdd60": 15.0,
                        "tdd60_ann": 15.0, "beta_down": 0.5, "mdd_180d": 20.0,
                        "ret180": 0.0, "pos_eq60": 0.5, "ret60": 0.0, "mdd_exp_10d": 0.0,
                        "drawdown_now": 0.0, "apr_30d": 0.0, "hl_apr_pct": 0.0, "pnl_alltime": 0.0,
                        "ret7": 0.0, "ret14": 0.0, "r45_vec": np.zeros(15),
                    })
                    vf_base["is_reformed"] = False
                    vf_base["is_anchor"] = False
                    vf_base["hwm_protected"] = True
                    vf_base["principal_usd"] = round(prin, 2)
                    vf_base["pnl_usd"] = round(cur_eq - prin, 2)
                    vf_base["sgra_score"] = 0.0
                    vf_base["sleeve"] = "🛡️ HWM 원금보호 (+전환 대기)"
                    locked_hwm_weights[h_addr] = w_lk
                    locked_hwm_meta[h_addr] = vf_base

    def _sleeve_label(v_obj: Dict[str, Any], is_uw_flag: bool) -> str:
        if v_obj.get("is_tier3_satellite"):
            return "🎯 WATCH 위성 (저점·턴어라운드)"
        if v_obj.get("is_reformed") and is_uw_flag:
            return "CORE · 체질개선 & HWM 보호"
        if v_obj.get("is_reformed"):
            return "CORE · 체질개선 (180d 검증)"
        if v_obj.get("is_anchor"):
            return "🛡️ ANCHOR (저베타 위기방어)"
        if v_obj.get("pos_eq60", 0.5) <= 0.35:
            return "🚀 ALPHA (고스킨 저점매집)"
        return "🚀 ALPHA (고스킨 복리유지)"

    # Candidate Selection:
    # 1) Retain Top-(K+rank_buf) Held Compounders (preserving 10% HWM fee credits!)
    # 2) Optional Low-Beta Crisis-Alpha Anchors (`anchor_slots`)
    # 3) High-Conviction Top-K Core Selection (`eff_max_slots`, default 4 @ 35% cap + optional 12% Watchlist Satellite)
    sel_core: List[Dict[str, Any]] = []
    held_core_keep = [
        core_pool[h] for h in held_norm
        if h in core_pool and h in keep_set and h not in emergency_set
    ]
    held_core_keep.sort(key=lambda x: x["sgra_score"], reverse=True)
    for vc in held_core_keep[:eff_max_slots]:
        v_item = dict(vc)
        cur_eq = equities_map.get(v_item["address"], 0.0)
        prin = principals_map.get(v_item["address"], cur_eq)
        is_uw = bool(hwm_prot_enabled and principals_map and cur_eq > 7.0 and cur_eq < (prin - 1.0))
        v_item["hwm_protected"] = is_uw
        v_item["principal_usd"] = round(prin, 2) if principals_map else None
        v_item["pnl_usd"] = round(cur_eq - prin, 2) if principals_map else None
        v_item["sleeve"] = _sleeve_label(v_item, is_uw)
        sel_core.append(v_item)

    sel_addrs = {v["address"] for v in sel_core}
    if anchor_slots > 0:
        cur_anc = sum(1 for v in sel_core if v.get("is_anchor"))
        anc_cands = [
            v for v in scored_list
            if v.get("is_anchor") and v["address"] not in sel_addrs and v["address"] not in emergency_set and v["ret7"] >= -0.03
        ]
        while cur_anc < anchor_slots and len(sel_core) < eff_max_slots and anc_cands:
            av = dict(anc_cands.pop(0))
            av["sleeve"] = _sleeve_label(av, False)
            sel_core.append(av)
            sel_addrs.add(av["address"])
            cur_anc += 1

    rem_cands = [
        v for v in scored_list
        if v["address"] not in sel_addrs and v["address"] not in emergency_set
    ]
    if bear_entry_guard and is_bear:
        rem_cands = [
            v for v in rem_cands
            if v.get("is_anchor") or (v["beta_down"] <= 0.65 and v["ret7"] >= -0.015 and v["mdd60"] <= 15.0)
        ]

    # Core New-Entry Live On-Chain Position Risk Guard:
    # Blocks unheld new core candidates carrying unhedged single-coin concentration (>= 0.80x),
    # excessive BEAR net long leverage (> +0.60x), or deep open unrealized losses (< -5.0%).
    core_onchain_blocked: List[Dict[str, Any]] = []
    if core_onchain_guard_on and rem_cands:
        probe_addrs = [v["address"] for v in rem_cands[:12] if v["address"] not in held_norm]
        core_pos_risk_map = _fetch_live_vault_position_risk(probe_addrs) if probe_addrs else {}
        filtered_rem: List[Dict[str, Any]] = []
        for cv in rem_cands:
            caddr = cv["address"]
            pr = core_pos_risk_map.get(caddr) if caddr not in held_norm else None
            block_reasons: List[str] = []
            if pr and pr.get("ok"):
                mc_ratio = float(pr.get("max_single_coin_ratio", 0.0))
                h_ratio = float(pr.get("hedge_ratio", 1.0))
                net_exp_c = float(pr.get("net_exposure_ratio", 0.0))
                upnl_c = float(pr.get("unrealized_pnl_pct", 0.0))
                mc_coin = pr.get("max_single_coin") or "?"
                mc_side = pr.get("max_single_coin_side") or ""
                if mc_ratio >= core_max_unhedged_single_x and h_ratio < 0.20:
                    block_reasons.append(
                        f"단일코인 무헤지 집중({mc_coin} {mc_side} {mc_ratio:.2f}x >= {core_max_unhedged_single_x:.2f}x, 헤지 {h_ratio*100:.0f}%)"
                    )
                if is_bear and net_exp_c > core_bear_max_net_long_x:
                    block_reasons.append(
                        f"BEAR 하락장 과다 순롱({net_exp_c:+.2f}x > +{core_bear_max_net_long_x:.2f}x)"
                    )
                if upnl_c < core_min_entry_upnl_pct:
                    block_reasons.append(
                        f"온체인 미실현물림 과다({upnl_c:+.2f}% < {core_min_entry_upnl_pct:.1f}%)"
                    )
            if block_reasons:
                core_onchain_blocked.append({
                    "address": caddr,
                    "name": cv["name"],
                    "sgra_score": cv["sgra_score"],
                    "net_exposure_ratio": pr.get("net_exposure_ratio"),
                    "max_single_coin": pr.get("max_single_coin"),
                    "max_single_coin_ratio": pr.get("max_single_coin_ratio"),
                    "unrealized_pnl_pct": pr.get("unrealized_pnl_pct"),
                    "reason": " / ".join(block_reasons),
                })
            else:
                filtered_rem.append(cv)
        rem_cands = filtered_rem

    while len(sel_core) < eff_max_slots and rem_cands:
        existing_for_twin = sel_core + list(locked_hwm_meta.values())
        if twin_corr_block > 0.0 and existing_for_twin:
            rem_cands = [
                cv for cv in rem_cands
                if max(_pairwise_corr_vec(cv, sv) for sv in existing_for_twin) < twin_corr_block
            ]
            if not rem_cands:
                break
        if not corr_pen_enabled or not sel_core:
            best_v = rem_cands.pop(0)
            v_item = dict(best_v)
            v_item["sleeve"] = _sleeve_label(v_item, False)
            sel_core.append(v_item)
            sel_addrs.add(v_item["address"])
        else:
            best_v = None
            best_adj = -1e9
            for cv in rem_cands:
                adj = float(cv["sgra_score"])
                max_c = max(_pairwise_corr_vec(cv, sv) for sv in sel_core)
                if max_c > max_corr:
                    adj *= max(0.30, 1.0 - 0.90 * (max_c - max_corr))
                if adj > best_adj:
                    best_adj = adj
                    best_v = cv
            if best_v is None:
                break
            v_item = dict(best_v)
            v_item["sleeve"] = _sleeve_label(v_item, False)
            sel_core.append(v_item)
            sel_addrs.add(v_item["address"])
            rem_cands = [x for x in rem_cands if x["address"] != v_item["address"]]

    # Exact Constrained Water-Filling Allocation
    target_weights: Dict[str, float] = dict(locked_hwm_weights)
    selected_meta: Dict[str, Dict[str, Any]] = dict(locked_hwm_meta)
    rem_budget = max(0.0, 1.0 - sum(locked_hwm_weights.values()))

    if sel_core and rem_budget > 1e-4:
        fl = np.array([
            min(equities_map.get(v["address"], 0.0) / deploy_capital_usd, 1.0)
            if (v.get("hwm_protected") and deploy_capital_usd > 0.0) else 0.0
            for v in sel_core
        ], dtype=float)
        caps = np.array([
            max(
                fl[idx],
                min(
                    float(v.get("slot_cap_override", max_slot_w)),
                    (max_tvl_share * v["tvl"]) / cap_ref,
                ),
            )
            for idx, v in enumerate(sel_core)
        ], dtype=float)

        if float(np.sum(fl)) >= rem_budget - 1e-9:
            w = fl * (rem_budget / max(float(np.sum(fl)), 1e-9))
        else:
            if use_risk_w:
                eff_risk = np.array([
                    max(
                        0.40 * float(v.get("eff_mdd", v["snap_mdd"]))
                        + 0.35 * float(v.get("mdd60", v["snap_mdd"]))
                        + 0.25 * float(v.get("tdd60_ann", 10.0)),
                        6.0,
                    )
                    for v in sel_core
                ], dtype=float)
                raw_w = np.array([max(float(v["sgra_score"]), 0.05) for v in sel_core], dtype=float) / np.sqrt(eff_risk)
            elif core_weight_mode == "equal":
                # C1: Equal-weight across selected core slots (177d proven CAGR +105.7%, OffMDD 7.0%)
                raw_w = np.ones(len(sel_core), dtype=float)
            else:
                raw_w = np.array([
                    max(0.05, float(v["robustness"]))
                    / math.sqrt(max(0.5 * float(v.get("eff_mdd", v["snap_mdd"])) + 0.5 * float(v["drawdown_now"]), 7.0))
                    for v in sel_core
                ], dtype=float)

            target_sum = min(rem_budget, float(np.sum(caps)))
            lo = 0.0
            hi = float(np.max(caps / np.maximum(raw_w, 1e-9))) * 2.0 + 1.0
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if float(np.sum(np.clip(mid * raw_w, fl, caps))) < target_sum:
                    lo = mid
                else:
                    hi = mid
            w = np.clip(0.5 * (lo + hi) * raw_w, fl, caps)

        for v, wi in zip(sel_core, w):
            if wi > 1e-4:
                target_weights[v["address"]] = float(wi)
                selected_meta[v["address"]] = v

    # Bull Idle-Cash Accelerator Sleeve (deploys any TVL-capped residual cash during confirmed Bull)
    idle_w = 1.0 - sum(target_weights.values())
    if is_bull and idle_w > 0.03:
        mom_cands = []
        for v in v_feats.values():
            if v["address"] in target_weights or (v["address"] in em_cooldown_map and v["address"] not in held_norm):
                continue
            if (
                not v["allow"]
                or v["tvl"] < 20000.0
                or v["leader_ratio"] < 0.15
                or v["vdays"] < 14
                or v["pnl_alltime"] <= 0
            ):
                continue
            if v["ret14"] <= 0.02 or v["snap_mdd"] > min(35.0, max_hist_mdd) or v["snap_sharpe"] < 2.0:
                continue
            v_copy = dict(v)
            v_copy["is_reformed"] = False
            v_copy["is_anchor"] = False
            v_copy["hwm_protected"] = False
            v_copy["sgra_score"] = round(v["ret14"], 4)
            v_copy["sleeve"] = "⚡ BULL ACCEL (14d 모멘텀)"
            mom_cands.append((v["ret14"], v_copy))
        mom_cands.sort(key=lambda x: x[0], reverse=True)
        rem = idle_w
        for _, mv in mom_cands[:3]:
            if rem <= 0.015:
                break
            cap_m = min(0.20, (max_tvl_share * mv["tvl"]) / cap_ref)
            add_w = min(rem, cap_m)
            if add_w >= 0.015:
                target_weights[mv["address"]] = add_w
                selected_meta[mv["address"]] = mv
                rem -= add_w

    allocations = []
    for addr, wi in sorted(target_weights.items(), key=lambda x: x[1], reverse=True):
        m = selected_meta[addr]
        cur_eq_exact = equities_map.get(addr)
        if m.get("hwm_protected") and cur_eq_exact is not None and abs(wi * deploy_capital_usd - cur_eq_exact) < 1.0:
            tgt_usd_val = round(cur_eq_exact, 2)
        else:
            tgt_usd_val = round(wi * deploy_capital_usd, 2)
        allocations.append({
            "address": addr,
            "name": m["name"],
            "sleeve": m["sleeve"],
            "target_weight_pct": round(wi * 100.0, 2),
            "target_usd": tgt_usd_val,
            "tvl_usd": round(m["tvl"], 0),
            "leader_usd": round(m.get("leader_usd", 0.0), 0),
            "leader_ratio_pct": round(m["leader_ratio"] * 100.0, 1),
            "cushioned_sharpe": round(m["snap_sharpe"], 2),
            "robustness": round(m["robustness"], 3),
            "beta_down": round(float(m.get("beta_down", 0.0)), 2),
            "mdd_60d_pct": round(float(m.get("mdd60", m["snap_mdd"])), 2),
            "pos_eq60_pct": round(m.get("pos_eq60", 0.5) * 100.0, 1),
            "ret_60d_pct": round(m.get("ret60", 0.0) * 100.0, 2),
            "mdd_180d_pct": round(m.get("mdd_180d", m["snap_mdd"]), 2),
            "ret_180d_pct": round(m.get("ret180", 0.0) * 100.0, 2),
            "is_reformed": bool(m.get("is_reformed", False)),
            "is_anchor": bool(m.get("is_anchor", False)),
            "hwm_protected": bool(m.get("hwm_protected", False)),
            "principal_usd": m.get("principal_usd"),
            "pnl_usd": m.get("pnl_usd"),
            "drawdown_now_pct": round(m["drawdown_now"], 2),
            "max_mdd_pct": round(m["snap_mdd"], 2),
            "apr_30d_pct": round(m["apr_30d"], 1),
            "hl_apr_pct": round(m.get("hl_apr_pct", 0.0), 2),
            "ret_14d_pct": round(m["ret14"] * 100.0, 2),
            "sgra_score": m["sgra_score"],
        })

    vault_lookup: Dict[str, Dict[str, Any]] = {}
    for a, v in v_feats.items():
        cur_eq = equities_map.get(a)
        prin = principals_map.get(a)
        pnl_u = round(cur_eq - prin, 2) if (cur_eq is not None and prin is not None) else None
        vault_lookup[a] = {
            "name": v["name"],
            "allow": v["allow"],
            "tvl": v["tvl"],
            "leader_usd": v["leader_usd"],
            "beta_down": round(float(v.get("beta_down", 0.0)), 2),
            "mdd_60d_pct": round(float(v.get("mdd60", v["snap_mdd"])), 2),
            "pos_eq60_pct": round(v["pos_eq60"] * 100.0, 1),
            "is_anchor": bool(selected_meta.get(a, {}).get("is_anchor", False)),
            "hwm_protected": bool(selected_meta.get(a, {}).get("hwm_protected", False)),
            "is_stagnant_excluded": bool(exclude_stagnant and _is_stagnant_low_velocity(v)),
            "is_tvl_exodus_excluded": bool(hwm_exempt_tvl_exodus and (float(v.get("tvl", 0.0)) < 20000.0 or float(v.get("tvl_chg_7d", 0.0)) <= -50.0)),
            "principal_usd": round(prin, 2) if prin is not None else None,
            "pnl_usd": pnl_u,
        }
    for a in held_norm:
        if a not in vault_lookup:
            cur_eq = equities_map.get(a)
            prin = principals_map.get(a)
            vault_lookup[a] = {
                "name": selected_meta.get(a, {}).get("name", a[:12]),
                "allow": True,
                "tvl": cur_eq or 0.0,
                "leader_usd": 0.0,
                "beta_down": 0.5,
                "mdd_60d_pct": 15.0,
                "pos_eq60_pct": 50.0,
                "is_anchor": False,
                "hwm_protected": bool(selected_meta.get(a, {}).get("hwm_protected", False)),
                "principal_usd": round(prin, 2) if prin is not None else None,
                "pnl_usd": round(cur_eq - prin, 2) if (cur_eq is not None and prin is not None) else None,
            }

    return {
        "snapshot_date": latest_date,
        "regime": regime,
        "mkt_14d_pct": round(mkt_cum14 * 100.0, 2),
        "mkt_7d_pct": round(mkt_cum7 * 100.0, 2),
        "breadth_14d_pct": round(breadth14 * 100.0, 1),
        "mkt_dd30_pct": round(mkt_dd30 * 100.0, 2),
        "deploy_capital_usd": round(deploy_capital_usd, 2),
        "deployed_weight_pct": round(sum(target_weights.values()) * 100.0, 2),
        "cash_reserve_pct": round(max(0.0, 1.0 - sum(target_weights.values())) * 100.0, 2),
        "cash_reserve_usd": round(max(0.0, 1.0 - sum(target_weights.values())) * deploy_capital_usd, 2),
        "allocations": allocations,
        "target_map_usd": {a["address"]: a["target_usd"] for a in allocations},
        "emergency_exits": emergency_exits,
        "emergency_cooldown_blocked": list(em_cooldown_map.values()),
        "core_onchain_blocked": core_onchain_blocked,
        "watchlist_monitors": watchlist_monitors,
        "vault_lookup": vault_lookup,
    }


# ==============================================================================
# 4. Two-Phase Delta Execution Engine (DRY_RUN & LIVE Hyperliquid Mainnet)
# ==============================================================================
def _build_delta_plan(
    current_positions_usd: Dict[str, float],
    target_map: Dict[str, float],
    locked_map: Dict[str, Dict[str, Any]],
    emergency_addrs: set,
    v_lookup: Dict[str, Dict[str, Any]],
    only_emergency: bool,
    band: float,
    min_trade: float,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    planned_sells: List[Dict[str, Any]] = []
    planned_buys: List[Dict[str, Any]] = []
    skipped_band: List[Dict[str, Any]] = []

    all_involved = sorted(set(current_positions_usd.keys()) | set(target_map.keys()))
    for addr in all_involved:
        cur_u = float(current_positions_usd.get(addr, 0.0))
        tgt_u = float(target_map.get(addr, 0.0))
        vinfo = v_lookup.get(addr, {})
        vname = vinfo.get("name") or addr[:12]

        if only_emergency and addr not in emergency_addrs:
            continue

        if tgt_u <= 0.5 and cur_u > 7.0:
            if addr in emergency_addrs:
                sell_reason = "비상 손절 탈출"
            elif vinfo.get("is_tvl_exodus_excluded"):
                pnl_u = vinfo.get("pnl_usd")
                pnl_tag = f" ({'+' if pnl_u >= 0 else ''}${pnl_u:,.2f})" if pnl_u is not None else ""
                sell_reason = f"TVL 급감·리더 이탈 볼트 제외(HWM 예외{pnl_tag}) → 핵심 4슬롯 고스킨 코어 교체"
            elif vinfo.get("is_stagnant_excluded"):
                pnl_u = vinfo.get("pnl_usd")
                pnl_tag = f" ({'+' if pnl_u >= 0 else ''}${pnl_u:,.2f})" if pnl_u is not None else ""
                sell_reason = f"저속·저탄력 볼트 제외(실험 3 필터{pnl_tag}) → 핵심 4슬롯 고스킨 코어 교체"
            else:
                pnl_u = vinfo.get("pnl_usd")
                pnl_tag = f" ({'+' if pnl_u >= 0 else ''}${pnl_u:,.2f})" if pnl_u is not None else ""
                sell_reason = f"Top-6 코어 순위 외 원금회복·익절{pnl_tag} → 핵심 4슬롯 고스킨 코어 교체"
            planned_sells.append({
                "address": addr, "name": vname, "action": "WITHDRAW_FULL",
                "current_usd": round(cur_u, 2), "target_usd": 0.0, "delta_usd": round(cur_u, 2),
                "is_locked": addr in locked_map,
                "locked_until": locked_map.get(addr, {}).get("locked_until"),
                "reason": sell_reason,
            })
        elif cur_u > tgt_u * (1.0 + band) and (cur_u - tgt_u) >= min_trade:
            diff = cur_u - tgt_u
            planned_sells.append({
                "address": addr, "name": vname, "action": "WITHDRAW_TRIM",
                "current_usd": round(cur_u, 2), "target_usd": round(tgt_u, 2), "delta_usd": round(diff, 2),
                "is_locked": addr in locked_map,
                "locked_until": locked_map.get(addr, {}).get("locked_until"),
                "reason": f"역위험 목표비중 초과 리밸런싱 (+{band*100:.0f}% 밴드 초과)",
            })
        elif tgt_u > cur_u * (1.0 + band) and (tgt_u - cur_u) >= min_trade:
            diff = tgt_u - cur_u
            role_tag = "저베타 앵커" if vinfo.get("is_anchor") else "고스킨 알파"
            planned_buys.append({
                "address": addr, "name": vname, "action": "DEPOSIT",
                "current_usd": round(cur_u, 2), "target_usd": round(tgt_u, 2), "delta_usd": round(diff, 2),
                "reason": (
                    f"{role_tag} 신규 편입"
                    if cur_u < 1.0
                    else f"{role_tag} 비중 증액 (-{band*100:.0f}% 밴드 초과)"
                ),
            })
        elif cur_u > 1.0 and tgt_u > 1.0:
            if vinfo.get("hwm_protected"):
                pnl_u = vinfo.get("pnl_usd")
                prin_u = vinfo.get("principal_usd")
                pnl_str = f"현재 -${abs(pnl_u):,.2f} · 원금 ${prin_u:,.2f} " if (pnl_u is not None and prin_u is not None) else ""
                skip_reason = f"🛡️ HWM 원금보호 유지 ({pnl_str}+전환 전 손절 차단)"
            else:
                skip_reason = f"±{band*100:.0f}% HWM 보존 불감대 이내 (수수료 절감 유지)"
            skipped_band.append({
                "address": addr, "name": vname,
                "current_usd": round(cur_u, 2), "target_usd": round(tgt_u, 2),
                "reason": skip_reason,
            })

    return planned_sells, planned_buys, skipped_band


def _fetch_fresh_vault_withdrawal_bounds(account_addr: str, vault_addr: str) -> Tuple[float, float]:
    """실시간 vaultDetails 조회로 거래소 Max 출금 가능액(maxWithdrawable)과 현재 평가금(vaultEquity)을 반환"""
    try:
        rq = urllib.request.Request(
            constants.MAINNET_API_URL + "/info",
            data=json.dumps({"type": "vaultDetails", "vaultAddress": vault_addr, "user": account_addr}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(rq, timeout=5) as rp:
            d = json.loads(rp.read().decode("utf-8")) or {}
        mw = float(d.get("maxWithdrawable") or 0.0)
        veq = float((d.get("followerState") or {}).get("vaultEquity") or mw)
        if mw <= 0.0 and veq > 0.0:
            mw = veq
        return mw, veq
    except Exception:
        return 0.0, 0.0


def _execute_live_vault_withdrawal(
    exchange: Any,
    account_addr: str,
    vault_addr: str,
    action: str,
    requested_usd: float,
) -> Tuple[bool, float, Any]:
    """
    Hyperliquid L1 볼트 출금 프로토콜 규약 준수 실행기:
    - 기존 `amt * 0.998` 방식은 잔류 예치금이 $0.01 ~ $4.99 사이로 남아
      Hyperliquid L1의 `"Vault deposits must be at least $5."` 규약에 의해 거절됨.
    - WITHDRAW_FULL(전액 출금) 시:
      1) 최신 `maxWithdrawable` 기준 100% 전액 지분 상환 시도 (오버클램프 -> 정밀 maxWithdrawable 3회 -> usd=0 검증)
      2) 만약 초단기 마크가격 급변동으로 1~3단계가 모두 거절될 경우 `maxWithdrawable - $5.50` 안전 출금으로 99%+ 즉시 회수
    - WITHDRAW_TRIM(일부 축소) 시:
      잔류 예치금이 $5.50 미만으로 남지 않도록 출금액 상한을 자동 보정.
    """
    mw, veq = _fetch_fresh_vault_withdrawal_bounds(account_addr, vault_addr)

    if action != "WITHDRAW_FULL":
        base_eq = veq if veq > 0.0 else requested_usd
        max_avail = mw if mw > 0.0 else requested_usd
        send_usd = min(requested_usd, max_avail)
        if 0.0 < (base_eq - send_usd) < 5.50:
            send_usd = max(0.0, max_avail - 5.50)
        if send_usd < 5.0:
            return False, 0.0, {"status": "err", "response": "Trim amount below $5 minimum after $5.50 retention guard"}
        micro_usd = int(round(send_usd * 1_000_000))
        resp = exchange.vault_usd_transfer(vault_address=vault_addr, is_deposit=False, usd=micro_usd)
        ok = isinstance(resp, dict) and resp.get("status") == "ok"
        return ok, round(send_usd, 2), resp

    last_resp: Any = None

    # Step 1: Request 1% above live maxWithdrawable (Hyperliquid L1 clamps >= equity to 100% share burn, leaving $0.00)
    base_full = max(mw, veq, requested_usd)
    if base_full > 0.01:
        over_micro = int(round(base_full * 1.01 * 1_000_000))
        resp = exchange.vault_usd_transfer(vault_address=vault_addr, is_deposit=False, usd=over_micro)
        last_resp = resp
        if isinstance(resp, dict) and resp.get("status") == "ok":
            return True, round(mw if mw > 0 else requested_usd, 2), resp

    # Step 2: Up to 3 rapid retries fetching fresh millisecond maxWithdrawable (exact Hyperliquid Web 'Max' value)
    for attempt in range(3):
        mw, veq = _fetch_fresh_vault_withdrawal_bounds(account_addr, vault_addr)
        if veq <= 0.05 and mw <= 0.05:
            return True, round(requested_usd, 2), {"status": "ok", "note": "already_withdrawn"}
        target_val = mw if mw > 0.0 else (veq if veq > 0.0 else requested_usd)
        micro_usd = int(round(target_val * 1_000_000)) if attempt == 0 else int(math.floor(target_val * 1_000_000))
        if micro_usd <= 0:
            continue
        resp = exchange.vault_usd_transfer(vault_address=vault_addr, is_deposit=False, usd=micro_usd)
        last_resp = resp
        if isinstance(resp, dict) and resp.get("status") == "ok":
            return True, round(micro_usd / 1_000_000.0, 2), resp
        time.sleep(0.15)

    # Step 3: Try usd=0 shorthand and verify on-chain balance actually dropped to ~$0
    mw_before, veq_before = _fetch_fresh_vault_withdrawal_bounds(account_addr, vault_addr)
    resp0 = exchange.vault_usd_transfer(vault_address=vault_addr, is_deposit=False, usd=0)
    if isinstance(resp0, dict) and resp0.get("status") == "ok":
        time.sleep(0.8)
        _, veq_after = _fetch_fresh_vault_withdrawal_bounds(account_addr, vault_addr)
        if veq_after <= 0.50:
            return True, round(mw_before if mw_before > 0 else requested_usd, 2), resp0
        last_resp = resp0

    # Step 4: Guaranteed $5.50-retention rescue if open perp mark price whipsaws every millisecond
    mw_final, _ = _fetch_fresh_vault_withdrawal_bounds(account_addr, vault_addr)
    avail_final = mw_final if mw_final > 0.0 else requested_usd
    if avail_final > 10.50:
        safe_usd = math.floor((avail_final - 5.50) * 100.0) / 100.0
        resp_safe = exchange.vault_usd_transfer(
            vault_address=vault_addr, is_deposit=False, usd=int(round(safe_usd * 1_000_000))
        )
        last_resp = resp_safe
        if isinstance(resp_safe, dict) and resp_safe.get("status") == "ok":
            return True, round(safe_usd, 2), resp_safe

    return False, round(requested_usd, 2), last_resp


def _sync_live_portfolio_files(
    account_addr: str,
    onchain: Dict[str, Any],
    current_positions_usd: Dict[str, float],
    now_iso: str,
    is_fresh_deploy: bool,
    cached_details: Optional[Dict[str, Dict[str, Any]]] = None,
) -> None:
    if not current_positions_usd:
        return
    old_pf: Dict[str, Any] = {}
    if MY_PORTFOLIO_FILE.exists():
        try:
            old_pf = json.loads(MY_PORTFOLIO_FILE.read_text(encoding="utf-8"))
        except Exception:
            old_pf = {}

    old_cap = float(old_pf.get("total_capital", 0.0) or 0.0)
    live_eq = round(float(onchain.get("total_equity_usd", sum(current_positions_usd.values()))), 2)
    today_str = now_iso[:10]

    # Fetch exact per-vault principal (basis = vaultEquity - pnl) so fluctuating equity NEVER overwrites principal
    v_details = (
        cached_details
        if cached_details is not None
        else fetch_live_vault_follower_details(account_addr, list(current_positions_usd.keys()))
    )
    cfg_floors = {str(k).lower(): float(val) for k, val in (load_autobot_config().get("principal_floors_usd") or {}).items()}
    principal_positions: Dict[str, float] = {}
    live_equities: Dict[str, float] = {}
    for addr, cur_eq in current_positions_usd.items():
        a_low = addr.lower()
        det = v_details.get(a_low)
        if det and det["principal_usd"] > 0.01:
            p_val = float(det["principal_usd"])
            e_val = float(det["vault_equity_usd"])
        else:
            old_p = (old_pf.get("positions") or {}).get(a_low)
            p_val = float(old_p if old_p else cur_eq)
            e_val = float(cur_eq)
        fl_v = cfg_floors.get(a_low, 0.0)
        if fl_v > 0.0 and e_val < (fl_v - 1.0):
            p_val = max(p_val, fl_v)
        principal_positions[a_low] = round(p_val, 2)
        live_equities[a_low] = round(e_val, 2)

    ledger_summary = fetch_wallet_vault_ledger_summary(account_addr, ttl_sec=5.0)
    ledger_cap = float(ledger_summary.get("net_capital_usd", 0.0) or 0.0) if ledger_summary.get("ok") else 0.0
    if ledger_cap < 100.0:
        ledger_cap = compute_net_wallet_capital(account_addr, fallback_capital=(old_cap if old_cap >= 200.0 else live_eq))
    base_cap = round(ledger_cap, 2) if ledger_cap >= 200.0 else (live_eq if (is_fresh_deploy or old_cap < 200.0) else old_cap)

    if ledger_summary.get("ok") and ledger_summary.get("invest_date"):
        inv_date = str(ledger_summary["invest_date"])
    elif is_fresh_deploy or old_cap < 200.0 or old_pf.get("account_address", "").lower() != account_addr.lower():
        inv_date = today_str
    else:
        inv_date = str(old_pf.get("invest_date") or today_str)

    atomic_write_json(MY_PORTFOLIO_FILE, {
        "_comment": "SGRA+ 자동운용 봇 실시간 동기화 포트폴리오 (positions = 실제 투자 원금 basis)",
        "account_address": account_addr,
        "fetched_at": now_iso,
        "total_capital": base_cap,
        "invest_date": inv_date,
        "positions": principal_positions,
        "live_equities": live_equities,
    }, indent=2)

    if VIRTUAL_PORTFOLIOS_FILE.exists():
        try:
            vp_list = json.loads(VIRTUAL_PORTFOLIOS_FILE.read_text(encoding="utf-8"))
            if isinstance(vp_list, list):
                changed = False
                for p in vp_list:
                    if p.get("id") == "default":
                        p["positions"] = principal_positions
                        p["total_capital"] = base_cap
                        p["invest_date"] = inv_date
                        changed = True
                        break
                if changed:
                    atomic_write_json(VIRTUAL_PORTFOLIOS_FILE, vp_list, indent=2)
        except Exception:
            pass


def run_autobot_cycle(
    force_rebalance: bool = False,
    trigger_override: Optional[str] = None,
) -> Dict[str, Any]:
    with _autobot_process_lock(timeout_sec=45.0) as locked:
        if not locked:
            return get_autobot_dashboard_payload()
        return _run_autobot_cycle_unlocked(
            force_rebalance=force_rebalance,
            trigger_override=trigger_override,
        )


def _run_autobot_cycle_unlocked(
    force_rebalance: bool = False,
    trigger_override: Optional[str] = None,
) -> Dict[str, Any]:
    cfg = load_autobot_config()
    state = load_autobot_state()
    account_addr, priv_key, cred_meta = get_wallet_credentials_meta()
    onchain = fetch_onchain_account_state(account_addr)

    now = datetime.now()
    now_iso = now.isoformat(timespec="seconds")

    requested_mode = str(cfg.get("mode", "LIVE")).upper()
    target_cap = float(cfg.get("target_capital_usd", 20000.0))
    min_deploy_eq = float(cfg.get("min_deploy_equity_usd", 100.0))
    live_total_eq = float(onchain.get("total_equity_usd", 0.0))

    can_sign_live = bool(
        cred_meta["key_configured"]
        and cred_meta["is_direct_master_key"]
        and onchain["connected"]
    )

    is_preview_capital = False
    mode_fallback_reason = None

    if requested_mode == "LIVE":
        # Real wallet mode: NEVER fabricate fake virtual balances!
        effective_mode = "LIVE"
        using_virtual_book = False
        current_positions_usd = {
            a: float(p["equity_usd"]) for a, p in onchain.get("vault_positions", {}).items()
        }
        locked_map = {
            a: p for a, p in onchain.get("vault_positions", {}).items() if p.get("is_locked")
        }
        avail_cash_usd = float(onchain.get("perp_withdrawable_usd", 0.0)) + (
            float(onchain.get("spot_usdc_usd", 0.0)) if cfg.get("auto_spot_to_perp", True) else 0.0
        )
        if live_total_eq >= min_deploy_eq:
            deploy_capital = live_total_eq if cfg.get("compound_profits", True) else min(live_total_eq, target_cap)
        else:
            # Wallet not funded yet: compute SGRA+ target table preview at target_cap ($20,000), keep actual $0/real holdings honest
            is_preview_capital = True
            deploy_capital = target_cap

        if cfg.get("enabled", False) and not can_sign_live:
            if cred_meta.get("is_delegated_agent_key"):
                mode_fallback_reason = (
                    "Hyperliquid L1 규약상 API 위임키는 볼트 입출금(vaultTransfer) 서명이 불가합니다. "
                    "setup_wallet_key.bat을 실행해 운용 지갑의 직접 개인키를 등록해주세요."
                )
            elif not cred_meta.get("key_configured"):
                mode_fallback_reason = (
                    "자동운용이 켜져 있으나 아직 .env 서명키가 등록되지 않았습니다. "
                    "폴더 내 setup_wallet_key.bat을 실행해 지갑 키를 등록해주세요."
                )
    else:
        # Explicit DRY_RUN paper simulation mode (only if user explicitly chooses DRY_RUN in settings)
        effective_mode = "DRY_RUN"
        using_virtual_book = True
        v_pos = state.get("virtual_positions") or {}
        v_cash = state.get("virtual_cash_usd")
        if v_cash is None and not v_pos:
            v_cash = target_cap
        current_positions_usd = {k.lower(): float(val) for k, val in v_pos.items() if float(val) > 0.5}
        locked_map = {}
        avail_cash_usd = float(v_cash if v_cash is not None else max(0.0, target_cap - sum(current_positions_usd.values())))
        deploy_capital = sum(current_positions_usd.values()) + avail_cash_usd
        if abs(deploy_capital - target_cap) > 1.0 and not current_positions_usd:
            deploy_capital = target_cap
            avail_cash_usd = target_cap

    live_follower_details: Optional[Dict[str, Dict[str, Any]]] = None
    held_principals: Dict[str, float] = {}
    held_live_equities: Dict[str, float] = {}

    if effective_mode == "LIVE" and account_addr and current_positions_usd:
        live_follower_details = fetch_live_vault_follower_details(
            account_addr, list(current_positions_usd.keys())
        )
        old_pf_positions: Dict[str, float] = {}
        if MY_PORTFOLIO_FILE.exists():
            try:
                _opf = json.loads(MY_PORTFOLIO_FILE.read_text(encoding="utf-8"))
                old_pf_positions = {
                    str(k).lower(): float(val) for k, val in (_opf.get("positions") or {}).items()
                }
            except Exception:
                old_pf_positions = {}
        for a_low, cur_eq in current_positions_usd.items():
            det = (live_follower_details or {}).get(a_low.lower())
            if det and float(det.get("principal_usd", 0.0) or 0.0) > 0.01:
                held_principals[a_low.lower()] = round(float(det["principal_usd"]), 2)
                held_live_equities[a_low.lower()] = round(float(det.get("vault_equity_usd", cur_eq) or cur_eq), 2)
            else:
                old_p = old_pf_positions.get(a_low.lower())
                held_principals[a_low.lower()] = round(float(old_p if old_p else cur_eq), 2)
                held_live_equities[a_low.lower()] = round(float(cur_eq), 2)
    else:
        held_live_equities = {k.lower(): float(v) for k, v in current_positions_usd.items()}

    signal = compute_sgra_signal(
        deploy_capital,
        {k for k, v in current_positions_usd.items() if v > 7.0},
        cfg,
        held_principals=held_principals,
        held_live_equities=held_live_equities,
    )
    if "error" in signal:
        state["last_checked_at"] = now_iso
        state["last_error"] = signal["error"]
        atomic_write_json(AUTOBOT_STATE_FILE, state, indent=2)
        return {"status": "error", "error": signal["error"]}

    # Parameters & preliminary delta plan
    interval_days = int(cfg.get("rebalance_interval_days", 14))
    last_reb_str = state.get("last_rebalance_at")
    days_since_reb = 999.0
    if last_reb_str:
        try:
            days_since_reb = (now - datetime.fromisoformat(last_reb_str)).total_seconds() / 86400.0
        except Exception:
            days_since_reb = 999.0

    band = float(cfg.get("no_trade_band_rel", 0.10))
    min_trade = float(cfg.get("min_trade_usd", 50.0))
    cash_buf = float(cfg.get("cash_buffer_usd", 2.0))

    pending_locked = state.get("pending_locked_withdrawals") or {}
    unlocked_retry_addrs = [a for a in pending_locked.keys() if a in current_positions_usd and a not in locked_map]
    emergency_exits = signal.get("emergency_exits", [])
    emergency_addrs = {e["address"] for e in emergency_exits}

    target_map = dict(signal["target_map_usd"])
    for ea in emergency_addrs:
        target_map[ea] = 0.0
    v_lookup = signal.get("vault_lookup", {})

    planned_sells, planned_buys, skipped_band = _build_delta_plan(
        current_positions_usd, target_map, locked_map, emergency_addrs, v_lookup, False, band, min_trade
    )

    is_initial_uninvested = (
        sum(current_positions_usd.values()) < min_deploy_eq
        and len(planned_buys) > 0
        and avail_cash_usd >= min_deploy_eq
    )
    bear_hold_cash_on = bool(cfg.get("bear_hold_emergency_cash", True))
    is_bear_regime = (signal.get("regime") == "BEAR")
    prev_bear_emergency_cash = float(state.get("bear_emergency_cash_usd", 0.0) or 0.0)
    if not bear_hold_cash_on or days_since_reb >= interval_days:
        prev_bear_emergency_cash = 0.0
    excess_cash_usd = avail_cash_usd - float(signal.get("cash_reserve_usd", 0.0)) - prev_bear_emergency_cash
    redeploy_cash_floor = max(200.0, min(500.0, 0.08 * deploy_capital))
    has_new_capital = (excess_cash_usd >= redeploy_cash_floor and len(planned_buys) > 0)

    trigger_type = "HOLD_NO_SIGNAL"
    trigger_reason = (
        f"정상 자동운용 감시 중 — 다음 정기 리밸런싱까지 {max(0.0, interval_days - days_since_reb):.1f}일 남음 "
        f"(보유 볼트 이상 없음, 10% HWM 보존)"
    )
    should_execute = False

    if not cfg.get("enabled", False) and not force_rebalance:
        trigger_type = "PAUSED_STANDBY"
        if effective_mode == "LIVE":
            if not cred_meta["key_configured"] and not is_preview_capital:
                trigger_reason = (
                    f"✅ Hyperliquid 내 운용 가능 자금(${live_total_eq:,.2f} USDC) 확인 완료! — "
                    f"폴더 내 setup_wallet_key.bat으로 서명키(.env) 1회 등록 후 [▶️ 자동운용 재개 실행]을 누르면 "
                    f"Spot→Perps 자동 이체 및 포트폴리오 배분이 즉시 시작됩니다."
                )
            elif not cred_meta["key_configured"]:
                trigger_reason = (
                    "입금 전 대기 중 (일시정지) — ① setup_wallet_key.bat 서명키 등록 및 ② Hyperliquid USDC 입금 후 "
                    "[▶️ 자동운용 재개 실행]을 누르면 즉시 자동 포트폴리오 운용이 시작됩니다."
                )
            elif is_preview_capital:
                trigger_reason = (
                    f"입금 전 대기 중 (일시정지) — 서명키 연결 완료! Hyperliquid 지갑에 자금 입금 후 "
                    f"[▶️ 자동운용 재개 실행]을 누르면 즉시 매수가 시작됩니다. (현재 지갑 총자산 ${live_total_eq:,.2f})"
                )
            else:
                trigger_reason = (
                    f"자동운용 일시정지 중 — 지갑 내 온체인 자산(${live_total_eq:,.2f}) 확인됨. "
                    f"[▶️ 자동운용 재개 실행] 클릭 시 즉시 자동 포트폴리오 배분을 시작합니다."
                )
        else:
            trigger_reason = "모의운용(DRY_RUN) 일시정지 상태입니다."
    elif effective_mode == "LIVE" and not can_sign_live:
        trigger_type = "AWAITING_KEY"
        trigger_reason = mode_fallback_reason or "운용 지갑 서명키(.env) 연결 대기 중입니다."
    elif effective_mode == "LIVE" and is_preview_capital:
        trigger_type = "AWAITING_DEPOSIT"
        addr_disp = (account_addr[:10] + "...") if account_addr else "미설정"
        trigger_reason = (
            f"자동운용 켜짐 (입금 감지 대기 중) — 지갑({addr_disp})에 ${min_deploy_eq:,.0f} 이상 USDC가 입금되면 "
            f"자동으로 포트폴리오 매수가 실행됩니다. (현재 지갑 총자산 ${live_total_eq:,.2f})"
        )
    elif trigger_override == "RESUME_AUTO_START":
        trigger_type = "RESUME_AUTO_START"
        trigger_reason = f"▶️ 자동운용 재개 실행 — 지갑 자금(${deploy_capital:,.2f}) SGRA+ 최적 포트폴리오 즉시 구성 및 자동운용 개시"
        should_execute = True
    elif force_rebalance:
        trigger_type = "MANUAL_FORCE"
        trigger_reason = f"⚡ 웹 관제센터 수동 즉시 리밸런싱 실행 (운용자산 ${deploy_capital:,.2f})"
        should_execute = True
    elif emergency_exits:
        trigger_type = "EMERGENCY_EXIT"
        trigger_reason = "🚨 비상 리스크 가드 발동: " + "; ".join(f"{e['name']}({e['reason']})" for e in emergency_exits)
        should_execute = True
    elif unlocked_retry_addrs:
        trigger_type = "LOCKUP_UNLOCKED_RETRY"
        trigger_reason = f"24시간 락업 해제 완료 볼트({len(unlocked_retry_addrs)}개) 대기 출금/재배분 실행"
        should_execute = True
    elif is_initial_uninvested:
        trigger_type = "INITIAL_DEPLOY"
        trigger_reason = f"💰 지갑 입금 자금(${deploy_capital:,.2f}) 감지 — SGRA+ 최적 포트폴리오 최초 자동 진입"
        should_execute = True
    elif days_since_reb >= interval_days:
        trigger_type = "SCHEDULED_14D"
        trigger_reason = f"🔄 정기 {interval_days}일 리밸런싱 시그널 도달 ({days_since_reb:.1f}일 경과)"
        should_execute = True
    elif has_new_capital:
        trigger_type = "NEW_CAPITAL_DEPLOY"
        trigger_reason = f"💰 신규 입금 가용 자금(${avail_cash_usd:,.2f}) 감지 — SGRA+ 목표 포트폴리오 자동 배분"
        should_execute = True

    scheduled_sells: List[Dict[str, Any]] = []
    scheduled_buys: List[Dict[str, Any]] = []

    only_urgent_addrs = emergency_addrs | set(unlocked_retry_addrs)
    if trigger_type in ("EMERGENCY_EXIT", "LOCKUP_UNLOCKED_RETRY") and days_since_reb < interval_days:
        for s_item in planned_sells:
            if s_item["address"] not in only_urgent_addrs:
                skipped_band.append({
                    "address": s_item["address"],
                    "name": s_item["name"],
                    "current_usd": s_item["current_usd"],
                    "target_usd": s_item["target_usd"],
                    "reason": "정기 리밸런싱 주기 전 HWM 크레딧 보존 유지",
                })
        planned_sells = [s for s in planned_sells if s["address"] in only_urgent_addrs]
        if bear_hold_cash_on:
            for b_item in planned_buys:
                skipped_band.append({
                    "address": b_item["address"],
                    "name": b_item["name"],
                    "current_usd": b_item["current_usd"],
                    "target_usd": b_item["target_usd"],
                    "delta_usd": b_item["delta_usd"],
                    "scheduled_action": b_item["action"],
                    "reason": "🛡️ 비상회수 현금 보호 (정기 리밸런싱 주기 도달 전 중도 재매수 보류)",
                })
            planned_buys = []
    elif trigger_type == "NEW_CAPITAL_DEPLOY" and days_since_reb < interval_days:
        rem_d = max(0.0, interval_days - days_since_reb)
        # Buy-only mid-cycle deployment: NEVER sell/trim existing holdings before scheduled rebalance!
        for s_item in planned_sells:
            skipped_band.append({
                "address": s_item["address"],
                "name": s_item["name"],
                "current_usd": s_item["current_usd"],
                "target_usd": s_item["target_usd"],
                "delta_usd": s_item["delta_usd"],
                "scheduled_action": s_item["action"],
                "reason": f"신규 입금 매수 전용 · 정기 리밸런싱(D-{rem_d:.1f}일) 전 기존 보유 HWM 보존",
            })
        planned_sells = []
    elif trigger_type == "HOLD_NO_SIGNAL":
        rem_d = max(0.0, interval_days - days_since_reb)
        scheduled_sells = list(planned_sells)
        scheduled_buys = list(planned_buys)
        for item in planned_sells:
            skipped_band.append({
                "address": item["address"],
                "name": item["name"],
                "current_usd": item["current_usd"],
                "target_usd": item["target_usd"],
                "delta_usd": item["delta_usd"],
                "scheduled_action": item["action"],
                "reason": f"정기 리밸런싱(D-{rem_d:.1f}일) 시 {item['reason']}",
            })
        for item in planned_buys:
            skipped_band.append({
                "address": item["address"],
                "name": item["name"],
                "current_usd": item["current_usd"],
                "target_usd": item["target_usd"],
                "delta_usd": item["delta_usd"],
                "scheduled_action": item["action"],
                "reason": f"정기 리밸런싱(D-{rem_d:.1f}일) 시 {item['reason']}",
            })
        planned_sells = []
        planned_buys = []

    exec_events: List[Dict[str, Any]] = []
    new_pending_locked: Dict[str, Any] = {}

    if should_execute:
        if planned_sells or planned_buys:
            exchange = None
            info_live = None
            if effective_mode == "LIVE":
                import eth_account
                from hyperliquid.exchange import Exchange
                pk_norm = priv_key if priv_key.startswith("0x") else ("0x" + priv_key)
                wallet = eth_account.Account.from_key(pk_norm)
                acct_override = None if (not account_addr or wallet.address.lower() == account_addr.lower()) else account_addr
                exchange = Exchange(wallet, constants.MAINNET_API_URL, account_address=acct_override)
                info_live = Info(constants.MAINNET_API_URL, skip_ws=True)

            # PHASE 1: Withdrawals / Trims
            for s in planned_sells:
                addr = s["address"]
                amt = float(s["delta_usd"])
                if s["is_locked"]:
                    prev_q = pending_locked.get(addr)
                    new_pending_locked[addr] = {
                        "name": s["name"],
                        "amount_usd": amt,
                        "locked_until": s["locked_until"],
                        "queued_at": prev_q.get("queued_at", now_iso) if isinstance(prev_q, dict) else now_iso,
                    }
                    if not prev_q:
                        exec_events.append({
                            "ts": now_iso, "mode": effective_mode, "trigger": trigger_type,
                            "action": "QUEUED_24H_LOCKUP", "vault": s["name"], "address": addr,
                            "amount_usd": amt, "status": "PENDING_UNLOCK",
                            "detail": f"입금 후 24시간 락업 중 ({s['locked_until']} 해제 후 자동 재시도)",
                        })
                    continue

                if effective_mode == "LIVE" and exchange is not None:
                    try:
                        ok, send_usd, resp = _execute_live_vault_withdrawal(
                            exchange=exchange,
                            account_addr=account_addr,
                            vault_addr=addr,
                            action=s["action"],
                            requested_usd=amt,
                        )
                        exec_events.append({
                            "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                            "action": s["action"], "vault": s["name"], "address": addr,
                            "amount_usd": round(send_usd, 2), "status": "OK" if ok else "REJECTED",
                            "detail": json.dumps(resp, ensure_ascii=False)[:240],
                        })
                    except Exception as ex:
                        exec_events.append({
                            "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                            "action": s["action"], "vault": s["name"], "address": addr,
                            "amount_usd": amt, "status": "ERROR", "detail": str(ex)[:240],
                        })
                else:
                    cur_v = current_positions_usd.get(addr, 0.0)
                    sold = min(cur_v, amt)
                    rem_v = cur_v - sold
                    if rem_v <= 0.5:
                        current_positions_usd.pop(addr, None)
                    else:
                        current_positions_usd[addr] = round(rem_v, 2)
                    avail_cash_usd += sold
                    exec_events.append({
                        "ts": now_iso, "mode": "DRY_RUN", "trigger": trigger_type,
                        "action": s["action"], "vault": s["name"], "address": addr,
                        "amount_usd": round(sold, 2), "status": "SIMULATED_OK",
                        "detail": s["reason"],
                    })

            # Refresh live withdrawable USDC after withdrawals & handle both Standard and Unified Accounts
            if effective_mode == "LIVE" and exchange is not None and info_live is not None:
                if planned_sells:
                    time.sleep(2.5)
                refreshed = fetch_onchain_account_state(account_addr)
                perp_free = float(refreshed.get("perp_withdrawable_usd", 0.0))
                spot_free = float(refreshed.get("spot_usdc_usd", 0.0))
                is_unified = bool(refreshed.get("is_unified_account", False))
                needed_buys = sum(b["delta_usd"] for b in planned_buys)

                if is_unified:
                    # Hyperliquid Unified Account: Spot & Perps share one margin pool; vault_usd_transfer draws directly!
                    avail_live_free = perp_free + spot_free
                else:
                    if needed_buys > perp_free and spot_free >= 10.0 and cfg.get("auto_spot_to_perp", True):
                        bridge_amt = math.floor(min(spot_free, needed_buys - perp_free + cash_buf) * 100.0) / 100.0
                        if bridge_amt >= 5.0:
                            try:
                                b_resp = exchange.usd_class_transfer(amount=bridge_amt, to_perp=True)
                                b_str = json.dumps(b_resp, ensure_ascii=False)
                                if isinstance(b_resp, dict) and b_resp.get("status") == "ok":
                                    time.sleep(1.5)
                                    refreshed = fetch_onchain_account_state(account_addr)
                                    perp_free = float(refreshed.get("perp_withdrawable_usd", 0.0))
                                    exec_events.append({
                                        "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                                        "action": "SPOT_TO_PERP_BRIDGE", "vault": "Hyperliquid Perps Account", "address": account_addr,
                                        "amount_usd": bridge_amt, "status": "OK",
                                        "detail": b_str[:200],
                                    })
                                elif "unified account" in b_str.lower():
                                    is_unified = True
                                else:
                                    exec_events.append({
                                        "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                                        "action": "SPOT_TO_PERP_BRIDGE", "vault": "Hyperliquid Perps Account", "address": account_addr,
                                        "amount_usd": bridge_amt, "status": "REJECTED",
                                        "detail": b_str[:200],
                                    })
                            except Exception as bx:
                                if "unified account" in str(bx).lower():
                                    is_unified = True
                                else:
                                    exec_events.append({
                                        "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                                        "action": "SPOT_TO_PERP_BRIDGE", "vault": "Hyperliquid Perps Account", "address": account_addr,
                                        "amount_usd": bridge_amt, "status": "ERROR", "detail": str(bx)[:200],
                                    })
                    avail_live_free = (perp_free + spot_free) if is_unified else perp_free

                target_cash_res = float(signal.get("cash_reserve_usd", 0.0))
                hold_em_cash = prev_bear_emergency_cash if (trigger_type == "NEW_CAPITAL_DEPLOY" and days_since_reb < interval_days) else 0.0
                spendable_usd = max(0.0, min(avail_live_free - max(cash_buf, target_cash_res) - hold_em_cash, deploy_capital))
            else:
                target_cash_res = float(signal.get("cash_reserve_usd", 0.0))
                hold_em_cash = prev_bear_emergency_cash if (trigger_type == "NEW_CAPITAL_DEPLOY" and days_since_reb < interval_days) else 0.0
                spendable_usd = max(0.0, avail_cash_usd - max(cash_buf, target_cash_res) - hold_em_cash)

            # PHASE 2: Deposits / Allocations
            total_buy_req = sum(b["delta_usd"] for b in planned_buys)
            scale = min(1.0, spendable_usd / total_buy_req) if total_buy_req > 0 else 0.0

            for b in planned_buys:
                addr = b["address"]
                buy_usd = round(b["delta_usd"] * scale, 2)
                if buy_usd < min_trade:
                    continue

                if effective_mode == "LIVE" and exchange is not None and info_live is not None:
                    try:
                        vdet = info_live.post("/info", {"type": "vaultDetails", "vaultAddress": addr}) or {}
                        if not vdet.get("allowDeposits", True) or vdet.get("isClosed", False):
                            exec_events.append({
                                "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                                "action": "SKIPPED_CLOSED", "vault": b["name"], "address": addr,
                                "amount_usd": buy_usd, "status": "SKIPPED",
                                "detail": "온체인 실시간 확인 결과 입금 비활성(allowDeposits=False) 볼트",
                            })
                            continue
                        micro_usd = int(round(buy_usd * 1_000_000))
                        resp = exchange.vault_usd_transfer(vault_address=addr, is_deposit=True, usd=micro_usd)
                        ok = isinstance(resp, dict) and resp.get("status") == "ok"
                        exec_events.append({
                            "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                            "action": "DEPOSIT", "vault": b["name"], "address": addr,
                            "amount_usd": buy_usd, "status": "OK" if ok else "REJECTED",
                            "detail": json.dumps(resp, ensure_ascii=False)[:240],
                        })
                    except Exception as ex:
                        exec_events.append({
                            "ts": now_iso, "mode": "LIVE", "trigger": trigger_type,
                            "action": "DEPOSIT", "vault": b["name"], "address": addr,
                            "amount_usd": buy_usd, "status": "ERROR", "detail": str(ex)[:240],
                        })
                else:
                    current_positions_usd[addr] = round(current_positions_usd.get(addr, 0.0) + buy_usd, 2)
                    avail_cash_usd = round(max(0.0, avail_cash_usd - buy_usd), 2)
                    exec_events.append({
                        "ts": now_iso, "mode": "DRY_RUN", "trigger": trigger_type,
                        "action": "DEPOSIT", "vault": b["name"], "address": addr,
                        "amount_usd": buy_usd, "status": "SIMULATED_OK",
                        "detail": b["reason"],
                    })

            state["pending_locked_withdrawals"] = new_pending_locked

            if using_virtual_book:
                state["virtual_positions"] = current_positions_usd
                state["virtual_cash_usd"] = round(avail_cash_usd, 2)
            elif effective_mode == "LIVE" and account_addr:
                time.sleep(1.5)
                onchain = fetch_onchain_account_state(account_addr)
                current_positions_usd = {
                    a: float(p["equity_usd"]) for a, p in onchain.get("vault_positions", {}).items()
                }
                locked_map = {
                    a: p for a, p in onchain.get("vault_positions", {}).items() if p.get("is_locked")
                }
                avail_cash_usd = float(onchain.get("perp_withdrawable_usd", 0.0)) + float(onchain.get("spot_usdc_usd", 0.0))
                _sync_live_portfolio_files(
                    account_addr=account_addr,
                    onchain=onchain,
                    current_positions_usd=current_positions_usd,
                    now_iso=now_iso,
                    is_fresh_deploy=(trigger_type in ("INITIAL_DEPLOY", "RESUME_AUTO_START") and not last_reb_str),
                )

            if exec_events:
                append_exec_logs(exec_events)
                if effective_mode == "LIVE" or cfg.get("notify_on_dry_run", False):
                    send_alert_notifications(
                        f"Hyperliquid SGRA+ 자동운용 ({effective_mode}) — {trigger_type}",
                        [
                            f"• 사유: {trigger_reason}",
                            f"• 시장 국면: {signal['regime']} (14d {signal['mkt_14d_pct']:+.2f}%, 상승폭 {signal['breadth_14d_pct']:.1f}%)",
                            f"• 실행 건수: 총 {len(exec_events)}건 (목표 투자비중 {signal['deployed_weight_pct']:.1f}%, 현금버퍼 {signal['cash_reserve_pct']:.1f}%)",
                        ] + [f"  - [{e['action']}] {e['vault']}: ${e['amount_usd']:,.0f} ({e['status']})" for e in exec_events[:8]],
                    )

            planned_sells, planned_buys, skipped_band = _build_delta_plan(
                current_positions_usd, target_map, locked_map, emergency_addrs, v_lookup, False, band, min_trade
            )
            if trigger_type in ("EMERGENCY_EXIT", "LOCKUP_UNLOCKED_RETRY") and days_since_reb < interval_days:
                rem_d = max(0.0, interval_days - days_since_reb)
                for s_item in planned_sells:
                    if s_item["address"] not in only_urgent_addrs:
                        skipped_band.append({
                            "address": s_item["address"],
                            "name": s_item["name"],
                            "current_usd": s_item["current_usd"],
                            "target_usd": s_item["target_usd"],
                            "reason": f"정기 리밸런싱(D-{rem_d:.1f}일) 전 HWM 크레딧 보존 유지",
                        })
                planned_sells = [s_item for s_item in planned_sells if s_item["address"] in only_urgent_addrs]
                if bear_hold_cash_on:
                    for b_item in planned_buys:
                        skipped_band.append({
                            "address": b_item["address"],
                            "name": b_item["name"],
                            "current_usd": b_item["current_usd"],
                            "target_usd": b_item["target_usd"],
                            "delta_usd": b_item["delta_usd"],
                            "scheduled_action": b_item["action"],
                            "reason": f"🛡️ 비상회수 현금 보호 · 정기 리밸런싱(D-{rem_d:.1f}일)까지 보류",
                        })
                    planned_buys = []
                elif not planned_sells and avail_cash_usd < redeploy_cash_floor:
                    for b_item in planned_buys:
                        if b_item["current_usd"] > 0.5:
                            skipped_band.append({
                                "address": b_item["address"],
                                "name": b_item["name"],
                                "current_usd": b_item["current_usd"],
                                "target_usd": b_item["target_usd"],
                                "reason": f"교체 회수금 투입 완료 · 정기 리밸런싱(D-{rem_d:.1f}일)까지 유지",
                            })
                    planned_buys = [b_item for b_item in planned_buys if b_item["current_usd"] <= 0.5]

        rescued_usd = sum(
            float(e.get("amount_usd", 0.0) or 0.0)
            for e in exec_events
            if e.get("action") in ("WITHDRAW_FULL", "WITHDRAW_TRIM") and e.get("status") in ("OK", "SIMULATED_OK")
        )
        if trigger_type in ("EMERGENCY_EXIT", "LOCKUP_UNLOCKED_RETRY") and days_since_reb < interval_days and bear_hold_cash_on:
            state["bear_emergency_cash_usd"] = round(min(avail_cash_usd, prev_bear_emergency_cash + rescued_usd), 2)
        elif trigger_type in ("RESUME_AUTO_START", "MANUAL_FORCE", "INITIAL_DEPLOY", "SCHEDULED_14D"):
            state["bear_emergency_cash_usd"] = 0.0
        else:
            state["bear_emergency_cash_usd"] = round(min(avail_cash_usd, prev_bear_emergency_cash), 2)

        vault_tx_ok = any(
            e.get("action") in ("DEPOSIT", "WITHDRAW_FULL", "WITHDRAW_TRIM")
            and e.get("status") in ("OK", "SIMULATED_OK")
            for e in exec_events
        )
        if (
            trigger_type in ("RESUME_AUTO_START", "MANUAL_FORCE", "INITIAL_DEPLOY", "SCHEDULED_14D")
            or (trigger_type == "NEW_CAPITAL_DEPLOY" and not last_reb_str)
        ) and (
            vault_tx_ok or (not is_preview_capital and not planned_sells and not planned_buys)
        ):
            state["last_rebalance_at"] = now_iso
    elif effective_mode == "LIVE" and account_addr and current_positions_usd:
        state["bear_emergency_cash_usd"] = round(min(avail_cash_usd, prev_bear_emergency_cash), 2)
        _sync_live_portfolio_files(
            account_addr=account_addr,
            onchain=onchain,
            current_positions_usd=current_positions_usd,
            now_iso=now_iso,
            is_fresh_deploy=False,
            cached_details=live_follower_details,
        )
    else:
        state["bear_emergency_cash_usd"] = round(min(avail_cash_usd, prev_bear_emergency_cash), 2)

    state["last_checked_at"] = now_iso
    state["last_signal_type"] = trigger_type
    state["last_trigger_reason"] = trigger_reason
    state["effective_mode"] = effective_mode
    state["is_preview_capital"] = is_preview_capital
    state["mode_fallback_reason"] = mode_fallback_reason
    state["using_virtual_book"] = using_virtual_book
    state["working_positions_usd"] = {k: round(v, 2) for k, v in current_positions_usd.items()}
    state["working_cash_usd"] = round(avail_cash_usd, 2)
    state["latest_signal"] = {k: v for k, v in signal.items() if k != "vault_lookup"}
    state["planned_sells"] = planned_sells
    state["planned_buys"] = planned_buys
    state["scheduled_sells"] = scheduled_sells
    state["scheduled_buys"] = scheduled_buys
    state["skipped_band"] = skipped_band
    atomic_write_json(AUTOBOT_STATE_FILE, state, indent=2)

    return get_autobot_dashboard_payload(cached_onchain=onchain, cached_creds=cred_meta)


def resume_autobot() -> Dict[str, Any]:
    """
    Called when the user clicks '▶️ 자동운용 재개 실행' on /autobot after depositing funds.
    1) Verifies .env signing key (Direct EOA) unless user explicitly opted into DRY_RUN.
    2) Enables auto-bot (`enabled=True`).
    3) If funds (>= min_deploy_equity_usd) are already in the wallet, IMMEDIATELY executes
       Spot->Perp transfer (if needed) + SGRA+ target portfolio allocation!
       Otherwise arms `AWAITING_DEPOSIT` so funds are automatically deployed upon arrival.
    """
    cfg = load_autobot_config()
    req_mode = str(cfg.get("mode", "LIVE")).upper()
    account_addr, _, cred_meta = get_wallet_credentials_meta()

    if req_mode == "LIVE":
        if not cred_meta["key_configured"]:
            return {
                "ok": False,
                "code": "MISSING_KEY",
                "message": (
                    "아직 운용 지갑 서명키(.env)가 등록되지 않았습니다.\n"
                    "폴더 내 setup_wallet_key.bat 파일을 더블클릭하여 지갑 키를 1회 등록하신 뒤 "
                    "다시 [▶️ 자동운용 재개 실행]을 눌러주세요."
                ),
                "payload": get_autobot_dashboard_payload(cached_creds=cred_meta),
            }
        if cred_meta.get("is_delegated_agent_key"):
            return {
                "ok": False,
                "code": "AGENT_KEY_NOT_ALLOWED",
                "message": (
                    "Hyperliquid 프로토콜 규약상 일반 주문용 API 위임키는 볼트 입출금(vaultTransfer) 서명이 불가합니다.\n"
                    "setup_wallet_key.bat을 실행해 운용 지갑 본체의 개인키를 등록해주세요."
                ),
                "payload": get_autobot_dashboard_payload(cached_creds=cred_meta),
            }

        onchain = fetch_onchain_account_state(account_addr)
        save_autobot_config({"enabled": True, "mode": "LIVE"})
        min_eq = float(cfg.get("min_deploy_equity_usd", 100.0))
        live_eq = float(onchain.get("total_equity_usd", 0.0))

        if live_eq >= min_eq:
            payload = run_autobot_cycle(force_rebalance=True, trigger_override="RESUME_AUTO_START")
            return {
                "ok": True,
                "code": "STARTED_AND_DEPLOYED",
                "message": f"🟢 자동운용이 시작되어 지갑 자산(${live_eq:,.2f})의 SGRA+ 포트폴리오 배분이 즉시 실행되었습니다!",
                "payload": payload,
            }
        else:
            payload = run_autobot_cycle(force_rebalance=False)
            return {
                "ok": True,
                "code": "ARMED_AWAITING_DEPOSIT",
                "message": (
                    f"🟢 자동운용 감시가 켜졌습니다! 현재 지갑 총자산(${live_eq:,.2f})이 최소 기준(${min_eq:,.0f}) 미만이어서 "
                    f"입금 대기 상태이며, Hyperliquid에 USDC를 입금하시면 자동으로 포트폴리오 매수가 시작됩니다."
                ),
                "payload": payload,
            }
    else:
        save_autobot_config({"enabled": True})
        payload = run_autobot_cycle(force_rebalance=True, trigger_override="RESUME_AUTO_START")
        return {
            "ok": True,
            "code": "STARTED_DRY_RUN",
            "message": "🧪 모의운용(DRY_RUN) 자동운용이 재개되었습니다.",
            "payload": payload,
        }


def pause_autobot() -> Dict[str, Any]:
    save_autobot_config({"enabled": False})
    payload = run_autobot_cycle(force_rebalance=False)
    return {
        "ok": True,
        "code": "PAUSED",
        "message": "⏸️ 자동운용이 일시정지되었습니다. (기존 보유 포지션은 그대로 유지됩니다)",
        "payload": payload,
    }


def get_autobot_dashboard_payload(
    cached_onchain: Optional[Dict[str, Any]] = None,
    cached_creds: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    cfg = load_autobot_config()
    state = load_autobot_state()
    if not state.get("latest_signal"):
        return run_autobot_cycle(force_rebalance=False)

    if cached_creds is None or cached_onchain is None:
        account_addr, _, cred_meta = get_wallet_credentials_meta()
        onchain = fetch_onchain_account_state(account_addr)
    else:
        cred_meta = cached_creds
        onchain = cached_onchain

    interval_days = int(cfg.get("rebalance_interval_days", 14))
    last_reb_str = state.get("last_rebalance_at")
    next_reb_str = "재개 실행 시 즉시 진입"
    days_remaining = 0.0
    if last_reb_str:
        try:
            dt_last = datetime.fromisoformat(last_reb_str)
            dt_next = dt_last + timedelta(days=interval_days)
            days_remaining = max(0.0, (dt_next - datetime.now()).total_seconds() / 86400.0)
            next_reb_str = dt_next.strftime("%Y-%m-%d %H:%M")
        except Exception:
            pass

    return {
        "config": cfg,
        "credentials": cred_meta,
        "onchain": onchain,
        "state": {
            "last_checked_at": state.get("last_checked_at"),
            "last_rebalance_at": last_reb_str,
            "next_rebalance_at": next_reb_str,
            "days_to_next_rebalance": round(days_remaining, 1),
            "last_signal_type": state.get("last_signal_type"),
            "last_trigger_reason": state.get("last_trigger_reason"),
            "effective_mode": state.get("effective_mode", cfg.get("mode", "LIVE")),
            "is_preview_capital": state.get("is_preview_capital", True),
            "mode_fallback_reason": state.get("mode_fallback_reason"),
            "using_virtual_book": state.get("using_virtual_book", False),
            "working_positions_usd": state.get("working_positions_usd", {}),
            "working_cash_usd": state.get("working_cash_usd", 0.0),
            "bear_emergency_cash_usd": round(float(state.get("bear_emergency_cash_usd", 0.0) or 0.0), 2),
            "virtual_positions": state.get("virtual_positions", {}),
            "virtual_cash_usd": state.get("virtual_cash_usd"),
            "pending_locked_withdrawals": state.get("pending_locked_withdrawals", {}),
        },
        "signal": state.get("latest_signal", {}),
        "planned_sells": state.get("planned_sells", []),
        "planned_buys": state.get("planned_buys", []),
        "scheduled_sells": state.get("scheduled_sells", []),
        "scheduled_buys": state.get("scheduled_buys", []),
        "skipped_band": state.get("skipped_band", []),
        "logs": load_exec_logs(limit=60),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hyperliquid $20,000 SGRA+ Auto Vault Bot")
    parser.add_argument("--force", action="store_true", help="즉시 리밸런싱 강제 실행")
    parser.add_argument("--dry-run", action="store_true", help="일회성 DRY_RUN 강제 설정")
    args = parser.parse_args()

    if args.dry_run:
        save_autobot_config({"mode": "DRY_RUN"})

    payload = run_autobot_cycle(force_rebalance=args.force)
    sig = payload.get("signal", {})
    st = payload.get("state", {})
    print("=" * 86)
    print(f"🤖 Hyperliquid SGRA+ v3.5 High-Alpha Shield (목표 MDD 8.9%) | Mode={st.get('effective_mode')} | Signal={st.get('last_signal_type')}")
    print(f"   Reason : {st.get('last_trigger_reason')}")
    print(f"   Regime : {sig.get('regime')} (14d={sig.get('mkt_14d_pct')}%, Breadth={sig.get('breadth_14d_pct')}%)")
    print(f"   Capital: ${sig.get('deploy_capital_usd', 0):,.2f} (Deployed {sig.get('deployed_weight_pct', 0):.1f}% / Cash {sig.get('cash_reserve_pct', 0):.1f}%)")
    print("-" * 86)
    for a in sig.get("allocations", []):
        print(
            f"  • [{a.get('sleeve', 'CORE'):<10}] {a['name'][:22]:<22} | {a['target_weight_pct']:>5.1f}% (${a['target_usd']:>8,.2f}) | "
            f"Skin {a['leader_ratio_pct']:>5.1f}% | BetaDn {a.get('beta_down', 0.0):>+5.2f} | MDD60 {a.get('mdd_60d_pct', 0.0):>4.1f}%"
        )
    print("=" * 86)
