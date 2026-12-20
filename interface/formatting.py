"""Terminal formatting helpers for Termux ARM64."""

from __future__ import annotations


def banner(name: str, version: str, motto: str) -> str:
    line = "=" * 54
    return (
        f"\n{line}\n"
        f"  {name} v{version} (Offline Modular Engine)\n"
        f"  {motto}\n"
        f"{line}\n"
        f"  Commands: /help  /status  /memory  /remember <text>\n"
        f"            /forget <id>  /train  /nn-demo  /translate\n"
        f"            /errors  /exit\n"
        f"{line}\n"
    )
