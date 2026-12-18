# For AI agents

## Using this list to build a Roblox game

Follow [skills/free-roblox-assets/SKILL.md](skills/free-roblox-assets/SKILL.md). Do not read the whole README: start from
https://awesome-free-roblox-assets.vercel.app/llms.txt and open only the category you need.

## Changing this list

- README.md is the only file to edit for assets. `site/assets.json`, `site/llms.txt` and `site/llms/` are built from it.
- Row format: `| [Name](https://original-page) | Creator or - | Details | License tag |`. Use a tag from the License key.
- For a Creator Store item, state the script count and the triangles, as the other rows do.
- Link to the original page, never a reupload, a leaked place or an exploit tool.
- After editing: `python -I tools/check_links.py`, `python tools/thumbs.py`, then `node tools/build-data.mjs`.
- Commits use Conventional Commits.
