#!/usr/bin/env python3
"""Generate HyperFrames captions.html in either `clean` cinema mode or `showcase` prompt mode.

Usage:
    python3 build_captions.py --timing tools/timing.json --style papercut --mode clean --out compositions/captions.html

tools/timing.json schema:
{
  "duration": 140.2,
  "roles": {"旁白": "#fffaf0", "老皇帝": "#fde74c"},
  "screens": [
    {"id": "c0", "t0": 0.2, "t1": 4.5, "role": "旁白", "direction": "温和舒缓", "text": "在遥远的东方……"}
  ],
  "cues": [
    {"id": "q0", "t0": 11.5, "t1": 14.0, "type": "音效", "text": "清透的银铃随风轻响"}
  ]
}
"""

import argparse
import html
import json
import pathlib

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
STYLES = json.loads((SKILL_DIR / "assets" / "styles.json").read_text(encoding="utf-8"))


def build_html(data: dict, style_key: str, mode: str) -> str:
    pal = STYLES["presets"][style_key]["captions"]
    roles = data.get("roles", {})
    hide_extra = "display: none !important;" if mode == "clean" else ""
    bottom_px = 68 if mode == "clean" else 108

    cap_nodes = []
    for s in data.get("screens", []):
        color = roles.get(s.get("role", ""), pal["ink"])
        role_html = html.escape(s.get("role", ""))
        dir_html = html.escape(s.get("direction", ""))
        text_html = html.escape(s["text"])
        label = (
            f'<div class="caplabel"><span class="rolechip" style="background:{color}">{role_html}</span>'
            f'<span class="dir">{dir_html}</span></div>'
            if role_html
            else ""
        )
        cap_nodes.append(
            f'<div class="capgroup" id="{s["id"]}"><div class="capin" id="{s["id"]}-in" style="opacity:0">'
            f'{label}<div class="capline" style="color:{color}"><span>{text_html}</span></div></div></div>'
        )

    cue_nodes = []
    for c in data.get("cues", []):
        cue_nodes.append(
            f'<div class="cue" id="{c["id"]}"><div class="cuein" id="{c["id"]}-in" style="opacity:0">'
            f'<div class="cuehead">● {html.escape(c.get("type", "音效"))}</div>'
            f'<div class="cuetext">{html.escape(c["text"])}</div></div></div>'
        )

    payload = json.dumps(data, ensure_ascii=False)
    return f"""<template>
  <style>
    @font-face {{ font-family: "ADSerif"; src: local("{pal['serif']} Bold"), local("{pal['serif']}"); font-weight: 700; }}
    @font-face {{ font-family: "ADSans"; src: local("Hiragino Sans GB"), local("HiraginoSansGB-W3"), local("STHeiti"); }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capgroup {{ position: absolute; left: 0; right: 0; bottom: {bottom_px}px; text-align: center; }}
    .capin {{ display: flex; flex-direction: column; align-items: center; gap: 10px; }}
    .caplabel, .cue {{ {hide_extra} }}
    .caplabel {{ font-family: "ADSans", sans-serif; font-size: 26px; color: #ece4cf; background: rgba(13,11,9,.6); padding: 3px 14px 3px 6px; border-radius: 4px; }}
    .rolechip {{ display: inline-block; font-weight: 600; color: #14110d; padding: 0 10px; margin-right: 10px; border-radius: 3px; }}
    .capline {{ max-width: 1520px; font-family: "ADSerif", serif; font-weight: 700; font-size: 50px; line-height: 70px; text-shadow: 0 2px 10px rgba(0,0,0,.85); }}
    .capline span {{ background: {pal['plate']}; padding: 6px 28px 8px; border-radius: 6px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
    .cue {{ position: absolute; left: 120px; top: 96px; width: 640px; }}
    .cuein {{ background: rgba(14,16,26,.7); border-left: 3px solid #fde74c; padding: 10px 16px; border-radius: 4px; }}
    .cuehead {{ font-family: "ADSans", sans-serif; font-size: 22px; color: #fde74c; letter-spacing: 2px; }}
    .cuetext {{ margin-top: 4px; font-family: "ADSans", sans-serif; font-size: 25px; line-height: 35px; color: #fffaf0; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
    {"".join(cap_nodes)}
    {"".join(cue_nodes)}
  </div>
  <script>
    (function () {{
      const D = {payload};
      const tl = gsap.timeline({{ paused: true }});
      (D.screens || []).forEach((s) => {{
        const el = "#" + s.id + "-in";
        tl.fromTo(el, {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power3.out" }}, s.t0);
        tl.to(el, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, Math.max(s.t0 + 0.2, s.t1 - 0.12));
      }});
      (D.cues || []).forEach((c) => {{
        const el = "#" + c.id + "-in";
        tl.fromTo(el, {{ opacity: 0, x: -10 }}, {{ opacity: 1, x: 0, duration: 0.16, ease: "power3.out" }}, c.t0);
        tl.to(el, {{ opacity: 0, duration: 0.25, ease: "power1.in" }}, Math.max(c.t0 + 0.3, c.t1 - 0.25));
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--timing", type=pathlib.Path, required=True)
    p.add_argument("--style", default=STYLES["default"])
    p.add_argument("--mode", choices=["clean", "showcase"], default="clean")
    p.add_argument("--out", type=pathlib.Path, required=True)
    args = p.parse_args()

    data = json.loads(args.timing.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build_html(data, args.style, args.mode), encoding="utf-8")
    print(f"wrote {args.out} (mode={args.mode}, screens={len(data.get('screens', []))}, cues={len(data.get('cues', []))})")


if __name__ == "__main__":
    main()
