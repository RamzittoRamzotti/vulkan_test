import random
import asyncio
import struct
import zlib

from multiprocessing import Process, Queue
from concurrent.futures import  ThreadPoolExecutor

MAX_CHUNK = 1024 * 1024 * 3

_executor = ThreadPoolExecutor()

def make_png_chunk(type, data):
    length = struct.pack("!I", len(data))
    chunk_type = type.encode('ascii')
    crc = struct.pack("!I", zlib.crc32(chunk_type + data) & 0xffffffff)
    return length + chunk_type + data + crc

def generate_random_png(width=256, height=256):
    yield b'\x89PNG\r\n\x1a\n'
    
    ihdr_data = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    yield make_png_chunk("IHDR", ihdr_data)
    count = 0
    compressor = zlib.compressobj()
    for _ in range(height):
        row = bytearray([0]) 
        for _ in range(width):
            row.extend(random.randbytes(3))
            count += 3
            if count >= MAX_CHUNK:
                compressed_data = compressor.compress(bytes(row))
                yield make_png_chunk("IDAT", compressed_data)
                row = bytearray([0])
                count = 0
                
        yield make_png_chunk("IDAT", compressor.compress(bytes(row)))
    yield make_png_chunk("IDAT", compressor.flush())

    yield make_png_chunk("IEND", b"")


def iterate_png(q, width, height):
    for chunk in generate_random_png(width, height):
        q.put(chunk)
    q.put("end")
    
    
async def process_image(width, height):
    loop = asyncio.get_event_loop()
    q = Queue()
    p = Process(target=iterate_png, args=(q, width, height))
    p.start()
    while True:
        data = await loop.run_in_executor(_executor, q.get)
        if data == "end":
            break
        yield data
    await loop.run_in_executor(_executor, p.join)
    
    
    
