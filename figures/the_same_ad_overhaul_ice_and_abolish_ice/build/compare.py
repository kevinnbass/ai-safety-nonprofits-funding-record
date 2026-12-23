"""python3 -IB build/compare.py FILM_OF_FEBRUARY FILM_OF_MAY [FOLDER_FOR_THE_TABLES]
Holds two films against each other, needs ffmpeg and Python 3. Picture: six frames a second, 320 by 180, gray, the mean difference of the points of each pair (0 is the same, 255 is black against white).
Sound: quarter seconds at 8,000 Hz, how well the two waves follow each other (1 is the same)."""
import array, math, subprocess, sys
from pathlib import Path
def run(f, *a): return subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *a, '-'], capture_output=True, check=True).stdout
def pictures(f): b = run(f, '-vf', 'fps=6,scale=320:180,format=gray', '-f', 'rawvideo'); n = 320 * 180; return [b[i:i + n] for i in range(0, len(b), n)]
def sound(f): return array.array('h', run(f, '-ac', '1', '-ar', '8000', '-f', 's16le'))
def follow(x, y):
    a, b = sum(x) / len(x), sum(y) / len(y); u = math.sqrt(sum((p - a) ** 2 for p in x) * sum((q - b) ** 2 for q in y)); return sum((p - a) * (q - b) for p, q in zip(x, y)) / u if u else 1.0
def compare(f, g):
    P = [(i / 6, sum(abs(p - q) for p, q in zip(x, y)) / len(x)) for i, (x, y) in enumerate(zip(pictures(f), pictures(g)))]; a, b = sound(f), sound(g); n = min(len(a), len(b)) // 2000
    return P, [(i / 4, follow(a[i * 2000:i * 2000 + 2000], b[i * 2000:i * 2000 + 2000])) for i in range(n)]
if __name__ == '__main__':
    P, S = compare(*sys.argv[1:3]); d = [t for t, v in P if v > 3]; s = [t for t, v in S if v < .9]
    print(len(P), 'pairs of frames, different from second {:.1f} to {:.1f}, {} of them'.format(d[0], d[-1], len(d))); print(len(S), 'quarter seconds of sound, different from second {:.2f} to {:.2f}, {} of them'.format(s[0], s[-1] + .25, len(s)))
    if len(sys.argv) > 3:
        o = Path(sys.argv[3]); (o / 'picture.tsv').write_text('second\tdifference\n' + ''.join('{:.2f}\t{:.2f}\n'.format(*x) for x in P)); (o / 'sound.tsv').write_text('second\tmatch\n' + ''.join('{:.2f}\t{:.3f}\n'.format(*x) for x in S))
