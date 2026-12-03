# Art Styles & Zero-Cost Prompt Templates

Pick **one** style per film and keep its lock sentence identical across every scene plate and character puppet. Machine-readable definitions live in `assets/styles.json`.

| Key | Visual Character | Best Genres | Puppet Rim / Shadow |
| --- | --- | --- | --- |
| `papercut` (default) | Multi-layered colored cardstock, fibrous torn edges, soft 3D pop-up book shadows | Fairy tales, fables, children's stories, fantasy | 3px warm cream rim + soft drop shadow |
| `ink-shadow` | Translucent carved shadow-puppet figures on xuan ink-wash paper, vermilion & indigo | Wuxia, folklore, Eastern myth | No rim + backlit shadow |
| `copperplate` | Victorian etching cross-hatching, aged paper grain, coal black & muted amber | Mystery, Gothic, horror, period drama | 5px bone rim + deep shadow |
| `storybook-cel` | Bright warm illustrated storybook, clean lines, glowing lanterns & soft bokeh | Slice of life, romance, cozy tales | 5px white rim + soft drop shadow |
| `noir-manga` | High-contrast black-and-white ink, screentone grays, dramatic speed lines | Thriller, action, sci-fi | 4px white rim, no drop shadow |

## Google Flow / Nano Banana 2.1 Prompt Templates

When generating stills in Google Flow (or any image generator) at 0 cost:

### 1. 16:9 Scene Plate Template
```text
<STYLE_LOCK_EN>, strictly no text, no letters, no watermarks, no borders.
<SCENE_DESCRIPTION: setting, lighting, palette, depth layers, focal point>.
```

### 2. White-Background Character Puppet Template (1:1 or 3:4)
```text
Isolated single subject centered on a PURE SOLID FLAT #FFFFFF WHITE BACKGROUND with wide white margins, no floor shadow, no background, no text.
<STYLE_LOCK_EN>: <CHARACTER_DESCRIPTION: age, clothing, expression, full/three-quarter pose>.
```

### Tip for Screenshots
If downloading from a web UI is awkward, macOS Retina screenshots work cleanly—set `"trimFrac": [0.05, 0.05]` in `tools/prep.json` so `prep_assets.py` strips rounded black UI corners before flood-filling `#FFFFFF`.
