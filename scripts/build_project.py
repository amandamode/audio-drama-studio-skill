#!/usr/bin/env python3
"""Compile a declarative storyboard.json into a complete deterministic HyperFrames project.

Usage:
    python3 build_project.py storyboard.json [--project-dir .]

storyboard.json schema:
{
  "title": "快乐王子",
  "subtitle": "王尔德童话",
  "audio": "assets/audio/voice.mp3",
  "duration": 148.5,
  "style": "storybook-cel",
  "scenes": [
    {
      "id": "s1-autumn",
      "start": 0.0,
      "end": 60.8,
      "bg": ["prince-gold-1", "prince-gold-2"],
      "bgSwitchAt": 29.2,
      "puppet": "swallow-1",
      "puppetTalk": "swallow-2",
      "talkWindows": [[35.6, 38.8]],
      "particles": "motes",
      "impactAt": null,
      "impactImg": null,
      "coldAt": null
    }
  ]
}
"""

import argparse
import json
import pathlib
import shutil

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
INDEX_TPL = (SKILL_DIR / "assets" / "index.tpl.html").read_text(encoding="utf-8")


def check_disk_space(target: pathlib.Path) -> None:
    free_gb = shutil.disk_usage(target).free / (1024 ** 3)
    if free_gb < 3.0:
        print(f"[WARN] Low disk space ({free_gb:.2f} GB free). Free >= 3 GB before running hyperframes render.")
    else:
        print(f"[OK] Disk space: {free_gb:.1f} GB free")


