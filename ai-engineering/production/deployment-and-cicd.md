# Deploying an AI service: Docker, Cloud Run and CI/CD

**Source:** FDE course, Saturday build day (deployment to Google Cloud Run, Docker versioning and CI/CD patterns). Instructor Sameer Dubey.

How a backend moves from a laptop to production, first by hand and then the way real teams automate it. The example is a FastAPI agent backend deployed to Google Cloud Run. The ideas carry over to AWS (see [AgentCore Runtime](../cloud/amazon-bedrock/agent-core-runtime.md)).

## The manual path

```mermaid
flowchart LR
    C[Code] --> D[Docker image on your machine]
    D --> T[Tag with the registry path and a version]
    T --> R[(Artifact Registry)]
    R --> CR[Cloud Run service]
    B[Billing account] -.-> P[Cloud project]
    P --> R
    P --> CR
```

- **Project:** a Google Cloud project owns the resources (Cloud Run, Artifact Registry, compute) and is linked to a billing account. Cloud Run charges that account.
- **Registry path:** a Docker Hub image is `docker.io/<user>/<image>`. An Artifact Registry image is `<region>-docker.pkg.dev/<project>/<repository>/<image>:<tag>`.
- **Steps:** build the image, authenticate Docker to Artifact Registry, tag the image with the registry path, push it, then run the Cloud Run deploy command with the right port. Finally move environment variables that hold keys into secrets.
- **Doing this by hand is slow and error prone** when many people ship often. Automation is the point of CI/CD.

## Rules for a good image

1. **Copy only the files you need.** Use a `.dockerignore` for tests, markdown files, `.env` files, logs, `.git` and virtual environments. Do not ship the Gradio front end or experiment files.
2. **No secrets inside the image.** Pass keys as environment variables, and in the cloud use the secret manager (in Cloud Run, move values from variables to secrets). Rotate keys, and keep more than one so you can swap without downtime.
3. **Tag versions properly.** Do not call everything `latest`.
4. **Test locally first.** Run the container, open the API docs page and send a request before pushing.
5. **Deploy the backend only.** Front end and back end live on different systems.

A typical Dockerfile: install system libraries, copy `requirements.txt` first and install it, copy the rest, create the data folder, expose the port (8000 here) and start `uvicorn` on `0.0.0.0`. Copying `requirements.txt` first lets Docker reuse the cached install layer when only code changes (my addition).

Data: in the exercise the database file was baked into the image. That is fine for practice. For real use, keep data in a hosted database and reach it through an API or connection string (for example Supabase for Postgres and Upstash for Redis).

## Image tags and versions

A tag is a label that points to an image digest (a hash of its content). Tagging does not copy or rename an image. It adds another pointer to the same hash.

```mermaid
flowchart LR
    V1[tag v1] --> H1[(digest AA...)]
    V2[tag v2] --> H2[(digest BB...)]
    L[tag latest] -.->|moved from v1 to v2| H2
```

- If you always build `app:latest`, each new build takes the name and the old image loses its tag. You cannot roll back.
- Tag each build with a version or commit SHA (`v1`, `v2`, `3f2a9c1`). Then move `latest` to the one you want in production. Re-tagging `latest` moves the pointer. The old version still exists under its own tag.
- Check you can see several versions side by side in the registry.

## What CI/CD automates

- **Branches:** the main branch holds the code running in production. A developer works on a branch, opens a pull request (PR), and the change merges to main after checks and review.
- **CI, continuous integration:** on each change, build the image and run tests. Output: a deployable version.
- **CD, continuous deployment (or delivery):** push that image to the registry and deploy it.
- A human still writes the code and approves it. Everything between should be automatic.

**Where to run it (options discussed)**

| Option | What it is | Note |
| --- | --- | --- |
| Cloud Run connect repository | Cloud Run watches a Git repo, builds the image and deploys on a change | Easiest, but least flexible for tests |
| Cloud Build | Google Cloud's build service, steps defined in a `cloudbuild` YAML file: repo to watch, tests, push, deploy | Good for complex tests |
| GitHub Actions (also GitLab CI, Bitbucket) | A YAML file in the repo runs on the host's own machines | Great for simple tests. Deploying to Google Cloud needs permissions set up first |
| Webhook trigger | A Git event calls an HTTP endpoint that starts the pipeline | Common with self-hosted clouds, less so on Google Cloud |
| Cloud Deploy | Promotes a build through environments: staging, tests, then production | Best when you use a staging environment |

You can combine them. A sensible split is basic tests in GitHub Actions and complex tests in Cloud Build, with Cloud Deploy for promotion. On a managed cloud, prefer its own tools because they are more robust. Git-hosted pipelines suit self-hosted clouds.

## Three deployment patterns

```mermaid
flowchart LR
    PR[Pull request] --> CI[CI tests: unit, API, evals, Docker build]
    CI --> RV[Human review]
    RV --> M[Merge to main]
    M --> IMG[Build image, push to registry]
    IMG --> ST[Staging: system, load and stress tests]
    ST --> AP{Human approval}
    AP --> PROD[Production]
```

