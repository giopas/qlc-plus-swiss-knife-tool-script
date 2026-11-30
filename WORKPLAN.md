# QLC+ Swiss Knife: work plan

This is the living plan for Swiss Knife: where the project stands, what comes next, how releases are made and which decisions stay in force. Finished work is not repeated here. The history is kept in two archives:

- [docs/WORKPLAN_ARCHIVE.md](docs/WORKPLAN_ARCHIVE.md): the working log from 23 September to 8 October 2026 (1.3 to 3.0). Code comments that mention "WORKPLAN 3.6" or similar point to its numbered sections.
- [docs/WORKPLAN_ARCHIVE_2.md](docs/WORKPLAN_ARCHIVE_2.md): the plan as it stood at 3.6.0 on 20 October 2026, with the full design of every release from 3.0.1 to 3.6.0 (Stage Monitor protocol, Cabling, the QLC+ 5.3 alignment).

**Contents**

1. Where we are
2. Next releases
3. Wishlist and dropped ideas
4. Release history
5. Goal and the Pub test
6. Principles
7. Standing decisions
8. How we work (git, documentation, releases)
9. QLC+ open-check before a release

---

## 1. Where we are

**Version 3.9.8, 23 October 2026** (tagged and pushed; the wiki is at the same state). Swiss Knife opens a QLC+ 5 workspace once, lets any tool change it as the show in progress, checks it with the Workspace Doctor and saves it as a new file with a report and a recipe.

