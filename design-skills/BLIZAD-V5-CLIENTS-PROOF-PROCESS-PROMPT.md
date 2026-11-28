# Blizad v5: Clients, Track record and How it works

Paste the prompt below into your coding agent, working in the `blizad` repo. First, download the 9 clips listed in step 0 yourself. Pexels blocks scripted downloads, so the agent can't fetch them.

---

## Step 0 (you): download the clips

Pexels licence: free for commercial websites, no credit needed. It doesn't allow implying that the people or brands shown endorse Blizad, or reselling the raw files. On each page, click **Free download** and pick **HD 1920×1080** (or 1280×720). Save the files with exactly these names.

| Save as | Used in | Pexels page | Why this clip |
|---|---|---|---|
| `media-src/video/pick.mp4` | How it works: 1 Pick | https://www.pexels.com/video/hands-scrolling-on-cellphone-13358555/ | Hands scrolling a phone in the dark: "browse the aisles" |
| `media-src/video/plan.mp4` | How it works: 2 Plan | https://www.pexels.com/video/writing-notes-by-laptop-in-dim-light-35823610/ | Notebook by a laptop in low light: a strategist mapping it out |
| `media-src/video/build.mp4` | How it works: 3 Build & launch | https://www.pexels.com/video/dark-room-coding-on-multiple-monitors-34160292/ | A dark room with code on several monitors, already blue and violet |
| `media-src/video/compound.mp4` | How it works: 4 Compound | https://www.pexels.com/video/timelapse-of-orange-tulips-blooming-in-darkness-30892710/ | Tulips opening on black: growth that compounds |
| `media-src/video/wall-1.mp4` | Track record wall | https://www.pexels.com/video/futuristic-data-visualization-dashboard-34129037/ | Dashboard lines and rings (spend, tracked) |
| `media-src/video/wall-2.mp4` | Track record wall | https://www.pexels.com/video/futuristic-data-analysis-dashboard-visualization-34128979/ | Charts and gauges |
| `media-src/video/wall-3.mp4` | Track record wall | https://www.pexels.com/video/darkroom-video-editing-studio-with-professionals-31050550/ | Editing suite: creative being made |
| `media-src/video/wall-4.mp4` | Track record wall | https://www.pexels.com/video/person-scrolling-through-social-media-4232959/ | A social feed on a phone: where the ads land |
| `media-src/video/wall-5.mp4` | Track record wall | https://www.pexels.com/video/abstract-futuristic-room-with-neon-screens-32336443/ | A room of glowing screens: reach and energy |

Backups if one doesn't suit:
- Pick: https://www.pexels.com/video/hands-holding-smartphone-in-low-light-setting-32246883/ (neon red and green; needs the blue tint)
- Compound: https://www.pexels.com/video/macro-video-of-roots-on-dark-background-38390292/
- Wall: https://www.pexels.com/video/dynamic-financial-charts-in-a-low-light-workspace-38101220/

---

## The prompt

