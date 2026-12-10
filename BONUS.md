# Extra credit checklist (maximum 15 points)

## 1. Run metrics (+5)
Run the normal Docker command in README. Inspect `cat output/metrics.json`. Commit a copy as evidence if desired (do not commit credentials).

## 2. Publish to GHCR (+5)
From WSL, after building the image, set your actual lowercase GitHub username:

```bash
export GH_USER=YOUR_LOWERCASE_GITHUB_USERNAME
read -rs -p 'GitHub classic token (write:packages): ' CR_PAT; echo
printf '%s' "$CR_PAT" | docker login ghcr.io -u "$GH_USER" --password-stdin
unset CR_PAT
docker tag wine-etl:1.0.0 ghcr.io/$GH_USER/wine-etl:1.0.0
docker push ghcr.io/$GH_USER/wine-etl:1.0.0
```

In GitHub Packages settings, make the package public. Replace the placeholder below with your actual username and add the concrete command to README. Verify the pull/run on a clean machine (no build):

```bash
mkdir -p output
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/YOUR_LOWERCASE_GITHUB_USERNAME/wine-etl:1.0.0
```

## 3. EC2 execution (+5)
Use an authorized EC2 instance with Docker installed, as in Lab 09. SSH using the instance's actual username and key. On the instance, run the public GHCR image (replace username):

```bash
mkdir -p ~/wine-run/output
cd ~/wine-run
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/YOUR_LOWERCASE_GITHUB_USERNAME/wine-etl:1.0.0
cat output/alcohol_summary.csv
cat output/metrics.json
```

If Docker requires elevated privileges, use `sudo docker`. Save a screenshot showing the EC2 terminal, successful execution and saved output to `evidence/ec2-run.png` in the repository. Do not expose keys or tokens. Stop the instance when finished if appropriate for your account.

## 4. Optional MongoDB Atlas (+5; backup option)
Use a dedicated database and database user with write permission. Allow the running machine's IP in Atlas network access. Copy `.env.example` to `.env` and replace placeholders with your actual URI (URL-encode special characters in credentials). Do not commit `.env`.

```bash
cp .env.example .env
# Edit .env with your actual connection settings before running.
mkdir -p output
docker run --rm --env-file .env -v "$(pwd)/output:/app/output" wine-etl:1.0.0 python pipeline.py --database
```

Verify summary documents in `wine_etl.alcohol_summary` in Atlas and save a redacted screenshot. The pipeline upserts group IDs and deletes stale groups in this dedicated collection; never point it at a collection containing unrelated data. The file is still saved. Database loading is optional and requires a live connection. It has not been integration-tested here.

Recommended bonus route: metrics + GHCR + EC2. Database loading is an alternative if one of the other bonuses is unavailable. The rubric caps bonus credit at 15.
