# Spacebar

A calm, keyboard-first work planner for product managers. One HTML file. No server, no account, no build step.

## Use it

Download or clone this folder, then start Spacebar:

- **Mac:** double-click `Spacebar.command`.
- **Anywhere:** run `python3 spacebar.py` in this folder.

It opens `http://localhost:4747` in your browser and saves your workspace to `spacebar.json` next to `index.html`. Every browser you open that address in shows the same workspace, because the data lives in that file, not in the browser. Keep the window that started it open while you work; close it (or press Ctrl+C) to stop.

Options: `python3 spacebar.py --data ~/somewhere/work.json` to keep the file elsewhere, `--port 5000` for another port. Only Python 3 is needed, nothing to install, and it only listens on your own computer.

It starts with a sample workspace (a rider-app PM at Uber); click **Start fresh** when you are ready for your own.

You can also open `index.html` directly without `spacebar.py`. Then your workspace saves in that one browser only.

**Moving from browser storage:** if you have been opening `index.html` directly, open it the old way once, go to Settings, **Data and Claude**, **Export**, then start `spacebar.py` and use **Import** on that export.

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

When you start Spacebar with `spacebar.py`, `spacebar.json` is your workspace. Claude (or any script) can read and edit it directly, and the open page picks up the change within about 2 seconds. The file explains its own format. If two browsers, or a browser and Claude, change it at the same moment, the page shows the newer version and lets you undo to keep yours. If the file stops being valid JSON, Spacebar pauses saving until it is fixed rather than overwrite it.

Opened directly instead, a Chromium browser (Chrome, Edge, Arc) can still link a JSON file in Settings under **Data and Claude**. In any browser you can use **Copy JSON** and **Paste JSON** to hand your workspace to Claude in a chat and load back what it returns.

## Credits

Drag and drop by [SortableJS](https://github.com/SortableJS/Sortable) (MIT), inlined in the file.
