"""
Simple Video Player Demo (Pure Python fallback)
For demonstration when C++ build tools aren't available
"""
import sys
import time
import os

try:
    import cv2
    import numpy as np
    from PIL import Image
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

try:
    import sdl2
    import sdl2.ext
    import ctypes
    HAS_SDL = True
except ImportError:
    HAS_SDL = False


class SimpleVideoPlayer:
    def __init__(self, video_path):
        self.video_path = video_path
        self.cap = None
        self.is_playing = False
        self.is_paused = False
        self.fps = 30
        self.frame_count = 0
        self.width = 0
        self.height = 0

    def initialize(self):
        """Open video file"""
        if not HAS_CV2:
            print("ERROR: OpenCV (cv2) not installed. Install with: pip install opencv-python")
            return False

        self.cap = cv2.VideoCapture(self.video_path)
        
        if not self.cap.isOpened():
            print(f"ERROR: Could not open video file: {self.video_path}")
            return False

        # Get video properties
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Get codec info
        fourcc = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
        
        # Print metadata
        print("\n" + "="*50)
        print("VIDEO METADATA")
        print("="*50)
        print(f"Codec:      {codec}")
        print(f"Resolution: {self.width}x{self.height}")
        print(f"FPS:        {self.fps:.2f}")
        print(f"Frames:     {self.frame_count}")
        print(f"Duration:   {self.frame_count/self.fps:.2f}s")
        print("="*50)
        print("\nControls:")
        print("  SPACE - Play/Pause")
        print("  Q/ESC - Quit")
        print("="*50 + "\n")

        self.is_playing = True
        return True

    def play(self):
        """Main playback loop using OpenCV"""
        frame_duration = 1.0 / self.fps
        window_name = f"Hybrid Video Player - {os.path.basename(self.video_path)}"
        
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, self.width, self.height)
        
        while self.is_playing:
            start_time = time.time()
            
            if not self.is_paused:
                ret, frame = self.cap.read()
                
                if not ret:
                    print("End of video - restarting...")
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                
                # Convert BGR to RGB for display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                cv2.imshow(window_name, frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):
                self.is_paused = not self.is_paused
                state = "PAUSED" if self.is_paused else "PLAYING"
                print(f"[{state}]")
            elif key == ord('q') or key == 27:  # Q or ESC
                print("Quitting...")
                self.is_playing = False
            
            # Frame timing
            elapsed = time.time() - start_time
            sleep_time = frame_duration - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        cv2.destroyAllWindows()

    def cleanup(self):
        """Release resources"""
        if self.cap:
            self.cap.release()


def main():
    print("="*50)
    print("HYBRID VIDEO PLAYER - DEMO MODE")
    print("="*50)
    print("\nNOTE: This is a Python-only demo version.")
    print("The full hybrid C++/Python version requires:")
    print("  - CMake")
    print("  - FFmpeg development libraries")
    print("  - pybind11")
    print("  - SDL2")
    print("\nSee README.md for build instructions.")
    print("="*50 + "\n")
    
    if len(sys.argv) < 2:
        print("Usage: python demo_player.py <video_file>")
        print("\nExample: python demo_player.py sample.mp4")
        sys.exit(1)

    video_path = sys.argv[1]
    
    if not os.path.exists(video_path):
        print(f"ERROR: File not found: {video_path}")
        sys.exit(1)

    try:
        player = SimpleVideoPlayer(video_path)
        if player.initialize():
            player.play()
            player.cleanup()
            print("Playback finished.")
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
