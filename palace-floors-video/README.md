# Palace floors of India: 10 s explainer animation

`palace-floors-of-india.mp4` is 1920×1080, 30 fps, 10 s, with a stereo soundtrack.

Rebuild:
```
node render.js /tmp/frames 30                 # frames from scene.html (Playwright)
python3 audio.py /tmp/frames/sync.json /tmp/audio.wav
ffmpeg -framerate 30 -i /tmp/frames/f%04d.jpg -i /tmp/audio.wav \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest palace-floors-of-india.mp4
```
