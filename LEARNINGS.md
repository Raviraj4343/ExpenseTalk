# Learnings

## Step 1: .gitignore

- Never commit secrets (`.env`); once pushed, a key must be treated as leaked and rotated.
- Never commit what can be rebuilt: installed packages (`venv/`, `node_modules/`) and generated files (caches, `dist/`).
- A pattern ending in `/` matches only folders, at any depth in the repo.
- `.gitignore` only affects untracked files; a file already committed stays tracked until `git rm --cached`.
- `git check-ignore -v <path>` shows which rule ignores a file, which helps with debugging.

## Step 2: Virtual environment

- A venv is a per-project copy of Python with its own `site-packages`, like a per-project `node_modules`.
- `python -m venv venv` creates it; `venv\Scripts\activate` (cmd) turns it on for that terminal only.
- Activating only puts `venv\Scripts` first on `PATH`, so `python` and `pip` point to the venv.
- Without activation, `pip install` puts packages in the global Python, where every project shares them.
- The venv is never committed; it is rebuilt from `requirements.txt`, the same way `node_modules` is rebuilt from `package.json`.
