# ASTRAL AGE - One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Renjqwerty/astral-age/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Renjqwerty/astral-age/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

An entry for [make.fun](https://make.fun)'s bounty
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

The pilot for an 80s New Age space-magic fantasy series, generated end to end
by this repository's own program: no footage, art, music, samples or characters
from anywhere else.

`video.mp4` at the root is the pilot: vertical 1080x1920, H.264 with an AAC
soundtrack, 60 seconds. `keyframes.jpg` is its sheet of 8 stills, made with the
bounty's own ffmpeg commands. `main.py` is the entrypoint make.fun runs: it
copies the sheet to `/output/entry.png`.

## The five sets

| time | set | what happens |
| ---- | --- | ------------ |
| 0-8 s | Starwell | the hooded traveller turns up out of a star-well, the title rising |
| 8-20 s | Nebula Gate | the traveller walks toward a rotating ring of glyphs |
| 20-33 s | Crystal Spire | a floating crystal answers the staff with light and sparks |
| 33-45 s | Sigil Flight | the traveller rides the light through a turning sigil wheel |
| 45-60 s | Return | the traveller turns back to camera, the sigil closing the loop |

## How it is made

Everything is drawn in code with numpy and Pillow: nebula backs from
domain-warped fractal noise, chrome and crystal forms, glowing sigils, the
hooded figure as a layered silhouette with rim light and star eyes. The score
in `astral/audio.py` is synthesised from oscillators - a pad bed, a bell
arpeggio, a sub pulse and shimmer chimes. ffmpeg only encodes the frames and
muxes the score; it is not used to make any image or sound.

## Run it

    python make_video.py --out video.mp4

(needs numpy, Pillow and ffmpeg on PATH; about ten minutes for the full minute)
Then make the sheet:

    python tools/make_sheet.py video.mp4
