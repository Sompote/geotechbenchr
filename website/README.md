# geotechbench.github.io

Static site for GeoTechBench: plain HTML, CSS and JavaScript, no build step.

| File | Role |
|---|---|
| `index.html` | the page |
| `style.css` | one token layer (light and dark) and the components |
| `app.js` | leaderboard table, filters, method bars, copy buttons |
| `data.js` | leaderboard rows and item counts, generated |
| `build_data.py` | writes `data.js` from `../leaderboard/entries/*.json` plus the community rows it lists |

After a new leaderboard entry or a new community row, run `python3 website/build_data.py` from the
repository root and copy the folder to the `geotechbench.github.io` repository. `.nojekyll` stops
GitHub Pages from running Jekyll. Preview locally with `python3 -m http.server -d website 8000`.
