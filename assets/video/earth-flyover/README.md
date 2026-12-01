# Earth flyover video (hero candidate)

Saved 1 Dec 2026. Not used on any page yet; kept as an option for the front page hero while other approaches are tried.

| File | What it is |
|---|---|
| `earth-flyover.mp4` | Desktop version: 1728 × 972, 60 fps, 30 s, H.264 High, 4:2:0, no audio, fast start, 4.3 MB |
| `earth-flyover-mobile.mp4` | Phone version: 1280 × 720, same settings, 2.3 MB |
| `earth-flyover-camera.jsx` | Google Earth Studio's 3D camera export for After Effects (camera position, rotation and zoom, 60 samples a second). Needed if the pins are ever drawn live over a pin-free render instead of being baked into the video. |

## How it was made

- Rendered in Google Earth Studio (1920 × 1080) with the KML of delivery locations thinned to one pin per 60 nm: transit hubs as gold round pins, other locations as purple round pins with their location icon.
- Cropped 10% off the top, keeping 16:9: crop 108 px top, 96 px left, 96 px right, giving 1728 × 972.
- The first HandBrake export was H.264 *High 4:4:4*, which browsers and phones can't play. Re-encoded with FFmpeg to standard 4:2:0, two-pass, aiming at the file sizes above; frame comparison with the HandBrake file shows no visible difference (SSIM 0.99).

```
# desktop
ffmpeg -i cropped.mp4 -vf "scale=1728:972:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow \
  -b:v 1200k -maxrate 2000k -bufsize 4000k -pass 1 -an -f mp4 /dev/null
ffmpeg -i cropped.mp4 -vf "scale=1728:972:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow \
  -b:v 1200k -maxrate 2000k -bufsize 4000k -pass 2 -profile:v high -an -movflags +faststart earth-flyover.mp4
# phone: same, with scale=1280:720 and -b:v 650k -maxrate 1100k -bufsize 2200k
```

## Using it in the hero

Load the phone version on small screens and the desktop version elsewhere, muted, `playsinline`, `autoplay`, `loop`, with a poster image. The front page must keep its real HTML text for search engines (see CLAUDE.md, Brand).
