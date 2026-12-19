# IQ Growth renderer

Renders the IQ Growth curiosity quiz Shorts (1080x1920, about 20 to 25 seconds).

n8n starts `.github/workflows/render.yml` with a quiz job as JSON. The job:
1. makes the narration with Kokoro, a free open-source voice that runs on the GitHub machine,
2. finds the picture on Pixabay (cartoon illustrations) or Pixabay photos (Pexels optional), all free,
3. renders the video with `render/quiz.py`,
4. posts the MP4 back to the n8n webhook.

## Secrets (Settings > Secrets and variables > Actions)
- `PIXABAY_API_KEY` (free, pixabay.com/api/docs)
- `PEXELS_API_KEY` (optional; Pixabay photos are used without it)
- `N8N_WEBHOOK_URL` (production URL of the "IQG 2. Review" webhook)
- `WEBHOOK_SECRET` (any long random string, also saved in n8n)

## Test locally
    pip install -r render/requirements.txt
    python render/make_video.py jobs/sample.json out.mp4 --offline

## Job format
See `jobs/sample.json`. Text between asterisks is highlighted. `options` has 2 or 4 entries.
`visual.type` is `cartoon` (Pixabay illustration of `subject`) or `photo` (Pexels photo of `query`).
Optional: repo variable `TTS_VOICE` picks the Kokoro voice (default `af_heart`).

Font: Poppins (SIL Open Font License).
