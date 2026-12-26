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

## Photo
`images/dp_web.png` is used as is. To make a smaller copy that browsers load first, run this once from the site folder (needs ImageMagick; on Ubuntu: `sudo apt install imagemagick webp`):

```bash
convert images/dp_web.png -resize 600x600^ -gravity center -extent 600x600 -strip -quality 82 images/dp_web.webp
ls -lh images/
```
If the .webp is smaller than the original PNG, commit it. The page falls back to the PNG when no .webp exists.