1. **Simple:** developer opens a PR, CI runs basic tests and builds the image, merge to main, push to the registry, deploy to production.
2. **With review:** the PR also runs unit tests, API tests, evals and a Docker build check. A human reviews the code (neatness and design) before merging. Then the same build, push and deploy.
3. **With staging (the right way for real systems):** after the merge, deploy to a staging environment that mirrors production. Run deployed system tests, stress tests and load tests. Only if they pass, and after optional human approval, promote to production. Cloud Build handles the build and tests. Cloud Deploy handles the promotion.

Do not push straight to production. People who do so are often the ones who regret it.

**Example from finance:** code ran in a lower environment (a silver layer) for two to three months before promotion to the final layer, because mistakes touch customers and regulators audit changes.

**What counts as a test, and when.** Unit and sanity tests (are the LLM keys defined, do the key packages import, does the API start) run before or while building the image. Deployed system tests, load tests and regression tests run in staging against the running service. Evals fit here too: see [regression harness](../evals/evals.md#regression-harness).

## Why Docker helps you scale

**Source:** Cohort session (2026-10-13), a side discussion.

A laptop you set up by hand (install the OS, Python, the database, copy the data, set passwords, start the server) is hard to repeat ten times. A **Dockerfile** is the written recipe: start `FROM` a base image (an OS, or an OS plus Python or PyTorch), then copy files and run the install steps. If any step fails, the image does not build, so every copy is the same.

```mermaid
flowchart LR
    C["Clients"] --> LB["Load balancer"]
    LB --> A["Server A<br/>same image"]
    LB --> B["Server B<br/>same image"]
    LB --> D["Server C<br/>same image"]
```

- **Scale out:** run several copies of the same image and put a **load balancer** in front. Clients talk to the balancer, not to one machine.
- **Autoscaling and its trap:** the instructor scaled on CPU use. It was a poor signal, because launching a new instance took three or four minutes, and a burst of users could hang the fifth person. Pick a better signal, or keep spare capacity.
- **Orchestrator:** when you run several kinds of service, you need something to start, kill and replace containers and connect them. That is **Kubernetes**, which one participant called the current standard. It restarts a failed container and scales the count up and down.
- **Alternative:** a bootstrap or user-data script that sets up each new server also works. Docker is not the only way, but it is the repeatable one.

**Two of my corrections.** A Dockerfile builds an **image**, and the platform runs **containers** from it. The session blurred "Docker launches the hardware" with what an autoscaler or orchestrator does. The image only describes the software.

## Gotchas

- **Mac and ARM:** an image built on an Apple Silicon Mac is for ARM. Cloud Run needs a Linux x86-64 image, so the deploy fails. Build with `docker buildx build --platform linux/amd64`. It is slow the first time.
- **Cost:** a running Cloud Run service uses credits. Stop or delete it when you finish practising.
- **Wrong tag at deploy time:** deploy the version tag, not whatever `latest` happens to be.

## Check yourself

| Question | Short answer |
| --- | --- |
| Why not tag every image `latest`? | The new build overwrites the old, so you cannot roll back. Tag versions and move `latest` deliberately |
| What does `docker tag` actually do? | Adds another name pointing to the same image digest. It does not copy or rename the image |
| What are CI and CD? | CI builds and tests each change. CD pushes the image to the registry and deploys it |
| Name three ways to trigger a pipeline | Cloud Run repo connection, Cloud Build, GitHub Actions, webhooks, Cloud Deploy |
| Why use a staging environment? | To run system, load and stress tests on something production-like before real users see it |
| What goes in `.dockerignore`? | Tests, docs, `.env`, logs, `.git`, virtual environments, and anything not needed at run time |
| Where do API keys go? | Secret manager or environment variables at run time, never inside the image |
| Why did the Mac build fail on Cloud Run? | It was built for ARM. Rebuild with buildx for `linux/amd64` |

## Notes

- **Corrections to what was said.**
  - Cloud Build and Cloud Deploy are separate Google Cloud services, not part of Cloud Run. Cloud Run's repository connection uses Cloud Build behind the scenes.
  - "If the Docker image fails, the merge to main will roll back" is not how it works. A failing check blocks the merge (through branch protection). A merge is not rolled back.
  - The session first said tests run before the Docker build, and then agreed that regression tests run after the image exists. I split them: fast checks before or during the build, deployed system tests in staging.
  - The session called tagging an image `latest` a "rename". It adds a pointer, which the session also explained correctly.
  - The session said Git-hosted pipelines "always run into permission problems" on Google Cloud. The usual fix is to grant a narrowly scoped service account, ideally through workload identity federation (my addition).
- **Added by me:** the diagrams, the Dockerfile layer-caching reason, the gotchas section, the Check yourself table.
- **Garbled in the transcript and read as:** "Artifix" is Artifact Registry, and "Cloud Run does not support AMD" is an x86-64 (amd64) versus ARM mismatch.
- **Left out:** the quiz, requests to turn cameras on, the walk-through of who finished and the logistics of sharing links and files. The live deploy at the end failed on the Mac image mismatch, and the session closed without a working deployment.

---

[Production](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
