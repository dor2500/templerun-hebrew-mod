# Temple Run – Hebrew mod (personal use)

A patcher that turns **your own copy** of Temple Run (Android, v1.44.0) into a Hebrew version with a slightly refreshed look.

**This repository contains no game files.** It holds only:

- the patch scripts (Python)
- the Hebrew translation, keyed by string IDs

You supply the game file yourself (`.apkm`). The script patches it on your machine.

## What the mod changes

| Area | Change |
|---|---|
| Text | All ~1,000 UI strings translated into Hebrew, right-to-left, with lines broken by the patcher |
| Fonts | 27 Hebrew letters added to the game's four localized bitmap fonts (rendered from Windows fonts: Aharoni, Frank Ruehl, David) |
| Main menu | New Hebrew title art: "קח את הפסל אם אתה מעז! / שחק!" (drawn by the patcher with the Aharoni font) |
| Look | New outfits: Guy (light blue shirt, navy trousers, brown hair), Scarlett (wine trousers, teal jacket), Barry (olive uniform), Zack (crimson kit), Karma (emerald dress, sky-blue blossoms), Francisco (blued-steel armour) |
| World | Temple stone shifts from mossy green to golden "Jerusalem stone"; jungle moss and leaves turn autumn amber; wing and fire power-up effects turn violet |
| New character | **Ariel (אריאל)**, an Israeli desert explorer, in Montana Smith's slot: white/sky-blue shirt, olive trousers, sand hat, black hair, plus a Hebrew name and bio. She is a new paint job on the existing explorer model, so the body shape is the original one |

## How it works

1. The Hebrew text goes into the **Russian** language slot. That slot is in the in-game language menu and uses the localized fonts.
   - Pick **Русский** in Settings → Language.
2. The string-table bundle's CRC check in the Addressables catalog is set to 0. Otherwise the game rejects the patched bundle.
3. The game draws text left-to-right. Each Hebrew line is converted to visual order (`python-bidi`) and pre-wrapped, so lines never come out bottom-up.
4. Hebrew glyphs are drawn into free space in each NGUI font atlas, which is extended if it is full. `BMGlyph` entries are added to every `UIFont` that uses that atlas.
5. The APKs are re-signed with a local key. This means the Play Store version must be uninstalled first.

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

- No game files, APKs or screenshots of the game.
- No characters from other games.
- Ads are not removed. The game has an in-app "No Ads" purchase for that.

## License

The scripts and the Hebrew translation are MIT-licensed. Temple Run and all of its content belong to Imangi Studios.
