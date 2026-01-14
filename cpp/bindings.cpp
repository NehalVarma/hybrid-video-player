#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "decoder.h"

namespace py = pybind11;

PYBIND11_MODULE(video_decoder, m) {
    m.doc() = "C++ Video Decoder using FFmpeg";

    py::class_<VideoMetadata>(m, "VideoMetadata")
        .def(py::init<>())
        .def_readwrite("codec_name", &VideoMetadata::codec_name)
        .def_readwrite("width", &VideoMetadata::width)
        .def_readwrite("height", &VideoMetadata::height)
        .def_readwrite("fps", &VideoMetadata::fps)
        .def_readwrite("duration_sec", &VideoMetadata::duration_sec);

    py::class_<DecodedFrame>(m, "DecodedFrame")
        .def(py::init<>())
        .def_readwrite("data", &DecodedFrame::data)
        .def_readwrite("width", &DecodedFrame::width)
        .def_readwrite("height", &DecodedFrame::height)
        .def_readwrite("pts", &DecodedFrame::pts)
        .def("get_data_ptr", [](DecodedFrame& self) {
            return reinterpret_cast<uintptr_t>(self.data.data());
        });

    py::class_<VideoDecoder>(m, "VideoDecoder")
        .def(py::init<>())
        .def("open", &VideoDecoder::open, "Open a video file")
        .def("close", &VideoDecoder::close, "Close the video file")
        .def("get_metadata", &VideoDecoder::get_metadata, "Get video metadata")
        .def("decode_next_frame", &VideoDecoder::decode_next_frame, "Decode next frame")
        .def("seek_to_start", &VideoDecoder::seek_to_start, "Seek to start of video")
        .def("is_open", &VideoDecoder::is_open, "Check if video is open");
}
