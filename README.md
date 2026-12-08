# FMO Beat Finder – Tehsil Gujjar Khan

A phone app that tells you **which beat you are standing in**. Pick your Union Council, tap one button, and the app uses your phone's GPS to show your sanitation beat and loader rickshaw beat.

---

## 1. Install on your phone (one time)

1. Open the link your supervisor sent you in **Google Chrome**.
   `https://<username>.github.io/fmo-beat-finder/`
2. Tap the **⋮** menu (top right) → **Add to Home Screen** (or **Install app**).
3. Tap **Add**. A **Beat Finder** icon appears on your home screen.
4. Open it once while you have internet. After that it also opens without internet.

> iPhone: open the link in **Safari** → Share button → **Add to Home Screen**.

---

## 2. Use it in the field

1. Turn on your phone's **Location / GPS**.
2. Open **Beat Finder**.
3. Choose your **Union Council** from the list. The app remembers it for next time.
4. Tap **📍 Detect my beat**.
5. When the phone asks for permission, tap **Allow** (choose "While using the app" and "Precise").
6. Wait a few seconds. The result appears.

### What you will see

| Item | Meaning |
|---|---|
| ✔ You are inside UC | You are in the UC you selected |
| **Sanitation beat** | Your beat number (e.g. B4) and the assigned worker |
| **Loader rickshaw beat** | The LR route covering this spot |
| **Nearest attendance point** | Closest attendance point and its distance |
| Map | Full map of your UC with every beat boundary and label. **Orange** = your beat, **red dot** = you (blue circle = GPS accuracy), blue dashed = LR beats, purple dots = attendance points. Tap any beat for its name and worker |
| Map buttons | **Street** / **Satellite** / **Outline** (no internet) change the background. **Full UC** shows the whole UC. **Me** zooms to you |
| GPS accuracy | ± metres. Smaller is better |

### If you see a warning
- **✘ You are NOT in (your UC)** – you selected the wrong UC. The app tells you which UC and beat you are actually in. Select the correct UC.
- **Outside all beat boundaries** – you are outside any mapped beat. The app shows the nearest beat and the distance.

---

## 3. Tips for accurate results

- Check the **GPS accuracy** line at the bottom. Wait until it is **under 30 m** before trusting the result.
- Stay outdoors or near a window. Indoors, the position can be wrong.
- Near a beat boundary, the result can flip between two beats. Walk a little into the street and check again.
- Keep **High accuracy / Precise location** switched on in phone settings.

---

## 4. Troubleshooting

| Problem | Fix |
|---|---|
| "Location error" | Turn on GPS. In Chrome: ⋮ → Settings → Site settings → Location → allow for this site. |
| Nothing happens on the button | Make sure you opened the **https** link, not a file received on WhatsApp. |
| Wrong beat or UC | Wait for better GPS accuracy. Confirm the correct UC is selected. |
| Old beats still showing | Close the app fully and reopen it while online. |
| My UC is missing | Tell your supervisor. The map data may need an update. |

---

## 5. Privacy

- The app reads your location **only on your phone** to find the beat. Your location is **not sent or stored anywhere**.
- CNIC numbers are **not** included in the app. Only the assigned worker name is shown.

---

## 6. For the supervisor / admin

### Files

| File | Purpose |
|---|---|
| `index.html` | The whole app, with beat data inside |
| `manifest.json`, `icon.svg` | Home-screen install details and icon |
| `sw.js` | Lets the app open offline |
| `template.html`, `build.py` | Used to rebuild `index.html` from the map data |

### Update the weekly pending/done beats (Monday–Saturday)

1. Drop your newly scraped `Left_Beats_...xlsx` report into `fmo-beat-finder`.
2. Double-click `update_status.bat` (or run `python fmo-beat-finder/update_status.py`). This generates a 5 KB `status.json`.
3. Upload **only `status.json`** to GitHub (**Add file → Upload files**, same name) and commit.
4. FMOs automatically see the updated red (Pending) and green (Done) beats the next time they open the app online.

### Update the beats (only when map boundaries change)

1. Put the new `operational-beats-gujjar-khan.geojson` in the folder **above** `fmo-beat-finder`.
2. Run `python fmo-beat-finder/build.py`. This makes a new `index.html`.
3. Upload the new `index.html` to GitHub (**Add file → Upload files**, same name) and commit.
4. FMOs get the update the next time they open the app online.

> Do **not** upload the original GeoJSON to a public repo. It contains CNIC numbers.

### Publish with GitHub Pages

1. Create a public repository, e.g. `fmo-beat-finder`.
2. Upload `index.html`, `manifest.json`, `sw.js`, `icon.svg`, and `README.md`.
3. Settings → Pages → Source: *Deploy from a branch* → `main` / `(root)` → Save.
4. Share the link `https://<username>.github.io/fmo-beat-finder/` with the FMOs.

### Known limits

- The map shows beat outlines only. There are no streets underneath.
- Beat names such as `B1` repeat across UCs, so selecting the UC first is required.
- Accuracy depends on the phone's GPS and the quality of the boundary data.
