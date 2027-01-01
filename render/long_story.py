"""make voices, stills, or the full video of a long story. usage: long.py stills|render job.json out"""
import sys, os, json, hashlib, subprocess, time
from multiprocessing import Process
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import puzzle, platforms, numpy as np, soundfile as sf
mode, jf, out = sys.argv[1:4]; yt = '--youtube' in sys.argv
job = platforms.version(json.load(open(jf)), yt)
import pathlib; V = '/home/claude/voices_cache'; os.makedirs(V, exist_ok=True)
import make_video; make_video.MODELS = '/home/claude/models'
ws, ds = [], []
for b in job['beats']:
    k = hashlib.md5(json.dumps([b['say'], b.get('voice'), 1.02]).encode()).hexdigest(); w = f'{V}/{k}.wav'
    if not os.path.exists(w):
        make_video.tts(b['say'], w, 1.02, b.get('voice')); a, sr = sf.read(w, dtype='float32'); i = np.where(np.abs(a) > .01)[0]; sf.write(w, a[max(i[0]-1600, 0): i[-1]+3200], sr)
    a, sr = sf.read(w); ws.append(w); ds.append(len(a)/sr)
sc = puzzle.Scene(job, ds); print('seconds', round(sc.end, 1), 'skipped', sc.skipped, 'words', sum(len(b['say'].split()) for b in job['beats']))
if mode == 'stills':
    from PIL import Image, ImageDraw
    surf = puzzle.cairo.ImageSurface(puzzle.cairo.FORMAT_ARGB32, 1080, 1920); c = puzzle.cairo.Context(surf); ims = []
    for i, d in enumerate(ds):
        sc.draw(c, sc.L[i] + d * .95); surf.flush(); im = Image.frombuffer('RGBA', (1080, 1920), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB').resize((270, 480)); ImageDraw.Draw(im).text((6, 4), str(i+1), fill='white', font_size=26); ims.append(im)
    for p in range(0, len(ims), 24):
        part = ims[p:p+24]; r = -(-len(part)//8); s = Image.new('RGB', (2160, 480*r)); [s.paste(im, (k % 8*270, k//8*480)) for k, im in enumerate(part)]; s.save(f'{out}{p//24+1}.jpg', quality=88)
else:
    work = '/tmp/longr'; os.makedirs(work, exist_ok=True); puzzle.make_audio(sc, ws, work+'/a.wav'); n = int(sc.end*30); J = os.cpu_count(); t0 = time.time()
    def part(j):
        f0, f1 = n*j//J, n*(j+1)//J; s2 = puzzle.Scene(job, ds); surf = puzzle.cairo.ImageSurface(puzzle.cairo.FORMAT_ARGB32, 1080, 1920); c = puzzle.cairo.Context(surf)
        p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',f'{work}/p{j}.mp4'], stdin=subprocess.PIPE)
        for f in range(f0, f1): s2.draw(c, f/30); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); assert p.wait() == 0
    ps = [Process(target=part, args=(j,)) for j in range(J)]; [p.start() for p in ps]; [p.join() for p in ps]; assert all(p.exitcode == 0 for p in ps)
    open(work+'/l.txt','w').write(''.join(f"file 'p{j}.mp4'\n" for j in range(J)))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',work+'/l.txt','-i',work+'/a.wav','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out], check=True); print('rendered in', round(time.time()-t0))