| Area | State |
|---|---|
| Tools | Quick Start, Fixtures, Rig Reducer, Function Porter, Brightness, Look Builder, VC Visual Editor, Stage and Meshes, Library, Setlist, Trigger Manager, Dictionary, Stage Monitor, Song Builder, Cabling, Workspace Doctor, Wizard Repair, Upgrade to QLC+ 5.3, Compare, ID Browser, Show Paperwork. |
| Reuse | The recipe replays a session to the same file. Show Profiles apply the same changes to another show. |
| Install | Packages for macOS (Apple silicon and Intel), Windows (installer and zip) and Linux, with an update check and *Update and restart*. |
| Language | English, Italian, French, German, Spanish, Portuguese, Japanese and Chinese. |
| Claude | An MCP server with 29 tools (among them `guide` and `song_builder`), seven ready requests, the guide as resources. Claude Desktop connects with one `.mcpb` file, Claude Code with one command. Claude gets only the folders you list and writes only new files (the Stage Monitor's own page and settings are the exception). |
| Tests | The suite passes in CI (1145 tests at 3.7.0, 1246 at 3.9.5 stage A, 1,371 at 3.9.8; a few skipped without `websocket`, `cv2` or a QLC+ binary). A live check against QLC+ 5.2.2 runs in CI (advisory). |
| Documentation | README, wiki (37 pages), CHANGELOG, release notes per version. |

**Order agreed on 21 October** (giopas, after the three outside UX reviews; design in [DESIGN_v2.md](DESIGN_v2.md), mockups in `mockups/mockup_D_v2.html`): 3.8.0 stage layouts and per-song tempo (released), 3.9.0 Tablet on stage (song cards, one entry, the page kit as pilot; released), 3.9.5 a clearer Swiss Knife (look, Start, page kit, in-app words; released 21 October), 3.9.6 plain-language wiki and README (released 21 October), 3.9.7 security audit and a clearer Show Paperwork (released 21 October), 3.9.8 Shows in the Setlist and the Song Builder (released 23 October). **On 23 October giopas moved the Teleprompter and Colour themes and porting by eye to the wishlist, and made 3.10.0 the VC Editor and Song Builder extras.** Before, the plain-language release (then 3.8.5) came before the Tablet release; it now comes after the screens it describes.

## 2. Next releases

**Release prepared: 3.23.0, Copy Colours** (giopas, 27 November 2026; the feature is on `main`, pushed 27 November; release commit on `chore/v3.23.0-release`, waiting for the tag; release asked the same evening). Asked: while preparing a show for a smaller stage, Claude had to copy colours from one fixture to another with its own script, because Swiss Knife could not; add it to the tool. Checked first: the Porter's *plays like* (`core/rig_grow.wire`) only adds a light to the looks it is missing from, and Brightness never touches colour, so neither does it. Done: `core/colour_copy.py` (`copy_colours(root, {target: source}, defs, brightness, add)`: scenes and sequence steps; colour channels are the emitters except the dimmer, the colour wheel and other *Colour* group channels; `keep` takes the source's hue at the target's own peak and leaves its dimmer, and skips a look where either is dark; `source` also takes the level (raw copy for the same type, `capability_map.encode` otherwise); the target is completed to every channel (`porter._complete`); the PANIC family is skipped; `add` calls `rig_grow.wire` on the looks where only the source plays; palette looks and RGB matrices are reported, not changed; `run` with the Doctor gate). Route `routes/colours_routes.py` (`fixtures`, `preview`, `apply` as one History step named after the pair), recipe rule (`pairs.*.target/source` as fixtures), screen *Copy Colours* in 2 · Adapt a show (`static/js/colours.js`, lines *X takes the colours of Y*, *＋ Another fixture*, brightness choice, *Also add it…*, preview as you choose), Start chip. Claude: `copy_colours` tool (also a `batch` step), guide entry, workflow line, *Claude Tools* regenerated. Wiki *Copy Colours* (new), *Home* row, README row, CHANGELOG under Unreleased. 27 screen strings in the seven languages. `tests/test_colour_copy_3230.py` (15); 1,916 tests pass (2 skipped here: no websocket, no soundfile). Seen in a browser (headless Chrome): preview, Apply, the History step. Release: version 3.23.0 (workspace, README, spec, both installers), CHANGELOG `[3.23.0]`, `docs/release-notes/RELEASE_NOTES_v3.23.0.md`. Pitch video: no slide claim changed and no tool renamed (slide 2 still true); no change proposed. Released 27 November (tag `v3.23.0`, all downloads, video and PDF attached); the `pitch-page` deploy step failed that evening. The pictures were not retaken before the tag (`shots.py` stopped on the Mac), so on 29 November they were retaken with `tools/shots.py readme`, `gif` and `cabling` in Claude's workspace (headless Chromium; every picture with the side menu now has *Copy Colours* and v3.23.0) and committed on `main`; the Stage Monitor tablet pictures (20, 21, `stage-monitor.gif`) were kept, since only their font smoothing would change. Pushing them runs `pitch` again (it watches `screenshots/`), which refreshes the video on v3.23.0 and starts `pitch-page`. **Left for giopas:** push `main`; try Copy Colours on a real show and open the result in QLC+.

**Release prepared: 3.22.0, Many shows at once** (giopas, 25 and 26 November 2026; the feature and the pictures are on `main`, pushed 26 November; release commit on `chore/v3.22.0-release`, waiting for the tag). giopas chose to release first and try `batch` from Claude Desktop after *Update and restart* (the installed app's connection has no `batch` before that); a problem found then becomes 3.22.1. Pitch slide *Undo It, or Ask Claude*: *Claude can start a new show, or do one job on many shows* and the voice-over to match (approved by giopas, 26 November; checked as a still, one line). Asked: consider Claude's *Code Mode* (Anthropic: code execution with MCP) next to the MCP server; build it only if useful and open to more later; keep 100% predictability and gain efficiency where needed. Assessment: not worth it for the tool count (32 tools and the `guide` on demand are already small), worth it for jobs over many shows and for long answers; running Claude's code inside the MCP server is refused (a safe sandbox is hard and the connection promises it cannot run commands). Done: (1) `Server.call_raw`, the one door into the tools (MCP `call_tool`, `batch` and the API all use it); (2) Claude's `batch` tool: `shows` or `query`, `steps` of {tool, args} limited to `BATCH_STEPS` (what goes between `open_show` and `save_show`), path order, at most `BATCH_MAX` 50, `save` off by default, a changed show saved as a new file with report and recipe, a failing show skipped and named, one short row per show (`doctor_check` as `total` and `by_code`); (3) `core/sk_api.py`, `SwissKnife()` with every tool as a method from `TOOLS` (so it cannot drift), answers as data never cut, `help()`, `SwissKnifeError`; sources only for now; (4) `docs/claude-code/SKILL.md`. Guide entry and workflow line, wiki *Claude Tools* regenerated and *Connect Claude to Swiss Knife* (*Many shows at once*, *Scripts with Claude Code*, the write-to-disk list), README sentence, CHANGELOG under Unreleased. `tests/test_batch_api_3220.py` (12); 1,897 tests pass. No screen text, no translations. Design and the choices in the Claude project's `CODE_MODE_PLAN.md`. **Left for giopas:** try from Claude Desktop *"in my shows folder, run the Doctor on every show and fix what is safe, don't save"*, then the same with save; try a script from the repository folder (`python3 -c "from core.sk_api import SwissKnife; print(SwissKnife().list_shows())"`); version 3.22.0, CHANGELOG `[3.22.0]` and `docs/release-notes/RELEASE_NOTES_v3.22.0.md` done. **Also fixed (26 November):** `tools/shots.py` showed the Mac's login name and the hour on the Start picture (*Good morning, giopas*), so every retake changed it; the app it starts now gets `SK_NO_USER_NAME` and says *Welcome* (`tests/test_shots_greeting_3220.py`). The pictures retaken on 22 November for 3.21.0 were never committed: retake them after this fix and commit them with the release. **Possible later:** the API from the packaged app; a `batch` that applies a Show Profile by name; a *Copy the Claude Code skill* button in Connect to Claude.

**Release prepared: 3.21.0, Alongside QLC+** (giopas, 22 November 2026; branch `feat/v3.21.0`, committed locally, waiting for the push and the tag). Asked after feedback on the wiki: Rig Reducer and Function Porter look like QLC+'s Fixture Remap, brightness belongs in palettes, and rig planning is done in Vectorworks with MVR/GDTF. Checked against the code and QLC+'s docs and release notes (Remap restored in 5.2.2, slider fix in 5.3.1; channel modifiers keep user curves as `.qxmt` files in each computer's ModifiersTemplates folder). giopas asked for clear actions for the tool and its documentation that work with QLC+ as it is now, then a release with all of them. Done: (1) Brightness: `palette_plan` / `_apply_palette_plan` / `palette_preview` in `core/brightness.py`; the preview returns `palette_looks`; *Also scale the Dimmer palettes* (`scale_palettes`, off by default) scales a Dimmer palette in place when only scaled lights use it, otherwise makes a scaled copy (`Dimmer Full 70%`, reused when it exists) for the looks of the scaled lights; looks that mix levels stay and are counted; lights with no dimmer channel ignored; FanValue scaled too; bar `#brt-palettes` under the toolbar, footer and History count them. (2) Porter: `core/porter_map.py` and `POST /api/porter/map/export|import`, *Save mapping… / Load mapping…* in step 3 (`<source>_to_<target>.portermap.json`; lights found by ID+name, name+model+mode, name, ID+model+mode; mirror and skip bound the same way). (3) Docs: wiki *Swiss Knife and QLC+* (new), *Function Porter* (Porter or Remap table, mapping file), *Rig Reducer* (why not delete in QLC+), *Brightness* (palette looks; Brightness, palettes and channel modifiers), *Upgrade Older Shows* and *Look Builder* (added palettes do not drive existing looks), *Cabling* (scope; Vectorworks Spotlight, MVR, GDTF), *Words used here* (palette, palette look, Fixture Remap, channel modifier), *Home*, README paragraph. (4) Claude's guide: *QLC+ itself first* paragraph in `WORKFLOWS`; *Claude Tools* regenerated. (5) `/api/help` accepts `Page#anchor`. (6) **Added the next morning (giopas, 22 November):** after a talk on why palettes can't be the default (a Dimmer palette holds one level for every light it reaches; on the band test shows about 85% of looks mix levels), giopas asked for the optional migration. Upgrade to QLC+ 5.3 step `dimmerpal` (QLC+ 5.3 only, never in `DEFAULT_STEPS`, in `WIZARD_OWN`): `dimmer_plan` in `core/upgrade53.py` moves a look only when every lit light sets all its Dimmer-palette channels to one level L (dark lights keep or get an explicit 0) and `Resolver` says the look sets the same values after; skips PANIC family, sequence-bound scenes, layer looks, looks with palettes or groups, unknown definitions; reuses a flat Dimmer palette at L or makes `Dimmer N%`. Festival 23/139, Pub 16/133, FloorShow 102/150. Tools adjusted so a migrated show keeps working: Doctor D005 counts palette-set channels on own fixtures as declared (counts unchanged after migration); Brightness `_palette_reach` (groups' fixtures plus own fixtures that don't set their dimmer) for the palette plan and the baseline (baseline identical before and after migration); Porter `_inline_palettes` writes resolved palette values into ported looks with own values and palettes, drops the refs when no group needs them, `inlined` in the result. Card text in `upgrade.js`, 12 strings in seven languages, `upgrade_show` description and guide, wiki *Upgrade Older Shows* (step row and a *Dimmer from palettes* section), *Swiss Knife and QLC+*, *Brightness*; `tests/test_upgrade_dimmerpal_3210.py` (10), `test_upgrade53.py` expects the new 5.3-only step; 1,892 pass. **Decided not to build (reasons in the wiki):** Brightness writing channel modifiers (a custom curve is a file on each computer, so the show alone would not carry it); a separate *replace fixtures in this show* mode (Quick Start + Porter *plays like* + Rig Reducer already does it; written up as a how-to). 26 screen strings in the seven languages. Tests: `tests/test_brightness_palettes_3210.py` (8, one of them caught limits being converted twice), `tests/test_porter_map_3210.py` (6), help anchor in `test_ui_consistency.py`; 1,882 pass. Version 3.21.0, CHANGELOG `[3.21.0]` (with the video-page items that were under Unreleased), release notes, security audit note. Pitch video: no tool renamed and no slide claim changed; no change proposed. Not checked in a browser here (no Chromium in the sandbox). **Left for giopas:** look at Brightness on a Show Wizard show (the bar, the tick box, *Dimmer Full 70%* in QLC+) and at the two new buttons in Porter step 3 (save, then load on the next port); `python3 tools/shots.py all` (screenshots 05 and 06 may change); then merge, tag `v3.21.0` and push `main`, the tag and the wiki (one local commit).

**Release prepared: 3.20.1, Music and click, all downloads** (giopas, 13 November 2026; branch `fix/v3.20.1`, committed locally, waiting for the push and the tag). The v3.20.0 release run failed on macOS (both) and Linux: the release builds run `pytest` before packing, and `tests/test_pitch_ci.py` (added with the pitch-video workflow after 3.19.0, so first run by a release here) loads `tools/make_pitch_video.py`, which exits without Pillow; the release builds do not install Pillow. 1,866 tests passed, only those two failed; Windows passed, so v3.20.0 was published with the Windows downloads only. Fix: the two tests `importorskip("PIL")`, `tests.yml` installs Pillow so they still run there; version 3.20.1, CHANGELOG, release notes (with 3.20.0's under them). A tag is never moved: v3.20.0 stays as published.

**Release prepared: 3.20.0, Music and click** (giopas, 13 November 2026; branch `feat/v3.20.0`, committed locally, waiting for the push and the tag). Asked after a question on the QLC+ forum (can the click go to a separate output for the drummer while the main output stays clean?): add the click beside the music, made for the song from its BPM, set by hand or found from the music, then fit the lights. **Decided by giopas the same day:** not a DAW or a mixer (one music track and one click, no volumes); the BPM is found by listening, with a dependency added (numpy and soundfile) rather than stdlib only; when the first downbeat is not at 0:00, the first part starts at 0:00 and covers the lead-in. **Read in QLC+'s source** (master of 10 November 2026): an Audio function keeps its own output as `<Source Device="…">` (`engine/audio/src/audio.cpp`), matched by the device's description; when it is not found, `AudioPluginCache::getOutputDeviceInfo` returns the default output without a warning. Done: `song_builder` (`first_beat` → `lead_ms`, the first part covers the lead-in, bars, beats and `until bar` count from it, `to the end` and clock `until` stay absolute; `click` {path | function_id, device} on a track *Click* beside *Music*; a click this tool made follows a new device, another sound of the same file is left alone; the stored table gains `first_beat` and `click` only when set), `click_track.clicks(first_beat_ms)` (the lead-in counted back at the first tempo, the bytes unchanged without it), `workspace.song_click` passes the lead, `song_tempo`, `song_devices`; `core/tempo_detect.py` (spectral flux at about 11 kHz, autocorrelation with a prior at 120 BPM, a comb at every phase for the exact BPM and phase, a whole BPM when it fits as well, bar 1 from harmony change, kick and accent, the first downbeat once the music sounds; 27 ms onset lag measured; `available()` names what to install); routes `POST /api/songbuilder/tempo` and `GET /api/songbuilder/devices`; Doctor **I010** (a sound on its own output); page: block 2 *Music and click* with *Find the tempo*, *First beat at*, half/double buttons, *Click track* with sound, output (datalist) and *Make the click track* (outlined: the screen's one filled button stays *Build the Show*), a third bar row *Click* and a bar-1 mark; Claude's `song_builder` (`first_beat`, `click`, `find_tempo`) and the guide; `requirements.txt`, the PyInstaller spec (hidden imports), `release.yml` and `tests.yml` install numpy and soundfile; `app.py --smoke` in a frozen build writes a click track and must hear 120 BPM back. 25 screen strings in the seven languages. Tests: `tests/test_song_click_3200.py` (31), `tests/test_tempo_detect_3200.py` (12, skipped without the add-ons); 1,874 pass. Checked in Chromium on the demo show with a test band at 122 BPM, first beat 1.300 s: found 122 and 0:01.301, the click made and built with an output. Wiki *Song Builder* (block 2, the click on its own output, Find the tempo), *Workspace Doctor* (I010), *Claude Tools* regenerated; README; CHANGELOG `[3.20.0]` (the CI items of `[Unreleased]` go with it); release notes; security audit line; version 3.20.0. Pitch video: the Song Builder bullet *even a click track* is still true; no change proposed. **Left for giopas:** try it on the Mac with a real song (Find the tempo, then the click in QLC+ on the in-ear interface, and the main output with the interface unplugged); `python3 tools/shots.py all` (screenshot 25 shows block 2); the forum name to credit in the CHANGELOG if wanted; then merge, tag and push.

**Fixed: a release's own video run skipped itself** (giopas, 12 November 2026; branch `fix/pitch-skip`, committed locally, waiting for the push). Found in another project with the same workflow: called by `release.yml`, `GITHUB_EVENT_NAME` is the tag's `push`, so the skip meant for a release commit pushed to `main` also matched the release's own call, and the video was never made (job green, steps skipped). Swiss Knife's `pitch.yml` had the same check. Now it skips only when `IN_TAG` is empty, `GITHUB_REF` is `refs/heads/main` and HEAD has a version tag; `.github/workflows/pitch.yml` is the first path under `on: push`, so this push runs `pitch` for the latest release and then `pitch-page`. Test in `tests/test_pitch_ci.py`. CI only, no version bump.

**Done: the video plays in the browser** (giopas, 12 November 2026; branch `chore/pitch-page`, committed locally, waiting for the push). Seen by giopas: a file attached to a release is always downloaded, never played. Done: `.github/workflows/pitch-page.yml` publishes a small page on GitHub Pages (`https://giopas.github.io/qlc-plus-swiss-knife-tool-script/`): `tools/pitch_page/index.html` with the latest release's `QLC_Swiss_Knife_Pitch.mp4` in a player (poster: a frame of the video), the PDF, *Download Swiss Knife* and the repository; `share.png` (the README poster) for link previews. `pitch.yml` starts it on `main` (`gh workflow run`, needs `actions: write`, also granted in `release.yml`) after it attaches new files to the latest release, because the `github-pages` environment refuses a deploy from a tag; it also runs by itself when the page or the poster change on `main`. The README poster opens the page; the two download links stay. Nothing committed but the page template. `tests/test_pitch_ci.py` (6). **Once, by giopas:** Settings > Pages > Source: GitHub Actions.

**Done: the pitch video makes itself** (giopas, 12 November 2026; branch `chore/pitch-ci`, committed locally, waiting for the push). Asked: add *Claude can even start a new show from scratch* to the slide *Undo It, or Ask Claude*, and put the video and the PDF on GitHub without handling anything by hand. Done: the bullet and a line of the voice-over in `SLIDES`; `--strict-voice` (stops when the asked voice is missing or a slide gets none) and `--poster PNG` (the README picture: icon, name, tagline, a play button; no version, so it never has to be made again) in `tools/make_pitch_video.py`; Liberation Sans before DejaVu, so Linux and CI draw with Arial's metrics. `.github/workflows/pitch.yml` installs ffmpeg, fonts-liberation, Pillow and edge-tts, runs `make_pitch_video.py --stills --tts edge --strict-voice` (three tries a minute apart) and attaches `QLC_Swiss_Knife_Pitch.mp4` and `.pdf` to the release with `--clobber`. It runs after every release (`release.yml` job `pitch`, after `publish`, so a problem with the video never holds back the apps), on a push to `main` that changes the slides, the screenshots, the logo or the click sounds (it refreshes the latest release, and skips a commit that carries a release tag), and by hand from the Actions tab. When the video cannot be made, a release that already has the files keeps them, and a new one gets the files of the release before, so the README link never breaks. The README has *See it in two minutes*: `screenshots/pitch-poster.png` linking to `releases/latest/download/QLC_Swiss_Knife_Pitch.mp4`, and links to the video and the slides. The files are still never committed, and the updater ignores them (its pattern takes only `QLC-Swiss-Knife-X.Y.Z-…`). `tests/test_pitch_ci.py` (5). Pushing this to `main` runs `pitch` once and attaches the files to v3.19.0.

**Released: 3.19.0, New shows, tidier screens** (giopas, 12 November 2026; tag `v3.19.0`, pushed). It carries Claude's new show from scratch and the 3.18.2 fixes below, and a UI review. Asked: review the whole interface with the `ui-review` skill, then implement every finding and prepare the release. The review rendered every tool in Chromium (1440 x 900 and 1024 x 700; dark, grey and light; keyboard focus) and measured contrast, text sizes and click targets. Thirteen findings, all done: (1) the header keeps **Open…** and **Save as new file…** on screen in a narrow window (`.ms-actions` never shrinks, the file and the show bar give way, below 1280 px History and Undo are icons and Save reads *Save…*); (2) the side panel's files, language, updates, Connect to Claude, session and a new *Colours* row fold into a `<details id="fp-settings">` **Settings** (closed by default, remembered in `sk-settings-open`), and *Recent tools* moved from the menu to the top of *Go to…* (`skRecentTools`, `palette.js`); (3) `--text-faint` raised in the three themes to pass 4.5:1 (it was used for real content: ID columns, headers, notes), coloured words on `-text` shades, light `--violet` darker, `.kbd` and bare `<small>` at 11 px; (4) Doctor: *Show them / Hide them* on one line, right padding, *Copy Report* and *Take the show elsewhere* in the toolbar, main button kept right when a footer wraps; (5) Song Builder on the `.out-footer` with the apply chip and a *Build the Show* that waits for a name, VC Editor *Apply* lit only with pending edits (`_vceSyncApply`), Compare *Compare again* waits for a path, Look Builder *Apply to the show*; (6) selects without a class wear the theme; (7) stage plot labels placed without overlap and cut with … (`_placeLabel`, `_fitLabel` in `fixture.js`, Porter passes the full name); (8) Setlist *Show QLC+ functions* outlined and *Assign* not filled; (9) Porter's empty source has a Browse button, Wizard Repair's empty state is `skEmpty` with *Open the Doctor*; (10) `.btn-sm`, `.sc-link`, `.sb-link`, chips and Song Builder row buttons at least 24 px; (11) the 21 per-tool theme buttons removed; (12) the Start banner as wide as the cards; (13) `aria-label` on every **?**, **✕** and icon-only button. Tests: `tests/test_ui_review_3190.py` (13), `test_tokens_contrast.py` (4.5:1 for faint, faint quieter than dim), `test_ui_lint.py` (the `font:` shorthand), `test_kit_390.py` (Wizard Repair may use `skEmpty`); 13 new strings in the seven languages; wiki *Home*, *Show in Progress*, *Look Builder*, *Song Builder*, *Workspace Doctor*, *Installing and updating*, *Connect Claude to Swiss Knife*, *Tutorial Big Venue to Pub*. Version 3.19.0 (workspace, spec, both installers, README), CHANGELOG `[3.19.0]`, release notes, pictures retaken with `tools/shots.py all`. **Left for giopas:** look at the app on the Mac (Settings at the bottom of the side menu, a narrow window), try `new_show` from Claude Desktop as written below, then merge, tag and push (done the same day).

**Done: a pitch video** (giopas, 11 November 2026; on `main`, commit `7d11ad9`, pushed). Asked: port the vertical pitch video tool from another project, following its spec. Done: `tools/make_pitch_video.py` turns the README screenshots and GIFs into a 9:16 video of about 106 seconds (720x1280, H.264 and AAC, about 10 MB, so it fits a WhatsApp chat or a story), and with `--stills` one PNG per slide and a PDF deck. Eleven slides in `SLIDES` at the top of the script, each claim taken from the README and the wiki; no real names, shows or band. The colours come from `static/css/tokens.css`, the icon from `static/logo/icon-512.png`, the version from `core/workspace.py`. The backing groove uses Swiss Knife's own click sounds (`core/click_track.py`: tick, wood block, beep) and steps a little chaser of four lights in the header on the beat. Voice: macOS `say` (best installed English voice), `espeak-ng`, or `edge-tts` online; captions run without a voice too. Needs Pillow and ffmpeg only for this tool; `requirements.txt` is unchanged and the output goes to `dist/marketing/`, already ignored by git. Checked on Linux: the stills, frames at 3 and 8 seconds, `ffprobe` (h264 720x1280, aac 44100), peak at -5 dB, `--only`, `--tts none`, `--no-music`, `--stills-only`, `--hd`, a failing voice, no Pillow, no ffmpeg. **Left for giopas:** run it on the Mac with `python3 tools/make_pitch_video.py --stills --tts edge` (the command for every release, see section 8), watch it, change any words in `SLIDES`, then commit.

**In 3.19.0: Claude starts a show from scratch** (giopas, 10 November 2026; on `main`, pushed before the release; it carries the 3.18.2 fixes already on `main`). Asked: use the tool directly from Claude to create show files from nothing, even when the destination folder is empty. Before, every Claude tool started from `open_show`, so an empty folder was a dead end. Done: two new Claude tools. `find_fixtures` (reads only) searches QLC+'s fixture library on this computer (stock and user, read only) and the `.qxf` files in the shared folders; every word must match, spaces and dashes ignored; with five hits or fewer it gives the modes. `new_show` builds the show with the Quick Start's own code (`build_workspace`: patch, groups, functions, Virtual Console, stage layout, the Doctor gate), patches lines with an `address` first and the rest in the first free channels (rolling to the next universe), places each line in a row (`at`, or spread across the stage), writes `<name>_v1.qxw` as a new file only (`open(…, "xb")`, a taken name becomes `_v2`), makes a missing folder only inside a shared one, writes the definitions QLC+ lacks next to it without replacing a different file (`write_qxf(overwrite=False)`; the window keeps the old behaviour), and opens it as the show in progress so the other tools go on. `preview=true` writes nothing. `qlc_library.catalogue()` and `read_names()`; `list_shows` says what to do in an empty folder; ready request *Start a new show from scratch*; guide entries and a workflow line; the Claude Desktop bundle text; wiki *Claude Tools* regenerated and *Connect Claude to Swiss Knife* updated. `tests/test_mcp_new_show_3190.py` (12 tests). No screen text changed, so no translations. **Left for giopas:** try it from Claude Desktop on the Mac with the real QLC+ 5.3.1 library (a request like the one in the wiki), open the result in QLC+, then the release steps of section 8 (version bump, release notes, pictures are not affected).

**Release prepared: 3.18.1, The tablet follows the setlist** (giopas, 10 November 2026; on `main`, committed, waiting for the push and the tag). Asked with screenshots of SangAKlang_v7: open the page on this computer, light/dark did not work (the ☀/☾ was the keep-awake button), empty space above song 1, show the setlist QLC+ plays (Feed The Fox, Strange Traffic), a visible Stop in the companion. Done: `App.open_here` and `POST /api/open` (localhost, only the page's own views); `light` theme and the ◐ colours button (kept in `localStorage`); keep-awake as an eye; `#list::before` gone; `started()` in `page.html` follows a list that starts playing (poll or CUE_STATE) and marks playing tabs ▶; `stagemonAddNew` puts the new cue lists on the page; `.btn-danger` Stop; 7 languages; `tests/test_stage_open_here_3181.py`. Checked in Chromium with a simulated QLC+.

**Release prepared: 3.18.0, QLC+ Stage Monitor** (giopas, 10 November 2026; branch `feat/v3.18.0`, committed, waiting for the push and the tag). Asked: a small companion app for the Stage Monitor that checks QLC+ is on with web access, shows the address and port with a QR code for the band, and prints the setlist; like SSP but its own colour, a name and icon close to Swiss Knife. **Decided by giopas the same morning:** name *QLC+ Stage Monitor*; it does **not** export (Swiss Knife stays the one place that makes and changes the page, so features do not scatter); Swiss Knife's Stage Monitor hands over to it (installed: open it; not installed: say where to get it); same repository, and a change to one must not endanger the other; translations, wiki and Claude's tool follow; icon: Swiss Knife's tile, ring and knife with an amber tablet in the ring (option "A with B's tablet"). Done: `stage_app/` (folder reader of the exported `index.html` and `serve_stage.py`; a stdlib web socket probe with five states off / no_web / not_qlc / other_show / ready, `getWidgetStatus` only; setlist PDF in two layouts on `core.pdf.assemble_pdf`; a token-guarded control server on 127.0.0.1 and a pywebview window, browser fallback; a second start hands its folder to the open window; settings in its own folder; eight languages in `stage_app/i18n/`), `qlc_stage_monitor.py`, `packaging/stagemonitor.spec`, `packaging/windows/stagemonitor.iss`, `make_archive.py --app stage-monitor`, release workflow builds, smoke-tests and packs both apps (`QLC-Stage-Monitor-*` assets, in `SHA256SUMS`; the updater's asset pattern is unchanged). Swiss Knife: `core/companion.py` (find: `$QLC_STAGE_MONITOR`, then the same sources when run from sources, then next to Swiss Knife and the system's usual place; `open -n -a` on macOS), routes `/api/stagemon/companion` and `/get-companion`, *Open in QLC+ Stage Monitor* / *Get QLC+ Stage Monitor* on the Send tab (stops Swiss Knife's own server on that folder first), `stage_monitor` tool `open_app`, guide, `wiki/Claude-Tools.md` regenerated; 14 new screen strings in the seven languages. Guards: `tests/test_stage_app.py` (the exported page format read back, the probe against a fake QLC+, the PDFs, the control server's token and Host checks, the import boundary both ways, every app string in every language), `tests/test_companion_3180.py`. 1,779 tests pass. Docs: wiki `QLC-Stage-Monitor.md` (new), Tablet on stage, Installing and updating, Home; README; CHANGELOG; release notes; security audit note; screenshot 28. **Left for giopas:** `python3 tools/shots.py all` on the Mac (the Send tab has two new buttons; screenshot 19 may change), try the app from the sources (`python3 qlc_stage_monitor.py`) with QLC+ 5.3 and a real tablet, then merge, tag and push (section 8). **Added the same morning (giopas):** the companion updates itself. `core/update.py` got `configure(prefix, name, settings_file)` (Swiss Knife never calls it; default unchanged); `stage_app/updates.py` sets it to `QLC-Stage-Monitor` with its own `update.json`, checks once at start in the background, and the window shows a card with *Update and restart* / *Open the release page* and a *Check for updates* / *Check now* row; after the install the app quits so the swap script runs, then starts on the remembered folder. Tests: each app picks only its own download, the companion's check through a feed file, the window's update routes with a fake updater (quit after install), the smoke test checks the asset choice in the bundle. 1,783 tests pass. *Not in this release:* a Swiss Knife update that also updates the companion.

**Release prepared: 3.17.1, Setlists keep their looks** (giopas, 8 November 2026; branch `fix/v3.17.1-setlist-merge`, committed, waiting for the push and the tag; it carries the screen-on change below). Asked with screenshots on SangAKlang_v6 and a setlist .txt with BPMs: *Load setlist…* showed the BPMs but no looks, the show's own list had looks but no BPMs. Cause: `load-file` replaced the slot's rows with names only, and Re-Match matched the song-named copies of the earlier Apply (no `SwissKnifeClone` left) instead of their originals. Done: `workspace.merge_loaded_rows` (same name, case and ` (Setlist)` ignored, repeated names paired in order; the file's order, songs, BPMs and non-default times win) used by `load-file` (`merge`, default on) and the new `POST /api/setlist/<slot>/merge` (paste in replace mode, browser fallback, which now reads `Song | 128 BPM`); `workspace.original_of` in `auto-match`; after a load the page auto-matches the rest, saves and says kept / matched / left (7 languages); `tests/test_setlist_merge_3171.py`; wiki *Setlist Manager*. Checked on giopas's show: 35 songs, 34 kept their look, 20 BPMs, Oasis - Hello left to assign; 1745 tests pass. Version, CHANGELOG `[3.17.1]` and release notes done. Still to do: the real iPad/Android check of the screen-on change, then merge, tag, push.

**Change in progress: 3.17.1, the tablet's screen stays on** (giopas, 8 November 2026; branch `fix/v3.17.1`, committed, waiting for the push). Asked: the Stage Monitor tablet should not dim or lock during a show. giopas chose the small video trick over the Wake Lock API (that one needs https or localhost). Done: a 2 KB silent looping MP4 (16×16, black, silent AAC track) inlined as a `data:` video in `page.html`; the first tap anywhere starts it, the ☀/☾ button `#wk` turns it off and on (kept in `localStorage`), it starts again when the tablet wakes; `media-src data:` added to the three Stage Monitor CSPs (`stage_monitor.py`, `serve_stage.py`, the preview in `app.py`); two page strings in 7 languages; `tests/test_stage_awake_3171.py`; wiki *Tablet on stage*; checked in Chromium (iPad emulation): it plays, loops, and the button toggles. Still to do at release: version bump, release notes, a real check on an iPad and an Android tablet.

**Release in progress: 3.17.0, Beams as in QLC+** (giopas, 7 November 2026; branch `feat/v3.17.0`, waiting for the push and the tag). Asked with screenshots of QLC+'s 3D and 2D views of a real show: Stage & Meshes drew beams the wrong way. Cause: pan mirrored and roll applied first. Done: `stage3d.beam_direction` with QLC+'s own rotation (`palettes._rotation`, qZ·qY·qX with negated angles), sent as `dir` with each fixture; `_stBeamDir` in `stage3d.js` matches it (checked against the server on seven real rotations); dimension lines on the cabling plot and the stage size with a link to Stage & Meshes over it; 7 languages; `tests/test_stage_beams_3170.py`; wiki *Stage and Meshes*, *Cabling*. Released with the version bump, release notes and screenshots 09 and 22 retaken.

**Released before: 3.16.0, Your cabling decisions** (giopas, 7 November 2026; tag `v3.16.0`). Asked after 3.15.0: keep the radio choices when proposing again, and approve a plan as the one wanted. Done: `plan.radio_groups`, `approve`, `back_to_approved`, `approval` (in `evaluate`), `approved` kept in the plan file; `auto.alternatives` keeps fixtures by radio in every alternative (`_with_radio`, `_free_output`) and adds `vs_approved`; the Plan step's approval bar and the comparison under each alternative; a note to propose again after a change by hand; 7 languages; `tests/test_cabling_3160.py`; wiki *Cabling*; the `cabling` tool description. Released with the version bump, release notes and screenshot 22 checked.

**Released before: 3.15.0, Cabling by radio** (giopas, 7 November 2026; tag `v3.15.0`). Asked on a real plan: send two PA fixtures by radio from a transmitter on a splitter output, mark them on the plan, reroute the cables and move the terminators; then a readable plot. Done: one receiver per radio chain placed by its fixture, the transmitter by what feeds it, `radio_feeds`, C006 skips radio outputs, C005 when receivers run short, no terminator on a transmitter without thru, ring and RX/TX boxes, cable lengths on white tags with leaders, fixture names placed where free, a white halo on every word, the legend kept inside the plot; *by radio, a receiver of its own* in the fixture panel; the `cabling` tool description; 7 languages; `tests/test_cabling_3150.py`; wiki *Cabling*; screenshot 22; version 3.15.0 and release notes. The main branch already carries the two feature commits (pushed before the release commit).

**Released before: 3.14.1, the update card** (giopas, 7 November 2026; tag `v3.14.1`). 3.14.0, a clearer Song Builder, was released the same day (tag `v3.14.0`). Everything else waits in the wishlist in section 3; the two designed items (Teleprompter, Colour themes and porting by eye) are written out at the end of that section.

### 3.25.0 · Start on the stage tablet

| # | Step | Status |
|---|------|--------|
| 1 | `core/stage_page/page.html`: the Control-mode *Stop* button is also *Start list* while the list is stopped (`PROTOCOL.play`, `<id>|PLAY`, held for the normal safety hold). A stopped list never gets Stop. | done |
| 2 | "Start list" in `PAGE_STRINGS` and the seven languages; `tests/test_stage_monitor.py` asserts; wiki *Tablet on stage* (the old "Play is left out on purpose" is gone) and `STAGE_MONITOR_PROTOCOL.md`. | done |
| 3 | Release 3.25.0: workspace, README, spec, both installers, CHANGELOG, `RELEASE_NOTES_v3.25.0.md`. | done |
| 4 | Hand check at rehearsal: stop a list, hold *Start list*, it starts from the selected step; also on a *Play/Stop/Pause* list; QLC+ 5.3.x. | to do |

### 3.24.0 · Resize the stage and refit what is on it (branch `feat/v3.24.0`)

**Asked by giopas, 29 November 2026,** with two screenshots of a 6 × 3 × 4 m box made 4 × 2.7 × 3 m: resize the stage and squeeze or stretch the fixtures and meshes with it, delete meshes from the tool, and show what no longer fits.

| # | What | Status |
|---|---|---|
| 1 | `core/stage3d.set_stage(refit=…)`: `scale` (each item keeps its share of the free room per axis, `_refit_lo`), `centre`, `keep` (default, as before), `none`; fixtures follow too (`qxf_defs`); `keep_meshes=False` still means `none` for `stage_layouts`. | done |
| 2 | `outside_sides`, `off_stage` (`{id: [left, right, back, front, above]}`), `bring_inside` (shortest way, larger than the stage → centred, too high → lowered, not below the floor), `remove_meshes` (all or nothing, meshes only). | done |
| 3 | Route `/api/stage/op`: `stage` takes `refit`, new `inside`, `remove` takes `ids`; `/state` carries `outside`. | done |
| 4 | `static/js/stage3d.js`: refit choice in the Stage tab (remembered in `sk.stage.view`), card *Off the stage*, views grow and draw off-stage items in red (CSS `.out`), Delete button / *Delete N mesh(es)* / Delete key. | done |
| 5 | `tests/test_stage_refit_3240.py` (6 tests); full suite green (1,934). Seven languages (36 strings each). Wiki *Stage-and-Meshes*: *Resize the stage*, *What no longer fits*. CHANGELOG under Unreleased. | done |
| 6 | Hand check by giopas on the Mac: IrishPub_v3, 6×3×4 → 4×2.7×3 with each choice; Off the stage card; Delete key; save and open in QLC+ 5.3.1 3D view. giopas chose to release first and test in the installed app (29 November); a problem found becomes 3.24.1. | to do |
| 7 | Release: version 3.24.0 (workspace, README, spec, both installers), CHANGELOG `[3.24.0] — Resize the stage`, `docs/release-notes/RELEASE_NOTES_v3.24.0.md`. Pictures not retaken (screenshot 09 shows Stage & Meshes; `python3 tools/shots.py readme --only 09` on the Mac when wanted). Pitch video: no tool renamed, no slide claim changed; no change proposed. | done |

### 3.14.1 · The update card (fix)

**Seen by giopas on 7 November**, in the installed 3.12.0 right after 3.13.0 came out: the card said *v3.13.0 is out* and *Update and restart downloads the new version…*, but had only *Open the release page*. Cause (`core/update.py`): the check had run while GitHub was still building the packages after the tag, found no download for this computer, and that answer was cached for 12 hours, so the button stayed hidden. Fixed: an answer with no package for this computer is kept only 10 minutes (`CACHE_PENDING_MINUTES`); the page gets `pending` and the card says the download is still being prepared and to press *Check now*. The release notes in the card are rendered (headings, bold, italics, code, bullets), escaped first. Two tests; seven languages for the new sentence. **The real cause, found the same hour** (giopas's screenshot of the Actions page): the release builds of v3.13.0 and v3.14.0 both lost the Apple-silicon job (`The configuration 'macos-14-arm64-us-default' is not supported`: GitHub retired the macos-14 runner), so those releases have no `macos-arm64` download and his Mac had nothing to install. `release.yml` now builds on `macos-15`; `tests/test_update.py` follows. The cache fix stays: the same thing happens for 10 to 15 minutes after every tag. Already-installed copies (3.12.0 to 3.14.0) still have the old cache: **Check now** under the side menu asks again at once.

### 3.14.0 · A clearer Song Builder (released 7 November 2026, tag v3.14.0)

**Asked by giopas on 7 November**, after the 3.13.0 tests: the Song Builder has many options and is no longer easy to use in real life. Seen during the tests: he put a tempo on the wrong row because it was not visible that a tempo carries on to the next parts; *Beats/step* was filled in on scenes, where it does nothing and nothing says so; the greyed `3:45` in the music length box looked like a value; *to the end* is cut to *to the er*; the music row holds seven controls; *Preview* repeats what the page already shows live.

Proposal, **confirmed by giopas on 7 November** (extras in a ⋯ panel per row, not a switch for all columns; 3.13.0 is pushed first and this is its own release):

| # | What | Status |
|---|---|---|
| 1 | Three blocks in order: **Song** (open a song built here or start a new one, name, tempo as BPM and 4/4, lengths in bars or seconds), **Music** (one choice: none, a file with Browse…, a sound already in the show, or a click track), **Parts**. | done |
| 2 | Parts table, first view: Part, Look, Length, Starts. Repeat, fades, tempo change and steps go in a ⋯ panel per row; a row shows what is set there as small chips (×2, fade 0.5 s, ♩90, step every beat). | done |
| 3 | Tempo shown on every row: the row that changes it in full, the rows that carry it on in grey, so it is plain where 90 starts and stops. | done |
| 4 | Steps only for a chaser: *its own timing / every beat / every 2 beats / every bar*; not offered for a scene. | done |
| 5 | Music length box only when the file's length cannot be read; *to the end* as a button state on the last row, not typed text. | done |
| 6 | No Preview button (the bar and the starts update as you type); every message says what to do next. | done |
| 7 | A *Load an example* link on an empty table: the demo song, so a first-time user sees how it is meant to be filled in. | done |

**Built on 7 November.** Only the page changed (`templates/index.html`, `static/js/songbuilder.js`, CSS): the table sent to the server is the same, so recipes, Claude's `song_builder` tool and the tests are unchanged, except that steps are no longer sent for a look that is not a chaser. The table keeps the field being typed in when it is redrawn (ids `sbd-f-<field>-<row>`). Checked headless (jsdom) on the demo song with your test table: no script error, tags and grey/coloured tempo right, *to the end* on the last row, ⋯ panel with the five settings, footer *Ready: 5 parts, 0:32.0*; a new song with *Start from a typical song* and the click-track choice. Found and fixed there: a new song kept the previous song's music length. Seven languages; wiki *Song-Builder* rewritten for the three blocks; CHANGELOG under Unreleased.

**Checked by giopas on 7 November** on the Mac: passed, release asked the same morning. **Release:** version 3.14.0 in `core/workspace.py`, README, packaging; CHANGELOG `[3.14.0]`; `docs/release-notes/RELEASE_NOTES_v3.14.0.md`. Screenshot 25 now shows the three blocks with the second verse at 90 on the chaser *Rock Loop* and its ⋯ open (`tools/make_screenshots.py`). **Left for giopas:** `python3 tools/shots.py readme --only 25` on the Mac (Playwright is not available here), then merge, tag `v3.14.0`, push `main`, the tag and the wiki.

### 3.13.0 · Ready for QLC+ 5.3.1 (released 7 November 2026, tag v3.13.0, with the tempo changes)

**Asked by giopas on 6 November 2026**, the morning after QLC+ 5.3.1 came out (tag `QLC+_5.3.1`, 5 November). Read in the QLC+ source (`debian/changelog-v5` and the diff from 5.3.0): two changes reach the files Swiss Knife reads and writes. Decided by giopas: Swiss Knife must read and fix 5.3.1 files and the upgrade tool must follow the latest QLC+; ship it with the tempo changes as 3.13.0.

What changed in QLC+ 5.3.1, and what Swiss Knife does about it:

- **Virtual Console pages are saved without an `ID`.** QLC+ gives a page an ID while it runs and no longer writes it (commit "keep VC pages out of the widgets map"); an ID read from a file is ignored. Swiss Knife finds pages by `ID` in many places (Pages, Function Porter, Look Builder, VC Builder, group pages, Compare, the D010 fix). Fix: every show read through `core/xml_safe.py` gets an ID on each page that has none (`core/qlc531.py`, next free widget ID, in page order, so the same file always gets the same IDs). A page ID in a file is harmless in 5.3.1 and needed by 5.2.2 and 5.3.0.
- **Cross-universe fixtures have a mode.** `<CrossUniverse>` was `True` (channels run straight on into the next universe); it is now `Pixel` (whole heads only, a head that would not fit starts the next universe) or `Fill` (straight on). 5.3.1 reads an old `True` as `Pixel`, 5.3.0 and 5.2.2 read any value as straight on, so the same file can patch a pixel bar to other addresses in 5.3.1. A fixture without the flag that runs past channel 512 is moved to address 1 when the show loads, in every QLC+ 5 (unchanged, but nothing reported it).
- Smaller, nothing to do: Animation widget presets can carry MIDI/key bindings (`Input`/`Key` inside `Control`; the Input Manager and D012 already walk up to the widget); 3D generic items gain a `Color` attribute (kept as is).

| # | What | Status |
|---|---|---|
| 1 | `core/qlc531.py`: page IDs at load; cross-universe addressing as QLC+ 5.3.1 does it (`Fixture::channelAddress`, `crossUniversePixelSize`). | done |
| 2 | Doctor D009 (address overlap) uses that addressing, so a fixture crossing into the next universe is checked there. | done |
| 3 | Doctor D026 (warning): a fixture without cross-universe that runs past channel 512; every QLC+ moves it to address 1 when it loads the show (`Fixture::loadXML`; checked in the source, the 5.3.1 changelog line about skipped channels does not apply to such a fixture). | done |
| 4 | Doctor D027 (warning, with a fix ticked by default; made a warning rather than an info because it is reported only when the addresses really change): an old `True` flag that patches differently in 5.3.1 than in 5.3.0; the fix writes `Fill`, which keeps the 5.3.0 addresses in every version. | done |
| 5 | Upgrade tool follows the latest QLC+: target *QLC+ 5.3.1 (latest)* or *QLC+ 5.2.2* (5.3.0 takes the same steps as 5.3.1), new step *Cross-universe fixtures* (same change as the D027 fix), labels and the seven languages. | done |
| 6 | Tests (pages without ID through every page tool, addressing against the QLC+ code, the new rules and step), CHANGELOG, wiki pages *Upgrade-Older-Shows* and *Workspace-Doctor*, release notes. | done |

**Built on 6 November 2026** (branch `feat/v3.13.0`). `core/qlc531.py`, called by `core/xml_safe.py` for every workspace read; Doctor D009 rewritten on it, D026 and D027 with its fix (ticked by default); `upgrade53`: step `crossuniverse` (ticked by default, every target), `target_of` takes 5.3, 5.3.0 and 5.3.1 as the same target, `latest` and `newer` in the analysis; MCP `upgrade_show` takes the step and 5.3.1. 20 tests in `tests/test_qlc531.py` (pages without ID through copy page, new page, the Doctor and the D010 fix, three corpus shows with page IDs taken out; addressing against the QLC+ code; the rules and the step). Seven languages, wiki *Workspace-Doctor* and *Upgrade-Older-Shows* (committed in the wiki repo, `91f51eb`, not pushed).

**Fix found on a real show, 6 November** (giopas's show saved by QLC+ 5.3.1): its buttons with no function carry `<Function ID="4294967295"/>`, QLC+'s "no ID", and the first version counted it, so pages got IDs above QLC+'s range. Only widgets count now, never 4294967295 (commit `880e2d0`, regression test). On that show, after the fix: pages 6009 to 6012, the Doctor gives the same findings as on the 5.3.0 file, copying a page gives 6013 with no duplicate ID, the upgrade has no cross-universe fixture to change. Diff of the two files: only the version, the page IDs and the order of two Master Dim sliders.

**Hand checks by giopas, 6 November afternoon** on that 5.3.1 show: copy a page, passed. Function Porter (*MID-SONG SOLO!* from `RockShow_8generic_0.01.qxw` onto the copied page): failed with *The string did not match the expected pattern*. Cause, replayed from his recipe: `routes/porter_routes.py` `apply()` took the VC widget count as a list when titling the History step, so porting any VC widget into the show in progress raised a TypeError (a Flask HTML 500, which Safari reports that way). Old bug from 30 September (`1be5af0`), not from 5.3.1; no test ported widgets into the show. Fixed, with a test (widget onto a chosen empty page); his recipe replayed: the button lands on *MASTER SHOW (copy)*. Doctor: run again after the fix.

**Hand checks, 7 November.** Function Porter retested after the fix: *MUSIC REACTIVE* ported onto a new page, passed. The Doctor then listed eight D006 on its *Utility: Music Reactive Mode* (Mode 255, Audio Mode); the recommended fix would have switched the mode off, so *sound* and *reactive* now mark a look as intended FX. Song Builder: the error on *Outro* was the music file missing next to the show (`SongBuilder_demo.wav`), so *to the end* had no length; the screenshots also showed *Starts* counted at the song BPM after a tempo change (bar 12.33 instead of 11), fixed with `_sbdBeats` (the JS walks the preview's parts, each at its own BPM).

**Song Builder music, 7 November (second screenshot):** the `.wav` *was* next to the show on his Desktop. Cause: `music_info` and `/api/songbuilder/music` read a relative path from the working directory of the app, not the show's folder (the corpus tests ran from the repo root, so they never saw it). Fixed: `song_builder.resolve` against `workspace.show_folder()` in plan, build and the route; new **Browse…** button (`sbdBrowseMusic`, the native picker) as he asked; a picked file inside the show's folder is written relative, as QLC+ stores it. Tests run from another folder.

**Demo buzz, 7 November:** `SongBuilder_demo.wav` is a 220 Hz tone at 2 kHz, 8 bit (tools/make_songbuilder_sample.py), so it buzzes; the built Show was checked and its times are right (0, 4, 12, 20, 30.667 s). The demo looks are single scenes, so nothing steps: test with the chaser *Rock Loop* and Beats/step 1.

**Next, asked by giopas on 7 November:** the Song Builder has many options and is hard to use in real life; after the tempo test passes, review it for clarity (what is needed for a first song, what can stay hidden until asked for).

**Asked by giopas, 7 November:** the Doctor or the Upgrade should make a show 5.3.1-ready. Done: Upgrade shows *Ready for QLC+ 5.3.1* when nothing reads differently (no D026, no D027, not newer); D026 gets a fix (not ticked by default, `Fill`); the cross-universe step points to it. Decided not to strip page IDs or write 5.3.1 as the version: 5.3.1 ignores page IDs, 5.2.2 and 5.3.0 need them, and QLC+ writes its own version on save.

**Release, 6 November:** version 3.13.0 in `core/workspace.py`, README, packaging; CHANGELOG `[3.13.0]` and `docs/release-notes/RELEASE_NOTES_v3.13.0.md` with both parts of the release. To push: merge `feat/v3.13.0` into `main`, tag `v3.13.0`, push `main`, the tag and the wiki (one local commit ahead).

**Hand checks passed** (giopas, 6 and 7 November, QLC+ 5.3.1 on the Mac): copy a page, port a function onto a page, Doctor. **Left for giopas:** merge `feat/v3.13.0` into `main`, tag `v3.13.0`, push `main`, the tag and the wiki.

### 3.13.0 · Song Builder: tempo changes within a song

**Status, 5 November 2026: built.** `core/song_builder.py` keeps a running BPM as it walks the parts (a part's own `bpm`, when set, takes over from there on); `_until_dur` resolves `until bar N` / `until beat N` by the beats gone by so far at each part's own tempo, so a bar or beat target still lands right after a tempo change (a clock time such as `until 1:20` needed no change: it was always an absolute position). `build()` fits a chaser's beats per step to the part's own effective BPM, not the song-level one. New column **BPM** in the table (`templates/index.html`, `static/js/songbuilder.js`); the coloured bar carries a small ♩ BPM mark on a part whose tempo differs from the one before it (`_sbdBars`). Five new tests in `tests/test_song_builder.py` (29 pass, 1,685 in the full suite); the seven languages have the two new tooltips. Claude's `song_builder` tool and the wiki *Song-Builder* page are updated; `tools/make_claude_tools_wiki.py` run again.

**Asked by giopas on 5 November 2026**, while discussing an upstream QLC+ feature request (timecode sync for the Show Manager, not part of this tool). Today `song_builder` takes one BPM for the whole song, so every part's position is one multiplication off that single number. A song with a bridge or an outro at a different speed cannot be built right: timecode would fix QLC+'s own clock drifting from the real one, but it cannot fix a song that changes tempo mid-way if the Song Builder still assumes one BPM throughout.

**What it is.** Let a part set a new BPM from that point on, instead of only the song-level one. A short tempo map: each part either keeps the running BPM or declares its own, and bars, beats and the *to the end* / *until* positions are then worked out piece by piece, part by part, rather than off a single BPM for the whole song.

| # | What | Status |
|---|---|---|
| 1 | A part can optionally carry its own `bpm`; when absent, it keeps the BPM in force from the part before it (or the song-level one for the first part). | done |
| 2 | Bar/beat-to-seconds conversion walks the parts in order, applying each part's own BPM, instead of one multiplication for the whole song. | done |
| 3 | `to the end` and `until 1:20` keep working across a tempo change (they already count from the start in the song's unit; the conversion from part 2 makes that correct again once BPM varies). | done |
| 4 | The coloured bar and the preview (`apply=false`) show each part's BPM when it differs from the one before it. | done |
| 5 | Claude's `song_builder` tool and the wiki *Song-Builder* page updated for the optional per-part BPM. | done |

**Settled, 5 November 2026:** a changed BPM did not feed the click track. **Changed on 7 November** (asked by giopas, to test the tempo change by ear): `click_track.clicks` takes the tempo map from the plan, `(start_ms, bpm)` per change, each change starting on a first beat; the click lasts max(parts, music) so *to the end* keeps its time; file name lists the tempos. Without changes the bytes are the same as before (test).

**Hand check passed, 7 November** (giopas): *Demo Song* with the second verse at 90 and the new tempo-following click track, played in QLC+: the parts land on the clicks. **Was left:** `python3 tools/shots.py all` if the new BPM column should appear in a screenshot; then merge and tag. Decided on 6 November: it ships as `v3.13.0` together with *Ready for QLC+ 5.3.1*.

### 3.6.1 · Ready for the gig (released 20 October, branch `fix/v3.6.1`)

No new screens. Fix what a real gig would show, and do the checks on the Mac that 3.0.1 to 3.6.0 left open.

**Fixed so far**

- Brightness looked for fixture definitions in its own list of folders, which missed the macOS user folder `~/Library/Application Support/QLC+/Fixtures`. A definition made in QLC+'s Fixture Editor on the Mac was therefore not found by Brightness. It now uses the shared lookup (`core/quick_start/qlc_library.library_dirs()`) first, like the Porter, the Doctor, Quick Start, Show Paperwork and Cabling. Test: `tests/test_brightness_dirs.py`.
- Show Paperwork's cabling section read the rig with only the show folder's definitions, while the Cabling screen uses `_defs()` (show folder, then the QLC+ library). A stock fixture's connector was unknown on paper (3-pin guessed, C101), so the printed plan could differ from the screen. It now uses `_defs()` too.
- Input profiles: the lookup also covers the Windows user folder `%USERPROFILE%\QLC+\InputProfiles`, `~/Applications/QLC+.app`, `C:\qlcplus\InputProfiles`, and spells the macOS user folder `InputProfiles` as QLC+ does (matters on a case-sensitive disk). Tests for both: `tests/test_lookup_dirs_361.py`.

**Automated checks done (20 October)**: the full test suite (1102 passed after the fixes above), `tools/ground_truth.py` clean apart from two stale `maintenance.lock` files (removed), the Doctor on the nine test shows (only the known D002 in the raw `Festival_14fix.qxw`, which the tests expect).

**Checks on the Mac** (giopas). A1 to A6 passed on 20 October; A7 is done right after each push (*Update and restart* from the previous version). The B and C checks stay open and move with the next releases; anything that fails becomes a fix.

A. Before the next gig (the show path)

| # | Check | From |
|---|---|---|
| A1 | ✓ Open the gig show in Swiss Knife, Doctor at 0 errors, save, open in the QLC+ used on stage (5.2.2 or 5.3.0); PANIC RESET, a scene, a chaser, the setlist CueList with DMX on | 3.x |
| A2 | ✓ Stage Monitor with QLC+ and the MIDI pedal: `tools/stage_probe.html` first, then the exported page; current and next cue follow every press | 3.5.0 |
| A3 | ✓ Stage Monitor on the real tablet (10-inch Android and/or iPad, portrait), via *Start Stage Monitor* on the installed app; tablet Wi-Fi off and on; QLC+ quit and restarted | 3.5.0, 3.5.3 |
| A4 | ✓ Stage Monitor: a two-hour soak; the two black colours under stage light; control mode *Previous*, *Next*, *Stop* with the chosen *Safety hold* | 3.5.0, 3.5.5 |
| A5 | ✓ Stage Monitor: a CueList on a hidden page of a multipage frame still reports | 3.5.0 |
| A6 | ✓ Cabling with the real cable bag (lengths, counts, any mic cables): a plan for the next venue, plot and labels printed, pick list used to pack | 3.6.0 |
| A7 | *Update and restart* from 3.6.1 to 3.7.0 | release |

B. Before the next release (the tools)

| # | Check | From |
|---|---|---|
| B1 | Cabling screen, four steps, dark and light; Library round trip of the kit; *Ask Claude…* with a photo of a fixture's back; the `cabling` tool and both ready requests in Claude Desktop | 3.6.0 |
| B2 | The five guided routes start to end; Quick Start *Save and go on*; *Skip*; leaving and coming back to a route; a narrow window | 3.4.0 |
| B3 | Look Builder on a show with moving heads: *Start from Concert*, *Add to the show*, then in QLC+ 5.3.0 the Looks page (one page per group, gobo and strobe looks, circle aimed at a musician, fly out and in); the same show in QLC+ 5.2.2 | 3.3.0 |
| B4 | An upgraded Festival or Pub show in QLC+ 5.3.0 (folders, palettes, Groups page, frame page selector) and in 5.2.2; floor XY pads and Position3D palettes on moving heads | 3.2.0 |
| B5 | Claude Desktop with the packaged macOS app (so far only from the sources) | 3.0 |
| B6 | Dictionary *Ask Claude…*, a dictionary written by Claude, cue notes seen in QLC+ | 3.0.1 |
| B7 | Doctor fixes with a choice, output opened in QLC+ | 2.4.0 |
| B8 | ✓ Fit a console to the real tablet and to a Pi touchscreen: *Fit*, *Check* with its list of small buttons, the result in QLC+'s web page (port 9999) on the device; the iPad sizes against what Safari reports | 3.7.0 |
| B9 | ✓ *Take the show elsewhere (.zip)*: unzip on a computer without your user definitions, open the show in QLC+ and see the fixtures as moving heads, not dimmers | 3.7.0 |

C. For other users (when there is a chance)

| # | Check | From |
|---|---|---|
| C1 | Claude Desktop on Windows with `QLC Swiss Knife MCP.exe` and the launcher | 2.9 |
| C2 | Each language on the Mac; native readers for the seven translations | 3.0.2, 3.4.1 |
| C3 | A Library file moved between two computers | 2.7.0 |
| C4 | The SINCO MIDI patch with a real controller | 2.6.0 |

### 3.7.0 · Another computer, another screen

For moving a show to another machine (a stage laptop, a Raspberry Pi) or another screen (a tablet, a small touchscreen). giopas plays from his MacBook Pro, so this is mainly for other users, and for the day the show moves.

**Status (20 October, branch `feat/v3.7.0`, released as 3.7.0 once merged; B8 and B9 passed).** Both parts are built and committed locally; the wiki (separate repository) has its commit too. 1145 tests pass (1 skipped without the `websocket` module). Version bump, CHANGELOG and release notes are done. Left: the pictures with `python3 tools/shots.py all` (giopas, on the Mac), the merge as in section 8, then A7 (*Update and restart* from 3.6.1).

- Part 1 is `core/definitions.py` (where each definition was found; the zip), `core/quick_start/qlc_library.py` (`stock_dirs()`, `user_dirs()`, `in_stock()`), Doctor D021 to D023 and I009 in `core/doctor/checks.py`, `/api/show/definitions` and `/api/show/travel`, the button in the Doctor and Show Paperwork, and `save_show` with `with_definitions`. Severities, confirmed from QLC+'s `Fixture::loadXML`: D021 to D023 are warnings (a missing mode becomes a generic dimmer sized by the file's channel count). The *chosen folder* source is in `source_of()` but no screen offers a chosen folder yet.
- Part 2 is `core/vc_screens.py` (the sizes; your own in `~/.qlc_swiss_knife/vc_screens/`; Library kind `vc_screen`), `apply_screen()` and `preview_screen()` in `core/vc_builder.py`, `/api/vc/screen-preview`, the panel in `static/js/vc_builder.js`, the outline in `static/js/vc_editor.js`, and `edit_vc` `screen` with `preview` for Claude. A call with no `mode` behaves as before 3.7.0 (text unchanged), so recorded sessions replay to the same file.
- Pixel values: the 7-inch touchscreens (800 × 480, 1024 × 600) and the Pi Touch Display 2 (720 × 1280 native, 1280 × 720 turned to landscape) were checked against shop and maker pages. The iPad sizes (CSS points, landscape) come from memory and are to be checked on the device (B8).
- Tap size: 44 px on the short side (Apple asks for 44 pt, Material for 48 dp), `vc_screens.TAP_MIN`.

**1. Fixture definitions that travel**

A `.qxw` names each fixture's manufacturer, model, mode and channel count but does not carry the definition. QLC+ finds it in its stock library, in the user folder, or next to the workspace as `<Manufacturer>-<Model>.qxf` (`Fixture::loader`). On another computer a custom definition is missing, and channels, sliders and addresses go wrong without a clear message.

- One lookup for every tool: the stock and user folders of the system (`qlc_library.library_dirs()`), the show's folder, and the folder the user chose for decoding. Each definition remembers where it was found: *QLC+ library*, *user folder*, *show folder* or *chosen folder*.
- New Doctor checks (severities confirmed against QLC+'s `Fixture::loadXML` on 20 October: warnings):
  - D021: the fixture's mode is not in its definition.
  - D022: the channel count in the show differs from the mode's channels in the definition.
  - D023: a scene sets a channel beyond the fixture's channel count.
  - I009: the definition is not in QLC+'s stock library (user folder or show folder only), so it has to travel with the show.
  - I003 stays as it is (no definition found).
- *Take the show elsewhere (.zip)*, in the Doctor and in Show Paperwork: the show, every definition that is not in the stock library, saved next to the show under the name QLC+ looks for (so it loads with no copying), the side files (`<show>.stage.json`, `<show>.cabling.json`), and a short text on where definitions go on macOS, Linux, Windows and a Pi if you prefer to install them. A new file every time; fixed timestamps in the zip, as in Show Paperwork's CSV export, so the same show gives the same zip.
- Claude: an option on an existing tool (the tool count stays 28).

**2. Fit the Virtual Console to a screen**

QLC+ places Virtual Console widgets at fixed pixel positions, so a console made on a laptop overflows a small touchscreen and is tiny on a big one. QLC+'s web page (port 9999) draws the desktop layout and scales it down. The VC Visual Editor already has *Screen size* with four sizes and *scale the widgets too*, which scales width and height separately (square buttons get stretched) and leaves the fonts unchanged.

- Screen sizes as data (principle 7), shareable through the Library: the four of today plus a 7-inch 800 × 480 and 1024 × 600 touchscreen (Raspberry Pi and similar), current iPad and Android tablet sizes, Full HD and larger monitors. Pixel values checked before release. Your own width and height. Portrait or landscape.
- Three ways to apply: *Fit* (one factor for width and height, so shapes keep their proportions; the default), *Stretch* (today's behaviour), *Page size only*.
- Fonts scale with the widgets, within limits so text stays readable.
- On a touch screen size, a warning for buttons and sliders that end up too small to tap, with their names.
- The device's outline drawn over the page in the editor before applying.
- The result is saved as usual, as a new `_vN`. It is recorded in the recipe, so a Show Profile can fit another show to the same screen.
- Claude: `edit_vc`'s screen operation takes the size, the orientation and the way to apply.

### 3.8.0 · Stage layouts and per-song tempo

**Released 20 October (tag `v3.8.0`).** Also in: Hold has a tick *Wait for the pedal (Inf)*; an empty Hold box now means 0. New: `core/setlist_tempo.py`, `core/stage_layouts.py`, tests `test_setlist_tempo_380.py` and `test_stage_layouts_380.py`, release notes, wiki pages, translations in the seven languages.

Deviations from the plan below:
- A chaser used by two songs is not named `<name> · 128 BPM`; the clone is named after the song as every setlist clone is, and each song has its own, so the CueList already points to it.
- Beats per step is a per-song field (default 1); the Look Builder's recorded value is not read.
- Layouts are written as meshes only. Colours and the curtain stay in the layout. Built-in layouts use scaled cubes from `generic/cube.obj`, so they work without the user's mesh library.
- Walkways are not written into the show (Cabling keeps them in its plan); the Cabling screen has an *Add* button that places a layout's walkways for the night's stage width.
- Positions are stored relative to the centre line and the back edge, so a layout fits another stage width.
- The Library now has nine kinds.

Decided 18 October, from the wiki of mjcmatrix's fork of QLC+ (https://github.com/mjcmatrix/qlcplus/wiki, by Matt C). Ideas only, no code; Swiss Knife writes only what upstream QLC+ 5.2.2 to 5.3.x reads. Both features credit mjcmatrix by name, with a link, in the CHANGELOG, the release notes and their wiki pages.

**1. Stage layouts.** A saved layout of the stage and the band, used as the base of a new show, the way My kit is the base of tonight's kit in Cabling.

- It holds the stage size and type, drum riser, backline, members by role (vocals, guitar, bass, drums, keys) and where they stand, wedges, curtain or backdrop, the band floor and walkways.
- Kept in the user's settings, shared through the Library; several layouts (full band, acoustic, festival). *Save as layout* takes one from the current show's meshes.
- Quick Start and Stage & Meshes start a new show from it; Cabling takes its band floor, so it is defined once; the Look Builder's *places on the stage* aim at its members.
- Written in the show: the meshes and their positions, as Stage & Meshes writes them today. Colours and the curtain only if upstream QLC+ 5 stores them; otherwise they stay in the layout.

**2. Per-song tempo in the setlist** (the fork's *Show Tempo Sections*).

- A setlist line takes an optional tempo: `Song name | 128BPM` (spaces, case and the `BPM` word optional). Lines without it work as today; *Save setlist…* writes it back.
- A *BPM* column on the Setlist screen, and a check that flags a matched chaser whose step timing does not fit the tempo.
- *Apply tempo* recomputes hold and fade of each step from the BPM and the beats per step (Swiss Knife's chasers run on time; no BPM speed dial). Beats per step: what the Look Builder recorded, else 1, changeable per song.
- A chaser used by two songs at different tempos is copied per song (`<name> · 128 BPM`) and each song's CueList step points to its copy.
- Every change goes through the show in progress, the History and the Doctor. Claude's `setlist` tool reads and writes the tempo.

### 3.9.0 · Tablet on stage (song cards and one Tablet entry)

**Status: released (tag `v3.9.0`, 21 October).** Done: step 0 (the page kit), song cards, Next song banner, views by role, the one screen with two modes, translations. Also done: QR code for the address and the role views. Cards in the Simple page (question 10.4, decided yes by giopas on 21 October) and views by role of your own (id, layout, fields, one player) are in too. Left for later: VC button tiles in control mode, the Setlist order on the live page, shared text size and colours with the Simple page.

The cheap part of the teleprompter idea: what each player needs to know about the next song, on the stage tablet, from data Swiss Knife already has.

Design in [DESIGN_v2.md](DESIGN_v2.md) section 10. The new screen is also the pilot of the page kit that 3.9.5 rolls out.

- **Step 0, the page kit.** `static/css/kit.css` and `skActionBar()` (DESIGN_v2.md section 8): page header, toolbar, change panel, sticky action bar with a chip that names what the main button does, `data-why` for a disabled button, empty and done states, a segmented control. Used only by this screen; no existing screen changes in 3.9.0. Tokens are not touched.

- A card per song: tuning, tempo (from 3.8.0), who starts and how (count-in, drums 4 bars), pedal or FX settings per player, a free note. Edited on the Stage Monitor screen, kept in `<show>.stage.json` (shared by every version of the show), with the Dictionary's descriptions offered as a start.
- *Next song* alert: when the setlist reaches a new song, a large banner shows its card for a few seconds or until the next step; a change of tuning from the previous song is shown in its own colour.
- Views by role in the address: `?role=commander` (cues and card side by side, for the player with the pedal), `?role=vocals`, `?role=band`. Same page, same export, no setup on the tablet.
- From the 3.5.0 phase 3: chosen VC buttons (PANIC RESET) as big tiles in control mode, the Setlist screen's order, a QR code for the address if a small pure-Python encoder fits.
- The page stays offline (nothing from the internet) and read-only by default.
- **One Tablet entry** (giopas, 20 October). The Setlist screen's *📱 Tablet page…* (a static `.html` with every song, ticked off by tap) and the Stage Monitor (live from QLC+) do the same job, putting the setlist on a tablet on stage, and are two places today. Bring them into one *Tablet on stage* area with two modes, *Simple page (no network)* and *Live monitor*. Shared settings (theme, text size, songs shown) are set once. The Setlist button leads there. Rename the sidebar entry, keep the old wiki titles as redirects, and move the wiki text into one page.
- The screen: one sidebar entry *Tablet on stage* with two modes (*Live monitor*, *Simple page*), the song list on the left and a right pane with the tabs *Song card*, *Page* and *Send to the tablet*; the pages follow the stage rules of DESIGN_v2.md section 10.3 (7:1 contrast for the current song, 56 px targets, no motion, colour never alone). Open questions in section 10.4 (cards in the Simple page, one renderer, QR code).

### 3.9.5 · A clearer Swiss Knife

**Released 21 October 2026 (tag `v3.9.5`, merged to `main` and pushed; `tools/ground_truth.py` found nothing unpushed). All five stages are in, the pictures were retaken in the 3.9.5 look (commit `b370fa2`) and the release commit is `e271f1c`. Still open and giopas's: check D2 (Start in its five states, five seconds), check D3 (a guided route with the keyboard only, and the Pub test again from a clean profile), A7 for this version (*Update and restart* from 3.9.0), and the open look at Doctor, Porter step 3 and Setlist in a browser. The status paragraphs below are the working log, kept as written.**

**Status, 21 October: stage A built on `feat/v3.9.5` (three local commits, not pushed; the release is merged only after stage E).** Done: five type steps with the 11 px floor, radii 8/6/pill, motion tokens and the reduced-motion rule, `--*-text` colour pairs and `--accent-ring` in all three themes (`tests/test_tokens_contrast.py`), `:focus-visible` everywhere, the four button kinds (`btn-accent`, `btn-surface`, `btn-ghost`, `btn-danger`), no inline style in the shell, and every emoji replaced by a sprite icon (20 new symbols), with the i18n keys and translations of the seven languages migrated in one step (`tests/test_ui_lint.py`). 1246 tests pass. Not done in A, on purpose: bundling a font (open question 3 of DESIGN_v2.md, waiting for giopas), the 6/10/5/3 px padding and the 86 hex colours in `style.css` (the design leaves tools on their own spacing until they move to the kit in stage C), the before and after contact sheet (`python3 tools/shots.py all` on the Mac). Two server messages in `routes/` still name *Open…* by its old emoji. Inter is bundled (`static/fonts/`, licence included). The light theme's teal (`#0b7a70`) and orange (`#a05508`) are a little darker so that text on them passes 4.5:1.

**Stage B built the same day (ribbon with Doctor by kind and a split Open, Start that follows five states, recents with date and Doctor result, side menu with recent tools and folding groups; the state rules are tested with node in `tests/test_start_state.py`). Left in B: nothing from the design; the five-second test D2 is giopas's. Next: stage C, the kit on every tool.**

**Stage C built the same day (a chip in the kit's words on every footer, a reason beside every disabled main button, a toast with Undo and History after each Apply, the Setlist's one main button; the writing buttons are audited in the CHANGELOG). Open question 4 settled: *Save Songs* only keeps working state in the session, so it is a quiet button now. Left in C: the change panel before Apply (a list of what will change) was not built, the existing summaries and outcome lines already say it. Next: stage D, Doctor by kind, the Porter, Setlist rail and tables.**

**Stage D built the same day (Doctor summary by kind with filters, Porter step 3 on the mapping list with a remembered stages toggle, Setlist folds and match pills, table pass). Not looked at in a browser yet: check Doctor, Porter step 3 and Setlist by eye. Left for E: the plain-language meaning of each Doctor rule. Next: stage E, the words.**

**Stage E built the same day (one outcome sentence under each tool title, 25 tooltips cut to 20 words, a plain meaning for every Doctor rule, all in the seven languages; checked by `tests/test_ui_lint.py`). No tool rename was confirmed, so none was made. All five stages are built; before the release remain: the `--missing` commands, the picture retake, the release notes, the merge command, and giopas's checks D2 and D3.**

**Release prepared the same day: `[Unreleased]` became `[3.9.5] — A clearer Swiss Knife`, `VERSION` is 3.9.5 (also in the README, the spec and the installer), the `--missing` lists show no new untranslated sentence (about 1000 per language are names and technical strings that were already there). Left for giopas: retake the pictures (`python3 tools/shots.py readme`, `gif`, `stage`, `cabling`), checks D2 and D3, then merge and tag.**

Decided 21 October (giopas). Design: [DESIGN_v2.md](DESIGN_v2.md); mockups: `mockups/mockup_D_v2.html`. Look, structure and words of the app, from three outside UX reviews checked against the code. **No change to `core/`, to the API routes or to what any button writes**; recorded sessions replay to the same file. One branch, five stages, each ending with the tests green and a before and after contact sheet from `tools/shots.py`. Details, files and acceptance in DESIGN_v2.md section 12.2.

- **A. Foundation.** Five type steps with a floor of 11 px, shared spacing and radii, semantic colours with soft and text pairs, `:focus-visible`, reduced motion, emoji replaced by the icon sprite (first a script that strips the emoji from the keys of the seven language files), inline styles in the shell to classes, the button classes folded into four. Decide whether to bundle a font.
- **B. Shell and Start.** Ribbon (room for the file name, the Doctor pill counts kinds of problem, save states, a split *Open…*), sidebar (recent tools, active bar, label contrast), Start that follows the state (no show, route in progress, error, unsaved changes, clean), recent shows with date and Doctor result.
- **C. The kit on every tool.** `skActionBar` everywhere, one meaning for each verb that writes (Apply to the show, Save as new file, Export, Save to settings), `data-why` on disabled buttons, the change panel, toast and History highlight; an audit of every button that writes, in the CHANGELOG.
- **D. Key screens.** Doctor summary by kind, Function Porter step 3 opening on the mapping list, Setlist rail and match pills, tables.
- **E. In-app words.** Header sentences, tooltips, empty states, confirmed tool renames; the seven languages once.
- New automatic checks: `tests/test_tokens_contrast.py` (WCAG ratios of the token pairs in the three themes) and `tests/test_ui_lint.py` (no Apply without summary and `data-why`, no literal font size below 11 px, no inline style in the shell and the kit).
- Checks for giopas: **D2** the Start screen in each of its five states, a new user finds where to start in five seconds; **D3** a guided route with the keyboard only; the Pub test again from a clean profile, 12 minutes or less, same file byte for byte.

### 3.9.6 · Plain-language wiki and README

**Status: built and prepared for release on 21 October (branch `docs/v3.9.6` in the main repository and in `wiki/`; version, CHANGELOG and release notes done). Check D1 was not done before the release and stays open. Progress is logged under *Log* at the end of this entry.**

Decided 20 October (giopas), moved after 3.9.5 on 21 October because the wiki describes the screens 3.9.5 changes and its pictures are retaken then. Docs only, so no installer test. Swiss Knife is a powerful tool and must also be extremely clear to everyone. No new features; the words change.

- Review every wiki page and the README, and rewrite where needed so that a reader of 10 or 15 can follow each feature. Not every page needs a full rewrite: add an intro box and a worked example where the page is dense.
- Each feature page starts with a short box *In one minute*: what it is for, in everyday words, with an example from a real gig (a pub, a band of five, a pedal).
- Terms explained the first time they appear (chaser, step, fade, hold, BPM, beat, mesh, DMX universe, cue list), or linked to one *Words used here* page.
- A table or a small picture where a number or a layout is easier to see than to read; the 3.8.0 Setlist section on tempo and Beats is the model.
- The README gets the same treatment: what Swiss Knife is in three sentences, who it is for, the first ten minutes (install, open, Quick Start), then the feature list in plain words.
- The Pub test (section 5) is the test: someone who has never used the tool follows a page and gets the result.
- Plain prose rules stay: no dashes as connectors, no marketing tone. Plain does not mean childish.
- In-app texts (tooltips, the guide) are done in 3.9.5 stage E; the wiki uses the same wording.
- Page shape, the *Words used here* page and the order of the pages: DESIGN_v2.md sections 11 and 12.3. `tools/plain_check.py` (advisory) lists long sentences, terms used before they are explained and pages without the *In one minute* box.
- Check **D1**: the Pub test for the docs, two readers, one of them not a lighting person.

**Log (3.9.6)**

- 21 October: `ground_truth.py` clean apart from two stale `maintenance.lock` files, which were removed.
- 21 October, steps 1 to 3 of DESIGN_v2.md 12.3 done: *Words used here* (new wiki page), the README, and every wiki page to the template of 11.2 (box, before you start, example, if it does not work, words), the 36 pages and the three stubs apart. `tools/plain_check.py` and its test are in; it reports 0 pages without the box, an average sentence of 14 to 16 words, and Cabling, Look Builder and the tablet page as the longest (about 17). The full suite passes (1286 tests, 1 skipped without `websocket`).
- Tablet on stage is documented in the new wiki page `Tablet-on-stage`; `Stage-Monitor` stays as a pointer. The app's **?** button and `tests/test_ui_consistency.py` use the new name (one line each).
- The wiki and README button names follow the app since 3.9.5 (no emoji).
- Left: **step 4**, the pictures (the 3.9.5 pictures were retaken in `b370fa2`; run `python3 tools/shots.py all` only if a screen changed since), **step 5**, check **D1** (the Pub test for the docs, two readers, one of them not a lighting person, on Quick Start and Rig Reducer), the Italian text of the new page read by giopas, then the release: bump `VERSION` and the README title to 3.9.6, move `[Unreleased]`, `python3 tools/release_notes.py v3.9.6`, merge, tag, push (section 8).
- Git: the sandbox cannot push. Both repositories carry a local commit on `docs/v3.9.6`.

### 3.9.7 · Security audit and a clearer Show Paperwork

**Status: released on 21 October (tag v3.9.7; `docs/SECURITY_AUDIT_3.9.7.md`; 1,329 tests passed at the time).**

- **Show Paperwork** reads in four numbered steps (*Who is it for?*, *What goes in*, *On every page*, *Check it*); the presets are toggle chips that can be combined, the Custom chip is gone, a count and a "Changed by hand" tag show what is in. What each button writes did not change.
- **Audit**, eleven findings (F1 to F11), all fixed with tests in `tests/test_security_397.py`; `tools/xss_probe.py` (advisory) loads a show of script payloads into every screen. Residual risks are listed in the audit.
- Left for giopas: pictures of Show Paperwork (`python3 tools/shots.py showbook`), a read of the new Italian texts, and the checks still open from 3.9.6 (D1, D2, D3).
- Rule from now on: a new screen that loads anything from outside the app, or a new route that writes to a path the page sends, needs a line in the audit's *Repeat* section and a test.

### 3.9.8 · Shows in the Setlist and the Song Builder (released 23 October 2026, tag v3.9.8)

**What it is.** A setlist cue can play a QLC+ Show (a timeline) for a song with music or a click, and a plain scene or chaser for the others. The tool now sees inside a Show, and a new tool builds a song's Show from a table.

- **QLC+ behaviour, played by giopas on 22 October.** A cue can start a Show; the next click cuts it completely (sound included), Previous brings it back from 0:00, Stop darkens everything, a Show followed by a Show replaces it. Read in QLC+'s source: a Show item has only a function, a start, a length and a colour; the runner never loops, cuts or stretches an item and sets no fade, and a sound always plays from its start. So fades, loops and lengths come from the functions themselves.
- **Show awareness.** `core/media.py`; Doctor D004 (empty Show), D018 (Show with no light), D024 (missing sound or video file), D025 (cue shorter than its Show); `contains` and `show_ms`; the Setlist's Show pill; a warning when Apply replaces an edited copy of a Show; the media list in the travel zip READ ME; dictionary draft. `tests/test_shows_398.py`.
- **Song Builder** (own tool under *Run the show*, below Setlist). A table of parts: a look (scene or chaser), a length, a repeat, fades and, for a chaser, beats per step. One unit for the whole song (seconds, bars or beats at a BPM); a length can also be *to the end* of the music (last part only) or *until* a point counted from the start; ⇥ fills the number that reaches the end of the music; ⧉ copies a row. One music track that is never cut (a sound function, a file by path, or *no music*). Parts with the same name share a track. A coloured bar shows the parts and the free time as it is typed. Fades are a copy of the scene (an empty box keeps the scene's own fade, `0` forces none); a chaser copy loops and follows the BPM. The table is kept on the Show (`SwissKnifeSong`), a rebuild replaces the Show and its copies. A step in the History. Claude's `song_builder` tool. `core/song_builder.py`, `routes/songbuilder_routes.py`, `static/js/songbuilder.js`, wiki *Song-Builder*, `tests/test_song_builder.py`.
- **Demo and test shows.** `tests/corpus/SongBuilder_demo.qxw` (+ `.wav`, QLC+ 5.3, two songs in the cue list) made by `tools/make_songbuilder_sample.py`; wiki *Test-Shows*; screenshot `25-song-builder.png`.
- **Security pass.** Names escaped, picks by data attribute (no inline handler), caps (300 parts, 3,000 items, 24 hours), plain-text names and paths, 16 KB read of a music file, stored table capped at 200 KB; `tools/xss_probe.py` visits the screen (clean).
- **Dropped.** *Split at markers* (one Show per section) was built, tried and reverted on 23 October (commit 8a6a050): a song with its music stays one Show and one cue; a sound item cannot be cut. Splitting into cues stays the old, by-hand way.
- **Hand checks done by giopas on 23 October.** A ten-part song with music ends with the music; the Show plays as a cue; a 3 s fade in and out on a scene is visible; a chaser copy (3 steps, 2 beats a step at 60 BPM) keeps cycling for the whole 16 s part. Nothing is open.
- **Left for the wishlist.** A click track made by the tool, a section-split helper, a read-only picture of a Show (see section 3).

### 3.12.0 · Brightness levels (released 5 November 2026, tag v3.12.0)

**Asked by giopas on 5 November 2026**, right after 3.11.0, on his SangAKlang show: the brightest scene alone does not show a limit chosen long ago (the Ceilings reach 100% in 2 scenes of 100, but nine in ten stop at 90%), and he wants to set the level directly (100, 75, 50) instead of scaling again.

| # | What | Status |
|---|---|---|
| 1 | *Usually up to X%* per card and per fixture: the level nine lit scenes in ten stay at or below (`usual_top` in the baseline). | done |
| 2 | *Brightest scene to __%* per card and for every card: **Scale** (slider so the brightest lands there), **Limit** (`caps`: only values above come down; applied after the scale, kept in the recipe, listed in the history as *limit X%*), **✕ limit**. *After your change* line on each card. | done |

Built and tested (1,680 tests), seven languages, wiki Brightness page, screenshot 06. Note: while finishing, two files copied back in the wrong order brought older copies of `brightness.js` and `style.css` into the folder; found by a check, fixed before any commit. 3.11.0 as released was checked and is right.

### 3.11.0 · Notes from a gig (released 5 November 2026, tag v3.11.0)

**Asked by giopas on 5 November 2026**, after preparing a new show file from an old one. Fifteen points, in his order. Status, 5 November: all fifteen built, with tests (1,667 pass), the seven languages, the wiki pages (Setlist Manager, Stage and Meshes, Cabling, Tablet on stage, Connect Claude, Community Library), the Claude tools page and the CHANGELOG. Checked on screen with the Festival test show. **Release, 5 November (giopas asked for it the same morning):** version 3.11.0, CHANGELOG section *Notes from a gig*, release notes in `docs/release-notes/RELEASE_NOTES_v3.11.0.md`, every picture retaken (`tools/shots.py all`), `tools/xss_probe.py` clean, a plain-language pass on the new texts and their seven translations. Left: merge, tag and push (section 8).

**Hand checks for giopas:** rename a CueList and its chaser, then open the saved file in QLC+; open an older show and see its songs; the beams on a show with tilted heads (do they point where QLC+'s 3D view shows?); click a fixture in Cabling and connect it by radio; mark a cable venue and read the pick list; a request to Claude from *Describe the wiring* with the same show open in the window; pull the network cable and watch the dot; switch the views by role off and open `?role=band` on the tablet.

| # | Where | What | Status |
|---|---|---|---|
| 1 | Setlist Manager | Rename a CueList (✎ beside it; can rename its chaser too). New VC operation `rename_widget`, also for Claude's `edit_vc`. | done |
| 2 | Setlist Manager | A show opens with the songs its CueList already plays, matched to the original functions (a copy made by *Apply* points back to its original). The first CueList is selected. | done |
| 3 | Stage and Meshes | Show or hide meshes and fixtures in the two views, and choose which are drawn on top, so a fixture inside a truss can be clicked. View only. | done |
| 4 | Stage and Meshes | A rough beam from each fixture (its rotation and the lens of its definition, 25° when unknown), on the plan and the front view. | done |
| 5 | Cabling | Click a fixture on the plan (or its name in a chain): after another fixture, first on an output, or by radio through a wireless receiver (placed beside it; a transmitter chain is added when none sends to it). | done |
| 6 | Cabling | The terminator mark sits inside the last fixture, drawn after the fixtures. | done |
| 7 | Cabling | *Show the meshes (band floor)* on Places and Plan (`hide_band` in the plan file); routing still avoids them. | done |
| 8 | Cabling | *Describe the wiring to Claude* makes a request to paste in Claude Desktop; new `cabling` *action=wire* (layout without chains, then chains by name or id, cable marks); the page reloads the plan when the plan file changes (`/api/cabling/rev`, the file time: the MCP server is another process). Swiss Knife itself still never calls an AI. | done |
| 9 | Cabling | `cable_marks` per destination device (`f:<id>` / `i:<id>`): buy (shopping list, no C005), borrowed or venue (not taken from the kit; own pick list sections; label on the plot). | done |
| 10 | Cabling | ☆ on an alternative (`preferred` in the plan file); *Propose* picks it first; Claude's `choose` marks it too. Reading chosen by Claude: one preferred alternative, not several saved plans (giopas to confirm). | done |
| 11 | Settings, Claude | `core/netcheck.py`: a TCP connection to claude.ai and github.com, nothing sent, kept 20 s. Dot beside *Connect to Claude*, *Check now* and in the card; checked every 30 s while the window is visible. | done |
| 12 | Tablet on stage | Column names; *Name shown on the tablet (optional)*, the cue name as hint. | done |
| 13 | Tablet on stage | Plain explanation; each view shows *Name of the view* and *Its address ends with …/?role=word*. | done |
| 14 | Tablet on stage | *Use views by role* (`roles: false` in the settings; the page then gets no views). | done |
| 15 | Library | *My kit (Cabling)* in *Where my items are*. | done |
| 16 | Brightness | Asked on 5 November during the release: *was it changed before, is there room?* Each card shows the brightest scene and the room to go brighter (read from the scenes, always right); a box lists earlier Brightness changes read from the recipe chain next to the file (`brightness.history`: undo and redo counted, a jump in the History flagged, a file edited after saving flagged); the counter warns about values cut at full or going dark. | done |
| 17 | Brightness | Sliders by fixture group (the show's groups, plus *Not in any group*; a fixture in several groups keeps the last value). | done |
| 18 | Brightness | The *↺* button sat over the fixture list: now *↺ 100%* under the card's slider. | done |

### 3.10.0 · VC Editor and Song Builder extras (finished, waiting for the push)

**Status, 1 November 2026 (branch `feat/v3.10.0`, local commits, not pushed): finished and hand-tested; version bumped to 3.10.0, release notes in `docs/release-notes/RELEASE_NOTES_v3.10.0.md`; 1,643 tests pass.** Done: A.1 resize by handles, A.2 the four widgets (Knob, XYPad, SpeedDial, Clock, from the reference file `tests/corpus/VC_widgets_qlc530.qxw`), A.3 templates with keys and MIDI, B.1 the click track with beep, wood block and soft tick, B.3 the picture of a Show. Found in giopas's hand tests and fixed: resize bounds with a duplicated ID, a Grid box in the toolbar, the upgrade note stays until *Not now*, the message after a resize stays, a clearer duplicate-ID message; a rebuilt song now updates the Setlist's copy of the Show (before, the copy lost its lights and music); the Setlist function list shows each function once (a ✦ marks an original with a copy). The Setlist screen is now called **Setlist Manager** in the interface, the languages, the README and the wiki. Hand checks passed: resize, the four widgets in QLC+ 5.3, a template with bindings, the click track in QLC+ (plays 32 s, lights on the beat), the Picture in the Setlist Manager and in the Doctor. Not hand-tested in QLC+: a key or MIDI press on a button made from a template (covered by tests). Checks of 1 November: Bandit has the same totals as 3.9.8, `pip-audit` is clean, no personal names or paths in the pushed files, the seven languages have every screen text (the rest of the `--missing` list is code and Claude tool text). Left: retake the pictures (`python3 tools/shots.py all`, the menu name changed), run `python3 tools/xss_probe.py` once more, then merge, tag and push (section 8).

**Choices made while building A.3 (giopas to confirm or change).** A template keeps the key and MIDI input (universe and channel) of each widget only when *keep keys and MIDI inputs* is ticked on save; the input *device* of a universe is not part of a page and never travels. On apply, the template shows every binding first: taken, or *set again* when the show already uses it, when the template repeats it or when it is not a valid key or input. A clash is never written; the Trigger Manager's own key and universe-and-channel check decides. Default on apply is *keep* for a template that has bindings, *drop* for one that has none.

**Scheduled on 23 October 2026 (giopas); scope decided the same morning (see *Decisions* below).** Both parts improve tools that exist; neither adds a new screen. Work on a branch `feat/v3.10.0`. Hand checks in QLC+ are listed at the end, as in section 9.

**A. VC Editor extras** (from the wishlist, written out)

1. **Resize by dragging handles.** Today a widget's size is typed. A widget selected in the editor gets handles on its corners and sides; dragging changes `w` and `h` (and `x`, `y` for the left and top handles). **It always snaps to a grid, and the grid step can be changed (coarser or denser) in the editor** (giopas). One History step per drag, not one per pixel. Works for frames and their children, and keeps a child inside its frame.
2. **More widgets: knob, XY pad, speed dial, clock.** Each becomes a kind that *Create* offers beside Button, Frame, SoloFrame, Slider, Label and CueList, with the settings QLC+ 5.x writes for it. The rule from the Porter and the Doctor stays: write only what QLC+ itself writes, and check every new kind against a real file made in QLC+ first.
3. **Templates with key or MIDI bindings.** A template (for example a page of song buttons) can carry the key or MIDI input that a widget uses, with a clear marker for what is taken from the template and what must be set again. Applying a template must not create a clash: the Trigger Manager's clash check runs on the result and is shown before apply.

**Decisions (giopas, 23 October 2026)**
- **All four widgets** in this release: knob, XY pad, speed dial, clock.
- **A widget kind that only QLC+ 5.3 reads, in a show saved for 5.2.2:** the editor says the show needs QLC+ 5.3.x or later, and **allows it and converts the file to 5.3 compliance** (it does not refuse). The conversion uses the existing *Upgrade to QLC+ 5.3* steps; which steps run by default, and whether the user sees them first, is settled at the start of the implementation chat (proposal: show the steps, as the Upgrade screen does, and write nothing without a click).
- **Resize snaps always**, to a grid whose step the user can change. The *Fit* grid of 3.7.0 is the starting point.
- **Delivered 23 October:** `tests/corpus/VC_widgets_qlc530.qxw`, saved by QLC+ 5.3.0 with a knob, an XY pad, a speed dial and a clock. The XML in it is the only reference; nothing was written from memory.
- **Agreed 23 October:** the upgrade to 5.3 is *proposed by default* when one of the four widgets goes into a show saved before 5.3 (a note and *Review the upgrade*), never done without a click. The click track gets a choice of sound.
*Still to settle at the start of the chat:* what a template keeps of key and MIDI bindings (see A.3).

**B. Song Builder extras** (from the wishlist, written out; two items remain: the click track and the picture of a Show)

1. **A click track made by the tool.** A plain audio file (standard library `wave`) with a click on every beat and a louder one on the first beat of each bar, at the song's BPM and for its length, written as a new `.wav` next to the saved show, never over a file. It can then be chosen as the song's music. No dependency is added.
2. **The split helper is dropped** (giopas, 23 October 2026): splitting a song into cues stays the old way, by hand in the cue list (see 3.9.8, commit 8a6a050).
3. **A read-only picture of a Show.** The coloured bar of the Song Builder, but for any Show of the open file (tracks, items, music), shown in the Setlist next to the Show pill and in the Doctor's findings for Shows. No dragging: QLC+ has its own timeline editor for fine work.

*Not planned:* a drag and drop timeline editor.

**For both parts.** The standing rules apply: words in plain language and in all seven languages, a wiki page updated, `CHANGELOG.md` and the version, tests (one per rule and per route), the Claude guide if a tool changes (`vc_pages`, `edit_vc`, `song_builder`), and a line in the security audit's *Repeat* section for anything that writes to a path the page sends (the click track does).

**Hand checks before the release (QLC+ 5.3)**
- A resized widget keeps its size after saving and reopening in QLC+.
- A show saved for 5.2.2, given a 5.3-only widget and converted, opens in QLC+ 5.3 with the widget working.
- Each new widget kind opens, shows and works in QLC+ (the knob, the XY pad, the speed dial and the clock each tried once).
- A template applied with bindings triggers the right function by key and by MIDI.
- The click track plays in QLC+ in step with a built song.

## 3. Wishlist and dropped ideas

**Wishlist** (no date)

| Item | Note |
|---|---|
| Import markers into a Show or a CueList | The band has song sessions with markers but uses no DAW at gigs. Read a DAW's marker list (REAPER marker CSV first) and bring it into a Show or a CueList: each marker becomes a step of the CueList chaser, with infinite hold (pedal) or its own duration (backing track), or a marker on the Show's timeline. Fits with the tempo and with the Song Builder. |
| Teleprompter | Chords and lyrics following the setlist on the stage tablet, from `song_writer`, ChordPro or plain text. Moved here on 23 October. The design and its six open questions are at the end of this section. |
| Colour themes | Push a show, or part of it, towards a colour, keeping brightness and timings. Moved here on 23 October; the design is at the end of this section. |
| Porting by eye | A table per fixture pair (source channel, what it does, target channel) shown before porting, and the choices kept as a Library item. Moved here on 23 October; the design is at the end of this section. |
| Compare, more detail | Widget position and size, key and MIDI bindings, timings in seconds, a Markdown export. Compare stays read-only. |
| Power planning | Circuits and powerCON chains from `PowerConsumption`, on the Cabling kit model. |
| Cabling extras | A network switch or Wi-Fi between computer and node, cables in QLC+'s 3D view, trusses in 3D, links to shops. |
| Porter | Replace all of a widget's bindings when a ported widget takes over; fan-in ordering by Left, Right, Front and Back in names. |
| Doctor | Renumbering of fixtures and groups (D002), more CueList, matrix and bound-scene repairs; D012 belongs to a future MIDI manager. |
| Moving heads | Positions beyond what the Look Builder sets (pan and tilt are centred unless set). |
| Quick Start | Its rig in memory as the Porter's target (only if the save-first hand-off feels clumsy); write `5.2.2` instead of `4.13.1` as the QLC+ version (QLC+ never reads it; it changes the golden files). |
| Rig Editor | Rename, add and wiring in one place. |
| MIDI learn simulation | Tell what a message would trigger. |
| Folder names | In the user's language or naming profile (the upgrade writes English, like the Show Wizard). |
| Separate `build_chaser` and `describe_show` Claude tools | Covered by `build_looks` and `show_summary`. |

**Dropped**

| Idea | Why |
|---|---|
| A new cross-mapping engine for the Porter (20 Oct brief) | `core/capability_map.py` already does it, deterministically, and keeps the white emitter that the brief's blend would lose. |
| Revert or copy single changes from Compare (20 Oct brief) | Copying between files with different IDs is the Porter's job; a second way would duplicate it with the most risk of breaking a show. |
| `.mid` marker files and automatic look choice by an AI (20 Oct brief) | Swiss Knife never calls an AI itself; marker names can be matched by rules, and Claude works through the MCP tools. |
| The audio-trigger helper; upstream bug reports to QLC+ | Dropped earlier. |

### Designed, not scheduled

The two items below were planned as 3.10.0 and 3.11.0 and moved to the wishlist on 23 October 2026. Their text is kept as it was.

#### Teleprompter (was 3.10.0)

Chords and lyrics following the setlist on the stage tablet. **The source is not fixed to `song_writer`.** The same screen should take three kinds of text: `song_writer` notation, ChordPro (`.cho`, `.chordpro`, `.pro`; `{title:}`, `{start_of_chorus}`, `[C]` inside the lyric) and Ultimate Guitar style plain text (chords on the line above the lyric, `[Verse]` headers). Each is read into one inside model (song, sections, lines of lyric with chord positions) and the page uses only that model. To be designed when song cards have been used at a gig, and a **design review comes first** (see *Open design questions*).

- The notation files are taken from a folder and put inside the exported page, so it still needs no internet. Songs are matched to the setlist with the setlist's own name matching.
- A CueList step named like a section (`03 - Chorus`) brings that section of the sheet (`[Chorus]`) to the middle of the screen and highlights it; manual scrolling stays possible.
- Text size A− / A+, chords and lyrics, lyrics only.
- Depends on a section name Swiss Knife can match, whatever the format: `[Chorus]` in song_writer and UG, `{start_of_chorus}` or `{comment: Chorus}` in ChordPro. A file with no section names still works as a plain scrolling sheet.

**Open design questions (for a separate design session, not decided here)**

1. The matching rule between a CueList step (`03 - Chorus`) and a section (`Chorus`, `Chorus 2`, `Verse 1`, `Ch.`): exact, ignoring numbers and case, or a per-song map.
2. Reading UG text: chords above the lyric need column alignment, and many files are pasted with wrong spaces. Tolerance, and what to do when a line cannot be read (show it as it is).
3. ChordPro scope: which directives are read (title, key, capo, tempo, comment, chorus, verse, bridge), which are ignored, and how `[C]` inline chords are drawn.
4. How the files reach the page: a folder or a pick, matched to the setlist by the setlist's own name matching; embedded so the page stays offline and read-only; size limit per page.
5. Screen behaviour: scroll and highlight when a step changes, manual scroll hold, A−/A+, chords and lyrics, lyrics only, transpose or not, dark/light on a stage.
6. Where the file stays the owner of its text: Swiss Knife never edits the song files (one writer).

#### Colour themes and porting by eye (was 3.11.0)

**1. Colour themes.** Push a whole show, or part of it, towards a colour: more green for a Saint Patrick's night, more blue, more red, or a song re-themed to suit a venue's backdrop.

- *Shift towards* a colour by an amount, *swap* one colour for another within a tolerance, or *rotate* every hue.
- Brightness stays as it is: dimmers, strobe, timings and every non-colour channel are untouched; whites and near-whites stay white.
- Scope: the whole show, one song's chaser and its scenes, or a fixture group. Colour-mixing fixtures get new values; colour-wheel fixtures get the nearest slot (`core/capability_map.py`); QLC+ 5.3 colour palettes are changed with them.
- Before and after swatches for each scene before applying. Recorded in the recipe, so a theme (*Saint Patrick's*) can be saved as a Show Profile and applied to another show.

**2. Porting by eye.** The Function Porter already translates between fixture types by capability (`core/capability_map.py`). What is missing is seeing it: a table per fixture pair (source channel, what it does, target channel) shown before porting, and the choices kept as a Library item for the next port between the same two models.

## 4. Release history

Details of each release are in [CHANGELOG.md](CHANGELOG.md), `docs/release-notes/` and the two archives.

| Versions | Dates | What they did |
|---|---|---|
| 1.3.2 to 1.10.0 | 23 Sep to 1 Oct | The foundation: one safe writer, the Workspace Doctor and its fixes, Quick Start, Function Porter, Rig Reducer, looks and chasers, VC Visual Editor, meshes, the show in progress, Show Paperwork, guided routes. |
| 2.0.0 to 2.2.1 | 1 to 5 Oct | The Pub test passed; fixture groups, Compare, the recipe, Show Profiles, UI polish. |
| 2.3.0 to 2.7.0 | 5 to 6 Oct | Themed releases: new-show flow, Doctor and Quick Start, looks and stage, paperwork and setlists and MIDI, languages and the Library. |
| 2.8.0 to 2.8.6 | 6 to 7 Oct | Packages for three systems, the update check, the logo, Windows installer. |
| 2.9.0 to 3.0.3 | 8 to 9 Oct | Swiss Knife as an MCP server for Claude; the 3.0.0 milestone; eight languages. |
| 3.1.0 | 14 Oct | QLC+ 5.3 Show Wizard shows: palettes read everywhere, Doctor D019 and D020, Wizard Repair. |
| 3.2.0 | 15 Oct | Upgrade to QLC+ 5.3 for older shows; Doctor I008. |
| 3.3.0 | 15 Oct | The Look & Chaser Builder in the wizard's families: gobo, strobe and level looks, places, movement effects, a page per group. |
| 3.4.0, 3.4.1 | 16 Oct | One way forward in the guided routes; the languages checked screen by screen; `tools/shots.py` and `tools/release_notes.py`. |
| 3.5.0 to 3.5.5 | 17 Oct | Stage Monitor: the current cue live on a tablet on stage, black colours, preview in the browser, Start Stage Monitor, asking before replacing a page, Stop and *Safety hold* in control mode. |
| 3.6.0 | 20 Oct | Cabling: a DMX cabling planner with the kit you own, 24 checks, plot, pick list, labels and load-in order; Claude's `cabling` tool. |
| 3.6.1 | 20 Oct | Ready for the gig: the show path checked on stage (A1 to A6); fixture definitions and input profiles found in every folder QLC+ uses. |
| 3.7.0 | 20 Oct | Another computer, another screen: definitions that travel (Doctor D021 to D023, I009, the travel zip); the Virtual Console fitted to a screen (Fit, Stretch, Page size, Check, tap-size warning). |
| 3.8.0 | 20 Oct | Stage layouts and per-song tempo: saved layouts of the stage and the band (three built in, shared through the Library), a tempo per song in the setlist with *Apply tempo*, *Wait for the pedal* on Hold. |
| 3.9.0 | 21 Oct | Tablet on stage: song cards, the Next song banner, views by role, a QR code, one screen for the live monitor and the simple page, the first use of the page kit. |
| 3.9.5 | 21 Oct | A clearer Swiss Knife: type scale and bundled Inter, four button kinds, ribbon and Start that follow the state, the kit's chip and reason on every footer, Doctor by kind, plain words under every tool title. No change to `core/` or to what a button writes. |
| 3.9.6 | 21 Oct | Plain-language docs: the README and every wiki page rewritten to one shape (*In one minute*, steps, *If it does not work*), a *Words used here* page, the Tablet on stage page, `tools/plain_check.py`. Docs only. |
| 3.9.7 | 21 Oct | Security audit (eleven findings fixed: Host and Origin checks, no CDN script, tablet server allowlist, safe save paths, safer updater and XML) and a Show Paperwork screen in four steps. |
| 3.9.8 | 23 Oct | Shows in the Setlist and the Song Builder: Doctor D004, D018, D024, D025 for Shows, a Show pill in the Setlist, a new Song Builder tool (a song as a table of parts, one unit, to the end / until, fades, music or none, a bar with the free time), Claude's `song_builder` tool, a demo show and the *Test-Shows* wiki page. |

## 5. Goal and the Pub test

The goal is to build the next show file with the tool, and not by asking an AI to patch XML. The tool must reduce or adapt a rig, port looks and effects, generate looks and chasers, lay out the Virtual Console, place fixtures and meshes in 3D and validate everything before export. The result has to be deterministic (the same input gives a byte-identical output), accurate (QLC+ opens it cleanly and it behaves on stage) and useful to other QLC+ users (conventions are configurable and nothing is hard-coded to one band's habits).

The acceptance benchmark was the **Pub test**: rebuild the 6-fixture pub show from the 14-fixture festival show using only Swiss Knife. It passed in 2.0.0 in 12 minutes, with the Doctor at 0 errors, the show played in QLC+, the same patch, groups, looks, chasers, pages and setlist as the hand-made show, and a byte-identical replay from the recipe.

## 6. Principles

These apply to every change.

1. **Never overwrite.** Every write produces a new file: `<name>_v<N+1>.qxw`. The original is never touched. The one exception is the Stage Monitor: a page from an earlier Stage Monitor export is replaced, and only after a yes (see *The one exception* in section 7).
2. **One writer.** All `.qxw` output goes through `core/qxw_io.write_qxw()`, which keeps the XML declaration and the `<!DOCTYPE Workspace>`. A load, write, load round trip must lose nothing.
3. **Deterministic IDs and ordering.** New IDs are `max(existing) + 1` in a stable order. Generated XML has no timestamps or random values. Golden-file tests compare output byte for byte.
4. **The Doctor gates every export.** Quick Start, Porter, Rig Reducer, Look Builder and VC Builder run it before writing. Errors block the export and warnings go into the report.
5. **Safe show content by default.** Generated scenes declare every channel of every fixture they touch, keep strobe and internal-program channels at 0 unless asked, and always include a PANIC RESET. A VC button and a chaser step never share a scene.
6. **QLC+ is the reference.** Every generator has a manual open-check (section 9) before release.
7. **Conventions are data.** Naming, palettes, VC screen sizes and templates live in JSON profiles that users can share.
8. **Tests and CI are green before a merge.** Nothing merges without tests.
9. **A visual change does not change what a button writes.** Look, wording and structure may change in a redesign; `core/`, the API routes and the files written do not, unless a defect is found and justified separately.

## 7. Standing decisions

The reasons and dates are in the archives.

| Topic | Decision |
|---|---|
| Saving | Every tool that writes a `.qxw` saves a new `_v<N+1>` file. |
| The one exception | A page from an earlier Stage Monitor export (`index.html`, `serve_stage.py`, Start Stage Monitor; they carry a mark) is replaced only after a yes, in the app and for Claude (`replace=true`). Files the Stage Monitor did not write are refused. |
| Side files | Settings that belong to a show but not to QLC+ live next to it without `_vN`: `<show>.stage.json`, `<show>.cabling.json`. Personal kit and stage layouts live in the user's settings and travel through the Library. |
| No AI or internet from Swiss Knife | Swiss Knife never calls the internet or an AI itself. Claude works through the MCP tools or an *Ask Claude…* window; what Claude proposes is saved only after the user confirms, each value with its source. |
| Claude | The only AI connected (others cannot start a local program; putting Swiss Knife online is not planned). Full tool set, new files only (plus the Stage Monitor exception), only the folders giopas lists. Connection by one `.mcpb` for Claude Desktop. |
| Supported QLC+ | 5.2.2 to 5.3.x. QLC+ 4 is not a target. Behaviour verified in real QLC+ (`tools/qlc_check.py`), not only by reading XML. |
| Fixture tilt | QLC+ 3D convention: 0 straight down, 90 horizontal, 180 straight up. Truss fixtures 45° toward the stage, floor fixtures 45° up toward the performers. |
| Doctor severities | D001 to D003 errors; D004 to D009, D012, D016 and D021 to D023 warnings; D015 and the I-codes information. |
| PANIC RESET | A script: stop every generated function, start a neutral-state scene, wait 100 ms, stop itself. |
| Quick Start VC | One page; looks and effects in one solo frame; each fixture group in its own solo frame with a submaster; RGB matrices through a collection that opens the master dimmers. |
| Generated XML | Indented like QLC+'s own files. Definitions QLC+ lacks are saved next to the workspace as `.qxf`. |
| Porter | Fan-in takes the first lit source of a block. Unmapped source fixtures are an error unless *leave out* is ticked. Functions left with no fixture are removed and reported. VC copies drop key and MIDI bindings unless you opt in. |
| Layer scenes | Swiss Knife's generators declare every channel; layer and palette scenes from others are accepted (I004) and never filled in. |
| Chasers and tempo | Swiss Knife's chasers run on time; no BPM speed dial. Positions are palettes and XY pads, not position-only scenes. |
| Test data | Real shows are renamed and scrubbed. The public repository carries no real names. Commits use the author *giopas*. |
| Ideas from others | Credited by name and link in the CHANGELOG, release notes and wiki. Ideas only, no code. |
| README | A presentation only. History lives in the CHANGELOG. |
| Verbs that write | Four meanings: *Apply to the show* (changes the show in progress, nothing on disk), *Save as new file* (a new `_vN.qxw`, ribbon), *Export* (a file that is not a show: PDF, CSV, page, zip), *Save to settings* (Swiss Knife's settings or a side file next to the show). Each button's footer says which one it is (DESIGN_v2.md section 6). |
| Design | One teal accent, no new framework, five type steps with a floor of 11 px, one primary button per screen (DESIGN_v2.md section 5). |
| Forum | One complete post at 2.0, one at 3.0. No post per release. Drafts stay out of the repository. |
| Signing | Apps are not signed or notarised; the README and wiki explain the warning. No Linux AppImage unless someone asks. |

## 8. How we work

### Branches and commits

One branch per release, named `feat/vX.Y.Z` (or `fix/...` for a small change). Commits follow Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`), small and focused. The sandbox Claude works in cannot reach GitHub, so Claude commits locally and giopas pushes.

### At the start of a session

Run `python3 tools/ground_truth.py` before trusting this file or any note. It says what git and GitHub show: anything not pushed, a branch only on this disk, the tag and the release for `VERSION`, the last CI run and stale lock files. Exit code 0 means nothing to act on, 1 means drift, 2 means a check could not run. Run it again after a release.

### Before every commit

- Tests added or updated, and `python -m pytest -q` green.
- Every new or changed interface string has its entry in each file of `static/i18n/` (`it`, `fr`, `de`, `es`, `pt`, `ja`, `zh`). `python tools/i18n_extract.py --missing <code>` lists what a language lacks. Placeholders such as `{0}` stay.
- No version-specific text on the Start page.
- Nothing confidential or working-material is committed: no scratch folders (`_tmp_sync/`), archives, assistant folders (`.claude/`), notes, forum drafts, real show files or real names, keys, logs or personal paths. Run `git status` and `git diff --cached --stat` and read them.
- CHANGELOG entry under `## [Unreleased]`.
- Docstrings on new public functions, and user-facing wording checked.
- Documentation prose is written plainly: no dashes as connectors, no staged contrasts, no marketing tone.
- Every step of the work is written into this file as it happens, so work can continue safely after an interruption.

### Before a release

- Run the two `--missing` commands once more.
- Bump `VERSION` in `core/workspace.py` (it must match the CHANGELOG), the installer version, the README title and the spec comment.
- Move `[Unreleased]` to `[X.Y.Z] — date — Short title`: two to four words that say what the release is for. The GitHub release is called `vX.Y.Z · Short title` and its text is that CHANGELOG section; `python3 tools/release_notes.py vX.Y.Z` shows both before the push.
- Retake the pictures with `python3 tools/shots.py all` (quit Swiss Knife first; it needs port 5731). It retakes the README screenshots, the route GIF and the tutorial pictures, says which changed and writes `contact.png`. `--dry` leaves the repo alone, `--only 07` keeps one picture, `python3 tools/shots.py state <name> "<js>" … --lang it` takes any other screen.
- A wiki page for each new or changed tool. When a Claude tool changed, run `python tools/make_claude_tools_wiki.py` (the tests fail until the page matches).
- Release notes in `docs/release-notes/RELEASE_NOTES_vX.Y.Z.md`.
- Pitch video and slide deck. Check quickly whether the release makes them out of date: a new or renamed tool, a changed screen in a screenshot they use, a claim that is no longer true (`SLIDES` at the top of `tools/make_pitch_video.py`). If they need to change, Claude proposes the change to `SLIDES` (words, pictures, which slide) for giopas to approve. Nobody makes or uploads them by hand: the `pitch` workflow makes them with the edge voice after every release and attaches `QLC_Swiss_Knife_Pitch.mp4` and `.pdf` to it, `pitch-page` puts them on the GitHub Pages page that plays the video, and the README links to both. To look at them before a release, `python3 tools/make_pitch_video.py --stills --tts edge` writes the same files to `dist/marketing/` (not in git). If nothing needs to change, Claude says so in the chat when it hands over the release.

### Merge and release, always this way

Do not push the feature branch (that starts a third test run for the same commit). Merge locally, tag, push `main` and the tag together, then the wiki:

```
cd <repository folder> && git status --short
git checkout main && git merge --ff-only feat/vX.Y.Z && git tag vX.Y.Z && git push origin main vX.Y.Z && (cd wiki && git push origin master)
```

**How Claude hands over the push.** Always as these two lines in one code block, with the real folder and the real version filled in, so giopas can paste them as they are (his real folder goes in the chat message, never in a file of the repository: here it is written `<repository folder>`). Not as a list of steps and not with a different command order. Only when this cannot work (for example the branch is not fast-forwardable) say so first and give the changed commands in the same two-line shape.

`git status --short` must print nothing first. For a change that is not a release, leave out the `git tag` part. If a change is risky, push `main` first, wait for `tests` to pass, then push the tag.

Pushing runs `tests` once on `main`, `qlc-live-check` once (advisory) and `release` once on the tag (tests, build, installer test on macOS twice, Windows and Linux). Check that the release is marked *Latest* and keeps only the `…-X.Y.Z-…` files plus `SHA256SUMS` and, a few minutes later, `QLC_Swiss_Knife_Pitch.mp4` and `.pdf`: macOS arm64 and Intel (`.tar.gz` and `.dmg`), Windows (`-setup.exe` and `.zip`), Linux (`.tar.gz`) and the Claude Desktop file (`-claude.mcpb`). Then try *Update and restart* from the previous version.

### Keeping this file in step

This file lives in the repository and in the Claude project (`claude/WORKPLAN.md`). After a change, copy the repository file to the project.

## 9. QLC+ open-check before a release

1. Open the output in QLC+ 5. The log shows no warnings, every function is listed and the VC shows the expected page.
2. In the Fixture Manager the addresses match and nothing overlaps.
3. In the 3D monitor, fixtures and meshes sit where you expect and are tilted as expected.
4. Run PANIC RESET, a scene, a chaser and the CueList with DMX output on. PANIC RESET and VC loading are automated: `python3 tools/qlc_check.py file.qxw` (see `docs/qlc-live-check.md`).
5. Save from QLC+ and run the Doctor on the saved file. It must still be clean, which shows QLC+ did not have to repair anything.
