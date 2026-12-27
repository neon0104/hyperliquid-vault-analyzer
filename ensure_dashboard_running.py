#!/usr/bin/env python3
"""
ensure_dashboard_running.py — 웹 대시보드(Port 5001) + Cloudflare 터널 무중단 감시 & 평생 고정 게이트웨이 동기화
=================================================================================================================
1) http://127.0.0.1:5001/manifest.json 헬스체크 → 미응답 시 web_dashboard.py 백그라운드 우선 기동
2) cloudflared.exe 실행 및 다중 재시도(3회, 회당 10초) 검증 → 일시적 지연으로 터널을 불필요하게 재시작(주소 변경)하지 않도록 보호
3) PC 재부팅 등으로 내부 터널 주소가 변경되더라도 AES-256-GCM 암호화 포인터(docs/gateway.json)를 GitHub Pages에 즉시 자동 갱신하여
   사용자 전용 평생 고정 외부 주소(https://neon0104.github.io/hyperliquid-vault-analyzer/autobot/#...)는 영구 불변 유지!
"""
import base64
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON_EXE = sys.executable
LOG_FILE = BASE_DIR / "vault_data" / "dashboard_server.log"
CF_LOG_FILE = BASE_DIR / "vault_data" / "cloudflared_tunnel.log"
STATUS_FILE = BASE_DIR / "vault_data" / "status.json"
LOCK_FILE = BASE_DIR / "vault_data" / "dashboard_keeper.lock"
GW_KEY_FILE = BASE_DIR / "vault_data" / "gateway_secret.key"
GW_JSON_FILE = BASE_DIR / "docs" / "gateway.json"
GH_PAGES_BASE = "https://neon0104.github.io/hyperliquid-vault-analyzer"
HEALTH_URL = "http://127.0.0.1:5001/manifest.json"
CREATION_FLAGS = 0x08000000 | 0x00000008  # CREATE_NO_WINDOW | DETACHED_PROCESS


def get_or_create_gateway_secret() -> str:
    GW_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if GW_KEY_FILE.exists():
        val = GW_KEY_FILE.read_text(encoding="utf-8").strip()
        if len(val) >= 12:
            return val
    # 16-char URL-safe random secret (never committed to git)
    raw = secrets.token_urlsafe(12).replace("-", "A").replace("_", "9")[:16]
    GW_KEY_FILE.write_text(raw, encoding="utf-8")
    return raw


def get_permanent_urls() -> dict[str, str]:
    sec = get_or_create_gateway_secret()
    return {
        "permanent_url": f"{GH_PAGES_BASE}/go/#{sec}",
        "permanent_live_url": f"{GH_PAGES_BASE}/live/#{sec}",
        "permanent_autobot_url": f"{GH_PAGES_BASE}/autobot/#{sec}",
    }


