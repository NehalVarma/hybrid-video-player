"""
Hybrid Video Player - Main Entry Point
Python controls, C++ decodes, SDL renders
"""
import sys
import time
import sdl2
from player import VideoPlayer


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <video_file.mp4>")
        sys.exit(1)

    video_path = sys.argv[1]

    try:
        # Initialize player
        player = VideoPlayer(video_path)
        player.initialize()

        # Main event loop
        running = True
        last_frame_time = time.time()

        while running:
            # Handle SDL events
            event = sdl2.SDL_Event()
            while sdl2.SDL_PollEvent(ctypes.byref(event)) != 0:
                if event.type == sdl2.SDL_QUIT:
                    running = False

                elif event.type == sdl2.SDL_KEYDOWN:
                    key = event.key.keysym.sym

                    # Space - Play/Pause
                    if key == sdl2.SDLK_SPACE:
                        player.toggle_pause()

                    # Q or ESC - Quit
                    elif key == sdl2.SDLK_q or key == sdl2.SDLK_ESCAPE:
                        print("Quitting...")
                        running = False

            # Frame timing control
            current_time = time.time()
            elapsed = current_time - last_frame_time

            if elapsed >= player.get_frame_duration():
                if not player.play_frame():
                    running = False
                last_frame_time = current_time
            else:
                # Small sleep to avoid busy waiting
                time.sleep(0.001)

        # Cleanup
        player.cleanup()
        print("Playback finished.")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    import ctypes
    main()
