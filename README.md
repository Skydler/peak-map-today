# PEAK Map Today

An unofficial fan site that shows today's biomes in the game PEAK, with a countdown to the next map.

**Live site:** https://peak.skydler.me/

## What the page does

- Shows the five biomes of today's map as 3D islands, joined by ropes. Shore is at the bottom and you climb upward.
- Counts down to the next map, which changes each day at 17:00 UTC. The page updates itself when the countdown ends.
- Select an island to see it up close. The sky changes color to match the biome.
- Move between biomes with the on-screen buttons or the arrow keys. To see the whole climb again, press `Escape`, click the background or use the button.
- Drag an island to turn it.
- Adapts to wide and tall screens.
- Stops the animations if your system asks for reduced motion.
- Shows still images of the islands while the models load, or if WebGL is not available.

The page does not show map variants or tomb information.

## How the schedule works

The browser calculates the map from a fixed 208-day rotation in [`src/lib/rotation.ts`](src/lib/rotation.ts). It does not call a server or the wiki.

If the game changes its rotation, you must update that file by hand.

## Development

Built with React, TypeScript, Vite, Tailwind CSS and three.js (through React Three Fiber). CI uses Node 24.

```sh
npm ci
npm run dev      # local server
npm run build    # type check and production build
npm run lint
```

In development, add `?date=YYYY-MM-DD` to the URL to see the map that starts on that day.

### Island models

Python scripts in [`scripts/islands`](scripts/islands) generate the island and campfire models. You need [Blender](https://www.blender.org/) on your `PATH`.

```sh
npm run islands                  # all models
npm run islands -- shore roots   # only these
```

The scripts write the `.glb` files in `src/assets/models`. They do not update the still images in `src/assets/islands`.

## Deployment

Each push to `main` deploys the site to GitHub Pages.

## Credits

The biome schedule is adapted from data by PEAK Wiki contributors, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [`public/credits.txt`](public/credits.txt) for the sources.
