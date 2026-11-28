# Open, test, and adjust EmpowerEd Edge

## Try the new learning hub
Open `http://127.0.0.1:8080/learn` while Edge is running. Choose Everyday essentials or Create & code. Try changing the HTML example and updating its preview, or build a route with direction buttons and run it.

Use **Save my work** to keep a workshop draft on this browser. **Download my work** exports a project JSON that can be reopened in the same workshop and language on another browser. Webpages and storyboards/plans have separate readable downloads. Shared-browser users can see saved drafts; use **Clear saved copy** after exporting. Browser drafts are not included in server backups.

Workshop text and Arabic translations live in `content/workshops.json`; interactions live in `static/workshops.js`; their layout is in `static/workshops.css` and `templates/workshop.html`. Keep workshop slugs stable so saved projects still match. Restart Edge after changing workshop JSON or Python files, then refresh the browser. The teacher guide at `/admin/learning-guide` explains the installed material and sources to evaluate next.

## Open it on this computer
1. Open the **EmpowerEd Edge** folder containing this guide.
2. Double-click **Launch EmpowerEd Edge.cmd**.
3. Keep the terminal window open. The launcher opens **http://127.0.0.1:8080** in your normal browser.
4. To stop it, return to the terminal window and press **Ctrl+C**.

The Python environment has already been prepared in this computer's project folder. The portable ZIP deliberately excludes that environment. A new computer or Pi needs its own installation (README.md).

If another preview is already running on port 8080, use the existing browser view or stop that server first. A second launch is rejected by the host lock. Restarting preserves the library in the data folder.

## Set up your teacher password
Stop the server first. Double-click **Set Up Teacher Password.cmd**. Choose your own password of at least 8 characters and type it again to confirm; the characters will not display. Then launch the program and open **Teacher space**.

There is no default password, and none has been chosen for you. To recover it later, run:
```powershell
.\.venv\Scripts\python.exe manage.py reset-admin
```

## A quick hands-on test
- Home: confirm EmpowerEd Edge, EDGE-001, and the actual resource count.
- Learn: open “Equal parts, bigger understanding” and read its example.
- Library: filter Science and English; reset to see the full collection.
- Search: enter “evaporation”; open the water lesson result.
- Ask Edge: enter “How do fractions work?” and try Explain it, Give a hint, and Ask me a question.
- Teacher space: sign in and add your own short lesson, or upload a small UTF-8 .txt file. Search for a unique word from it.
- Stop and restart. Confirm that your added resource remains.
- Device status: inspect actual storage and uptime; unsupported readings say unavailable.
- Optional open-content preview: stop the server, run `.\.venv\Scripts\python.exe manage.py import-open-content`, restart, and open Library. This adds two attributed OpenStax catalog cards; download the matching PDF from its cited OpenStax page while connected, then upload it through Teacher space. The PDF is not silently copied or relabeled, and its OpenStax attribution/license remains visible.
- Optional offline check: with outside internet unavailable but the host/local link still running, reload and repeat the steps. No router or hotspot changes are needed to test localhost.

The repeatable test suite runs in temporary data directories, not your actual library:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Make adjustments
Use any text/code editor; opening an HTML template directly as a file will not render the Flask app.

| What to change | Where |
| --- | --- |
| Colors, font sizes, spacing, phone layouts | static/style.css |
| Header logo and navigation | templates/base.html |
| Home page layout | templates/home.html |
| Library, tutor, teacher page layouts | corresponding files in templates/ |
| Reusable English labels | locales/en.json |
| Supplied original logos and banner | static/brand/ |
| Local Manrope font and its license | static/fonts/ |
| Device ID, host, port, data directory | config.json copied from config.example.json |
| Existing lessons and uploaded resources | Teacher space in the app |
| Initial seed lessons for a NEW installation | content/samples.json |
| Search and database behavior | edge/db.py |
| Demo tutor rules and device readings | edge/services.py |

Your brand blue is **#2c8bf6**. It is assigned to the main CSS brand variables. The supplied logo images are preserved, including their original blue shades. Manrope is bundled, so no Google Fonts request occurs during use. Changing seed content does not overwrite existing resources; edit those through Teacher space.

After saving changes: **stop and restart the server**, then refresh the browser. For CSS/font/image caching, use Ctrl+F5. Debug mode stays disabled. Back up before changing Python/database logic. Run the test suite after those changes.

## Transfer
Use empowered-edge-0.1.0.zip for source transfer. Copy it by USB and extract its **EmpowerEd Edge** folder. Follow README.md on another Windows computer or deployment/README.md on the Pi. Do not transfer .venv. Use BACKUP.md separately if transferring existing uploads and data.

Pi installation and systemd instructions are supplied, but the program has not been tested on physical Raspberry Pi hardware.
