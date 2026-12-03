Sole-Mate 0.1.3 — targeted letterbox update
Apply over square-input reticle patch and reticle test fix. Copy web/ and scripts/ into repository root, overwriting matching files. No export or model changes.
Camera and photo share the 640x640 canvas. Full source is resized proportionally and padded with RGB 114. Odd padding places extra pixel on right/bottom. Browser canvas interpolation is not guaranteed pixel-identical to OpenCV INTER_LINEAR. Confidence is shown as rounded percent.
Local: node scripts/capture_state_test.mjs passed all ten groups; JS syntax checks passed. Playwright unavailable locally; run existing CI browser tests. Real model parity and physical camera testing outstanding.
