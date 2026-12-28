"""
Bonus B1: Weekday 8 PM NAV Auto-Fetch Scheduler
Bluestock Fintech - Mutual Fund Analytics Capstone

Supports:
- --run-now : Immediately runs live_nav_fetch.py + etl_pipeline.py with logging
- --print-cron : Prints Linux crontab and Windows schtasks commands for 8:00 PM Mon-Fri
"""

from pathlib import Path
import argparse
import datetime
import subprocess
import sys


BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
LOG_PATH = BASE_DIR / "reports" / "scheduled_etl.log"


def run_job() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [f"[{ts}] Starting scheduled weekday NAV fetch + ETL..."]

    for script in ("live_nav_fetch.py", "etl_pipeline.py"):
        res = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / script)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
        )
        lines.append(f"[{script}] exit_code={res.returncode}")
        if res.returncode != 0:
            lines.append(res.stderr[-800:])
            LOG_PATH.write_text("\n".join(lines), encoding="utf-8")
            raise RuntimeError(f"Scheduled job failed at {script}")

    lines.append(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Completed successfully.")
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def print_schedules() -> None:
    py_exe = sys.executable
    script_path = Path(__file__).resolve()
    print("=== Linux / macOS Crontab (Weekdays at 8:00 PM) ===")
    print(f'0 20 * * 1-5 cd "{BASE_DIR}" && "{py_exe}" "{script_path}" --run-now >> "{LOG_PATH}" 2>&1')
    print("\n=== Windows Task Scheduler (Weekdays at 8:00 PM) ===")
    print(
        f'schtasks /Create /TN "BluestockMF_DailyNAV_ETL" /SC WEEKLY /D MON,TUE,WED,THU,FRI '
        f'/ST 20:00 /TR "\\"{py_exe}\\" \\"{script_path}\\" --run-now" /F'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Weekday 8 PM NAV ETL scheduler.")
    parser.add_argument("--run-now", action="store_true", help="Execute live NAV fetch + ETL now.")
    parser.add_argument("--print-cron", action="store_true", help="Print cron / schtasks commands.")
    args = parser.parse_args()

    if args.run_now:
        run_job()
    else:
        print_schedules()


if __name__ == "__main__":
    main()
