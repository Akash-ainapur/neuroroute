# NeuroRoute — SNH'26 submission package

Everything for the submission, in one place.

| File | What it is |
|---|---|
| `NeuroRoute_SNH26_submission.pptx` | Presentation deck (18 slides, fonts embedded, speaker notes) |
| `NeuroRoute_SNH26_submission.pdf` | Same deck as PDF |
| `videos/neuroroute_promo.mp4` | 30-second promo with voiceover |
| `videos/neuroroute_explainer.mp4` | 3 min 23 s architecture explainer for the judges |

Rebuild the deck: `node build_deck.js` (with `NODE_PATH=./node_modules`), then `./finalize.ps1` to embed fonts and export the PDF.
The video sources are in `../promo/` (Remotion + ElevenLabs).
