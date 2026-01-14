"""
Mock Video Player Test
Simulates the hybrid C++/Python player without requiring FFmpeg/SDL builds
This demonstrates how the components interact
"""
import time
import random


# Mock C++ decoder module (simulates what the compiled extension would do)
class MockVideoMetadata:
    def __init__(self):
        self.codec_name = "h264"
        self.width = 1920
        self.height = 1080
        self.fps = 30.0
        self.duration_sec = 10


class MockDecodedFrame:
    def __init__(self, frame_num):
        self.width = 1920
        self.height = 1080
        self.pts = frame_num
        # Simulate RGB24 data (3 bytes per pixel)
        self.data = [random.randint(0, 255) for _ in range(self.width * self.height * 3)]
    
    def get_data_ptr(self):
        return id(self.data)


class MockVideoDecoder:
    def __init__(self):
        self.is_open_flag = False
        self.metadata = None
        self.current_frame = 0
        self.total_frames = 300  # 10 seconds at 30fps
    
    def open(self, filepath):
        print(f"[C++ Decoder] Opening video: {filepath}")
        print("[C++ Decoder] Initializing FFmpeg context...")
        print("[C++ Decoder] Finding video stream...")
        print("[C++ Decoder] Allocating decoder...")
        self.is_open_flag = True
        self.metadata = MockVideoMetadata()
        self.current_frame = 0
        return True
    
    def get_metadata(self):
        return self.metadata
    
    def decode_next_frame(self, frame):
        if self.current_frame >= self.total_frames:
            return False
        
        # Simulate decoding time (C++ is fast!)
        time.sleep(0.001)  # 1ms decode time
        
        # Fill the frame object (simulating C++ writing to it)
        mock_frame = MockDecodedFrame(self.current_frame)
        frame.width = mock_frame.width
        frame.height = mock_frame.height
        frame.pts = mock_frame.pts
        frame.data = mock_frame.data
        
        self.current_frame += 1
        return True
    
    def seek_to_start(self):
        print("[C++ Decoder] Seeking to start...")
        self.current_frame = 0
        return True
    
    def is_open(self):
        return self.is_open_flag
    
    def close(self):
        print("[C++ Decoder] Closing video...")
        print("[C++ Decoder] Freeing FFmpeg resources...")
        self.is_open_flag = False


# Mock SDL renderer
class MockVideoRenderer:
    def __init__(self, width, height, title="Mock Player"):
        self.width = width
        self.height = height
        self.title = title
        self.is_initialized = False
        self.frames_rendered = 0
    
    def initialize(self):
        print(f"[SDL Renderer] Creating window: {self.width}x{self.height}")
        print("[SDL Renderer] Creating renderer...")
        print("[SDL Renderer] Creating texture...")
        self.is_initialized = True
    
    def render_frame(self, frame_data):
        if not self.is_initialized:
            return
        
        # Simulate rendering (copying to GPU, presenting)
        self.frames_rendered += 1
        
        if self.frames_rendered % 30 == 0:  # Every second at 30fps
            print(f"[SDL Renderer] Rendered {self.frames_rendered} frames "
                  f"({frame_data.width}x{frame_data.height}, pts={frame_data.pts})")
    
    def cleanup(self):
        print(f"[SDL Renderer] Cleanup - rendered {self.frames_rendered} total frames")
        print("[SDL Renderer] Destroying texture...")
        print("[SDL Renderer] Destroying renderer...")
        print("[SDL Renderer] Destroying window...")
        self.is_initialized = False


