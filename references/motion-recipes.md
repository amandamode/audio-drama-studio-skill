# Deterministic HyperFrames Motion Recipes

Every HyperFrames scene must be a **pure function of timeline time `t`**, driven by a single paused GSAP timeline:

```js
const tl = gsap.timeline({ paused: true });
tl.to({}, { duration: D, ease: "none", onUpdate: () => render(tl.time()) }, 0);
render(0);
window.__timelines["s1-scene"] = tl;
```

Never use `Math.random()`, `Date.now()`, `setInterval`, or CSS `@keyframes`. Always use `window.AD.kf`, `window.AD.rnd`, `window.AD.shake`, and `window.AD.clamp` from `index.tpl.html`.

## Core Recipes

1. **Cover Frame 0 (Thumbnail Hold)**: Keep frame 0 a complete, crisp illustration + title for `0.0–1.6s`, then zoom `1.0 → 1.12` and cross-fade into Scene 1 with a brief radial light bloom.
2. **Dual-Angle Ken Burns & Dissolves**: Oversize `1920x1080` plates to `2112x1188` (`left: -96px; top: -54px`) so `scale(1.0 → 1.12)` and `translate(±40px)` never expose canvas edges. Cross-fade between wide & close-up angles every `5–12s`.
3. **Cutout Paper-Puppet Acting**:
   - Pop-in entrance: `AD.kf(t, [[t0, 200], [t0 + 0.9, 0, "back.out(1.5)"]])`
   - Idle breathing / bobbing: `Math.sin(t * 3.2) * 5` px vertical + `Math.sin(t * 2.1) * 3` deg tilt
   - Departure glide: smoothly interpolate `x`, `y`, `scale`, and `opacity` with sine wing-arc oscillation.
4. **High-Impact SFX Hit (e.g. Snap / Crash / Thunder)**:
   - Pin `tHit` directly from `audio_envelope.py --ascii` peak.
   - Combine `AD.shake(t, tHit, 28, 5.2)` on the camera wrapper, a 0.45s white flash overlay, punch-zoom on the close-up insert (`1.18 → 1.03`), and 16 seeded SVG polygon shards (`AD.rnd`) flying radially with gravity (`p * p * 260`).
5. **Heartbeat / Tension Vignette**: Stack Gaussian pulses `Math.exp(-Math.pow((t - tBeat) / 0.25, 2))` on a radial crimson vignette overlay aligned to exact heartbeat timestamps.
6. **Drifting Petals / Dust Motes**: Pre-create 18–24 SVG shapes once at init with seeded positions/velocities (`AD.rnd`), and update `transform` deterministically from `t` using modulo wrapping.
