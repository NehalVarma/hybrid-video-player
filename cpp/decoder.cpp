#include "decoder.h"
#include <iostream>
#include <cstring>

VideoDecoder::VideoDecoder() 
    : format_ctx_(nullptr),
      codec_ctx_(nullptr),
      sws_ctx_(nullptr),
      frame_(nullptr),
      frame_rgb_(nullptr),
      packet_(nullptr),
      video_stream_idx_(-1) {
}

VideoDecoder::~VideoDecoder() {
    cleanup();
}

bool VideoDecoder::open(const std::string& filepath) {
    // Open video file
    format_ctx_ = avformat_alloc_context();
    if (avformat_open_input(&format_ctx_, filepath.c_str(), nullptr, nullptr) != 0) {
        std::cerr << "Error: Could not open video file: " << filepath << std::endl;
        return false;
    }

    // Retrieve stream information
    if (avformat_find_stream_info(format_ctx_, nullptr) < 0) {
        std::cerr << "Error: Could not find stream information" << std::endl;
        cleanup();
        return false;
    }

    // Find video stream
    video_stream_idx_ = -1;
    for (unsigned int i = 0; i < format_ctx_->nb_streams; i++) {
        if (format_ctx_->streams[i]->codecpar->codec_type == AVMEDIA_TYPE_VIDEO) {
            video_stream_idx_ = i;
            break;
        }
    }

    if (video_stream_idx_ == -1) {
        std::cerr << "Error: No video stream found" << std::endl;
        cleanup();
        return false;
    }

    if (!init_codec()) {
        cleanup();
        return false;
    }

    // Fill metadata
    AVStream* video_stream = format_ctx_->streams[video_stream_idx_];
    metadata_.codec_name = avcodec_get_name(codec_ctx_->codec_id);
    metadata_.width = codec_ctx_->width;
    metadata_.height = codec_ctx_->height;
    
    // Calculate FPS
    AVRational frame_rate = video_stream->avg_frame_rate;
    if (frame_rate.den != 0) {
        metadata_.fps = static_cast<double>(frame_rate.num) / frame_rate.den;
    } else {
        metadata_.fps = 25.0;  // fallback
    }
    
    // Duration in seconds
    if (format_ctx_->duration != AV_NOPTS_VALUE) {
        metadata_.duration_sec = format_ctx_->duration / AV_TIME_BASE;
    } else {
        metadata_.duration_sec = 0;
    }

    return true;
}

bool VideoDecoder::init_codec() {
    AVCodecParameters* codec_params = format_ctx_->streams[video_stream_idx_]->codecpar;
    
    // Find decoder
    const AVCodec* codec = avcodec_find_decoder(codec_params->codec_id);
    if (!codec) {
        std::cerr << "Error: Unsupported codec" << std::endl;
        return false;
    }

    // Allocate codec context
    codec_ctx_ = avcodec_alloc_context3(codec);
    if (!codec_ctx_) {
        std::cerr << "Error: Could not allocate codec context" << std::endl;
        return false;
    }

    // Copy codec parameters to context
    if (avcodec_parameters_to_context(codec_ctx_, codec_params) < 0) {
        std::cerr << "Error: Could not copy codec parameters" << std::endl;
        return false;
    }

    // Open codec
    if (avcodec_open2(codec_ctx_, codec, nullptr) < 0) {
        std::cerr << "Error: Could not open codec" << std::endl;
        return false;
    }

    // Allocate frames
    frame_ = av_frame_alloc();
    frame_rgb_ = av_frame_alloc();
    packet_ = av_packet_alloc();

    if (!frame_ || !frame_rgb_ || !packet_) {
        std::cerr << "Error: Could not allocate frame or packet" << std::endl;
        return false;
    }

    // Setup RGB conversion context
    sws_ctx_ = sws_getContext(
        codec_ctx_->width, codec_ctx_->height, codec_ctx_->pix_fmt,
        codec_ctx_->width, codec_ctx_->height, AV_PIX_FMT_RGB24,
        SWS_BILINEAR, nullptr, nullptr, nullptr
    );

    if (!sws_ctx_) {
        std::cerr << "Error: Could not initialize swscale context" << std::endl;
        return false;
    }

    return true;
}

bool VideoDecoder::decode_next_frame(DecodedFrame& frame) {
    while (av_read_frame(format_ctx_, packet_) >= 0) {
        if (packet_->stream_index == video_stream_idx_) {
            int ret = avcodec_send_packet(codec_ctx_, packet_);
            av_packet_unref(packet_);

            if (ret < 0) {
                std::cerr << "Error sending packet to decoder" << std::endl;
                return false;
            }

            ret = avcodec_receive_frame(codec_ctx_, frame_);
            if (ret == 0) {
                // Convert to RGB
                int num_bytes = codec_ctx_->width * codec_ctx_->height * 3;
                frame.data.resize(num_bytes);

                uint8_t* dest[1] = { frame.data.data() };
                int dest_linesize[1] = { codec_ctx_->width * 3 };

                sws_scale(
                    sws_ctx_,
                    frame_->data, frame_->linesize, 0, codec_ctx_->height,
                    dest, dest_linesize
                );

                frame.width = codec_ctx_->width;
                frame.height = codec_ctx_->height;
                frame.pts = frame_->pts;

                return true;
            } else if (ret == AVERROR(EAGAIN)) {
                continue;
            } else if (ret == AVERROR_EOF) {
                return false;
            }
        } else {
            av_packet_unref(packet_);
        }
    }

    // EOF
    return false;
}

bool VideoDecoder::seek_to_start() {
    if (!is_open()) return false;
    
    int ret = av_seek_frame(format_ctx_, video_stream_idx_, 0, AVSEEK_FLAG_BACKWARD);
    if (ret < 0) {
        return false;
    }
    
    avcodec_flush_buffers(codec_ctx_);
    return true;
}

VideoMetadata VideoDecoder::get_metadata() const {
    return metadata_;
}

void VideoDecoder::cleanup() {
    if (packet_) {
        av_packet_free(&packet_);
    }
    if (frame_) {
        av_frame_free(&frame_);
    }
    if (frame_rgb_) {
        av_frame_free(&frame_rgb_);
    }
    if (sws_ctx_) {
        sws_freeContext(sws_ctx_);
    }
    if (codec_ctx_) {
        avcodec_free_context(&codec_ctx_);
    }
    if (format_ctx_) {
        avformat_close_input(&format_ctx_);
    }
}

void VideoDecoder::close() {
    cleanup();
    format_ctx_ = nullptr;
    codec_ctx_ = nullptr;
    sws_ctx_ = nullptr;
    frame_ = nullptr;
    frame_rgb_ = nullptr;
    packet_ = nullptr;
    video_stream_idx_ = -1;
}
