import os, shutil, subprocess, sys, time
import cv2

CLAHE = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))

CHARS = ".,:-=+*#%@"

def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python ascii_video.py video.mp4 [--color]")
    path, color = sys.argv[1], "--color" in sys.argv
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"Impossible d'ouvrir {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    os.system("")
    audio = None
    if shutil.which("ffplay"):
        audio = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path])
    sys.stdout.write("\x1b[2J\x1b[?25l")
    start, i = time.time(), 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            i += 1
            if time.time() - start > i / fps:
                continue
            cols, rows = shutil.get_terminal_size()
            ratio = frame.shape[0] / frame.shape[1] * 0.5
            w = min(cols, int((rows - 1) / ratio))
            h = max(int(w * ratio), 1)
            small = cv2.resize(frame, (w, h))
            gray = CLAHE.apply(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            hsv[:, :, 2] = 70 + gray.astype("uint16") * 185 // 255
            small = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).tolist()
            gray = gray.tolist()
            lines = []
            for y in range(h):
                if color:
                    lines.append("".join(f"\x1b[38;2;{r};{g};{b}m{CHARS[v * 9 // 255]}"
                                         for (b, g, r), v in zip(small[y], gray[y])))
                else:
                    lines.append("".join(CHARS[v * 9 // 255] for v in gray[y]))
            sys.stdout.write("\x1b[H" + "\n".join(lines) + "\x1b[0m")
            sys.stdout.flush()
            time.sleep(max(0, i / fps - (time.time() - start)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        if audio:
            audio.terminate()

if __name__ == "__main__":
    main()
