# Sole-Mate

Mobile-first research prototype for computer-vision footwear sorting, derived from CV-Waste-Everywhere. Images are processed locally; no image upload is implemented.

## GitHub Pages

Repository Settings → Pages → Build and deployment → Source: **GitHub Actions**. Push to `main` or run **Sole-Mate Pages** manually. Expected project URL: https://avawleoben.github.io/Sole-Mate/ (subject to Pages settings).

The workflow publishes a preview if no `.pt` checkpoint is present. Camera/photo preview works, but classification is disabled. It never substitutes a household-waste model. A checkpoint that fails validation blocks deployment.

## Enable footwear inference

1. Place a trained Ultralytics YOLO **detection** checkpoint in `models/` (one checkpoint, or select `model_path` manually).
2. Populate `web/config.json` with the exact checkpoint class names and order. The empty default is intentional. Example class object (illustrative only): `{"prompt":"sneaker","de":"Sneaker","en":"Sneaker"}`. Optional `destination` and `advice` objects have `de` and `en` strings; only add verified sorting guidance.
3. Push. CI exports float32 TFLite at 640×640, checks numerical agreement, packages the site, and runs browser tests. The browser test checks forced CPU and automatic backend selection (which may fall back to CPU); it does not guarantee GPU availability on every device.

## Local development

Run `python -m http.server 8000` and visit `http://localhost:8000/web/` for the preview. For a trained build, use the packaged `site/` output. Camera access requires HTTPS or localhost.

`node scripts/capture_state_test.mjs` runs mocked runtime regression tests without dependencies. Browser tests require Playwright (`npm install --no-save --no-package-lock playwright@1.56.1`, `npx playwright install chromium`). Package `web/` into `site/` before running `node scripts/preview_test.mjs`; `node scripts/capture_test.mjs` runs the mocked camera flow. Real-model `node scripts/browser_test.mjs` requires exported files in `site/models/`.

## Validation status

Source syntax, checkpoint-free selection and mocked runtime state tests passed locally. Chromium navigation was blocked by the execution environment, so visual and browser tests remain unverified locally. No checkpoint was supplied, so numerical export and real inference were not run. GitHub Pages deployment has not been executed against the remote repository.
