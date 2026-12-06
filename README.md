# Spacebar

A calm, keyboard-first work planner for product managers. One HTML file. No server, no account, no build step.

## Use it

### [Download for Mac](../../releases/latest/download/Spacebar.dmg)

1. Open `Spacebar.dmg` and drag Spacebar into Applications.
2. Open Spacebar. The first time, macOS says it cannot verify the app: click **Done**, open **System Settings > Privacy & Security**, scroll down and click **Open Anyway**. You only do this once.
3. Click **Allow** when Spacebar asks to use your Documents folder.

Your workspace is saved to `Documents/Spacebar/spacebar.json`, not in a browser, and Claude can edit that file directly.

**No Mac?** Download `index.html` and open it in any browser. It saves in that browser only.

It starts with a sample workspace (a rider-app PM at Uber); click **Start fresh** when you are ready for your own.

**Moving from the browser to the app:** in the browser, open Settings, **Data and Claude**, **Export**. Quit Spacebar, rename the exported file to `spacebar.json` and put it in `Documents/Spacebar`, replacing the one there, then open Spacebar again.

## How it is organised

- **Board.** Initiatives sit in stages: Shape, Build, Land. Star up to 5 as priority; they stay expanded, the rest fold to one line. Each initiative has dates, a Slack link and its next steps.
- **Planner.** A side sheet with three cards:
  - **Daily**: your short list for today, capped at 10. When it is full, a task joins only by swapping another out.
  - **Weekly**: up to 3 objectives for the cycle, each with a status and the tasks that move it.
  - **Scratchpad**: quick notes.
- **Modes.** Every task is Think, Do or Chase, so you can pick work by the energy you have. Daily groups tasks by mode.

Stages, modes, limits and the cycle length are all editable in Settings.

## Keyboard

| Key | Action |
|---|---|
| Space | Cycle the Planner: closed, Daily, Weekly, Scratchpad |
| N | Open the Scratchpad |
| Arrows or j k h l | Move between cards |
| Enter | Edit a task, or expand an initiative or objective |
| A | Add a next step |
| D | Add to or remove from Daily |
| X | Complete |
| 1, 2, 3 | Set mode |
| O | Link to an objective |
| . | More actions |
| / | Search |
| ? | All shortcuts |

## Editing with Claude

In the Mac app, `Documents/Spacebar/spacebar.json` is your workspace. Claude (or any script) can read and edit it, and the app picks up the change within about 2 seconds. The file explains its own format. If the app and Claude change it at the same moment, the app shows the newer version and lets you undo to keep yours. If the file stops being valid JSON, Spacebar pauses saving until it is fixed rather than overwrite it.

With just the HTML file, a Chromium browser (Chrome, Edge, Arc) can link a JSON file in Settings under **Data and Claude**. In any browser you can use **Copy JSON** and **Paste JSON** to hand your workspace to Claude in a chat and load back what it returns.

## Building the app

`npm install`, then `npx tauri build`. The app is a thin [Tauri](https://tauri.app) window around the same `index.html`; the code that reads and writes the file is in `src-tauri/src/main.rs`.

**Releasing:** on GitHub, go to Releases, **Draft a new release**, create a tag like `v0.1.0`, and click **Publish release**. A workflow builds the Mac app and attaches it to the release as `Spacebar.dmg`, which is what the Download for Mac link above points to. To remove the macOS warning, add the signing secrets listed at the top of `.github/workflows/release.yml`.

## Credits

Drag and drop by [SortableJS](https://github.com/SortableJS/Sortable) (MIT), inlined in the file.
