"""
LLM Quota / Connectivity Checker
Run:  python check_llm_quota.py
"""
import os
import sys
import time
from pathlib import Path
from datetime import datetime

# ── Load .env ──────────────────────────────────────────────────────────────────
from dotenv import load_dotenv

for env_path in [Path(".env"), Path("multi_agent_system/.env")]:
    if env_path.exists():
        load_dotenv(env_path)
        break

# ── Helpers ────────────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def ok(msg):   print(f"  {GREEN}[OK]{RESET}  {msg}")
def fail(msg): print(f"  {RED}[FAIL]{RESET} {msg}")
def warn(msg): print(f"  {YELLOW}[WARN]{RESET} {msg}")
def info(msg): print(f"  {CYAN}[INFO]{RESET} {msg}")

SEP = "=" * 60

# ── Main check ─────────────────────────────────────────────────────────────────
def run_checks():
    print(f"\n{BOLD}{SEP}{RESET}")
    print(f"{BOLD}  LLM Quota & Connectivity Check — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}")
    print(f"{BOLD}{SEP}{RESET}\n")

    # 1. API key present
    api_key = os.getenv("OPENAI_API_KEY", "")
    print(f"{BOLD}1. API Key{RESET}")
    if not api_key:
        fail("OPENAI_API_KEY not found in environment / .env file")
        print(f"\n{RED}Cannot continue without an API key. Exiting.{RESET}\n")
        sys.exit(1)
    masked = api_key[:12] + "..." + api_key[-6:]
    ok(f"Key found: {masked}")
    print()

    # 2. Import openai
    print(f"{BOLD}2. OpenAI Package{RESET}")
    try:
        import openai
        ok(f"openai package version: {openai.__version__}")
    except ImportError:
        fail("openai package not installed. Run: pip install openai")
        sys.exit(1)
    print()

    # 3. Client creation
    print(f"{BOLD}3. Client Initialization{RESET}")
    try:
        client = openai.OpenAI(api_key=api_key)
        ok("OpenAI client created")
    except Exception as e:
        fail(f"Client creation failed: {e}")
        sys.exit(1)
    print()

    # 4. Minimal test call (cheapest possible)
    print(f"{BOLD}4. Test API Call (gpt-4o-mini, 1 token){RESET}")
    t0 = time.time()
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Reply with the single word: OK"}],
            max_tokens=5,
            temperature=0,
        )
        elapsed = round((time.time() - t0) * 1000)
        reply = response.choices[0].message.content.strip()
        used   = response.usage
        ok(f"Response received in {elapsed} ms")
        ok(f"Model reply: '{reply}'")
        info(f"Tokens used — prompt: {used.prompt_tokens}, completion: {used.completion_tokens}, total: {used.total_tokens}")

    except openai.AuthenticationError as e:
        fail(f"Authentication failed — invalid or expired API key")
        _print_error_detail(e)
        _print_fix("Check your OPENAI_API_KEY in multi_agent_system/.env")
        _conclude("QUOTA_OR_AUTH", False)
        return

    except openai.RateLimitError as e:
        msg = str(e).lower()
        if "insufficient_quota" in msg or "exceeded your current quota" in msg:
            fail("QUOTA EXHAUSTED — your OpenAI account has run out of credits")
            _print_error_detail(e)
            _print_fix(
                "1. Go to https://platform.openai.com/account/billing\n"
                "     2. Add credits or upgrade your plan\n"
                "     3. Re-run this script to confirm"
            )
            _conclude("QUOTA_EXHAUSTED", False)
        else:
            warn("Rate limit hit — too many requests per minute (not quota)")
            _print_error_detail(e)
            _print_fix("Wait 60 seconds and try again, or reduce concurrent requests")
            _conclude("RATE_LIMITED", False)
        return

    except openai.APIConnectionError as e:
        fail("Network connection failed — cannot reach OpenAI servers")
        _print_error_detail(e)
        _print_fix("Check your internet connection and firewall / proxy settings")
        _conclude("NETWORK_ERROR", False)
        return

    except openai.APIStatusError as e:
        fail(f"OpenAI API returned HTTP {e.status_code}")
        _print_error_detail(e)
        _conclude("API_ERROR", False)
        return

    except Exception as e:
        fail(f"Unexpected error: {type(e).__name__}: {e}")
        _conclude("UNKNOWN_ERROR", False)
        return

    print()

    # 5. Model availability check
    print(f"{BOLD}5. Model List{RESET}")
    try:
        models = client.models.list()
        names  = [m.id for m in models.data]
        for target in ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]:
            if target in names:
                ok(f"{target} — available")
            else:
                warn(f"{target} — NOT found in your account")
    except Exception as e:
        warn(f"Could not list models: {e}")
    print()

    _conclude("ALL_OK", True)


def _print_error_detail(e):
    detail = str(e)[:300]
    print(f"         {YELLOW}Detail: {detail}{RESET}")


def _print_fix(tip: str):
    lines = tip.split("\n")
    print(f"\n  {BOLD}How to fix:{RESET}")
    for line in lines:
        print(f"     {line}")


def _conclude(status: str, success: bool):
    print(f"\n{BOLD}{SEP}{RESET}")
    if success:
        print(f"{BOLD}{GREEN}  RESULT: LLM is WORKING — no quota issues detected{RESET}")
    else:
        labels = {
            "QUOTA_EXHAUSTED": f"{RED}  RESULT: QUOTA LIMIT HIT — add credits to your OpenAI account{RESET}",
            "RATE_LIMITED":    f"{YELLOW}  RESULT: RATE LIMITED — slow down requests{RESET}",
            "QUOTA_OR_AUTH":   f"{RED}  RESULT: AUTH ERROR — invalid API key{RESET}",
            "NETWORK_ERROR":   f"{RED}  RESULT: NETWORK ERROR — no internet / firewall{RESET}",
            "API_ERROR":       f"{RED}  RESULT: API ERROR — check OpenAI status page{RESET}",
            "UNKNOWN_ERROR":   f"{RED}  RESULT: UNKNOWN ERROR — see detail above{RESET}",
        }
        print(BOLD + labels.get(status, f"{RED}  RESULT: FAILED ({status}){RESET}") + RESET)
    print(f"{BOLD}{SEP}{RESET}\n")


if __name__ == "__main__":
    run_checks()
