# The War of Doom (Canopy War VR)

Online 4-on-4 VR war for Meta Quest: Capuchins and Big Scaries against Gorillas and Gillas.
Vote on the map (Trench, Treeline, Canopy) and mode (Team Deathmatch, Hardpoint, Tag War) in the lobby camp,
pick your gun, and fight.

## Layout
- `index.html`: the whole game (Three.js + WebXR, PeerJS for online play)
- `lib/`: bundled Three.js and PeerJS
- `manifest.webmanifest`, `sw.js`, `icons/`: make it installable as a Quest app
- `android/twa-manifest.json`: settings for building the Quest APK with Meta's Bubblewrap

The site is served with GitHub Pages at https://chumo-14.github.io/TheWarOfDoom/ and the Quest APK loads it from there.

## Building the Quest APK
```
npm i -g @meta-quest/bubblewrap-cli
cd android
bubblewrap update --skipVersionUpgrade
bubblewrap build
```
The signing keystore is not in this repo. Keep it safe: every update of the app must be signed with the same key.
