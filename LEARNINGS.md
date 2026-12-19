# Learnings

## Step 1: .gitignore

- Never commit secrets (`.env`); once pushed, a key must be treated as leaked and rotated.
- Never commit what can be rebuilt: installed packages (`venv/`, `node_modules/`) and generated files (caches, `dist/`).
- A pattern ending in `/` matches only folders, at any depth in the repo.
- `.gitignore` only affects untracked files; a file already committed stays tracked until `git rm --cached`.
- `git check-ignore -v <path>` shows which rule ignores a file, which helps with debugging.
