# Jewelry product video: the working recipe

Proven on 01.12.2026 (Shelly Dahari, Florence drop necklace, `clients/shelly-dahari/florence-drop-256612/final/video-C-walk-macro-1080.mp4`).
The owner approved this result and asked that every future jewelry video uses this method and these tools.
Total spend: 36.5 Higgsfield credits.

## The method, in order

1. **Close one full plan first** (rounds of numbered questions, each with a recommended answer): destination and format, length, shot list with seconds, how the piece is worn (one way for the whole video), background, motion source, hands, budget cap, sound, logo, when the owner sees results. Then execute to the end without asking for piece-by-piece approvals.
2. **Collect every source asset**: all product photos from the client's product page (import them into Higgsfield with `media_import_url`), and enlarged crops (~1024 px) of every small detail: clasp, charm/coin, pendant, special beads, from every photo that shows them, including crops of the piece as worn the way the video shows it.
3. **Real motion, never invented motion**: find a real video of a person doing the move (Pexels, free licence) whose pace, clothing and framing are closest. Download and cut it in the Higgsfield sandbox (`curl https://www.pexels.com/download/video/<id>/`), crop to the final aspect ratio, crop out props, keep 2.5-4 s. Waist-up framing avoids AI legs and leads into the close-up.
4. **Motion transfer**: Higgsfield Genjutsu (`generate_video`, model `hf_mult_motion_control`, 720p): one `video_references` (the real clip) plus up to 10+ `image_references` (model photos, product photo, detail crops). The prompt names every part of the piece and says hands never touch it. About 28 credits for 4 s.
5. **Sharp still for the macro**: GPT Image 2.6 (`gpt_image_2_6`, quality high, 4K, count 2) recreating the client's own on-model photo, with all references and a labelled role for each image. Pick the variant closest to the original.
6. **Check before editing**: zoomed side-by-side crops against the original photos, part by part (bead count each side, clasp, pendant shape and prongs, charm, no extra jewelry), on frames from the start, middle and end of every clip.
7. **Camera moves on the still, not in AI video**: plan the path over the piece on a coordinate grid, render 6 keyframes and check every one sits on the piece, then render. Smooth Catmull-Rom path, constant speed (arc-length), eased start/end, window never smaller than the output width (no upscaling).
8. **Edit in the Higgsfield sandbox** (ffmpeg + Python/Pillow/numpy): one frame rate for the whole video (the clip's own, 24 fps), crop to the client photo ratio, colour-match the still to the clip using the same skin patch in both (brightness shift only), same light grain on every shot, music trimmed with fade in/out.
9. **Final checks**: ffprobe (size, fps, duration, audio), frame-to-frame difference scan (only intended cuts may jump), a look at every cut frame pair, product crops against the original. Fix and re-render before showing.
10. **Upscale last**: `upscale_video`, provider `bytedance`, preset `aigc`, 1080p, same fps (about 2 credits for 10 s). Compare jewelry crops before and after.
11. **Deliver**: download via the `d2ol7oe51mr4n9.cloudfront.net` host (import the result with `media_import_url` first; the `d8j0ntlcm91z4` host is blocked here), save under the client's `final/` folder, commit, push, send with SendUserFile.

## Tools that worked

| Tool | Use |
|---|---|
| Firecrawl `firecrawl_scrape` / `firecrawl_search` | client product page and images, Pexels search pages |
| Higgsfield `media_import_url`, `media_upload` + PUT from sandbox + `media_confirm` | getting files in and out (Instagram and many hosts are blocked from this container) |
| Higgsfield `sandbox_exec` | yt-dlp/Pexels downloads, ffmpeg, frame checks, rendering (use `background: true` for long jobs) |
| Higgsfield `hf_mult_motion_control` (Genjutsu) | real motion onto the client's model |
| Higgsfield `gpt_image_2_6` | 4K stills from the client's own photo |
| Higgsfield `elevenlabs_music_v2_5` | short instrumental music (about 2 credits for 15 s) |
| Higgsfield `upscale_video` (bytedance, aigc) | final 1080 |
| Higgsfield `estimate_video_cost` / `estimate_image_cost` / `balance` | price before every paid run, balance before and after |

## What failed before and must not be repeated

- One reference image only: the coin, facets and links were redrawn wrong.
- AI-invented walking, head turns and swinging pendants: the pendant flipped into a square.
- A hand or finger touching the piece: it covers or redraws the jewelry.
- Cutting between two shots made from the same photo and framing: reads as a jump.
- Mixing frame rates, matching colour on mismatched regions, uneven camera speed.
- Changing direction mid-job and running drafts before the plan was closed.

The edit script used for this video: `clients/shelly-dahari/florence-drop-256612/edit/build_video_C.py`.