def encrypt_and_push_gateway(pub_url: str) -> bool:
    """AES-256-GCM으로 최신 터널 URL을 암호화해 docs/gateway.json에 기록하고 GitHub에 자동 반영."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        sec = get_or_create_gateway_secret()
        key_bytes = hashlib.sha256(sec.encode("utf-8")).digest()
        iv = os.urandom(12)
        now_iso = time.strftime("%Y-%m-%dT%H:%M:%S")
        plain = json.dumps({"url": pub_url, "ts": now_iso}, ensure_ascii=False).encode("utf-8")
        ct = AESGCM(key_bytes).encrypt(iv, plain, None)

        GW_JSON_FILE.parent.mkdir(parents=True, exist_ok=True)
        gw_payload = {
            "v": 1,
            "iv": base64.b64encode(iv).decode("ascii"),
            "ct": base64.b64encode(ct).decode("ascii"),
            "updated_at": now_iso,
        }
        GW_JSON_FILE.write_text(json.dumps(gw_payload, indent=2), encoding="utf-8")

        def _git(args: list[str], timeout: float = 20.0) -> subprocess.CompletedProcess:
            return subprocess.run(
                ["git"] + args,
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                timeout=timeout,
                creationflags=0x08000000,
                check=False,
            )

        _git(["add", "docs/gateway.json", "docs/go/index.html", "docs/autobot/index.html", "docs/live/index.html"])
        diff_chk = _git(["diff", "--cached", "--quiet"])
        if diff_chk.returncode != 0:
            _git(["commit", "-m", f"Sync encrypted gateway pointer [{now_iso}]"])
        _git(["pull", "origin", "main", "--no-rebase", "--autostash"], timeout=25.0)
        push_res = _git(["push", "origin", "main", "HEAD:master"], timeout=25.0)
        return push_res.returncode == 0
    except Exception:
        return False


def is_dashboard_healthy(timeout: float = 3.5) -> bool:
    for _ in range(2):
        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=timeout) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.6)
    return False


def find_cloudflared() -> str | None:
    local_bin = BASE_DIR / "cloudflared.exe"
    if local_bin.exists():
        return str(local_bin)
    w = shutil.which("cloudflared")
    if w:
        return w
    cand = (
        Path(os.environ.get("LOCALAPPDATA", ""))
        / r"Microsoft\WinGet\Packages\Cloudflare.cloudflared_Microsoft.Winget.Source_8wekyb3d8bbwe\cloudflared.exe"
    )
    if cand.exists():
        return str(cand)
    return None


def is_cloudflared_running() -> bool:
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq cloudflared.exe"],
            text=True,
            errors="replace",
            creationflags=0x08000000,
        )
        return "cloudflared.exe" in out.lower()
    except Exception:
        return False


def _notify_telegram_permanent_once(perm_urls: dict[str, str]) -> None:
    cfg_file = BASE_DIR / "telegram_config.json"
    if not cfg_file.exists():
        return
    try:
        import urllib.parse

        cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        if not cfg.get("enabled", True):
            return
        token = cfg.get("bot_token", "")
        chat_id = cfg.get("chat_id", "")
        if not (token and chat_id):
            return
        msg = (
            "🔒 [평생 고정 외부 접속 주소 활성화 완료]\n\n"
            f"🤖 자동운용 관제센터:\n{perm_urls['permanent_autobot_url']}\n\n"
            f"📱 내 실제 포트폴리오:\n{perm_urls['permanent_live_url']}\n\n"
            f"🌐 전체 메인 대시보드:\n{perm_urls['permanent_url']}\n\n"
            "• 이제 PC가 재부팅되어 내부 터널이 바뀌어도 위 주소는 평생 바뀌지 않고 자동 연결됩니다."
        )
        payload = urllib.parse.urlencode({"chat_id": chat_id, "text": msg}).encode("utf-8")
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=payload)
        urllib.request.urlopen(req, timeout=6).read()
    except Exception:
        pass


def sync_tunnel_url_from_log() -> str | None:
    if not CF_LOG_FILE.exists():
        return None
    try:
        txt = CF_LOG_FILE.read_text(encoding="utf-8", errors="replace")
        matches = re.findall(r"https://[a-zA-Z0-9\-]+\.trycloudflare\.com", txt)
        if not matches:
            return None
        pub_url = matches[-1]
        perm_urls = get_permanent_urls()

        st = {}
        if STATUS_FILE.exists():
            try:
                st = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
            except Exception:
                st = {}

        url_changed = st.get("public_url") != pub_url
        need_gw_sync = (st.get("gateway_synced_url") != pub_url) or (not GW_JSON_FILE.exists())
        notified_perm = bool(st.get("permanent_url_notified", False))

        st["public_url"] = pub_url
        st["public_mobile_url"] = pub_url + "/live"
        st.update(perm_urls)

        if need_gw_sync:
            if encrypt_and_push_gateway(pub_url):
                st["gateway_synced_url"] = pub_url
                st["gateway_synced_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                if not notified_perm:
                    _notify_telegram_permanent_once(perm_urls)
                    st["permanent_url_notified"] = True

        if url_changed or need_gw_sync:
            st["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            STATUS_FILE.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")

        return pub_url
    except Exception:
        return None


def is_public_tunnel_healthy(retries: int = 3) -> bool:
    """
    일시적 네트워크 지연(Cloudflare 엣지 또는 대시보드 스냅샷 연산) 때문에 멀쩡한 터널 프로세스를
    죽여서 주소가 바뀌는 현상을 원천 방지하기 위해 최대 3회(회당 10초) 여유 있게 재검증합니다.
    """
    if not CF_LOG_FILE.exists():
        return False
    try:
        txt = CF_LOG_FILE.read_text(encoding="utf-8", errors="replace")
        if "protocol=quic" in txt:
            return False
        matches = re.findall(r"https://[a-zA-Z0-9\-]+\.trycloudflare\.com", txt)
        if not matches:
            return False
        target = matches[-1] + "/manifest.json"
        for attempt in range(max(1, retries)):
            try:
                req = urllib.request.Request(target, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10.0) as resp:
                    if resp.status == 200:
                        return True
            except Exception:
                if attempt + 1 < retries:
                    time.sleep(2.5)
        return False
    except Exception:
        return False


def main() -> None:
    open_browser = "--open-browser" in sys.argv
    dash_ok = is_dashboard_healthy()
    cf_exe = find_cloudflared()
    # 로컬 대시보드가 살아 있을 때만 외부 터널 응답을 검사 (대시보드 재시작 중 터널 오살 방지!)
    cf_ok = (is_cloudflared_running() and (is_public_tunnel_healthy(retries=3) if dash_ok else True)) if cf_exe else True

    if dash_ok and cf_ok:
        sync_tunnel_url_from_log()
        if open_browser:
            webbrowser.open("http://localhost:5001")
        return

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    fh = open(LOCK_FILE, "a+b")
    try:
        import msvcrt

        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except Exception:
        fh.close()
        return

    try:
        # Step 1: 반드시 로컬 웹서버(Port 5001)부터 먼저 살려 놓는다.
        if not is_dashboard_healthy():
            if LOG_FILE.exists() and LOG_FILE.stat().st_size > 5 * 1024 * 1024:
                bak = LOG_FILE.with_suffix(".log.bak")
                try:
                    if bak.exists():
                        bak.unlink()
                    LOG_FILE.rename(bak)
                except Exception:
                    pass

            env = os.environ.copy()
            env["PYTHONUTF8"] = "1"
            env["PYTHONIOENCODING"] = "utf-8"

            log_fp = open(LOG_FILE, "a", encoding="utf-8", errors="replace")
            log_fp.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting detached web_dashboard.py...\n")
            log_fp.flush()

            subprocess.Popen(
                [PYTHON_EXE, "-X", "utf8", str(BASE_DIR / "web_dashboard.py")],
                cwd=str(BASE_DIR),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log_fp,
                stderr=log_fp,
                creationflags=CREATION_FLAGS,
                close_fds=True,
            )

            for _ in range(20):
                time.sleep(0.5)
                if is_dashboard_healthy(timeout=1.5):
                    break

        # Step 2: 로컬 서버가 정상 기동된 상태에서 외부 터널이 실제로 죽었을 때만 재기동한다.
        if cf_exe and not (is_cloudflared_running() and is_public_tunnel_healthy(retries=3)):
            if is_cloudflared_running():
                subprocess.run(
                    ["taskkill", "/F", "/IM", "cloudflared.exe"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=0x08000000,
                    check=False,
                )
                time.sleep(0.8)
            cf_fp = open(CF_LOG_FILE, "w", encoding="utf-8", errors="replace")
            subprocess.Popen(
                [cf_exe, "tunnel", "--protocol", "http2", "--no-autoupdate", "--url", "http://127.0.0.1:5001"],
                cwd=str(BASE_DIR),
                stdin=subprocess.DEVNULL,
                stdout=cf_fp,
                stderr=cf_fp,
                creationflags=CREATION_FLAGS,
                close_fds=True,
            )
            for _ in range(24):
                time.sleep(0.5)
                if CF_LOG_FILE.exists():
                    t_txt = CF_LOG_FILE.read_text(encoding="utf-8", errors="replace")
                    if re.search(r"https://[a-zA-Z0-9\-]+\.trycloudflare\.com", t_txt):
                        break
            sync_tunnel_url_from_log()
        else:
            sync_tunnel_url_from_log()

        if open_browser and is_dashboard_healthy():
            webbrowser.open("http://localhost:5001")
    finally:
        try:
            import msvcrt

            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        except Exception:
            pass
        fh.close()


if __name__ == "__main__":
    main()
