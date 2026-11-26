import os

# macOS: Homebrew's plain `ffmpeg` has no drawtext (libfreetype); the keg-only `ffmpeg-full` does. Put it first on
# PATH for every pipeline tool so `sheet`, `clip_probe` and `avatar` grids work without touching the shell profile.
_FFMPEG_FULL = "/opt/homebrew/opt/ffmpeg-full/bin"
if os.path.isdir(_FFMPEG_FULL) and not os.environ.get("PATH", "").startswith(_FFMPEG_FULL):
    os.environ["PATH"] = _FFMPEG_FULL + os.pathsep + os.environ.get("PATH", "")
