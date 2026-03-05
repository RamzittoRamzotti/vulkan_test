import random
import asyncio
import struct
import zlib

from concurrent.futures import ThreadPoolExecutor

MAX_CHUNK = 1024 * 1024 * 3

_executor = ThreadPoolExecutor()


def make_png_chunk(chunk_type, data):
    length = struct.pack("!I", len(data))
    type_bytes = chunk_type.encode('ascii')
    crc = struct.pack("!I", zlib.crc32(type_bytes + data) & 0xFFFFFFFF)
    return length + type_bytes + data + crc


def generate_random_png(width, height):
    yield b'\x89PNG\r\n\x1a\n'

    ihdr_data = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    yield make_png_chunk("IHDR", ihdr_data)

    compressor = zlib.compressobj()
    buf = bytearray()

    for _ in range(height):
        row = b'\x00' + random.randbytes(width * 3)
        buf.extend(compressor.compress(row))

        while len(buf) >= MAX_CHUNK:
            yield make_png_chunk("IDAT", bytes(buf[:MAX_CHUNK]))
            del buf[:MAX_CHUNK]

    buf.extend(compressor.flush())
    if buf:
        yield make_png_chunk("IDAT", bytes(buf))

    yield make_png_chunk("IEND", b"")


async def process_image(width, height):
    loop = asyncio.get_event_loop()
    gen = generate_random_png(width, height)

    def get_next():
        try:
            return next(gen)
        except StopIteration:
            return None

    while True:
        chunk = await loop.run_in_executor(_executor, get_next)
        if chunk is None:
            break
        yield chunk
