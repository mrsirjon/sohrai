# Deploy Sohr.ai speech-to-text on Google Cloud Run

Cloud Run runs the container only while a request is being handled and scales to zero afterwards, so an
invite-only app usually stays inside the monthly free tier. Training and benchmarks stay on Vast.ai.

## One-time setup
1. Create a Google Cloud account and project. A billing account with a card is required even for the free tier.
2. **Set a budget alert first:** Billing -> Budgets & alerts -> budget of $1 with email alerts at 50 % and 100 %.
3. Install the Google Cloud CLI on your PC, then:
   ```
   gcloud auth login
   gcloud config set project <your-project-id>
   gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
   ```
4. Store your Hugging Face token as a secret (read access is enough):
   ```
   echo -n "hf_..." | gcloud secrets create hf-token --data-file=-
   ```

## Convert the model once
```
bash convert_and_upload.sh mrsirjon/sohrai-whisper-small-sat-v3 mrsirjon/sohrai-whisper-small-sat-ct2
```
Start with **whisper-small** (about 250 MB at int8). large-v3 is about 1.6 GB and much slower on 2 CPUs.

## Deploy (from this folder)
```
gcloud run deploy sohrai-stt --source . --region asia-south1 \
  --cpu 2 --memory 4Gi --min-instances 0 --max-instances 2 --concurrency 2 --timeout 300 --cpu-boost \
  --allow-unauthenticated \
  --set-env-vars MODEL_REPO=mrsirjon/sohrai-whisper-small-sat-ct2,API_KEYS=<key1>,<key2>,THREADS=2 \
  --set-secrets HF_TOKEN=hf-token:latest
```
- `--min-instances 0` is what keeps it free when idle. The first request after idle waits for a cold start
  (download + load, roughly 20-40 s); later requests are fast.
- `--max-instances 2` caps your worst-case bill.
- `API_KEYS`: one random key per invited user (`python -c "import secrets;print(secrets.token_urlsafe(24))"`).
- Region: the free tier is priced at us-central1 rates and applies to Tier 1 regions; check that your region
  is Tier 1 on the Cloud Run pricing page, or use `us-central1`.

## Test
```
curl -X POST -H "X-API-Key: <key1>" -F "file=@clip.wav" https://<service-url>/transcribe
```

## How far the free tier goes
Request-based billing gives 180,000 vCPU-seconds and 360,000 GiB-seconds free per month. With 2 vCPU and
4 GiB, that is about 25 hours of busy instance time a month. At the speed whisper-small int8 usually manages
on 2 cores, that covers many hours of transcribed audio. Measure your real speed with
`python -m sohrai_asr.cpu_speed` and watch the Billing page during the first week.

## The rest of the app
- **Review panel and Telegram bot** are light: the always-free `e2-micro` VM (1 per month, US regions only)
  can host them. It is too small for the speech model itself.
- **Static pages** (sohr.ai, adiva.si) stay on GitHub Pages.
