"""One-pass final render for small machines: scene + captions (real word times) + logo, straight to 720p.
  python3 render_final.py seg <k> <n>     renders part k of n to out/seg/kk.mp4
  python3 render_final.py join <out.mp4>  joins the parts, two-pass encode, adds audio/voice.m4a
"""
import json, os, pathlib, re, subprocess, sys
import numpy as np, skia
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[1]
os.environ["CAPTION_Y"] = "0.345"
# start of every shown word, seconds into the film (from a forced alignment of audio/voice.m4a)
WT = json.loads((HERE / "word_times.txt").read_text())
(HERE / "out/seg").mkdir(parents=True, exist_ok=True)
if sys.argv[1] == "seg":
    G = {"__file__": str(HERE / "paint_sulaiman-part2.py"), "__name__": "paint_ep"}
    exec(compile((HERE / "paint_sulaiman-part2.py").read_text(), "paint_ep", "exec"), G)
    sys.path.insert(0, str(REPO / "engine/tools")); import captions as C
    C.words_with_times = lambda seg: list(zip(seg["caption"].replace('"', "").split(), WT[str(seg["id"])]))
    cap = C.Captions("highlighter", 1080, 1920, G["TIM"], str(HERE / "fonts"))
    logo = skia.Image.open(str(REPO / "engine/core/brand/logo-transparent.png")); DUR = G["DUR"]; st = DUR - 2.2
    k, n = int(sys.argv[2]), int(sys.argv[3]); N = int(np.ceil(DUR * 30)); f0, f1 = N * k // n, N * (k + 1) // n
    out = HERE / f"out/seg/{k:02d}.mp4"; tmp = HERE / f"out/seg/{k:02d}.tmp.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=720:1280:flags=area",
                            "-c:v", "libx264", "-preset", "veryfast", "-threads", "1", "-crf", "14", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f / 30; img = G["frame"](t); ly = cap.layer(t)
        if t >= st:
            a = min(1, (t - st) / 0.6); s = skia.Surface(1080, 1920)
            with s as c:
                c.clear(0); p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeRadial(skia.Point(540, 422), 255, [skia.Color(0, 0, 0, int(160 * a)), skia.Color(0, 0, 0, 0)])); c.drawCircle(540, 422, 255, p)
                q = skia.Paint(); q.setAlphaf(a); c.drawImageRect(logo, skia.Rect.MakeXYWH(370, 252, 340, 340), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), q)
            l2 = s.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kPremul_AlphaType).astype(np.float32)
            img = np.clip(img * (1 - l2[..., 3:] / 255) + l2[..., :3], 0, 255).astype(np.uint8)
        if ly is not None:
            y0, y1 = 540, 760; a = ly[y0:y1, :, 3:4].astype(np.float32) / 255; img = img.copy()
            img[y0:y1] = np.clip(img[y0:y1] * (1 - a) + ly[y0:y1, :, :3], 0, 255).astype(np.uint8)
        enc.stdin.write(img.tobytes())
    enc.stdin.close(); assert enc.wait() == 0; tmp.rename(out); print("seg", k, f1 - f0)
else:
    seg = sorted((HERE / "out/seg").glob("[0-9][0-9].mp4")); (HERE / "out/seg/l.txt").write_text("".join(f"file '{p}'\n" for p in seg))
    base = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(HERE / "out/seg/l.txt")]
    v = ["-vf", "hqdn3d=3:3:6:6", "-c:v", "libx264", "-preset", "slow", "-b:v", os.environ.get("VBR", "316k"), "-maxrate", "900k", "-bufsize", "1800k", "-pix_fmt", "yuv420p", "-threads", "1", "-passlogfile", str(HERE / "out/seg/p")]
    subprocess.run(base + v + ["-an", "-pass", "1", "-f", "null", "/dev/null"], check=True)
    subprocess.run(base + ["-i", str(HERE / "audio/voice.m4a")] + v + ["-pass", "2", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", sys.argv[2]], check=True)
    print(os.path.getsize(sys.argv[2]))
