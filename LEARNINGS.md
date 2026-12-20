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

## Step 3: Requirements files

- Runtime dependencies (needed to run the app) and dev dependencies (only for testing/building) live in separate files, like `dependencies` vs `devDependencies`.
- `-r other.txt` inside a requirements file includes that file, so dev = runtime + test tools with no duplication.
- Pin with `==` so every machine installs the same versions; Python has no automatic lock file like `package-lock.json`.
- `pip install` also installs sub-dependencies (pytest brings pluggy, iniconfig, ...), but only top-level packages go in the file.
- Production installs `requirements.txt` only; your machine installs `requirements-dev.txt`.
