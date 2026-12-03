"""Free listing video from photos: slow push-in/pan on each photo with crossfades, 1080p H.264.
usage: python3 kenburns.py out.mp4 photo1.jpg photo2.jpg ... [--sec 4] [--music track.mp3]"""
import sys, subprocess, argparse, random
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('photos', nargs='+')
ap.add_argument('--sec', type=float, default=4.0); ap.add_argument('--fade', type=float, default=0.8); ap.add_argument('--music')
a = ap.parse_args(); fps = 30; n = int(a.sec * fps); W, H = 1920, 1080
inp, fl = [], []
for i, p in enumerate(a.photos):
    inp += ['-i', p]
    z = random.choice(['min(zoom+0.0009,1.12)', 'if(eq(on,1),1.12,max(zoom-0.0009,1.0))'])
    x = random.choice(['iw/2-(iw/zoom/2)', 'x+0.6', 'max(x-0.6,0)'])
    fl.append(f'[{i}:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z=\'{z}\':x=\'{x}\':y=\'ih/2-(ih/zoom/2)\':d={n}:s={W}x{H}:fps={fps},setsar=1,format=yuv420p[v{i}]')
prev = 'v0'; off = a.sec - a.fade
for i in range(1, len(a.photos)):
    fl.append(f'[{prev}][v{i}]xfade=transition=fade:duration={a.fade}:offset={off:.2f}[x{i}]'); prev = f'x{i}'; off += a.sec - a.fade
cmd = ['ffmpeg', '-y', *inp]
if a.music: cmd += ['-i', a.music]
cmd += ['-filter_complex', ';'.join(fl), '-map', f'[{prev}]']
if a.music: cmd += ['-map', f'{len(a.photos)}:a', '-shortest', '-c:a', 'aac', '-b:a', '192k']
cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-movflags', '+faststart', a.out]
subprocess.run(cmd, check=True); print('saved', a.out)
