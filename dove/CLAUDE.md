# Dove arm

- `*.sc` files are the source for the parts. Export the STEP and STL again after a change.
- Keep Robonine's own files untouched, so their updates merge easily.
- Commit `dove-assembly.sc`, `stock-assembly.sc` and `robo-arm-dove.3mf` at milestones only: each version adds 18 to 26 MB for good.
- Do not add the stock STLs that show as modified. They are Git LFS pointers replaced by the real files.
- Never push to `upstream`.
- After changing a part, update the manual in `manual/site` too.
