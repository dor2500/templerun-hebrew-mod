# Temple Run – Hebrew mod (personal use)

A patcher that turns **your own copy** of Temple Run (Android, v1.44.0) into a Hebrew version with a slightly refreshed look.

**This repository contains no game files.** It holds only:

- the patch scripts (Python)
- the Hebrew translation, keyed by string IDs

You supply the game file yourself (`.apkm`). The script patches it on your machine.

<p align="center">
  <img src="docs/images/main-menu.jpg" width="200" alt="Main menu with the Hebrew logo">
  <img src="docs/images/run-temple.jpg" width="200" alt="Running through the golden temple">
  <img src="docs/images/run-guy.jpg" width="200" alt="Guy in his new outfit">
  <img src="docs/images/characters-ariel.jpg" width="200" alt="Character list with Ariel">
</p>

## Trailer

[![Trailer: טמבל רץ](docs/images/trailer-poster.jpg)](docs/trailer.mp4)

A 36-second trailer ([docs/trailer.mp4](docs/trailer.mp4)) cut from emulator recordings of the modded game: the Hebrew title, the road, the ice, lava and neon worlds, and the Hawaiian shirt. The music is original, synthesized from scratch by [tools/trailer_music.py](tools/trailer_music.py); [tools/make_trailer.py](tools/make_trailer.py) makes the title cards and captions and cuts the video. Unofficial fan mod: not made by or connected to Imangi Studios.

## Falafel-Man

<p align="center">
  <img src="docs/images/falafel-man-list.jpg" width="420" alt="Falafel-Man in the character list">
</p>
<p align="center">
  <img src="docs/images/falafel-man.png" width="620" alt="Texture before and after, and the new portrait">
</p>

## Worlds

Pick a world when you build: in the window (the **עולם** list) or with `--theme`.

<p align="center"><img src="docs/images/worlds.jpg" width="820" alt="Golden, ice, lava and neon worlds in the game"></p>

| World | `--theme` | Look |
|---|---|---|
| מקדש זהב | `golden` (default) | Golden "Jerusalem stone", autumn jungle, desert-fox monkeys |
| מקדש קרח | `ice` | Blue-white frozen stone, snow instead of moss, frosted trees, white snow-monkeys |
| הר געש | `lava` | Black basalt with glowing orange cracks, burning moss, charred trees |
| ניאון לילה | `neon` | Dark stone with cyan glowing joints, magenta moss, purple monkeys |
| מדבר | `desert` | Pale sun-bleached sandstone, dry grass, sand-coloured monkeys |
| ממתקים | `candy` | Pastel pink stone, mint "frosting", pink monkeys |
| רעלים | `toxic` | Dark green stone with radioactive glowing slime |

Golden, ice, lava and neon were checked in the game on the emulator. Desert, candy and toxic were checked on the texture only:

<p align="center"><img src="docs/images/worlds-preview.png" width="600" alt="Desert, candy and toxic textures"></p>

```powershell
python build.py "C:\path	o	emple-run.apkm" --theme ice --install
```

New art drawn by the patcher (all original):

<p align="center">
  <img src="docs/images/logo.png" width="300" alt="טמבל רץ logo">
  <img src="docs/images/idol-title.png" width="160" alt="Hebrew idol title">
  <img src="docs/images/ariel-portrait.png" width="120" alt="Ariel portrait">
  <img src="docs/images/messages.png" width="200" alt="Hebrew end-of-run messages">
</p>

<p align="center">
  <img src="docs/images/hawaii-shirt.jpg" width="220" alt="Guy in a Hawaiian shirt">
  <img src="docs/images/death-bubbles.png" width="360" alt="Speech bubbles for the game-over pictures">
</p>

<p align="center">
  <img src="docs/images/road.jpg" width="200" alt="A road centre line on the temple path">
  <img src="docs/images/road-far.jpg" width="200" alt="The road runs into the distance">
  <img src="docs/images/station-sign.jpg" width="300" alt="Station sign on the ledges">
</p>

<p align="center">
  <img src="docs/images/logo-in-game.jpg" width="420" alt="The טמבל רץ logo in the game">
</p>

<p align="center">
  <img src="docs/images/launcher.png" width="120" alt="App name on the home screen">
  <img src="docs/images/monkeys-before-after.png" width="300" alt="Monkey fur before and after">
</p>

## What the mod changes

