"""Small CLI helper for installing / opening PulseDeck over USB."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pc"))

from core.adb_bridge import ACTIVITY, AdbBridge, parse_devices  # noqa: E402


def find_apk() -> Path | None:
    candidates = [
        ROOT / "PulseDeck.apk",
        ROOT / "app" / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk",
    ]
    for path in candidates:
        if path.is_file() and path.stat().st_size > 10_000:
            return path
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "open", "devices"], nargs="?", default="install")
    args = parser.parse_args()

    bridge = AdbBridge(ROOT, 18765, log=print, open_app=False)
    if not bridge.adb:
        print("[错误] 找不到 adb.exe。请确认 pc\\adb\\adb.exe 存在。")
        return 1
    bridge._ensure_server()
    code, out, err = bridge._run(["devices", "-l"])
    if code != 0:
        print(f"[错误] adb 无法运行：{(err or out).strip()}")
        return 1
    devices = parse_devices(out)
    print("检测到的设备：")
    if not devices:
        print("  （没有设备）")
    for device in devices:
        print(f"  {device['serial']}  {device['state']}  {device['model']}")
    authorized = [d for d in devices if d["state"] == "device"]
    if not authorized:
        print("")
        print("没有可用的手机。请检查：")
        print("  1. 数据线是否支持数据传输（不是纯充电线）")
        print("  2. 手机是否开启“开发者选项 → USB 调试”")
        print("  3. 手机屏幕上的“允许 USB 调试”是否点了“始终允许”")
        print("  4. 手机 USB 用途是否选了“传输文件 / MTP”")
        return 2
    serial = authorized[0]["serial"]

    if args.action == "devices":
        return 0

    if args.action == "open":
        for device in authorized:
            serial = device["serial"]
            bridge._run(["-s", serial, "reverse", "tcp:18765", "tcp:18765"])
            bridge._run(["-s", serial, "shell", "am", "start", "-n", ACTIVITY])
            print(f"已尝试打开 {device['model'] or serial} 上的 PulseDeck。")
        print("电脑端 start.bat 必须保持运行。")
        return 0

    apk = find_apk()
    if not apk:
        print("[错误] 找不到 PulseDeck.apk，请先构建 APK。")
        return 3
    failed: list[dict[str, str]] = []
    for device in authorized:
        serial = device["serial"]
        label = device["model"] or serial
        print(f"正在安装到 {label}（{serial}）…")
        code, out, err = bridge._run(["-s", serial, "install", "-r", str(apk)], timeout=240)
        text = (out + err).strip()
        print(text[-1200:])
        if code != 0 or "Success" not in text:
            failed.append(device)
            print(f"[失败] {label} 安装未成功。")
            print("  - 小米/红米：开发者选项里开启“USB 安装”")
            print("  - 华为/荣耀：关闭“仅充电时允许 ADB 调试”限制，或开启“允许安装未知应用”")
            continue
        bridge._run(["-s", serial, "reverse", "tcp:18765", "tcp:18765"])
        bridge._run(["-s", serial, "shell", "am", "start", "-n", ACTIVITY])
        print(f"[完成] {label} 已安装并打开。")

    print("")
    if failed:
        print(f"有 {len(failed)} 台设备安装失败，请按上面的提示处理后重试。")
        return 4
    print("全部设备安装完成。请保持 start.bat 运行；如果 App 显示未连接，稍等几秒会自动重试。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
