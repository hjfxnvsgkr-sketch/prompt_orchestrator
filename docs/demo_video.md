# Demo Video Notes

## Video link
- (YouTube / Vimeo / other public link goes here for App Review)

## Recording script (macOS App Store demo)
1. Launch app: `open /Applications/PromptOrchestrator.app` (or dev build under `desktop/dist/PromptOrchestrator.app`).
2. In kiosk header, confirm API URL = `http://localhost:8060` → Save.
3. Worker Control:
   - API URL: `http://localhost:8060`
   - Worker ID: `desktop-worker`
   - Modalities: `visual`
   - Image API Key/Endpoint: paste your own provider key + optional endpoint (mask key visually).
   - Click “Save & Start Worker”; ensure no error message.
4. Submit prompt:
   - In “Prompt Text”, enter 1–2 visual prompts (e.g., “cute jungle animal illustration for kids, 1024x1024, bright colors”).
   - Click “Submit Prompt”.
5. Show queue progress in “Recent Jobs”: job moves from queued → in_progress → completed.
6. Optional: refresh `/health` in browser (`http://localhost:8060/health`) to show `{"status":"ok"}`.
7. Close with a quick UI pan (settings, worker panel) and quit the app.

## App Review usage
- Use this link in App Store Connect → App Review Information (supports demo/feature proof).
