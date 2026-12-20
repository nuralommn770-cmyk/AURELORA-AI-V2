"""Interactive Termux command-line interface for AURELORA AI."""

from __future__ import annotations

from core.controller import AureloraController
from interface.formatting import banner


def run_terminal(controller: AureloraController) -> None:
    cfg = controller.settings.data
    print(
        banner(
            name=cfg.get("name", "AURELORA AI"),
            version=cfg.get("version", "1.0.0"),
            motto=cfg.get("identity", {}).get("motto", "Intelligence with Purpose."),
        )
    )
    print(f"AURELORA> {controller.chat.greeting(cfg.get('languages', {}).get('default', 'bn'))}\n")

    while True:
        try:
            user_input = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAURELORA> " + controller.chat.farewell("en"))
            break

        if not user_input:
            continue

        result = controller.process_input(user_input)
        print(f"AURELORA [{result['epistemic_status']} | {result['language']} | {result['intent']}]> {result['response']}\n")
        if result.get("should_exit"):
            break
