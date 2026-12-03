# Tour Studio · Udreament

Your production line for virtually staged 360° tours, staged photos and listing videos.

## First time (about 10 minutes)
1. Unzip this folder somewhere you keep projects, e.g. `~/Projects/tour-studio`.
2. Install Blender from blender.org into Applications (skip if you already have it).
3. In Terminal:
   ```
   cd ~/Projects/tour-studio
   bash setup_mac.sh
   ```

## Every day
1. Start the studio: `python3 studio/server.py`, then open **http://localhost:8787**.
2. Add a house, drop in the photos, video and floor plan, and press **Request** on the steps you want.
3. Open Claude Code in this folder (`cd ~/Projects/tour-studio && claude`) and paste the line from the green bar, e.g.
   `Run Tour Studio for “1234 Example St” (house id 1234-example-st-ab12)`
4. Watch the results appear in the studio. Approve each step, copy the client message, and get paid.

## Paid AI steps
Virtual staging and the photo-real 360 step use an AI image model (Higgsfield GPT Image, about 0.25 credits per image, or Kling). Connect the one you use in Claude Code's MCP settings. Claude always tells you the cost before spending. Sharpening, Blender and the listing video are free.

## What's inside
- `studio/`: the app (server.py, page, shim.js)
- `db/`, `media/`: your houses and files (back these up)
- `kit/`: all the scripts and page templates
- `houses/`: Claude's working files for each house
- `.claude/skills/house-tour-builder/`: the step-by-step procedure Claude Code follows
