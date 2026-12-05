# Hugging Face Space publishing — OIDC setup

This repository publishes the public Gradio Space from `huggingface-space/` to:

`https://huggingface.co/spaces/securesupplies/secure-supplies-agent-network`

## One-time Hugging Face setup

1. Sign in to the Hugging Face account `securesupplies`.
2. Create a **public Space** named `secure-supplies-agent-network` with the **Gradio** SDK if it does not already exist.
3. Open the Space's **Settings → Trusted Publishers**.
4. Add a trusted publisher with:
   - Provider: **GitHub Actions**
   - Repository: `Secure-Supplies/securesupplies-agent-network`
   - Branch: `main`
   - Workflow: `sync-huggingface-space.yml`
5. Keep the publisher scoped to this Space. Do not enable Inference Providers or broader account-level permissions for this publishing workflow.

## GitHub workflow

The workflow `.github/workflows/sync-huggingface-space.yml` requests GitHub's OIDC identity token and exchanges it for a short-lived Hugging Face token scoped to the Space. It uploads only the contents of `huggingface-space/`.

No long-lived `HF_TOKEN` GitHub secret is required. The workflow uses:

`HF_OIDC_RESOURCE=spaces/securesupplies/secure-supplies-agent-network`

The Space must exist and the Trusted Publisher claims must match before the workflow can publish successfully. After merging the workflow change to `main`, run **Sync Secure Supplies Agent Network to Hugging Face** once with workflow dispatch, then confirm the Space reaches **RUNNING**.

## Security and operating boundaries

- No account-wide Hugging Face token is stored in GitHub.
- The publisher is limited to the named Space, main branch and named workflow.
- No inference billing permission is requested.
- The Space contains public onboarding information only; no customer records, credentials, private supplier information or commercial commitments.
- A successful GitHub upload is not proof that the Gradio runtime is healthy; verify the Space build and runtime separately.
