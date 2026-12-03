# SeedAudio 1.5 Multi-Voice Prompt Guide

SeedAudio 1.5 can generate up to ~6 minutes of stereo multi-voice dialogue, ambience, foley SFX, and score in a single take (prompt limit ~10,000 chars).

## Pacing & Length Rules

- **Single-take sweet spot**: `500–1,100` Chinese characters of story text → ~`2.3–5.0` minutes of finished audio (~215 chars/min with sound design).
- **Single segment needs no reference audio**: Describe each role's age, gender, timbre, and emotional arc clearly in `【角色与音色】`. Only lock voices with `@音频N` when splitting a story across multiple segments.
- **Always audit the returned audio**: SeedAudio 1.5 occasionally skips a narration sentence or tightens a pause. Listen to the generated file and sync `script_aligned.txt` to what was *actually* spoken before building captions.

## Script Structure

```text
这是一段约两分半钟的中文多人广播剧，立体声，包含……，旁白、角色对白、环境声、拟音音效与配乐同步一次生成。

【总体要求】
1. `===正文开始===` 与 `===正文结束===` 之间为剧本；【】为角色与演绎指示，〔〕为音效/环境声/配乐指示，均不朗读；其余原文逐字完整朗读。
2. 混音层次：人声始终清晰居中靠前，对白时环境声与配乐自然压低，句间空隙托起。

【角色与音色】
旁白：……
角色A：……

【声场与环境设计】
第一场，地点：……

【配乐】
开篇……；在“某句台词”后切换为……

===正文开始===
〔开头：2秒环境铺底……〕
【旁白｜温和舒缓】原文第一句。
〔音效：具体拟音，与上一句句尾衔接〕
【角色A｜惊喜微颤】“台词内容。”
〔转场：转场音效……〕
===正文结束===
```
