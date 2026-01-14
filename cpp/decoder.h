#pragma once

#include <string>
#include <memory>
#include <vector>

extern "C" {
#include <libavformat/avformat.h>
#include <libavcodec/avcodec.h>
#include <libswscale/swscale.h>
}

struct VideoMetadata {
    std::string codec_name;
    int width;
    int height;
    double fps;
    int64_t duration_sec;
};

struct DecodedFrame {
    std::vector<uint8_t> data;
    int width;
    int height;
    int64_t pts;
};

class VideoDecoder {
public:
    VideoDecoder();
    ~VideoDecoder();

    // Disable copy
    VideoDecoder(const VideoDecoder&) = delete;
    VideoDecoder& operator=(const VideoDecoder&) = delete;

    bool open(const std::string& filepath);
    void close();
    
    VideoMetadata get_metadata() const;
    bool decode_next_frame(DecodedFrame& frame);
    bool seek_to_start();
    bool is_open() const { return format_ctx_ != nullptr; }

private:
    AVFormatContext* format_ctx_;
    AVCodecContext* codec_ctx_;
    SwsContext* sws_ctx_;
    AVFrame* frame_;
    AVFrame* frame_rgb_;
    AVPacket* packet_;
    
    int video_stream_idx_;
    VideoMetadata metadata_;
    
    bool init_codec();
    void cleanup();
};
