# Finding your way around EmpowerEd Edge

## Open the project folder
Press Windows + E to open File Explorer. Click its address bar, paste this exact path, and press Enter:

C:\Users\gabri\OneDrive\Documents\ChatGPT\EmpowerEd

This is the active project folder on this computer. Its current folder name is EmpowerEd; the program is EmpowerEd Edge. Right-click the folder and choose Pin to Quick access to make it easy to find again.

## Your illustrations
Open static, then downloads, then EmpowerEd Illustrations.
- index.html: double-click for a visual gallery that works even with the platform stopped.
- The seven named .svg files have the colored backgrounds used on the cards.
- Files ending in -transparent.svg contain the same artwork with no background.
- SVGs stay sharp when resized. Open one in a browser to view it, or import it into a design tool that supports SVG.
- The ZIP next to this folder contains the entire gallery, all 14 SVGs, and this guide. Extract it before opening index.html.
- These are exported copies. Changing them does not change the artwork inside the platform.
- The platform's illustration source is templates/workshop_art.html. After editing that source, run .\.venv\Scripts\python.exe export-illustrations.py from this project folder to rebuild the downloads.

## Which folder does what?
| Folder or file | What it contains / when to use it |
| --- | --- |
| static/brand | Your supplied EmpowerEd logos and banner. |
| static/fonts | The local Manrope font and its license. |
| static/style.css | Shared colors, typography, navigation, and page spacing. |
| static/workshops.css | Learn cards and workshop styling. |
| static/workshops.js | Workshop controls: code previews, budgets, routes, and saved work. |
| static/course.css | Course path and circuit lesson styling. |
| static/circuit.js | Circuit lesson interactions and browser progress. |
| templates | Page layouts. learning_hub.html builds Learn; workshop.html builds workshops; circuit_lesson.html builds the bird lesson. |
| content/workshops.json | Workshop descriptions, prompts, and Arabic starter translations. |
| content/courses.json | Course descriptions and concept sequence. |
| content/samples.json | Starter library material for NEW installations. Editing it does not update existing library entries. |
| locales/en.json | Shared interface labels. |
| edge | Python application code: routes, search, accounts, and database behavior. |
| data | This Edge's library database, uploads, and authentication data. Use Teacher space to edit existing library content. Keep this folder out of public downloads. |
| tests | Existing automated checks. |
| deployment | Raspberry Pi installation instructions. |
| .venv | This computer's installed Python dependencies; generally leave it alone. |
| Launch EmpowerEd Edge.cmd | Starts the local platform. |
| OPEN-AND-EDIT.md | More detailed launch, editing, and testing instructions. |
| BACKUP.md | How to back up or transfer the device's saved library. |

## View the platform
If it is already running, open http://127.0.0.1:8080/learn. Do not launch a second copy.
If it is stopped, double-click Launch EmpowerEd Edge.cmd in the main project folder. Keep its terminal window open.
To stop a server you launched, click that terminal and press Ctrl+C. If Codex started the server, ask Codex to stop it before launching another copy.

## Make a small design change
1. Make a copy of the file you plan to edit.
2. Open the relevant .css, .html, or .json file in a text/code editor. In File Explorer, View > Show > File name extensions helps distinguish file types.
3. Save your edit. The main brand blue is #2c8bf6.
4. For CSS or image changes, refresh the page with Ctrl+F5. For templates, content JSON, or Python changes, stop and restart the platform, then refresh.
5. Check both the changed page and a narrow browser window. Template files need the running app; double-clicking a file from templates does not render the full page.

Existing library lessons and uploads are easiest to change in Teacher space, available from the EDGE-001 dropdown. Workshop drafts and course progress are stored separately in the learner's browser. They are not files inside the data folder.

For code changes, the existing automated checks can be run in a terminal opened in the project folder:
.\.venv\Scripts\python.exe -m unittest discover -s tests
The tests use temporary data, not the live library.