| Area | Change |
|---|---|
| Text | All ~1,000 UI strings translated into Hebrew, right-to-left, with lines broken by the patcher |
| Fonts | 27 Hebrew letters added to the game's four localized bitmap fonts (rendered from Windows fonts: Aharoni, Frank Ruehl, David) |
| Name and logo | The game is called **טמבל רץ**: on the phone's home screen (app label in `resources.arsc`), in the Hebrew text, and in a newly drawn main-menu logo |
| Matching the game's style | The Hebrew logo, idol title and end-of-run messages are filled with the colour and grain of the game's own lettering. At build time `scripts/artfill.py` samples it from your copy, so nothing from the game is stored here. The logo has rough carved edges and drips |
| End of run | "High Score! / Nice Job! / Try Again!" art replaced with "שיא חדש! / כל הכבוד! / נסה שוב!" |
| Main menu | New Hebrew title art: "קח את הפסל אם אתה מעז! / שחק!" (drawn by the patcher with the Aharoni font) |
| Look | New outfits: Guy (light blue shirt, navy trousers, brown hair), Scarlett (wine trousers, teal jacket), Barry (olive uniform), Zack (crimson kit), Karma (emerald dress, sky-blue blossoms), Francisco (blued-steel armour) |
| World | Temple stone shifts from mossy green to golden "Jerusalem stone"; jungle moss and leaves turn autumn amber; wing and fire power-up effects turn violet; the demon monkeys get red desert-fox fur |
| Things that do not belong in a temple | Highway paint on the temple path (a white dashed centre line), blue "תחנת טמבל רץ" station signs with a little train on the gate ledges, and red "טמבל היה פה" graffiti on the walls at the turns. All drawn from scratch by `scripts/decals.py` |
| Hawaiian shirt | Guy runs in a flowered Hawaiian shirt |
| Game-over pictures | Every death picture gets a comic speech bubble ("אופס!", "איפה ההגה?!", "הרכבת איחרה..." and more) |
| New character | **Ariel (אריאל)**, an Israeli desert explorer, in Montana Smith's slot: white/sky-blue shirt, olive trousers, sand hat, black hair, a newly drawn portrait, and a Hebrew name and bio. In the game he is a new paint job on the existing explorer model, so the body shape is the original one |
| New character | **Falafel-Man (פלאפל-מן)**, a crispy falafel-ball hero, in Francisco Montoya's slot: the armour becomes a speckled falafel crust, the plume becomes parsley, the gold trim tahini and the breeches pita, plus a newly drawn portrait (a falafel ball in a pita) and a Hebrew name and bio. Like Ariel, it is a new paint job on the existing model |

## How it works

1. The Hebrew text goes into the **Russian** language slot. That slot is in the in-game language menu and uses the localized fonts.
   - Pick **Русский** in Settings → Language.
2. The string-table bundle's CRC check in the Addressables catalog is set to 0. Otherwise the game rejects the patched bundle.
3. The game draws text left-to-right. Each Hebrew line is converted to visual order (`python-bidi`) and pre-wrapped, so lines never come out bottom-up.
4. Hebrew glyphs are drawn into free space in each NGUI font atlas, which is extended if it is full. `BMGlyph` entries are added to every `UIFont` that uses that atlas.
5. The APKs are re-signed with a local key. This means the Play Store version must be uninstalled first.

## Easy way: the mod window

Double-click **`TempleRunHebrew.cmd`**. It opens a small Hebrew window with two buttons:

- **בדוק עדכונים** (check for updates): compares `VERSION` with the latest [GitHub release](https://github.com/dor2500/templerun-hebrew-mod/releases). If there is a newer one, it downloads it and replaces the patcher files (your `work\` folder is kept).
- **בנה והתקן בטלפון** (build and install): pick your `.apkm` once and choose a world. It then runs the build and installs on the phone connected by USB.

You still need the requirements below.

## Build

Requirements:

- Windows
- Python 3.10+
- Android SDK (`build-tools`, `platform-tools`)
- JDK (`keytool`)

```powershell
pip install -r requirements.txt
python build.py "C:\path\to\com.imangi.templerun_1.44.0.apkm" --install
```

The output goes to `work\out\`.

To install by hand:

```powershell
adb uninstall com.imangi.templerun
adb install-multiple work\out\base.apk work\out\split_config.arm64_v8a.apk work\out\split_config.armeabi_v7a.apk
```

Then, in the game: Settings → Language → **Русский**.

## Tested

- Pixel 10 Pro XL (Android 17)
- Android emulator: API 34, x86_64 with arm64 translation

## Not included, on purpose

- No game files or APKs, here or in Releases. Releases hold only the patcher. Screenshots in `docs/images` show the mod's changes.
- No characters from other games.
- No ad removal, unlimited coins or other ways around the game's purchases.
- No new gameplay or upgrades. Those would need changes to the game's compiled code, and this mod only changes art and text.

## License

The scripts and the Hebrew translation are MIT-licensed. Temple Run and all of its content belong to Imangi Studios.

## תנאי שימוש ופרטיות | Terms and Privacy

[תנאי שימוש | Terms of Use](TERMS.md) · [מדיניות פרטיות | Privacy Policy](PRIVACY.md) · [רישיון | License](LICENSE)
