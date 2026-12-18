# Fonts

`inter-latin.woff2` is the company typeface, Inter (supplied by John, 18 Dec 2026), made web-ready from
`Inter-VariableFont_slnt,wght.ttf`: upright only, weights 400–800, Latin, Latin Extended, Vietnamese,
punctuation, currency and arrows. Licence: SIL Open Font License 1.1 (`Inter-OFL.txt`).

To rebuild it (fontTools and brotli):

    python3 -c "from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; \
      instancer.instantiateVariableFont(TTFont('Inter-VariableFont_slnt,wght.ttf'), {'slnt': 0, 'wght': (400, 800)}).save('/tmp/inter-wght.ttf')"
    pyftsubset /tmp/inter-wght.ttf --output-file=inter-latin.woff2 --flavor=woff2 \
      --unicodes="U+0000-00FF,U+0100-024F,U+0259,U+0300-036F,U+1E00-1EFF,U+2000-206F,U+20A0-20CF,U+2100-214F,U+2190-21FF,U+2212,U+2215,U+FEFF,U+FFFD" \
      --layout-features="kern,liga,calt,tnum,case,ccmp,locl,mark,mkmk"
