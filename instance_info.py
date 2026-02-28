import psutil
import json
import time
from fastapi.responses import StreamingResponse

# GPU (opcional)
try:
    import pynvml
    pynvml.nvmlInit()
    has_gpu = True
except:
    has_gpu = False

net_prev = psutil.net_io_counters()

def stream_instance_info():
    def generate():
        global net_prev
        while True:
            # RAM
            mem = psutil.virtual_memory()
            ram = {
                "total": mem.total,
                "available": mem.available,
                "used": mem.used,
                "percent": mem.percent,
            }

            # VRAM
            vram = None
            if has_gpu:
                h = pynvml.nvmlDeviceGetHandleByIndex(0)
                info = pynvml.nvmlDeviceGetMemoryInfo(h)
                vram = {
                    "total": info.total,
                    "used": info.used,
                    "free": info.free,
                    "percent": info.used / info.total * 100,
                }

            # Disco
            disk = psutil.disk_usage("/")
            disk_data = {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": disk.percent,
            }

            # Red
            net_now = psutil.net_io_counters()
            net = {
                "upload": net_now.bytes_sent - net_prev.bytes_sent,
                "download": net_now.bytes_recv - net_prev.bytes_recv,
            }
            net_prev = net_now

            data = {
                "ram": ram,
                "vram": vram,
                "disk": disk_data,
                "net": net,
            }

            yield f"data: {json.dumps(data)}\n\n"
            time.sleep(1)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
        },
    )
