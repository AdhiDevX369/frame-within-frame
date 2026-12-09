# Frame Within Frame

Build scroll-driven websites that fly the visitor *through* a chain of still images, each one hiding the next inside a frame at its centre (a window, a mirror, a doorway, a stage). No video, no cuts.

Includes two skills:

- **frame-within-frame**: plans the chain, generates each scene with Nano Banana 3 on OpenRouter by outpainting around the previous one, measures every join, renders the flight on one canvas, and checks smoothness with numbers.
- **scroll-craft** by Nate Herk (MIT, bundled unchanged): premium scroll-site design and the visual test harness that frame-within-frame builds on.

## Requirements

- An OpenRouter API key in a `.env` file in your project (`OPENROUTER_API_KEY=...`). Never commit it. About $0.055 per 2K image; a five-scene site costs roughly $0.30 to $0.40.
- Node.js 18+ and Python 3.10+ for the bundled scripts.

## Install

```
/plugin install frame-within-frame --marketplace AdhiDevX369/frame-within-frame
```

Or add it from the Claude directory once listed.

## Use

Ask Claude Code for a scroll website "where you walk into the picture", or name the skill: "use frame-within-frame to build ...".

Full guide and example site: https://github.com/AdhiDevX369/frame-within-frame