def build_scene_html(scene: dict, idx: int, title: str, subtitle: str) -> str:
    cid = scene["id"]
    t_start = float(scene["start"])
    t_end = float(scene["end"])
    dur = round(t_end - t_start, 3)
    bgs = scene.get("bg") or []
    bg1 = bgs[0] if len(bgs) >= 1 else "cover"
    bg2 = bgs[1] if len(bgs) >= 2 else ""
    bg_switch = scene.get("bgSwitchAt")
    bg_switch_local = round(bg_switch - t_start, 3) if bg_switch is not None else round(dur * 0.5, 3)

    puppet = scene.get("puppet") or ""
    puppet_talk = scene.get("puppetTalk") or ""
    talk_wins = [[round(a - t_start, 3), round(b - t_start, 3)] for a, b in scene.get("talkWindows", [])]
    particles = scene.get("particles", "none")

    impact_at = scene.get("impactAt")
    impact_local = round(impact_at - t_start, 3) if impact_at is not None else -999
    impact_img = scene.get("impactImg") or ""

    cold_at = scene.get("coldAt")
    cold_local = round(cold_at - t_start, 3) if cold_at is not None else -999

    show_title = idx == 0 and bool(title)

    bg2_html = (
        f'<div id="{cid}-b2w" class="layer" style="opacity:0"><img id="{cid}-b2" class="plate" src="../assets/img/{bg2}.png" /></div>'
        if bg2 else ""
    )
    impact_html = (
        f'<div id="{cid}-impw" class="layer" style="opacity:0"><img id="{cid}-imp" class="plate" src="../assets/img/{impact_img}.png" /></div>'
        if impact_img else ""
    )
    puppet_html = ""
    if puppet:
        t_img = f'<img id="{cid}-pt" src="../assets/img/{puppet_talk}.png" style="opacity:0" />' if puppet_talk else ""
        puppet_html = (
            f'<div id="{cid}-pup" class="puppet">'
            f'<img id="{cid}-p1" src="../assets/img/{puppet}.png" />{t_img}</div>'
        )
    title_html = (
        f'<div id="{cid}-title" class="title"><div class="t1">{title}</div><div class="t2">{subtitle}</div></div>'
        if show_title else ""
    )

    cfg_js = json.dumps({
        "cid": cid, "dur": dur, "hasBg2": bool(bg2), "bgSwitch": bg_switch_local,
        "hasPuppet": bool(puppet), "hasTalk": bool(puppet_talk), "talkWins": talk_wins,
        "particles": particles, "impactAt": impact_local, "hasImpact": bool(impact_img),
        "coldAt": cold_local, "showTitle": show_title, "isFirst": idx == 0,
    }, ensure_ascii=False)

    return f"""<template>
  <style>
    @font-face {{ font-family: "ADTitleSong"; src: local("Songti SC Bold"), local("STSongti-SC-Bold"), local("Songti SC"); font-weight: 700; }}
    @font-face {{ font-family: "ADTitleSans"; src: local("Hiragino Sans GB"), local("HiraginoSansGB-W3"), local("STHeiti"); }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0e1222; }}
    .cam, .layer {{ position: absolute; inset: 0; overflow: hidden; }}
    .plate {{ position: absolute; left: -96px; top: -54px; width: 2112px; height: 1188px; object-fit: cover; transform-origin: 50% 50%; }}
    .puppet {{ position: absolute; left: 780px; top: 240px; width: 320px; transform-origin: 50% 60%; }}
    .puppet img {{ position: absolute; inset: 0; width: 100%; height: auto; }}
    .title {{ position: absolute; left: 120px; top: 180px; color: #fffaf0; text-shadow: 0 4px 24px rgba(10,12,28,0.88); }}
    .title .t1 {{ font-family: "ADTitleSong", serif; font-weight: 700; font-size: 132px; line-height: 144px; letter-spacing: 18px; }}
    .title .t2 {{ margin-top: 12px; font-family: "ADTitleSans", sans-serif; font-size: 34px; letter-spacing: 8px; color: #ffd36e; }}
    .fx-svg {{ position: absolute; inset: 0; pointer-events: none; }}
    .cold {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(16,28,58,0.42), rgba(10,16,38,0.58)); mix-blend-mode: multiply; opacity: 0; pointer-events: none; }}
    .desat {{ position: absolute; inset: 0; background: rgba(125,148,178,0.42); mix-blend-mode: saturation; opacity: 0; pointer-events: none; }}
    .flash {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 48%, #fff8d6, #ffd36e 50%, rgba(255,211,110,0) 90%); opacity: 0; pointer-events: none; }}
    .veil {{ position: absolute; inset: 0; background: #0e1222; opacity: 0; pointer-events: none; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    <div id="{cid}-cam" class="cam">
      <img id="{cid}-b1" class="plate" src="../assets/img/{bg1}.png" />
      {bg2_html}
      {puppet_html}
      {impact_html}
      <div id="{cid}-desat" class="desat"></div>
      <div id="{cid}-cold" class="cold"></div>
      <svg id="{cid}-fx" class="fx-svg" viewBox="0 0 1920 1080" width="1920" height="1080"></svg>
      {title_html}
      <div id="{cid}-flash" class="flash"></div>
      <div id="{cid}-veil" class="veil"></div>
    </div>
  </div>
  <script>
    (function () {{
      const C = {cfg_js};
      const A = window.AD;
      const cam = document.getElementById(C.cid + "-cam");
      const b1 = document.getElementById(C.cid + "-b1");
      const b2w = document.getElementById(C.cid + "-b2w");
      const b2 = document.getElementById(C.cid + "-b2");
      const pup = document.getElementById(C.cid + "-pup");
      const p1 = document.getElementById(C.cid + "-p1");
      const pt = document.getElementById(C.cid + "-pt");
      const impw = document.getElementById(C.cid + "-impw");
      const imp = document.getElementById(C.cid + "-imp");
      const desat = document.getElementById(C.cid + "-desat");
      const cold = document.getElementById(C.cid + "-cold");
      const fx = document.getElementById(C.cid + "-fx");
      const title = document.getElementById(C.cid + "-title");
      const flash = document.getElementById(C.cid + "-flash");
      const veil = document.getElementById(C.cid + "-veil");

      const parts = [];
      if (C.particles && C.particles !== "none") {{
        const count = C.particles === "snow" ? 32 : 22;
        const cols = C.particles === "petals" ? ["#ffb8c6", "#fff4dc", "#ff9aa2"] : C.particles === "snow" ? ["#ffffff", "#e6f2ff"] : ["#ffd36e", "#fff7ea"];
        for (let i = 0; i < count; i++) {{
          const el = document.createElementNS("http://www.w3.org/2000/svg", C.particles === "petals" ? "ellipse" : "circle");
          const r = 2.8 + A.rnd(i + 5) * 4.8;
          if (C.particles === "petals") {{ el.setAttribute("rx", (r * 1.9).toFixed(1)); el.setAttribute("ry", r.toFixed(1)); }}
          else {{ el.setAttribute("r", r.toFixed(1)); }}
          el.setAttribute("fill", cols[i % cols.length]);
          fx.appendChild(el);
          parts.push({{
            el, x0: A.rnd(i + 15) * 1920, y0: A.rnd(i + 29) * 1080,
            vx: C.particles === "snow" || C.particles === "petals" ? -(35 + A.rnd(i + 41) * 55) : (A.rnd(i + 41) - 0.5) * 24,
            vy: C.particles === "snow" ? (45 + A.rnd(i + 53) * 65) : C.particles === "petals" ? (18 + A.rnd(i + 53) * 32) : -(12 + A.rnd(i + 53) * 24),
            ph: A.rnd(i + 67) * 6.28
          }});
        }}
      }}

      function render(t) {{
        if (C.impactAt >= 0) {{
          const sh = A.shake(t, C.impactAt, 24, 4.8);
          cam.style.transform = `translate(${{sh.x.toFixed(1)}}px,${{sh.y.toFixed(1)}}px)`;
          flash.style.opacity = A.kf(t, [[C.impactAt - 0.08, 0], [C.impactAt + 0.02, 0.82], [C.impactAt + 0.6, 0, "power2.out"]]).toFixed(3);
          if (impw) {{
            impw.style.opacity = A.kf(t, [[C.impactAt - 0.1, 0], [C.impactAt + 0.05, 1]]).toFixed(3);
            imp.style.transform = `scale(${{A.kf(t, [[C.impactAt, 1.16], [C.impactAt + 0.55, 1.03, "power3.out"], [C.dur, 1.08]]).toFixed(4)}})`;
          }}
        }}
        b1.style.transform = `scale(${{A.kf(t, [[0, 1.0], [C.dur, 1.10]]).toFixed(4)}})`;
        if (C.hasBg2 && b2w) {{
          b2w.style.opacity = A.kf(t, [[C.bgSwitch - 0.6, 0], [C.bgSwitch + 0.8, 1, "power2.inOut"]]).toFixed(3);
          b2.style.transform = `scale(${{A.kf(t, [[C.bgSwitch, 1.08], [C.dur, 1.0]]).toFixed(4)}})`;
        }}
        if (C.hasPuppet && pup) {{
          const px = A.kf(t, [[0, -420], [2.4, 80, "power2.out"], [C.dur, 160]]);
          const py = Math.sin(t * 3.6) * 12;
          const rot = Math.sin(t * 2.5) * 5;
          pup.style.transform = `translate(${{px.toFixed(1)}}px,${{py.toFixed(1)}}px) rotate(${{rot.toFixed(2)}}deg)`;
          if (C.hasTalk && pt) {{
            const talking = C.talkWins.some(([a, b]) => t >= a && t <= b) ? 1 : 0;
            p1.style.opacity = 1 - talking;
            pt.style.opacity = talking;
          }}
        }}
        if (C.coldAt >= 0) {{
          cold.style.opacity = A.kf(t, [[C.coldAt, 0], [C.coldAt + 2.5, 0.88]]).toFixed(3);
          desat.style.opacity = A.kf(t, [[C.coldAt, 0], [C.coldAt + 2.5, 0.92]]).toFixed(3);
        }}
        if (C.showTitle && title) {{
          title.style.opacity = A.kf(t, [[0, 1], [2.6, 1], [3.8, 0, "power2.inOut"]]).toFixed(3);
          title.style.transform = `translateY(${{A.kf(t, [[0, 0], [3.8, -22]]).toFixed(1)}}px)`;
        }}
        const fin = C.isFirst ? 0 : A.kf(t, [[0, 0.88], [0.8, 0, "power2.out"]]);
        const fout = A.kf(t, [[Math.max(0, C.dur - 1.0), 0], [C.dur, 0.88, "power2.in"]]);
        veil.style.opacity = Math.max(fin, fout).toFixed(3);

        parts.forEach(p => {{
          const x = ((p.x0 + p.vx * t + 6000) % 1980) - 30;
          const y = ((p.y0 + p.vy * t + Math.sin(t * 2.1 + p.ph) * 18 + 6000) % 1120) - 20;
          if (C.particles === "petals") {{
            p.el.setAttribute("transform", `translate(${{x.toFixed(1)}},${{y.toFixed(1)}}) rotate(${{(t * 60 + p.ph * 57).toFixed(1)}})`);
          }} else {{
            p.el.setAttribute("cx", x.toFixed(1));
            p.el.setAttribute("cy", y.toFixed(1));
          }}
          p.el.setAttribute("opacity", (0.35 + 0.45 * Math.abs(Math.sin(t * 2.2 + p.ph))).toFixed(3));
        }});
      }}

      const tl = gsap.timeline({{ paused: true }});
      tl.to({{}}, {{ duration: C.dur, ease: "none", onUpdate: () => render(tl.time()) }}, 0);
      render(0);
      window.__timelines[C.cid] = tl;
    }})();
  </script>
</template>
"""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("storyboard", type=pathlib.Path)
    p.add_argument("--project-dir", type=pathlib.Path, default=pathlib.Path("."))
    args = p.parse_args()

    sb = json.loads(args.storyboard.read_text(encoding="utf-8"))
    root = args.project_dir.resolve()
    (root / "compositions").mkdir(parents=True, exist_ok=True)
    check_disk_space(root)

    hosts = []
    for i, sc in enumerate(sb["scenes"]):
        cid = sc["id"]
        st = float(sc["start"])
        dur = round(float(sc["end"]) - st, 3)
        hosts.append(
            f'      <div id="{cid}" class="clip" data-composition-id="{cid}" '
            f'data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{dur}" '
            f'data-track-kind="graphics" data-track-index="1" data-width="1920" data-height="1080" style="z-index: 1"></div>'
        )
        scene_path = root / "compositions" / f"{cid}.html"
        scene_path.write_text(build_scene_html(sc, i, sb.get("title", ""), sb.get("subtitle", "")), encoding="utf-8")
        print(f"wrote {scene_path.name} ({st}s..{sc['end']}s)")

    index_html = (
        INDEX_TPL
        .replace("<!--SCENES-->", "\n".join(hosts))
        .replace("__DURATION__", str(sb["duration"]))
        .replace("__AUDIO__", sb.get("audio", "assets/audio/voice.mp3"))
    )
    (root / "index.html").write_text(index_html, encoding="utf-8")
    if not (root / "package.json").exists():
        (root / "package.json").write_text(json.dumps({"name": root.name, "private": True, "type": "module"}, indent=2))
    if not (root / "hyperframes.json").exists():
        (root / "hyperframes.json").write_text(json.dumps({
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
            "media": {"autoProxy": True},
        }, indent=2))
    print(f"compiled {len(sb['scenes'])} scenes into {root / 'index.html'} (duration={sb['duration']}s)")


if __name__ == "__main__":
    main()
