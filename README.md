# Bad Apple on a macOS Terminal! - Complete Guide
Make Bad Apple on a macOS Terminal!
ASCII Video + Original Audio (macOS)

Play a local video in Terminal as ASCII art while the video’s audio plays. Uses Python packages and macOS’s built-in file picker; no Homebrew or FFmpeg command-line install is required.

Requirements

• macOS and Python 3
• Terminal
• Python packages: av, opencv-python, pygame

Install

python3 -m pip install av opencv-python pygame

If needed, use a virtual environment:

python3 -m venv .venv
source .venv/bin/activate
python -m pip install av opencv-python pygame

Run

Save the program as ascii_sync.py and run:

cd ~/Downloads

python3 ascii_sync.py

Choose your video in the file picker. Alternatively, pass a path:

python3 ascii_sync.py "/path/to/video.mp4"

What it does

1. Decodes the video’s audio and writes a temporary WAV.
2. Converts frames to grayscale ASCII.
3. Plays audio while pacing ASCII frames against playback time.
4. Removes the temporary audio file at exit.

Notes

• A wide Terminal window helps.
• Synchronization is best-effort; seeking and rendering may introduce timing variation.
• This is an experimental terminal player, not a full media player.
• The Terminal cursor is hidden during playback and restored afterward.

Program

See ascii_sync.py.

License

Choose a license before publishing. No license is provided by default.
