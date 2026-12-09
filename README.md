# frame-within-frame

**Scroll through a shop window, into a mirror, through a door, onto a stage. No cuts, no video.**

A Claude Code skill that builds scroll-driven "infinite zoom" websites from a
handful of still images. Each scene is generated *around* the one before it, so
the next scene is always waiting inside a frame at the centre. Scrolling zooms
into that frame until it becomes the whole screen, pixel for pixel.

![The VESPERA example, first screen](media/hero.jpg)

![Seven points along the flight](media/flight.jpg)

## What's in it

| Path | What |
|---|---|
| `plugins/frame-within-frame/skills/frame-within-frame/` | **The new skill.** Asset chain with Nano Banana 3 on OpenRouter, alignment, the live canvas renderer, a smoothness check |
| `plugins/frame-within-frame/skills/scroll-craft/` | **scroll-craft** by [Nate Herk](https://github.com/nateherkai/scroll-craft), bundled unchanged (MIT). The design floor, brief, copy windows and verification harness this skill builds on |
| `examples/vespera/` | The reference build: a fictional evening-wear house, five scenes, open `index.html` |

## Install

In Claude Code:

```
/plugin marketplace add AdhiDevX369/frame-within-frame
/plugin install frame-within-frame@frame-within-frame
```

Or in one step (Claude Code 2.1.275+):

```
/plugin install frame-within-frame --marketplace AdhiDevX369/frame-within-frame
```

Or copy the two folders under `plugins/frame-within-frame/skills/` into
`~/.claude/skills/`.

Then ask for something like *"build a frame-within-frame site for my brand"*.

## You need

- An [OpenRouter](https://openrouter.ai) API key in `OPENROUTER_API_KEY` or a `.env` file (never commit it).
  The reference build cost about **$0.34**: six 2K images on `google/gemini-nano-banana-3`.
- Node 18+, Python 3 with `pillow` and `numpy`, and Chrome for the checks.

## How it works, in four lines

1. Generate the destination scene. Then, for each outer scene, shrink the last one to 1/3 on a grey canvas and ask the model to outpaint a room around it, with a window, mirror, door or stage as the opening.
2. Measure where each inner scene landed (`align.py`), then snap the rect to the image aspect so every join is pixel-identical.
3. Draw the flight live on one `<canvas>`: a geometric zoom about a fixed point, scroll mapped through a monotone cubic, eased toward the scroll position.
4. Verify contrast (scroll-craft's harness), smoothness (`smooth-check.mjs`), and look at it with the GPU on.

The full guide is in the skill's [SKILL.md](plugins/frame-within-frame/skills/frame-within-frame/SKILL.md).

## Licence

MIT. scroll-craft is © Nate Herk, MIT, see its own `LICENSE`.
