# Hybrid Video Player

A minimal but professional video player that shows how Python and C++ work together in real video systems. Built for understanding video pipelines and performance-critical decoding.

## Why This Architecture?

**C++ handles decoding** because:
- FFmpeg is a C library - native performance, no overhead
- Video decoding is CPU-intensive (thousands of frames per second)
- Memory control matters - we avoid unnecessary copies between decoder and Python
- Zero-copy frame passing through pybind11 keeps it fast

**Python handles control** because:
- Event loop and UI logic don't need C++ speed
- SDL2 bindings exist for Python
- Easier to modify playback logic, add features
- Rapid development for non-critical parts

This is how real video tools work - performance-critical parts in C/C++, everything else in higher-level languages.

## How It Works (File to Screen)

```
Video File (MP4)
    ↓
[C++ Decoder - FFmpeg]
  - Opens file with libavformat
  - Finds video stream
  - Decodes compressed frames with libavcodec
  - Converts to RGB with libswscale
    ↓
[Python/C++ Bridge - pybind11]
  - Exposes C++ decoder to Python
  - Passes frame buffers without copying
    ↓
[Python Player Logic]
  - Controls play/pause state
  - Frame timing (enforces FPS)
  - Event handling (keyboard)
    ↓
[SDL2 Renderer]
  - Creates texture from RGB data
  - Displays to window
  - VSync for smooth playback
```

## Project Structure

```
hybrid-video-player/
├── cpp/                    # C++ side (performance critical)
│   ├── decoder.h          # FFmpeg decoder interface
│   ├── decoder.cpp        # Decoding implementation
│   └── bindings.cpp       # pybind11 Python bindings
│
├── python/                 # Python side (control logic)
│   ├── main.py            # Entry point, event loop
│   ├── player.py          # Playback controller
│   └── renderer.py        # SDL2 rendering
│
├── CMakeLists.txt         # C++ build config
├── setup.py               # Python package setup
└── README.md
```

## Build & Run

### Requirements
- Python 3.7+
- CMake 3.15+
- FFmpeg development libraries (libavformat, libavcodec, libswscale)
- SDL2 library
- pybind11

### Linux/Mac Build
```bash
# Install dependencies (Ubuntu/Debian)
sudo apt install python3-dev cmake libavformat-dev libavcodec-dev libswscale-dev libsdl2-dev

# Install Python packages
pip install pybind11 PySDL2

# Build C++ extension
python setup.py build_ext --inplace

# Run
python python/main.py video.mp4
```

### Windows Build
```powershell
# Install dependencies via vcpkg
vcpkg install ffmpeg sdl2 pybind11

# Build
python setup.py build_ext --inplace

# Run
python python/main.py video.mp4
```

## Controls
- **SPACE** - Play/Pause
- **Q / ESC** - Quit

## What Makes This Resume-Worthy

1. **Shows system understanding** - You know video isn't just "play a file", it's demuxing, decoding, color conversion, timing, and rendering

2. **Performance awareness** - Decoding in C++ shows you understand where bottlenecks are

3. **Language interop** - Real systems use multiple languages. This shows you can bridge them properly

4. **Memory management** - Frames are decoded once, passed by reference. No wasteful copies

5. **Clean architecture** - Separation of concerns. Decoder doesn't know about SDL. Player doesn't know about FFmpeg

## Performance Notes

- Frames are decoded to RGB24 in C++, then passed to Python without copying the pixel data
- pybind11 gives us zero-copy buffer access
- SDL texture updates are the only copy (unavoidable - GPU needs the data)
- For 1080p video at 30fps, we process ~190MB/sec of raw pixels efficiently

## What Recruiters Should Look For

- Understanding of video containers vs codecs
- Knowledge of when to use C++ vs Python
- Proper resource cleanup (FFmpeg contexts, SDL objects)
- Frame timing implementation (FPS control)
- Error handling at boundaries (file not found, unsupported codec)

## Extending This

Ideas for next features:
- Audio sync (add libavdevice + audio output)
- Seeking with slider
- Multiple format support
- Hardware acceleration (VAAPI, NVDEC)

The architecture supports all of these without major changes.