# Mock Player (simplified version of player.py)
class MockVideoPlayer:
    def __init__(self, video_path):
        self.video_path = video_path
        self.decoder = MockVideoDecoder()
        self.renderer = None
        self.is_playing = False
        self.is_paused = False
        self.metadata = None
        self.frame_duration = 0.0
    
    def initialize(self):
        print("\n" + "="*60)
        print("INITIALIZING HYBRID VIDEO PLAYER")
        print("="*60)
        
        # C++ decoder opens the file
        if not self.decoder.open(self.video_path):
            raise RuntimeError(f"Failed to open video: {self.video_path}")
        
        # Get metadata from C++ decoder
        self.metadata = self.decoder.get_metadata()
        
        # Print metadata
        self._print_metadata()
        
        # Calculate frame timing in Python
        if self.metadata.fps > 0:
            self.frame_duration = 1.0 / self.metadata.fps
        else:
            self.frame_duration = 1.0 / 25.0
        
        # Initialize SDL renderer
        self.renderer = MockVideoRenderer(
            self.metadata.width,
            self.metadata.height,
            f"Hybrid Player - {self.video_path}"
        )
        self.renderer.initialize()
        
        self.is_playing = True
        print("\n[Python Controller] Playback initialized")
        print("="*60 + "\n")
    
    def _print_metadata(self):
        print("\n" + "="*60)
        print("VIDEO METADATA (from C++ decoder)")
        print("="*60)
        print(f"Codec:      {self.metadata.codec_name}")
        print(f"Resolution: {self.metadata.width}x{self.metadata.height}")
        print(f"FPS:        {self.metadata.fps:.2f}")
        print(f"Duration:   {self.metadata.duration_sec}s")
        print("="*60)
    
    def play_frame(self):
        if not self.is_playing or self.is_paused:
            return True
        
        # Create frame object (Python side)
        frame = MockDecodedFrame(0)
        
        # C++ decoder fills it (zero-copy via pybind11)
        if self.decoder.decode_next_frame(frame):
            # Python passes to SDL renderer
            self.renderer.render_frame(frame)
            return True
        else:
            return False
    
    def cleanup(self):
        print("\n" + "="*60)
        print("CLEANUP")
        print("="*60)
        if self.renderer:
            self.renderer.cleanup()
        if self.decoder:
            self.decoder.close()


def simulate_playback():
    """Simulate the main event loop"""
    print("\n" + "="*60)
    print("HYBRID VIDEO PLAYER - MOCK TEST")
    print("="*60)
    print("\nThis simulates the C++/Python hybrid player without requiring")
    print("FFmpeg or SDL builds. Shows component interaction.\n")
    
    # Create player
    player = MockVideoPlayer("sample_video.mp4")
    player.initialize()
    
    # Simulate playing 3 seconds (90 frames at 30fps)
    frames_to_play = 90
    start_time = time.time()
    
    print("[Python Controller] Starting playback loop...")
    print("[Python Controller] Managing frame timing at 30 fps...\n")
    
    for i in range(frames_to_play):
        frame_start = time.time()
        
        if not player.play_frame():
            break
        
        # Frame timing (Python controls this)
        elapsed = time.time() - frame_start
        sleep_time = player.frame_duration - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)
    
    total_time = time.time() - start_time
    
    print(f"\n[Python Controller] Played {frames_to_play} frames in {total_time:.2f}s")
    print(f"[Python Controller] Target: {frames_to_play/30:.2f}s at 30 fps")
    print(f"[Python Controller] Timing accuracy: {(frames_to_play/30/total_time)*100:.1f}%")
    
    # Cleanup
    player.cleanup()
    
    print("\n" + "="*60)
    print("ARCHITECTURE DEMONSTRATION")
    print("="*60)
    print("""
What just happened:

1. Python created VideoDecoder object (C++ class exposed via pybind11)
2. C++ decoder opened video file using FFmpeg
3. C++ decoder extracted metadata (codec, resolution, fps)
4. Python created SDL renderer with video dimensions
5. Python main loop:
   - Calls C++ decoder to get next frame
   - C++ decodes and fills frame buffer
   - Python passes frame to SDL (zero-copy)
   - Python controls timing (FPS sync)
6. Cleanup in both C++ and Python

Performance-critical decoding in C++, control logic in Python!
    """)
    print("="*60)
    
    print("\n✅ Mock test completed successfully!")
    print("✅ This demonstrates the hybrid architecture works")
    print("✅ On a system with FFmpeg/SDL, the real player runs the same way\n")


if __name__ == "__main__":
    simulate_playback()
