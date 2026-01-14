"""
SDL2 Renderer for video frames
"""
import ctypes
import sdl2
import sdl2.ext


class VideoRenderer:
    def __init__(self, width, height, title="Hybrid Video Player"):
        self.width = width
        self.height = height
        self.window = None
        self.renderer = None
        self.texture = None
        self.is_initialized = False
        self.title = title

    def initialize(self):
        """Initialize SDL window and renderer"""
        if sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO) != 0:
            raise RuntimeError(f"SDL init failed: {sdl2.SDL_GetError()}")

        self.window = sdl2.SDL_CreateWindow(
            self.title.encode('utf-8'),
            sdl2.SDL_WINDOWPOS_CENTERED,
            sdl2.SDL_WINDOWPOS_CENTERED,
            self.width,
            self.height,
            sdl2.SDL_WINDOW_SHOWN
        )

        if not self.window:
            raise RuntimeError(f"Window creation failed: {sdl2.SDL_GetError()}")

        self.renderer = sdl2.SDL_CreateRenderer(
            self.window, -1,
            sdl2.SDL_RENDERER_ACCELERATED | sdl2.SDL_RENDERER_PRESENTVSYNC
        )

        if not self.renderer:
            raise RuntimeError(f"Renderer creation failed: {sdl2.SDL_GetError()}")

        # Create texture for frame data
        self.texture = sdl2.SDL_CreateTexture(
            self.renderer,
            sdl2.SDL_PIXELFORMAT_RGB24,
            sdl2.SDL_TEXTUREACCESS_STREAMING,
            self.width,
            self.height
        )

        if not self.texture:
            raise RuntimeError(f"Texture creation failed: {sdl2.SDL_GetError()}")

        self.is_initialized = True

    def render_frame(self, frame_data):
        """
        Render a decoded frame to the window
        Args:
            frame_data: DecodedFrame object from C++ decoder
        """
        if not self.is_initialized:
            return

        # Convert Python list to ctypes array
        if isinstance(frame_data.data, list):
            data_array = (ctypes.c_uint8 * len(frame_data.data))(*frame_data.data)
            data_ptr = ctypes.cast(data_array, ctypes.POINTER(ctypes.c_uint8))
        else:
            # Already a compatible buffer
            data_ptr = (ctypes.c_uint8 * len(frame_data.data)).from_buffer_copy(frame_data.data)

        # Update texture with frame data
        pitch = self.width * 3  # RGB24: 3 bytes per pixel
        
        sdl2.SDL_UpdateTexture(
            self.texture,
            None,
            ctypes.cast(data_ptr, ctypes.c_void_p),
            pitch
        )

        # Clear and render
        sdl2.SDL_RenderClear(self.renderer)
        sdl2.SDL_RenderCopy(self.renderer, self.texture, None, None)
        sdl2.SDL_RenderPresent(self.renderer)

    def cleanup(self):
        """Clean up SDL resources"""
        if self.texture:
            sdl2.SDL_DestroyTexture(self.texture)
            self.texture = None

        if self.renderer:
            sdl2.SDL_DestroyRenderer(self.renderer)
            self.renderer = None

        if self.window:
            sdl2.SDL_DestroyWindow(self.window)
            self.window = None

        sdl2.SDL_Quit()
        self.is_initialized = False

    def __del__(self):
        self.cleanup()
