#!/usr/bin/env python3
"""Registers the FM Tactics Lab MCP server in Claude Desktop's config file.
Claude Desktop ayar dosyasina FM Tactics Lab MCP sunucusunu ekler.

Usage / Kullanim (repo kokunden, from the repo root):
    python3 scripts/install_claude_config.py
    python3 scripts/install_claude_config.py --data-dir ~/fm-data
    python3 scripts/install_claude_config.py --config /custom/path/claude_desktop_config.json

Safe to run repeatedly: existing servers are kept, a backup is written first, and an
invalid JSON file is never overwritten.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MCP_DIR = REPO / "mcp"


def default_config_path() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/Claude/claude_desktop_config.json"
    if sys.platform.startswith("win"):
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData/Roaming"
        return base / "Claude/claude_desktop_config.json"
    return Path.home() / ".config/Claude/claude_desktop_config.json"


def venv_python() -> Path:
    if sys.platform.startswith("win"):
        return MCP_DIR / ".venv/Scripts/python.exe"
    return MCP_DIR / ".venv/bin/python"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=default_config_path(), help="claude_desktop_config.json path")
    ap.add_argument("--data-dir", type=Path, default=REPO / "data", help="where the SQLite database is stored")
    args = ap.parse_args()

    py = venv_python()
    if not py.exists():
        print(f"ERROR / HATA: {py} not found / bulunamadi.")
        print("Create the virtual environment first / Once sanal ortami kur:")
        print("  cd mcp && python3 -m venv .venv && .venv/bin/pip install -e .   (Windows: .venv\\Scripts\\pip)")
        return 1

    cfg = args.config.expanduser()
    cfg.parent.mkdir(parents=True, exist_ok=True)
    data: dict = {}
    if cfg.exists() and cfg.read_text(encoding="utf-8").strip():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"ERROR / HATA: {cfg} is not valid JSON / gecerli JSON degil ({e}). File left untouched / dosyaya dokunulmadi.")
            return 1
        shutil.copy(cfg, cfg.with_name(cfg.stem + ".backup.json"))

    data.setdefault("mcpServers", {})["fm-tactics-lab"] = {
        "command": str(py),
        "args": ["-m", "fm_tactics_mcp.server"],
        "env": {"FM_TACTICS_HOME": str(args.data_dir.expanduser().resolve())},
    }
    cfg.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK: {cfg}")
    print("Servers / Sunucular:", ", ".join(data["mcpServers"]))
    print("Now fully quit and reopen Claude Desktop / Simdi Claude Desktop'i tamamen kapatip yeniden ac.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
