# Sole-Mate

Mobile-first footwear recognition using locally exported CV Waste Studio LiteRT models. Images are processed on-device. Predictions are experimental, not verified recycling advice.

## Deploy

Place exactly one native FP32 640×640 NCHW Ultralytics LiteRT detection export directly in `models/`, together with `classes.json` (ordered class names). The export must include Ultralytics metadata; its class order must match the JSON. Nested utilities and PyTorch checkpoints are ignored. No model conversion or graph modification occurs in CI.

GitHub Actions validates the tensor shapes, metadata and class count, runs a CPU smoke test, copies the model byte-for-byte under a SHA-256-based filename, and runs browser tests before deploying GitHub Pages. No model produces a preview-only site. Multiple models or invalid packages fail deployment. Configure Pages to use GitHub Actions.

## Local checks

```sh
python -m pip install -r scripts/requirements.txt
python scripts/deploy_model.py
node scripts/capture_state_test.mjs
python scripts/test_model_config.py
npm install --no-save --no-package-lock playwright@1.56.1
npx playwright install chromium
node scripts/preview_test.mjs
node scripts/capture_test.mjs
node scripts/browser_test.mjs
```

Serve `site/` with `python -m http.server 8000`. Camera access requires HTTPS or localhost. The browser uses the existing 640×640 letterbox canvas, reticle overlay, confidence display and CPU/WebGPU runtime. Browser smoke tests do not establish numerical parity on real photographs.
