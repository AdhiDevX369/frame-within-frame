# Frame Within Frame (directory edition)

Build scroll-driven websites that fly the visitor *through* a chain of still images, each one hiding the next inside a frame at its centre (a window, a mirror, a doorway, a stage). No video, no cuts.

This edition is instructions only. When you use it, Claude writes the small helper files into your project from the skill's reference pages and shows them to you before running them. The full edition, with the helper files and the bundled scroll-craft skill, is at https://github.com/AdhiDevX369/frame-within-frame.

## Requirements

- The scroll-craft skill by Nate Herk: https://github.com/nateherkai/scroll-craft
- An OpenRouter account and API key, saved by you in a `.env` file in your project. About $0.055 per 2K image; a five-scene site is roughly $0.35.
- Python 3.10+ and Node.js 18+.

## Use

Ask for a scroll website "where you walk into the picture", or say "use frame-within-frame to build ...".

Guide: https://adithyabandara.medium.com/i-built-a-website-you-walk-into-five-ai-images-one-scroll-no-video-a748a6cdccec

## Data and privacy

- **Sent off-platform:** your image prompts and the images being extended are sent to OpenRouter (https://openrouter.ai), which routes them to Google's Nano Banana 3 model, using your own OpenRouter API key. OpenRouter's privacy policy and terms apply: https://openrouter.ai/privacy and https://openrouter.ai/terms
- **Your API key** stays in a `.env` file on your machine and is sent only to openrouter.ai. The skill never asks you to paste it into a chat.
- **Nothing else** leaves your machine. This plugin has no server of its own and the author collects and retains no data.
- **No personal data** is read or stored by the plugin.

## Support

Open an issue: https://github.com/AdhiDevX369/frame-within-frame/issues
