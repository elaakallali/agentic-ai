# Shared AFI site: Dalila and Touhemi

Both assistants run in this Angular application at http://127.0.0.1:5173. Use the top navigation or direct links `/#/dalila` and `/#/touhemi`. Switching sections preserves their state. Dalila dictation stops and finalizes in its draft when leaving that section. Component styles are isolated to avoid cross-section layout changes.

Touhemi uses the same FastAPI backend under `/api/v1/touhemi` for document import, original download, keyword search and local Ollama status. Its persistent data lives under `data/touhemi` in the repository root. AI-generated procurement answers and OCR are not connected yet. See `docs/touhemi.md` for scope and next steps.

# Dalila Angular interface

Angular 21 standalone application. Sample chat and land search work without a backend. Local Whisper dictation requires the FastAPI backend.

From the repository root, run `npm install`, then `npm run dev`.
Open http://127.0.0.1:5173. Use `npm run build` and `npm run typecheck` to validate changes.

## Included

- Responsive desktop workspace and mobile Conversation / Land tabs.
- Local sample chat, region/area filtering, loading and empty/error states.
- Lot detail dialog with keyboard focus handling, Escape and focus restoration.
- French, English and Arabic UI with RTL. Tunisian options use the French/Arabic UI and limited scripted replies; they are not a language model.
- AFI service entry points and expandable provenance for sample replies.

All lots are fictional. Availability and prices are unverified. The budget input is disabled until pricing rules are confirmed. Parcel graphics are illustrations, not maps or actual geometry.

## Dictation and Send

The microphone sends cumulative audio previews every four seconds to the same-origin `POST /api/v1/voice/transcribe`. FastAPI uses downloaded multilingual Whisper large-v3-turbo with faster-whisper, CPU INT8, four CPU threads and one shared model instance. Runtime loading uses an explicit local directory and `local_files_only=True`; there is no cloud fallback, API key or external transcription request. First setup requires internet for packages and model weights.

One preview runs per browser at a time; the backend skips previews while the model is busy and serializes final inference. CPU processing may take longer than the four-second interval, especially as the recording grows. This is periodic batch transcription, not word-by-word streaming. Stop sends the complete recording for a final pass. The request timeout is three minutes. Each response replaces provisional text without joining guessed fragments. No-speech results retract uncertain previews; other errors preserve the draft for review.

Browser and server energy checks reject silence. Server-side FFmpeg decodes the audio for this check; faster-whisper also uses Silero VAD and confidence thresholds. These are heuristics, not guarantees: noise can still cause guesses and quiet speech can be rejected. Evaluate Derja/French with real speakers. A repeated dictation replaces the previous dictated portion if the draft has not been edited; Clear text removes an old saved draft.

Nothing submits to chat automatically. Send stays disabled during recording/transcription. Text remains editable after Stop. The latest recording stays in browser memory for playback and is cleared on reset, navigation or another recording. Drafts use sessionStorage in the current tab. The backend closes temporary uploads after processing and does not save audio or transcripts. Recording is limited to 60 seconds / 8 MiB, and chat input to 500 characters. Auto is recommended for mixed Derja/French; ar, fr and en hints remain available.

### Local setup (from the repository root)

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\backend\.venv\Scripts\python.exe backend/scripts/download_whisper.py
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Create the environment first with `python -m venv backend/.venv` if needed. FFmpeg must be on PATH (`winget install Gyan.FFmpeg` on Windows, then restart the terminal). Downloaded weights live in `backend/models/whisper-large-v3-turbo` and are excluded from Git. `WHISPER_MODEL_PATH` defaults to `models/whisper-large-v3-turbo`, relative to backend; absolute paths are also accepted. Models load once on first use and remain in RAM until backend shutdown. To move to another offline computer, copy the complete model directory and install the dependencies there.

Open http://127.0.0.1:5173 and use the microphone as before. No API key is required. Run `npm --workspace frontend run test:speech` for controller tests and `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_voice.py -q` for backend tests. Synthetic audio can verify the pipeline, but does not establish physical microphone or Derja accuracy.

## Backend handoff

`src/types/api.ts` follows the snake_case fields in `../contracts/openapi.yaml`.
`src/app/services/dalila.service.ts` centralizes requests. Change `API_CONFIG.useMock` to false only after validating the backend and set its `baseUrl`. Voice uses the same-origin /api path through proxy.conf.json in development; configure an /api reverse proxy for deployment.
Never add model API keys to browser code. Database status interpretation and price calculations belong to the backend.

## Manual verification

1. Send `Je cherche un terrain à Sousse de 3000 m²`: exactly the fictional Sousse lot appears.
2. Search with minimum area 10000: an empty state appears; Clear restores examples.
3. Open a lot, close with Escape, and confirm focus returns to its button.
4. Select Arabic: interface labels and document direction switch to RTL; prior messages retain their original language.
5. At 390px width, switch Conversation / Land tabs; neither panel should overflow horizontally.
6. Reset while waiting for a reply: the stale reply must not reappear.

Branding uses AFI blue/cyan, Arial typography, the supplied AFI logo and the original Dalila mascot. Asset provenance is recorded in `public/brand/README.txt`. Fonts and branding images are served without third-party font requests.
