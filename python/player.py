"""
Video Player Controller
Manages playback state, frame timing, and decoder-renderer coordination
"""
import time
import video_decoder
from renderer import VideoRenderer


class VideoPlayer:
    def __init__(self, video_path):
        self.video_path = video_path
        self.decoder = video_decoder.VideoDecoder()
        self.renderer = None
        self.is_playing = False
        self.is_paused = False
        self.metadata = None
        self.frame_duration = 0.0

    def initialize(self):
        """Open video and initialize components"""
        # Open video with C++ decoder
        if not self.decoder.open(self.video_path):
            raise RuntimeError(f"Failed to open video: {self.video_path}")

        # Get metadata from decoder
        self.metadata = self.decoder.get_metadata()
        
        # Print metadata
        self._print_metadata()

        # Calculate frame duration for timing
        if self.metadata.fps > 0:
            self.frame_duration = 1.0 / self.metadata.fps
        else:
            self.frame_duration = 1.0 / 25.0  # fallback to 25 fps

        # Initialize renderer with video dimensions
        self.renderer = VideoRenderer(
            self.metadata.width,
            self.metadata.height,
            f"Hybrid Video Player - {self.video_path}"
        )
        self.renderer.initialize()

        self.is_playing = True

    def _print_metadata(self):
        """Print video information"""
        print("\n" + "="*50)
        print("VIDEO METADATA")
        print("="*50)
        print(f"Codec:      {self.metadata.codec_name}")
        print(f"Resolution: {self.metadata.width}x{self.metadata.height}")
        print(f"FPS:        {self.metadata.fps:.2f}")
        print(f"Duration:   {self.metadata.duration_sec}s")
        print("="*50)
        print("\nControls:")
        print("  SPACE - Play/Pause")
        print("  Q/ESC - Quit")
        print("="*50 + "\n")

    def play_frame(self):
        """Decode and render one frame"""
        if not self.is_playing or self.is_paused:
            return True

        frame = video_decoder.DecodedFrame()
        
        if self.decoder.decode_next_frame(frame):
            self.renderer.render_frame(frame)
            return True
        else:
            # End of video - loop back to start
            print("End of video - restarting...")
            self.decoder.seek_to_start()
            return True

    def toggle_pause(self):
        """Toggle play/pause state"""
        self.is_paused = not self.is_paused
        state = "PAUSED" if self.is_paused else "PLAYING"
        print(f"[{state}]")

    def stop(self):
        """Stop playback"""
        self.is_playing = False

    def get_frame_duration(self):
        """Get target frame duration for FPS control"""
        return self.frame_duration

    def cleanup(self):
        """Clean up resources"""
        if self.renderer:
            self.renderer.cleanup()
        if self.decoder:
            self.decoder.close()
