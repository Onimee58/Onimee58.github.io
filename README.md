# Saif's academic homepage

Static site for GitHub Pages (no build step).

## Files
- `index.html` About me
- `news.html`, `academics.html`, `experience.html`, `publications.html`
- `style.css` shared styling (accent colour is `--accent` at the top)
- `images/dp_web.png` put your photo here (square crops look best)
- `files/` optional place for PDFs

Paper titles on publications.html are short descriptions; replace them with the exact published titles.

## Publish
From inside this folder:

```bash
git init -b main
git add .
git commit -m "Initial site"
gh repo create Onimee58/Onimee58.github.io --public --source=. --remote=origin --push
```

Then in the repo: Settings > Pages > Deploy from a branch > `main` / `(root)`.
Site: https://onimee58.github.io

## Preview locally
```bash
python3 -m http.server 8000
```
Open http://localhost:8000
