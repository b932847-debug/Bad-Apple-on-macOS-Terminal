#!/usr/bin/env python3
import sys, os, tempfile, time, shutil, subprocess
import cv2
import av
import pygame

# Select a local video using macOS's native picker if no path is supplied.
if len(sys.argv) > 1:
    video_path = sys.argv[1]
else:
    video_path = subprocess.check_output([
        "osascript", "-e",
        'POSIX path of (choose file with prompt "Select a video")'
    ], text=True).strip()

if not video_path:
    raise SystemExit("No file selected.")

# Extract audio to a temporary WAV using PyAV (no FFmpeg command-line install).
container = av.open(video_path)
audio_stream = next((s for s in container.streams if s.type == "audio"), None)
if audio_stream is None:
    raise SystemExit("This file has no audio stream.")

resampler = av.AudioResampler(format="s16", layout="mono", rate=44100)
audio_frames = []
for frame in container.decode(audio_stream):
    for out_frame in resampler.resample(frame):
        arr = out_frame.to_ndarray()
        audio_frames.append(arr.tobytes())
for out_frame in resampler.resample(None):
    audio_frames.append(out_frame.to_ndarray().tobytes())
container.close()

with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
    audio_tmp = tmp.name

import wave
with wave.open(audio_tmp, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(44100)
    wf.writeframes(b"".join(audio_frames))

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=1024)
pygame.mixer.music.load(audio_tmp)

cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    raise SystemExit("Could not open video.")

chars = " .:-=+*#%@"
term = shutil.get_terminal_size((80, 24))
width = term.columns
height = term.lines - 1
fps = cap.get(cv2.CAP_PROP_FPS) or 24
delay = 1.0 / fps

print("\033[2J\033[?25l", end="", flush=True)
pygame.mixer.music.play()
start = time.monotonic()

try:
    while True:
        # Audio playback clock is the reference for frame timing.
        audio_ms = pygame.mixer.music.get_pos()
        if audio_ms < 0:
            break
        target_time = audio_ms / 1000.0

        frame_index = int(target_time * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        new_h = max(1, min(height, int(width * h / w * 0.45)))
        resized = cv2.resize(gray, (width, new_h), interpolation=cv2.INTER_AREA)

        lines = ["".join(chars[int(px) * (len(chars)-1) // 255] for px in row)
                 for row in resized]
        print("\033[H" + "\n".join(lines), end="", flush=True)

        # Pace the renderer against the audio playback clock.
        expected = frame_index / fps
        time.sleep(max(0, expected - (time.monotonic() - start) - 0.002))
        if not pygame.mixer.music.get_busy():
            break
finally:
    cap.release()
    pygame.mixer.music.stop()
    pygame.quit()
    print("\033[?25h")
    try:
        os.unlink(audio_tmp)
    except OSError:
        pass
print("Playback finished.")
