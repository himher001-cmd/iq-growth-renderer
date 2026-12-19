# IQ Growth renderer

Renders the IQ Growth curiosity quiz Shorts (1080x1920, about 20 to 25 seconds).

n8n starts `.github/workflows/render.yml` with a quiz job as JSON. The job:
1. makes the narration with OpenAI text-to-speech,
2. makes the picture with OpenAI images (cartoon) or Pexels (photo),
3. renders the video with `render/quiz.py`,
4. posts the MP4 back to the n8n webhook.

## Secrets (Settings > Secrets and variables > Actions)
- `OPENAI_API_KEY`
- `PEXELS_API_KEY`
- `N8N_WEBHOOK_URL` (production URL of the "IQG 2. Review" webhook)
- `WEBHOOK_SECRET` (any long random string, also saved in n8n)

## Test locally
    pip install -r render/requirements.txt
    python render/make_video.py jobs/sample.json out.mp4 --offline

## Job format
See `jobs/sample.json`. Text between asterisks is highlighted. `options` has 2 or 4 entries.
`visual.type` is `cartoon` (uses `subject`) or `photo` (uses `query`).

Font: Poppins (SIL Open Font License).
