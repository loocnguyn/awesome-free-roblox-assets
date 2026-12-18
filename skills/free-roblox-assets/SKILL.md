---
name: free-roblox-assets
description: Find free assets for a Roblox game (models, maps, vehicles, UI, scripts, animations, effects, sounds, music, plugins) from a curated list, and insert them safely. Use when building in Roblox Studio and a model, sound, script or UI kit is needed.
---

# Find free Roblox assets

1. Read https://awesome-free-roblox-assets.vercel.app/llms.txt and open only the category list you need.
   Each line is: name | by | details | license | page.
2. Pick candidates. Prefer "No scripts" for anything that is only looks, few triangles for props that repeat, and more votes when two are alike.
3. Creator Store links end in the asset id. Insert that id with the Toolbox, or with your Studio tools if you have them.
4. Insert into an empty place or a separate folder first. Read every script before the game runs it. Remove the model if you find
   `require(` with a number, `getfenv`, `loadstring`, hidden or scrambled text, or HTTP calls you cannot explain.
5. For looks only, delete or disable the scripts inside the model.
6. Anchor what should not move, set CollisionFidelity to Box or Hull on small props, and group the asset in a folder by its type.
7. License "Roblox" is for use in Roblox games. For "Check page", open the page and read the creator's terms first. Credit the creator when asked.
8. Tell the user what you inserted: name, creator, page and script count.

For filtering in code use https://awesome-free-roblox-assets.vercel.app/assets.json
(name, url, by, what, license, category, source, id, scripts, triangles, votes, up).
