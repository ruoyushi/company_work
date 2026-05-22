#!/usr/bin/env python3
"""Check DingTalk clock-out attendance and send a ServerChan WeChat reminder."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, time, timezone, timedelta
from pathlib import Path


API_TEMPLATE = "https://sctapi.ftqq.com/{sendkey}.send"
SECRET_FILE = Path.home() / ".codex" / "secrets" / "serverchan_sendkey.txt"
SHANGHAI = timezone(timedelta(hours=8), "Asia/Shanghai")


def load_sendkey() -> str:
    if os.environ.get("SCT_SENDKEY"):
        return os.environ["SCT_SENDKEY"].strip()
    if SECRET_FILE.exists():
        return SECRET_FILE.read_text(encoding="utf-8-sig").strip()
    return ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default=datetime.now(SHANGHAI).strftime("%Y-%m-%d"))
    parser.add_argument("--cutoff", default="18:00", help="Valid clock-out cutoff, HH:MM.")
    parser.add_argument("--dws-bin", default=os.environ.get("DWS_BIN", "dws"))
    parser.add_argument("--user-id", default="", help="Optional fixed DingTalk userId.")
    parser.add_argument("--sendkey", default=load_sendkey())
    parser.add_argument("--dry-run", action="store_true", help="Check only; do not send.")
    parser.add_argument("--send-test", action="store_true", help="Send a test WeChat push.")
    parser.add_argument("--timeout", type=int, default=20)
    return parser.parse_args()


def run_json(cmd: list[str], timeout: int) -> dict:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Command returned non-JSON output: {result.stdout[:500]}") from exc


def get_self(dws_bin: str, timeout: int) -> tuple[str, dict]:
    data = run_json([dws_bin, "contact", "user", "get-self", "--format", "json"], timeout)
    item = (data.get("result") or [{}])[0]
    profile = item.get("orgEmployeeModel") or item
    user_id = profile.get("userId") or profile.get("userid")
    if not user_id:
        raise RuntimeError("Could not find userId from dws contact user get-self output.")
    return user_id, profile


def get_attendance(dws_bin: str, user_id: str, date_str: str, timeout: int) -> dict:
    return run_json(
        [
            dws_bin,
            "attendance",
            "record",
            "get",
            "--user",
            user_id,
            "--date",
            date_str,
            "--format",
            "json",
        ],
        timeout,
    )


def millis_to_local(value: int | float | str) -> datetime:
    return datetime.fromtimestamp(int(value) / 1000, SHANGHAI)


def parse_cutoff(date_str: str, cutoff: str) -> datetime:
    hour, minute = [int(part) for part in cutoff.split(":", 1)]
    return datetime.combine(datetime.strptime(date_str, "%Y-%m-%d").date(), time(hour, minute), SHANGHAI)


def find_valid_clock_out(attendance: dict, cutoff_dt: datetime) -> tuple[bool, list[dict]]:
    result = attendance.get("result") or attendance
    records = result.get("recordList") or []
    clock_out_records: list[dict] = []

    for record in records:
        label = str(record.get("checkTypeDesc") or record.get("checkType") or "").lower()
        is_clock_out = any(token in label for token in ["下班", "offduty", "退勤", "clockout", "clock-out"])
        if not is_clock_out or record.get("invalid") is True:
            continue
        check_time = record.get("userCheckTime")
        if not check_time:
            continue
        local_time = millis_to_local(check_time)
        clock_out_records.append({**record, "_localTime": local_time.isoformat()})
        if local_time >= cutoff_dt:
            return True, clock_out_records

    return False, clock_out_records


def send_with_python(sendkey: str, payload: dict[str, str], timeout: int) -> dict:
    data = urllib.parse.urlencode(payload).encode("utf-8")
    request = urllib.request.Request(API_TEMPLATE.format(sendkey=sendkey), data=data, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8", errors="replace")
    return json.loads(body)


def send_with_curl(sendkey: str, payload: dict[str, str], timeout: int) -> dict:
    if not shutil.which("curl"):
        return {"code": -1, "message": "curl is not available"}
    cmd = ["curl", "-fsS", "--max-time", str(timeout), "-X", "POST"]
    for key, value in payload.items():
        cmd.extend(["--data-urlencode", f"{key}={value}"])
    cmd.append(API_TEMPLATE.format(sendkey=sendkey))
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
    if result.returncode != 0:
        return {"code": -1, "message": result.stderr.strip() or "curl request failed"}
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"code": -1, "message": "Non-JSON response", "raw": result.stdout}


def send_wechat(sendkey: str, title: str, short: str, message: str, timeout: int) -> dict:
    payload = {"title": title, "short": short, "desp": message}
    try:
        return send_with_python(sendkey, payload, timeout)
    except (urllib.error.URLError, json.JSONDecodeError):
        return send_with_curl(sendkey, payload, timeout)


def main() -> int:
    args = parse_args()

    if args.send_test:
        if not args.sendkey:
            print(json.dumps({"ok": False, "error": "missing_serverchan_sendkey"}, ensure_ascii=False))
            return 2
        result = send_wechat(
            args.sendkey,
            "钉钉打卡提醒测试",
            "微信提醒配置成功",
            "这是一条测试消息：钉钉考勤微信提醒脚本可以发送 Server 酱微信提醒。",
            args.timeout,
        )
        print(json.dumps({"ok": result.get("code") == 0, "serverchan": result}, ensure_ascii=False, indent=2))
        return 0 if result.get("code") == 0 else 1

    dws_bin = args.dws_bin
    if not shutil.which(dws_bin) and not Path(dws_bin).exists():
        print(json.dumps({"ok": False, "error": "dws_not_found", "dws_bin": dws_bin}, ensure_ascii=False))
        return 2

    try:
        user_id = args.user_id
        profile = {}
        if not user_id:
            user_id, profile = get_self(dws_bin, args.timeout)
        attendance = get_attendance(dws_bin, user_id, args.date, args.timeout)
        cutoff_dt = parse_cutoff(args.date, args.cutoff)
        is_valid, clock_out_records = find_valid_clock_out(attendance, cutoff_dt)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    output = {
        "ok": True,
        "userId": user_id,
        "name": profile.get("orgUserName") or profile.get("name") or "",
        "date": args.date,
        "cutoff": args.cutoff,
        "valid_clock_out": is_valid,
        "clock_out_records": clock_out_records,
    }

    if is_valid:
        output["status"] = "valid_clock_out_found"
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0

    output["status"] = "missing_or_early_clock_out"
    if args.dry_run:
        output["dry_run"] = True
        output["would_send"] = True
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0

    if not args.sendkey:
        output["sent"] = False
        output["error"] = "missing_serverchan_sendkey"
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 2

    result = send_wechat(
        args.sendkey,
        "钉钉打卡提醒",
        "记得打下班卡",
        f"{args.date} 还没完成 {args.cutoff} 之后的有效下班打卡，记得去钉钉打卡。",
        args.timeout,
    )
    output["sent"] = result.get("code") == 0
    output["serverchan"] = result
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if output["sent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
