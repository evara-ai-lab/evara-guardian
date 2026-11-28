# evara-guardian (trial)

Reviews open lesson pull requests in `evara-ai-lab/evara-lessons`.

- Runs every hour from **this** repo (admins only), or with **Actions → guardian → Run workflow**.
- Reads PR files through the GitHub API as text. It never checks out or runs PR code.
- Posts one comment per new commit and sets the status `evara/guardian` (✅ / ❌).
- Rule checks: 5 fields, author folder, author name, client data, text that tries to steer an AI.
- AI review (Claude) runs only when the `ANTHROPIC_API_KEY` secret exists.

## Secrets (Settings → Secrets and variables → Actions)

| Secret | What | Required |
|---|---|---|
| `LESSONS_TOKEN` | Fine-grained token, resource owner `evara-ai-lab`, repo `evara-lessons` only. Permissions: Pull requests **Read and write**, Commit statuses **Read and write**, Contents **Read** | Yes |
| `ANTHROPIC_API_KEY` | Key from the **development** Console organization | Later |