```text
Read CLAUDE.md and DESIGN.md first. Everything below must respect the v10 contract:
- the palette, the fonts and the 1-pin budget;
- motion uses transform and opacity only: no filter blur and no blend modes on moving layers;
- content comes from src/content and is never hard-coded;
- no count-ups, no logo walls, and the word budget applies;
- reduced motion and the static tier (<760px) show still images only.

Fix three home sections that feel long or empty: ClientsRoster ("Brands that moved with us."), ProofNumbers ("01 — Track
record") and HowItWorks ("From first message to momentum."). The source clips are already in media-src/video/
(see the table in website-builder/design-skills/BLIZAD-V5-CLIENTS-PROOF-PROCESS-PROMPT.md).

## 0. Video pipeline (scripts/optimize-video.mjs, "npm run media:video")
ffmpeg is installed (winget Gyan.FFmpeg). Find it on PATH, or fall back to
%LOCALAPPDATA%/Microsoft/WinGet/Packages/Gyan.FFmpeg*/**/bin/ffmpeg.exe.
Originals stay in media-src and never ship. Output goes to public/media/video/.

The tint is baked into the files, never applied as a CSS filter: a Blitz Blue duotone, made from
  hue=s=0,eq=contrast=1.12:brightness=-0.06,colorchannelmixer=rr=0.22:rg=0:rb=0:gr=0:gg=0.32:gb=0:br=0.10:bg=0.10:bb=1.0
Tune it so the result sits on #07070A with highlights near #7B93FF.

a) Step clips (pick, plan, build, compound). For each:
   - Pick the best 6s window. Write a colour MP4 (H.264, CRF 27, 960w, 30fps, no audio, +faststart, yuv420p) and a WebM
     (VP9, CRF 36, 960w).
   - Write a poster as WebP, 960w, taken from a strong frame. For compound, use a LATE frame: the tulips are black at the start.
   - Write a duotone poster, <name>-duo.webp.
   - Budget: ≤ 900 KB per MP4.
b) Track record wall. Combine wall-1..5 plus build into ONE 3×2 mosaic video with xstack:
   - 6 tiles of 640×360, so 1920×720 overall, 8s, looped seamlessly (crossfade the last 0.5s into the first).
   - Duotone baked in. Output wall.mp4 + wall.webm, ≤ 2.5 MB, plus wall-poster.webp.
   - Crop or blur away any readable third-party brand mark (Instagram UI icons in wall-4, any camera logos). DESIGN.md
     Honesty: never a third-party logo.
c) Commit the script and the outputs, not the originals.

## 1. ClientsRoster: from a 12-row list (~1700px) to a "roll call" paragraph (~450px)
Replace the 12 giant rows with one flowing paragraph of names. It reads like a sentence and fits in 3–4 lines at 1440:
  FLP INDIA (o) VESTIGE (o) KUSHWAHA HOMES (o) CONNECTX EVENTS (o) DOZ DRIPZ (o) HARMONICA STUDIOS (o) ...
- (o) is the client's round avatar, inline at the cap height (0.8em, rounded-full, border-line), sitting between names
  where a comma would go.
- Type: Clash Display 600, uppercase, clamp(1.9rem, 4.2vw, 4rem), leading 1.05, tracking -0.035em. Text colour is
  var(--fg) at 0.92.
- Hover or focus on a name (each name stays its own <a>, using the existing href rule; plain text when there's no href):
  - That name fills Blitz Blue to white with a background-clip:text sweep, paint only, 400ms.
  - The other names dim to 0.28.
  - The existing cursor-following 4:5 reveal card from ClientRoster.tsx is kept: same springs, same clip-path open, and
    the same avatar fallback when there's no cover. Move that logic into a shared hook rather than copying it.
- Entry: data-reveal="lines" on the paragraph (useSceneReveals already handles it).
- Under the paragraph: one muted mono line on the left, "12 brands shown", plus a link on the right ("See the work") to
  the existing work route. Use no figure that isn't in proof.ts, and no "50+" here.
- Touch and reduced motion: no floating card, and names wrap naturally at 1.75rem. Check that nothing overflows at 390.
- The list semantics stay: a <ul role="list"> with inline <li>, so screen readers still get a list of 12.
- Delete the old row markup and its CSS (roster2 rules that are no longer used).

## 2. ProofNumbers: the "control room" wall behind the numbers
The four figures currently float on flat black, and "₹13 Cr+" breaks over two lines. Make the section a full-bleed band:
- Background: wall.webm/mp4, object-fit cover, about 70vh tall, autoplay muted loop playsinline preload="none".
  - Start it with an IntersectionObserver and pause it off-screen.
  - Below 760px, with reduced motion, or on the static tier: wall-poster.webp only.
- Readability: a scrim from #07070A at 0.92 (left and bottom) to 0.55 (top right), as a static gradient layer. Every
  number and label must pass 4.5:1 against the brightest frame. Sample 5 frames and report the ratios.
- Figures: a glass-free row, each cell with a 1px top border in var(--line-strong).
  - Values are white-space:nowrap at clamp(2.6rem, 5.4vw, 5.5rem), so "₹13 Cr+" stays on one line at every width
    from 900 to 1440. "Cr+"/"+" stays in accent-2.
  - The labels move ABOVE the values, in mono uppercase-free small text.
- Keep the 6 avatars on "Brands worked with", and the attribution line under the band.
- Motion: one slow parallax on the video layer (data-parallax, ±6%). The numbers stay static (no count-up, M5).

## 3. HowItWorks: steps with a live picture
The right half of every step is empty. Fill it with a picture that comes alive.
- Desktop (≥ 1024): two columns.
  - Left: the 4 steps as they are now (number, title, line).
  - Right: ONE sticky media frame (position: sticky; top: 18vh; aspect 4:3; rounded-md 14px; border var(--line)). No
    GSAP pin: CSS sticky only, like the split scene.
  - The active step is set by hover/focus, or otherwise by scroll (the step whose centre is nearest the viewport centre,
    using IntersectionObserver with a rootMargin band).
  - Changing step crossfades (opacity, 450ms) to that step's clip. The incoming clip plays from 0, and the outgoing clip
    pauses and resets.
  - Inside the frame:
    - The duotone poster sits underneath. On the active step the colour video fades in over it, so it goes from blue and
      still to colour and moving.
    - A small mono caption, bottom left, with the step number and name ("03 Build & launch").
    - A 2px progress line along the bottom edge, tied to video.currentTime (transform scaleX).
  - The inactive steps on the left dim to 0.45. The active step's number takes its existing colour (accent-2 / fg /
    spark / accent-2).
- Below 1024: each step gets its own 16:10 card under its text, showing the duotone poster. It plays when it is at least
  60% in view, and only one plays at a time.
- Reduced motion and static tier: duotone posters only, no video elements in the DOM.
- Every <video>: muted, playsinline, loop, preload="none", poster set, aria-hidden. The clips are illustration, so the
  step text is the content.
- Word budget unchanged (the copy stays the same).

## 4. Checks (paste the output)
- npm run build, npm run scan (0 findings), npm run qa at 1440, 1024 and 390, and npm run qa -- --reduced.
- Section heights at 1440 before and after: the roster should drop from ~1700px to under 600px.
- Total new media weight (KB), and confirm no video requests before the sections are near the viewport (network log).
- Frame time while scrolling the proof band, against the current numbers. Report it if it drops below 55fps.
- Screenshots of the three sections at 1440 and 390, plus one with a roster name hovered and one with HowItWorks
  step 3 active.
- Add a "Stock footage" note to DESIGN.md: Pexels licence, the file list, the duotone recipe, and that clips are
  illustration only, never presented as client work.
Do not commit until I've seen the screenshots.
```

---

## Why these choices

- **Clients:** the current list is 12 rows of 4rem type, about 1.5 screens of names. A paragraph keeps the giant
  type and the hover reveal but takes a quarter of the height. The home page already has a scrolling client band
  (`ClientBand`), so a third row of names would repeat it.
- **Track record:** a mosaic of dashboards, an edit suite, a social feed and screens says "we run the whole machine"
  behind the spend figures. One pre-combined video is one request (about 2.5 MB) instead of six, and the baked-in blue
  tint keeps it on brand and avoids CSS filter costs.
- **How it works:** a sticky frame on the right uses the empty half and works like a hover GIF. It can't tie up the
  page, because there's no pin and nothing plays until the section is on screen.

Reference patterns:
- [Awwwards: list image hover](https://www.awwwards.com/inspiration/list-image-hover)
- [Awwwards: L'Étude clients list](https://www.awwwards.com/inspiration/clients-list-and-distinctions-letude-1)
- [Framer: process section with hover video](https://www.framer.com/community/posts/GhUhcXxpRnmcEnwRLtJRAU/)
- [Framer: video hover card](https://www.framer.com/community/marketplace/components/video-hover-card/)
- [Pexels licence](https://www.pexels.com/license/)
