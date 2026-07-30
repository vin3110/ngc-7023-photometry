# Animation

`iris-nebula-animation.mp4` is a web export of the final explanatory animation
from the original team repository. The content and 126-second running time are
unchanged. The export reduces the portrait video from 1080 by 1920 pixels and
42.7 MB to 720 by 1280 pixels and approximately 5 MB.

The conversion used H.264 video, AAC audio, a CRF of 25 and the `faststart`
flag:

```console
ffmpeg -i 18-irisnevel.mov -vf scale=-2:1280 -c:v libx264 -crf 25 \
  -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart \
  iris-nebula-animation.mp4
```

`iris-nebula-animation-preview.jpg` is a still frame used as the README link.
The animation is joint project material; see [`NOTICE.md`](../NOTICE.md).

