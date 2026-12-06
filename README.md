# Spacebar

A calm, keyboard-first work planner for product managers. One HTML file. No server, no account, no build step.

## Use it

**Mac app (recommended).** Open the latest successful [Build Mac app](../../actions/workflows/mac-app.yml) run, download **Spacebar-mac** under Artifacts, unzip it, open the `.dmg` and drag Spacebar to Applications. Your workspace is saved to `Documents/Spacebar/spacebar.json`, not in a browser, so it is always the same data, and Claude can edit that file directly.

The app is not signed with an Apple developer account, so the first time you open it macOS says it cannot verify it. Click Done, then open System Settings, Privacy & Security, and click **Open Anyway** next to Spacebar. You only do this once.

**Just the HTML file.** Download `index.html` and open it in any browser. It saves in that browser only.

It starts with a sample workspace (a rider-app PM at Uber); click **Start fresh** when you are ready for your own.

**Moving from the browser to the app:** in the browser you have been using, open Settings, **Data and Claude**, **Export**. Then in the app, open the same place and choose **Import**.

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

## Credits

Drag and drop by [SortableJS](https://github.com/SortableJS/Sortable) (MIT), inlined in the file.
