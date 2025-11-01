import subprocess
import numpy as np
import threading
import time
import queue
import struct
from http.server import HTTPServer, BaseHTTPRequestHandler
import json


def get_default_monitor():
    try:
        result = subprocess.run(['pactl', 'get-default-sink'],
                                stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL,
                                text=True,
                                check=True)
        default_sink = result.stdout.strip()
        if not default_sink:
            raise Exception("默认 sink 为空")
        return f"{default_sink}.monitor"
    except Exception as e:
        print('出现错误！具体:', e, flush=True)
        exit(1)


MONITOR_NAME = get_default_monitor()
SAMPLE_RATE = 48000
CHUNK_SIZE = 64  # 进一步减小块大小

audio_queue = queue.Queue(maxsize=2)  # 更小的缓冲区
current_loudness = 0.0
stop_flag = False


class LoudnessHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # 设置CORS头部，允许跨域访问
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

        # 返回当前响度值
        response = {
            'loudness': current_loudness,
            'timestamp': time.time()
        }
        self.wfile.write(json.dumps(response).encode('utf-8'))

    def do_OPTIONS(self):
        # 处理预检请求
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()


def start_http_server():
    server = HTTPServer(('0.0.0.0', 11451), LoudnessHandler)
    print(f"访问 http://localhost:11451 获取响度数据")
    server.serve_forever()


def audio_capture():
    cmd = [
        'parec',
        f'--device={MONITOR_NAME}',
        f'--rate={SAMPLE_RATE}',
        '--channels=2',
        '--format=float32le',
        '--raw',
        '--latency-msec=1'
    ]

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)

    try:
        while not stop_flag:
            num_bytes = 4 * 2 * CHUNK_SIZE
            raw_data = proc.stdout.read(num_bytes)

            if len(raw_data) == num_bytes:
                try:
                    # 非阻塞放入，如果队列满则丢弃
                    audio_queue.put_nowait(raw_data)
                except queue.Full:
                    pass  # 保持实时性，丢弃旧数据

    except Exception as e:
        print(f"\n⚠️ 音频读取错误: {e}", flush=True)
    finally:
        proc.terminate()


def audio_process():
    global current_loudness

    while not stop_flag:
        try:
            raw_data = audio_queue.get(timeout=0.05)

            # 快速响度计算
            total = 0.0
            samples = len(raw_data) // 8  # 每样本8字节(2通道×4字节)

            for i in range(0, len(raw_data), 8):
                left = struct.unpack('<f', raw_data[i:i + 4])[0]
                right = struct.unpack('<f', raw_data[i + 4:i + 8])[0]
                total += abs((left + right) * 0.5)

            if samples > 0:
                current_loudness = (total / samples) * 1000

        except queue.Empty:
            continue


# 启动所有线程
capture_thread = threading.Thread(target=audio_capture, daemon=True)
process_thread = threading.Thread(target=audio_process, daemon=True)
http_thread = threading.Thread(target=start_http_server, daemon=True)

capture_thread.start()
process_thread.start()
http_thread.start()

# 优化显示
try:
    last_print = 0
    while capture_thread.is_alive() and http_thread.is_alive():
        current_time = time.time()
        time.sleep(0.01)

except KeyboardInterrupt:
    stop_flag = True
    print("\n退出...")
    capture_thread.join(timeout=1)
    process_thread.join(timeout=1)
    http_thread.join(timeout=1)