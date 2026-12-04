#!/usr/bin/env python3
"""Compile a declarative storyboard.json into a complete deterministic HyperFrames project (v1.2.0).

Usage:
    python3 build_project.py storyboard.json [--project-dir .]

storyboard.json schema (v1.2.0 — backwards-compatible with v1.1.0):
{
  "title": "聂小倩",
  "subtitle": "聊斋志异 · 宣纸水墨皮影",
  "audio": "assets/audio/voice.mp3",
  "duration": 299.73,
  "style": "ink-shadow",
  "scenes": [
    {
      "id": "s1-temple",
      "start": 0.0,
      "end": 25.8,
      "bg": ["temple-rain-1", "temple-rain-2"],
      "bgSwitchAt": 14.3,
      "puppet": "puppet-scholar",
      "puppetTalk": null,
      "puppetPos": [1120, 385, 275, false],
      "puppetEnter": [1.5, 11.5, 420],
      "puppetMotion": "walk",
      "talkWindows": [],
      "particles": "rain",
      "lightningAt": [0.9, 12.2, 22.6],
      "sparksAt": null,
      "slashAt": [],
      "ripplesAt": [],
      "rippleOrigin": [720, 540],
      "impactAt": null,
      "impactImg": null,
      "impacts": [],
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
    p_pos = scene.get("puppetPos") or [780, 240, 320, False]
    p_left, p_top, p_width = int(p_pos[0]), int(p_pos[1]), int(p_pos[2])
    p_flip = bool(p_pos[3]) if len(p_pos) > 3 else False
    p_enter = scene.get("puppetEnter")
    p_enter_local = (
        [round(float(p_enter[0]) - t_start, 3), float(p_enter[1]), float(p_enter[2])]
        if p_enter else None
    )
    p_motion = scene.get("puppetMotion", "float")
    talk_wins = [[round(a - t_start, 3), round(b - t_start, 3)] for a, b in scene.get("talkWindows", [])]
    particles = scene.get("particles", "none")

    lightning_at = [round(float(x) - t_start, 3) for x in scene.get("lightningAt", [])]
    sparks_cfg = scene.get("sparksAt")
    sparks_local = (
        [round(float(sparks_cfg[0]) - t_start, 3), round(float(sparks_cfg[1]) - t_start, 3), float(sparks_cfg[2]), float(sparks_cfg[3])]
        if sparks_cfg else None
    )
    slash_at = [round(float(x) - t_start, 3) for x in scene.get("slashAt", [])]
    ripples_at = [round(float(x) - t_start, 3) for x in scene.get("ripplesAt", [])]
    ripple_origin = scene.get("rippleOrigin") or [720, 540]

    # Support both single impactAt/impactImg (v1.1) and multi-beat impacts[] (v1.2)
    raw_impacts = list(scene.get("impacts") or [])
    if not raw_impacts and scene.get("impactAt") is not None:
        raw_impacts.append({"at": scene["impactAt"], "img": scene.get("impactImg") or "", "flash": "gold"})
    impacts = [
        {"at": round(float(im["at"]) - t_start, 3), "img": im.get("img") or "", "flash": im.get("flash", "gold")}
        for im in raw_impacts
    ]

    cold_at = scene.get("coldAt")
    cold_local = round(cold_at - t_start, 3) if cold_at is not None else -999
    show_title = idx == 0 and bool(title)

    bg2_html = (
        f'<div id="{cid}-b2w" class="layer" style="opacity:0"><img id="{cid}-b2" class="plate" src="../assets/img/{bg2}.png" /></div>'
        if bg2 else ""
    )
    impact_layers = "".join(
        f'<div id="{cid}-impw-{k}" class="layer" style="opacity:0"><img id="{cid}-imp-{k}" class="plate" src="../assets/img/{im["img"]}.png" /></div>'
        for k, im in enumerate(impacts) if im["img"]
    )
    flip_css = "transform: scaleX(-1);" if p_flip else ""
    puppet_html = ""
    if puppet:
        t_img = f'<img id="{cid}-pt" src="../assets/img/{puppet_talk}.png" style="opacity:0;{flip_css}" />' if puppet_talk else ""
        init_op = " style=\"opacity:0\"" if p_enter_local else ""
        puppet_html = (
            f'<div id="{cid}-pup" class="puppet"{init_op}>'
            f'<img id="{cid}-p1" src="../assets/img/{puppet}.png" style="{flip_css}" />{t_img}</div>'
        )
    title_html = (
        f'<div id="{cid}-title" class="title"><div class="t1">{title}</div><div class="t2">{subtitle}</div></div>'
        if show_title else ""
    )

    cfg_js = json.dumps({
        "cid": cid, "dur": dur, "hasBg2": bool(bg2), "bgSwitch": bg_switch_local,
        "hasPuppet": bool(puppet), "hasTalk": bool(puppet_talk), "talkWins": talk_wins,
        "puppetEnter": p_enter_local, "puppetMotion": p_motion,
        "particles": particles, "lightningAt": lightning_at, "sparksAt": sparks_local,
        "slashAt": slash_at, "ripplesAt": ripples_at, "rippleOrigin": ripple_origin,
        "impacts": impacts, "coldAt": cold_local, "showTitle": show_title, "isFirst": idx == 0,
    }, ensure_ascii=False)

    return f"""<template>
  <style>
    @font-face {{ font-family: "ADTitleSong"; src: local("Songti SC Bold"), local("STSongti-SC-Bold"), local("Songti SC"); font-weight: 700; }}
    @font-face {{ font-family: "ADTitleSans"; src: local("Hiragino Sans GB"), local("HiraginoSansGB-W3"), local("STHeiti"); }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0e1222; }}
    .cam, .layer {{ position: absolute; inset: 0; overflow: hidden; }}
    .plate {{ position: absolute; left: -96px; top: -54px; width: 2112px; height: 1188px; object-fit: cover; transform-origin: 50% 50%; }}
    .puppet {{ position: absolute; left: {p_left}px; top: {p_top}px; width: {p_width}px; transform-origin: 50% 82%; filter: drop-shadow(0 14px 24px rgba(0,0,0,0.58)); }}
    .puppet img {{ position: absolute; inset: 0; width: 100%; height: auto; }}
    .title {{ position: absolute; left: 96px; top: 115px; padding: 24px 38px; border-radius: 10px; background: rgba(16,12,9,0.58); border-left: 5px solid #ffd97d; color: #fffaf0; text-shadow: 0 4px 20px rgba(0,0,0,0.92); }}
    .title .t1 {{ font-family: "ADTitleSong", serif; font-weight: 700; font-size: 122px; line-height: 134px; letter-spacing: 18px; }}
    .title .t2 {{ margin-top: 8px; font-family: "ADTitleSans", sans-serif; font-size: 30px; letter-spacing: 8px; color: #ffd97d; }}
    .fx-svg {{ position: absolute; inset: 0; pointer-events: none; }}
    .cold {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(16,28,58,0.42), rgba(10,16,38,0.58)); mix-blend-mode: multiply; opacity: 0; pointer-events: none; }}
    .desat {{ position: absolute; inset: 0; background: rgba(125,148,178,0.42); mix-blend-mode: saturation; opacity: 0; pointer-events: none; }}
    .lightning {{ position: absolute; inset: 0; background: radial-gradient(circle at 40% 18%, rgba(235,244,255,0.85), rgba(180,205,240,0.32) 55%, rgba(0,0,0,0) 90%); mix-blend-mode: screen; opacity: 0; pointer-events: none; }}
    .flash {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 48%, #fff8d6, #ffd36e 50%, rgba(255,211,110,0) 90%); mix-blend-mode: screen; opacity: 0; pointer-events: none; }}
    .veil {{ position: absolute; inset: 0; background: #0e1222; opacity: 0; pointer-events: none; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    <div id="{cid}-cam" class="cam">
      <img id="{cid}-b1" class="plate" src="../assets/img/{bg1}.png" />
      {bg2_html}
      {puppet_html}
      {impact_layers}
      <div id="{cid}-desat" class="desat"></div>
      <div id="{cid}-cold" class="cold"></div>
      <svg id="{cid}-fx" class="fx-svg" viewBox="0 0 1920 1080" width="1920" height="1080"></svg>
      <div id="{cid}-light" class="lightning"></div>
      {title_html}
      <div id="{cid}-flash" class="flash"></div>
      <div id="{cid}-veil" class="veil"></div>
    </div>
  </div>
  <script>
    (function () {{
      const C = {cfg_js};
      const A = window.AD;
      const NS = "http://www.w3.org/2000/svg";
      const cam = document.getElementById(C.cid + "-cam");
      const b1 = document.getElementById(C.cid + "-b1");
      const b2w = document.getElementById(C.cid + "-b2w");
      const b2 = document.getElementById(C.cid + "-b2");
      const pup = document.getElementById(C.cid + "-pup");
      const p1 = document.getElementById(C.cid + "-p1");
      const pt = document.getElementById(C.cid + "-pt");
      const desat = document.getElementById(C.cid + "-desat");
      const cold = document.getElementById(C.cid + "-cold");
      const fx = document.getElementById(C.cid + "-fx");
      const light = document.getElementById(C.cid + "-light");
      const title = document.getElementById(C.cid + "-title");
      const flash = document.getElementById(C.cid + "-flash");
      const veil = document.getElementById(C.cid + "-veil");

      // Particle layers (rain / leaves / embers / multi-layer petals / snow / motes)
      const parts = [];
      if (C.particles === "rain") {{
        for (let i = 0; i < 65; i++) {{
          const el = document.createElementNS(NS, "line");
          el.setAttribute("stroke", i % 3 === 0 ? "#e8dec8" : "#c7bda8");
          el.setAttribute("stroke-width", (1.2 + A.rnd(i + 71) * 1.4).toFixed(2));
          el.setAttribute("stroke-opacity", (0.22 + A.rnd(i + 11) * 0.36).toFixed(2));
          el.setAttribute("stroke-linecap", "round");
          fx.appendChild(el);
          parts.push({{ el, x0: A.rnd(i + 19) * 2300 - 150, y0: A.rnd(i + 53) * 1200, len: 55 + A.rnd(i + 1) * 90, spd: 720 + A.rnd(i + 37) * 580 }});
        }}
      }} else if (C.particles && C.particles !== "none") {{
        const count = C.particles === "petals" || C.particles === "leaves" ? 36 : C.particles === "snow" ? 34 : C.particles === "embers" ? 42 : 24;
        const cols = C.particles === "petals" ? ["#ffb8c6", "#ffd7df", "#fff1e6"] : C.particles === "leaves" ? ["#1b241d", "#0e0c0a", "#2b2118"] : C.particles === "embers" ? ["#fffbe0", "#ffd24c", "#ff6b1a"] : C.particles === "snow" ? ["#ffffff", "#e6f2ff"] : ["#ffd36e", "#fff7ea"];
        for (let i = 0; i < count; i++) {{
          const fg = (C.particles === "petals" || C.particles === "leaves") && i >= Math.floor(count * 0.72);
          const isEll = C.particles === "petals" || C.particles === "leaves";
          const el = document.createElementNS(NS, isEll ? "ellipse" : "circle");
          const r = fg ? (6.5 + A.rnd(i + 5) * 5.0) : (2.8 + A.rnd(i + 5) * 4.5);
          if (isEll) {{ el.setAttribute("rx", (r * 1.9).toFixed(1)); el.setAttribute("ry", r.toFixed(1)); }}
          else {{ el.setAttribute("r", r.toFixed(1)); }}
          el.setAttribute("fill", cols[i % cols.length]);
          fx.appendChild(el);
          parts.push({{
            el, fg, x0: A.rnd(i + 15) * 2100, y0: A.rnd(i + 29) * 1140,
            vx: C.particles === "leaves" ? -(420 + A.rnd(i + 41) * 480) : (C.particles === "snow" || C.particles === "petals") ? -(fg ? 95 : 38) - A.rnd(i + 41) * 55 : C.particles === "embers" ? (220 + A.rnd(i + 41) * 380) : (A.rnd(i + 41) - 0.5) * 24,
            vy: C.particles === "snow" ? (45 + A.rnd(i + 53) * 65) : C.particles === "petals" ? ((fg ? 68 : 26) + A.rnd(i + 53) * 40) : C.particles === "leaves" ? (A.rnd(i + 53) - 0.5) * 90 : -(16 + A.rnd(i + 53) * 28),
            ph: A.rnd(i + 67) * 6.28
          }});
        }}
      }}

      // Optional sparks burst (e.g. whetstone / fire)
      const sparks = [];
      if (C.sparksAt) {{
        for (let i = 0; i < 32; i++) {{
          const el = document.createElementNS(NS, "line");
          el.setAttribute("stroke", i % 2 === 0 ? "#fff4c2" : "#ff9b26");
          el.setAttribute("stroke-width", (1.8 + A.rnd(i + 5) * 2.2).toFixed(2));
          el.setAttribute("stroke-linecap", "round");
          el.setAttribute("stroke-opacity", "0");
          fx.appendChild(el);
          sparks.push({{ el, phase: A.rnd(i + 11) * 1.4, ang: -2.6 + A.rnd(i + 23) * 1.7, spd: 220 + A.rnd(i + 41) * 360, len: 12 + A.rnd(i + 59) * 24 }});
        }}
      }}

      // Optional sword-light slash line
      let slashEl = null;
      if (C.slashAt && C.slashAt.length) {{
        slashEl = document.createElementNS(NS, "line");
        slashEl.setAttribute("stroke", "#fff8d2");
        slashEl.setAttribute("stroke-width", "12");
        slashEl.setAttribute("stroke-linecap", "round");
        slashEl.setAttribute("stroke-opacity", "0");
        fx.appendChild(slashEl);
      }}

      // Optional expanding sound/knock ripples
      const ripples = (C.ripplesAt || []).map(rt => {{
        const c = document.createElementNS(NS, "circle");
        c.setAttribute("cx", String(C.rippleOrigin[0]));
        c.setAttribute("cy", String(C.rippleOrigin[1]));
        c.setAttribute("fill", "none");
        c.setAttribute("stroke", "#fff3cf");
        c.setAttribute("stroke-width", "3.2");
        c.setAttribute("stroke-opacity", "0");
        fx.appendChild(c);
        return {{ c, rt }};
      }});

      function render(t) {{
        // Camera shake + flash + layered impact plates
        let sx = 0, sy = 0, flOp = 0;
        (C.impacts || []).forEach((im, k) => {{
          const sh = A.shake(t, im.at, 24, 4.2);
          sx += sh.x; sy += sh.y;
          flOp = Math.max(flOp, A.kf(t, [[im.at - 0.08, 0], [im.at + 0.02, 0.88], [im.at + 0.75, 0, "power2.out"]]));
          const iw = document.getElementById(C.cid + "-impw-" + k);
          const ii = document.getElementById(C.cid + "-imp-" + k);
          if (iw && ii) {{
            iw.style.opacity = A.kf(t, [[im.at - 0.1, 0], [im.at + 0.06, 1]]).toFixed(3);
            ii.style.transform = `scale(${{A.kf(t, [[im.at, 1.12], [im.at + 0.65, 1.02, "power3.out"], [C.dur, 1.07]]).toFixed(4)}})`;
          }}
        }});
        cam.style.transform = `translate3d(${{sx.toFixed(1)}}px,${{sy.toFixed(1)}}px,0)`;
        flash.style.opacity = flOp.toFixed(3);

        // Background crossfade + push
        b1.style.transform = `scale(${{A.kf(t, [[0, 1.0], [C.dur, 1.09]]).toFixed(4)}})`;
        if (C.hasBg2 && b2w) {{
          b2w.style.opacity = A.kf(t, [[C.bgSwitch - 0.6, 0], [C.bgSwitch + 0.8, 1, "power2.inOut"]]).toFixed(3);
          b2.style.transform = `scale(${{A.kf(t, [[C.bgSwitch, 1.07], [C.dur, 1.0]]).toFixed(4)}})`;
        }}

        // Puppet choreography (grounded position + optional delayed entry + walk/sway/float motion)
        if (C.hasPuppet && pup) {{
          let px = 0, py = 0, rot = 0, op = 1;
          if (C.puppetEnter) {{
            const [es, ed, dx] = C.puppetEnter;
            const ep = A.eio(A.clamp((t - es) / Math.max(0.1, ed), 0, 1));
            op = A.ss(es - 0.2, es + 0.9, t);
            px = dx * (1 - ep);
            if (C.puppetMotion === "walk") {{
              const walking = (t >= es && t <= es + ed) ? 1 : 0.12;
              py = Math.abs(Math.sin(t * 4.6)) * -14 * walking;
              rot = Math.sin(t * 2.3) * (3.0 * walking + 0.6);
            }} else {{
              py = Math.sin(t * 1.9) * 7;
              rot = Math.sin(t * 1.3) * 2.0;
            }}
          }} else if (C.puppetMotion === "sway") {{
            py = Math.sin(t * 2.0) * 6;
            rot = Math.sin(t * 1.3) * 2.2;
          }} else {{
            px = A.kf(t, [[0, -260], [2.4, 40, "power2.out"], [C.dur, 120]]);
            py = Math.sin(t * 3.4) * 11;
            rot = Math.sin(t * 2.4) * 4.5;
          }}
          pup.style.opacity = op.toFixed(3);
          pup.style.transform = `translate3d(${{px.toFixed(1)}}px,${{py.toFixed(1)}}px,0) rotate(${{rot.toFixed(2)}}deg)`;
          if (C.hasTalk && pt) {{
            const talking = C.talkWins.some(([a, b]) => t >= a && t <= b) ? 1 : 0;
            p1.style.opacity = 1 - talking;
            pt.style.opacity = talking;
          }}
        }}

        // Cold mood shift
        if (C.coldAt >= 0) {{
          cold.style.opacity = A.kf(t, [[C.coldAt, 0], [C.coldAt + 2.5, 0.88]]).toFixed(3);
          desat.style.opacity = A.kf(t, [[C.coldAt, 0], [C.coldAt + 2.5, 0.82]]).toFixed(3);
        }}

        // Lightning flashes
        if (C.lightningAt && C.lightningAt.length) {{
          let lf = 0;
          for (const lt of C.lightningAt) {{
            const dt = t - lt;
            if (dt >= 0 && dt <= 0.75) {{
              lf = Math.max(lf, Math.exp(-dt * 12) * 0.9 + Math.exp(-Math.pow((dt - 0.24) * 16, 2)) * 0.6);
            }}
          }}
          light.style.opacity = lf.toFixed(3);
        }}

        // Sparks burst
        if (C.sparksAt) {{
          const [s0, s1, ox, oy] = C.sparksAt;
          const on = A.ss(s0 - 0.2, s0 + 0.3, t) * (1 - A.ss(s1 - 0.3, s1 + 0.3, t));
          for (const s of sparks) {{
            const life = (t * 1.85 + s.phase) % 1.0;
            const op = on * (1 - life);
            if (op <= 0.02) {{ s.el.setAttribute("stroke-opacity", "0"); }}
            else {{
              const d = life * s.spd;
              const x1 = ox + Math.cos(s.ang) * d;
              const y1 = oy + Math.sin(s.ang) * d + 140 * life * life;
              s.el.setAttribute("x1", x1.toFixed(1)); s.el.setAttribute("y1", y1.toFixed(1));
              s.el.setAttribute("x2", (x1 - Math.cos(s.ang) * s.len).toFixed(1));
              s.el.setAttribute("y2", (y1 - Math.sin(s.ang) * s.len).toFixed(1));
              s.el.setAttribute("stroke-opacity", op.toFixed(3));
            }}
          }}
        }}

        // Sword-light diagonal slash
        if (slashEl) {{
          let sop = 0;
          for (const st of C.slashAt) {{
            const dt = t - st;
            if (dt >= 0 && dt <= 1.6) {{
              const p = dt / 1.6;
              const lp = A.eo(A.clamp(p * 2.4, 0, 1));
              slashEl.setAttribute("x1", "160"); slashEl.setAttribute("y1", "860");
              slashEl.setAttribute("x2", (160 + 1620 * lp).toFixed(1));
              slashEl.setAttribute("y2", (860 - 680 * lp).toFixed(1));
              sop = Math.max(sop, Math.sin(p * Math.PI) * 0.95);
            }}
          }}
          slashEl.setAttribute("stroke-opacity", sop.toFixed(3));
        }}

        // Expanding ripples
        for (const rp of ripples) {{
          const dt = t - rp.rt;
          if (dt >= 0 && dt <= 1.3) {{
            const p = dt / 1.3;
            rp.c.setAttribute("r", (30 + p * 230).toFixed(1));
            rp.c.setAttribute("stroke-opacity", ((1 - p) * 0.72).toFixed(3));
          }} else {{
            rp.c.setAttribute("stroke-opacity", "0");
          }}
        }}

        // Opening title card
        if (C.showTitle && title) {{
          const tin = A.ss(0.4, 1.3, t) * (1 - A.ss(6.2, 7.6, t));
          title.style.opacity = tin.toFixed(3);
          title.style.transform = `translate3d(0,${{(16 * (1 - A.ss(0.4, 1.3, t))).toFixed(1)}}px,0)`;
        }}

        // Scene fade in/out
        const fin = C.isFirst ? 1 - A.ss(0, 0.8, t) : A.kf(t, [[0, 0.88], [0.8, 0, "power2.out"]]);
        const fout = A.kf(t, [[Math.max(0, C.dur - 1.0), 0], [C.dur, 0.92, "power2.in"]]);
        veil.style.opacity = Math.max(fin, fout).toFixed(3);

        // Particle update
        if (C.particles === "rain") {{
          for (const d of parts) {{
            const y = (d.y0 + t * d.spd) % 1260 - 120;
            const x = ((d.x0 - t * d.spd * 0.28) % 2300 + 2300) % 2300 - 180;
            d.el.setAttribute("x1", x.toFixed(1)); d.el.setAttribute("y1", y.toFixed(1));
            d.el.setAttribute("x2", (x - d.len * 0.28).toFixed(1)); d.el.setAttribute("y2", (y + d.len).toFixed(1));
          }}
        }} else {{
          parts.forEach(p => {{
            const x = (((p.x0 + p.vx * t) % 2120) + 2120) % 2120 - 100;
            const y = (((p.y0 + p.vy * t + Math.sin(t * 2.0 + p.ph) * 20) % 1160) + 1160) % 1160 - 40;
            if (C.particles === "petals" || C.particles === "leaves") {{
              p.el.setAttribute("cx", x.toFixed(1)); p.el.setAttribute("cy", y.toFixed(1));
              p.el.setAttribute("transform", `rotate(${{((t * (p.fg ? 95 : 55) + p.ph * 57) % 360).toFixed(1)}} ${{x.toFixed(1)}} ${{y.toFixed(1)}})`);
            }} else {{
              p.el.setAttribute("cx", x.toFixed(1)); p.el.setAttribute("cy", y.toFixed(1));
            }}
            p.el.setAttribute("opacity", (p.fg ? 0.68 : 0.42 + 0.36 * Math.abs(Math.sin(t * 2.2 + p.ph))).toFixed(3));
          }});
        }}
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
