# 装配成片

单镜无切点。第 1 帧对应 0 秒，第 240 帧在 10 秒处结束。按序读取 04_render/shot01 下的 16 位 RGB PNG，直接合入 06_audio 下同长的立体声 WAV，未作调速。用 FFmpeg 和 Python 3 运行本目录的 mux.py 可另存一个 MP4。没有 AE、PR 或达芬奇工程，也没有外部字体。06_audio/synthesize.py 是可选的音效生成源文件，需 NumPy 和 SciPy，随包的 WAV 已经可以直接使用。
