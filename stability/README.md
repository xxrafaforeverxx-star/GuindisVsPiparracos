# V2.26 — Security & Stability
- The original game rules, styles, assets and historical patch remain intact.
- The final build stage validates saved state, protects script execution with CSP, isolates cache releases and avoids forced activation during a game.
- Legacy unversioned script/style aliases remain available for older clients but are excluded from offline precaching.
- Every release runs syntax checks and regression tests before GitHub Pages deployment.
- Rebuild from the original ZIP using the workflow. Roll back to commit 6c23c8c (V2.25.28) if required.
- HTTPS enforcement, 2FA and secret scanning are repository/account settings to verify separately. Never put credentials in the client.
- Local saved games stay in the same browser storage key; an invalid game is discarded with a notice instead of rendering untrusted data.
