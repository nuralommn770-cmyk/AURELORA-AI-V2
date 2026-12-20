"""Pure-Python offline visual generators (SVG cards, bar charts, geometric art, ASCII banners)."""

from __future__ import annotations

import html
import math
import os
from datetime import datetime, timezone
from typing import Dict, List, Tuple


class OfflineVisualGenerator:
    """Creates crisp SVG designs and terminal banners offline using Python stdlib only."""

    _THEMES: Dict[str, Tuple[str, str, str]] = {
        "night": ("#0f172a", "#38bdf8", "#f8fafc"),
        "sunset": ("#451a03", "#fb923c", "#fff7ed"),
        "forest": ("#052e16", "#4ade80", "#f0fdf4"),
        "royal": ("#1e1b4b", "#a78bfa", "#f5f3ff"),
    }

    def __init__(self, output_dir: str = "storage/generated") -> None:
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _stamp(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")[:18]

    def generate_svg_card(self, title: str, subtitle: str = "Generated offline by AURELORA AI", theme: str = "night") -> Dict[str, object]:
        bg, accent, fg = self._THEMES.get(theme.lower().strip(), self._THEMES["night"])
        t = html.escape(title.strip() or "AURELORA AI")
        s = html.escape(subtitle.strip() or "Intelligence with Purpose")
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450">\n'
            f'  <rect width="800" height="450" rx="24" fill="{bg}"/>\n'
            f'  <circle cx="710" cy="85" r="110" fill="{accent}" fill-opacity="0.18"/>\n'
            f'  <circle cx="95" cy="390" r="130" fill="{accent}" fill-opacity="0.12"/>\n'
            f'  <rect x="64" y="64" width="672" height="322" rx="18" fill="none" stroke="{accent}" stroke-width="2" stroke-opacity="0.5"/>\n'
            f'  <text x="400" y="210" text-anchor="middle" font-family="sans-serif" font-size="44" font-weight="bold" fill="{fg}">{t}</text>\n'
            f'  <line x1="250" y1="242" x2="550" y2="242" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>\n'
            f'  <text x="400" y="290" text-anchor="middle" font-family="sans-serif" font-size="22" fill="{fg}" fill-opacity="0.88">{s}</text>\n'
            f'  <text x="400" y="362" text-anchor="middle" font-family="sans-serif" font-size="14" fill="{accent}">AURELORA AI • Offline SVG Card</text>\n'
            f'</svg>\n'
        )
        path = os.path.join(self.output_dir, f"card_{self._stamp()}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        return {"ok": True, "type": "svg_card", "path": path, "theme": theme}

    def generate_svg_bar_chart(self, title: str, items: List[Tuple[str, float]]) -> Dict[str, object]:
        if not items:
            return {"ok": False, "error": "No data points provided. Example: /chart A:10, B:25, C:15"}
        w, h = 800, 460
        pad_l, pad_r, pad_t, pad_b = 70, 40, 80, 75
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b
        max_val = max(max(v for _, v in items), 1e-6)
        n = len(items)
        gap = 18
        bar_w = max(16, (plot_w - gap * (n + 1)) / n)

        bars = []
        for idx, (label, val) in enumerate(items):
            bh = (max(0.0, val) / max_val) * plot_h
            x = pad_l + gap + idx * (bar_w + gap)
            y = pad_t + (plot_h - bh)
            lbl = html.escape(label[:14])
            bars.append(
                f'  <rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="6" fill="#38bdf8"/>\n'
                f'  <text x="{x + bar_w / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#f8fafc">{val:g}</text>\n'
                f'  <text x="{x + bar_w / 2:.1f}" y="{pad_t + plot_h + 26}" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#cbd5e1">{lbl}</text>'
            )

        safe_title = html.escape(title.strip() or "Offline Bar Chart")
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'  <rect width="{w}" height="{h}" rx="18" fill="#0f172a"/>\n'
            f'  <text x="{w / 2:.0f}" y="44" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="#f8fafc">{safe_title}</text>\n'
            f'  <line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{w - pad_r}" y2="{pad_t + plot_h}" stroke="#475569" stroke-width="2"/>\n'
            + "\n".join(bars)
            + "\n</svg>\n"
        )
        path = os.path.join(self.output_dir, f"chart_{self._stamp()}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        return {"ok": True, "type": "svg_bar_chart", "path": path, "bars": n}

    def generate_svg_pattern(self, style: str = "spiral", size: int = 500) -> Dict[str, object]:
        style_key = style.lower().strip()
        cx = cy = size / 2
        elems: List[str] = []

        if style_key == "mandala":
            for i in range(18):
                ang = (2 * math.pi * i) / 18
                rx = cx + math.cos(ang) * (size * 0.24)
                ry = cy + math.sin(ang) * (size * 0.24)
                elems.append(f'  <circle cx="{rx:.1f}" cy="{ry:.1f}" r="{size * 0.14:.1f}" fill="none" stroke="#a78bfa" stroke-width="1.8" stroke-opacity="0.7"/>')
            elems.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size * 0.08:.1f}" fill="#38bdf8" fill-opacity="0.8"/>')
        elif style_key == "grid":
            step = 50
            for x in range(step, size, step):
                for y in range(step, size, step):
                    r = 6 + ((x + y) % 15)
                    elems.append(f'  <circle cx="{x}" cy="{y}" r="{r}" fill="#38bdf8" fill-opacity="0.65"/>')
        else:
            style_key = "spiral"
            pts = []
            for i in range(160):
                t = i * 0.25
                rad = i * (size * 0.0026)
                pts.append(f"{cx + math.cos(t) * rad:.1f},{cy + math.sin(t) * rad:.1f}")
            elems.append(f'  <polyline points="{" ".join(pts)}" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round"/>')

        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">\n'
            f'  <rect width="{size}" height="{size}" fill="#0f172a"/>\n'
            + "\n".join(elems)
            + "\n</svg>\n"
        )
        path = os.path.join(self.output_dir, f"pattern_{style_key}_{self._stamp()}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        return {"ok": True, "type": "svg_pattern", "style": style_key, "path": path}

    def generate_ascii_banner(self, text: str) -> str:
        clean = text.strip() or "AURELORA AI"
        inner = f"  ★  {clean}  ★  "
        border = "═" * len(inner)
        return f"╔{border}╗\n║{inner}║\n╚{border}╝"

    @staticmethod
    def parse_chart_spec(spec: str) -> Tuple[str, List[Tuple[str, float]]]:
        """Parses 'Title | A:10, B:20' or 'A:10, B:20' into (title, items)."""
        title = "Offline Chart"
        body = spec.strip()
        if "|" in body:
            t_part, body = body.split("|", 1)
            if t_part.strip():
                title = t_part.strip()
        items: List[Tuple[str, float]] = []
        for chunk in body.split(","):
            chunk = chunk.strip()
            if ":" in chunk:
                k, v = chunk.split(":", 1)
                try:
                    items.append((k.strip(), float(v.strip())))
                except ValueError:
                    continue
        return title, items
