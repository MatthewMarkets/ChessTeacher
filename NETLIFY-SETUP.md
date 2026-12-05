# Deploy Endgame with Netlify

1. Link this repository (`MatthewMarkets/ChessTeacher`) to Netlify and use branch `main`.
2. Netlify reads `netlify.toml`: command `npm run build`, publish `dist`, Node 22.
3. After merging the setup pull request, open Netlify → Deploys and trigger a fresh deploy if it doesn't start automatically.
4. A successful deploy should contain a top-level `index.html` in the published `dist` folder.

The initial application is a prototype. The Stockfish WASM files are copied from npm during the build. The complete Lichess puzzle bundle is **not** checked in; the included empty `public/puzzles/index.json` keeps the site bootable, but puzzle training requires running `python3 scripts/puzzles.py` and committing the generated chunks or building them in CI.
