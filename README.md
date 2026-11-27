# jp-goo-lp, UK (branch goo-uk)

Jackpot landing, United Kingdom: "Spin & win your slots bonus, 200% + 100 FS".
Published at `/uk/` on the same Pages site as the AU page (`main`, site root)
and the Italian page (`goo-italy`, `/it/`).

One spin, the wheel always stops on 200% + 100 FS, then CLAIM BONUS opens
sign-up on the casino:
`https://jack-pot-uk.top/en?modal=signUp&btag=3217_14252_996c8bda-a492-4e60-8c89-69ad9319434d`.
There is no registration form and no IT platform connection on this page
(the AU page on `main` has both).

Design: Figma `2MyylxdZblfGnf05nQacUz`, section `128:1956` (AU · Wheel of
Fortune), with UK wording: slots instead of pokies, UK flag, "WELL DONE! YOU WON".

Plain HTML, CSS and JavaScript. No build step, no Node.

```bash
python -m http.server 8000      # http://127.0.0.1:8000
python tools/check.py           # smoke at 390/320/1440 + the sign-up links
```

## Files

| file | what |
|---|---|
| `index.html` | the page: header, hero, wheel, footer, the win `<dialog>` |
| `css/main.css` | all styles; colours are the `:root` variables at the top |
| `js/app.js` | wheel spin, countdown, win dialog |
| `tools/check.py` | the one check (Playwright) |

## Behaviour

- **Wheel.** Only the disc turns: five turns plus up to 18 degrees, so it lands
  inside segment 1 (200% + 100 FS) every time. Reduced motion: no spin, the win
  dialog opens after 300 ms.
- **After the spin** the main button reads "CLAIM BONUS" and, like the button
  in the win dialog, opens the sign-up link. The header has only the logo (no language pill, no Log in).
- **Countdown.** Decorative: starts at 23:59:59 on every load.
- **Cache.** Every change to `css/main.css` or `js/app.js` bumps the `?v=` on
  both references in `index.html` (one shared value, e.g. `?v=20261127.1`).

## Open

- Footer legal text: the page shows "18+ only. Please gamble responsibly."
  until Jackpot's UK licence text arrives.
- No analytics: on `main` they came from IT's landing response.
