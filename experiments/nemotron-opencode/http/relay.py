#!/usr/bin/env python3
"""Relay 127.0.0.1:8000 to IP:8000. tunnel.zsh uses it on the Spark, where no SSH is needed."""
import asyncio, sys

ip = sys.argv[1]


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()


async def relay(reader, writer):
    try:
        up_reader, up_writer = await asyncio.open_connection(ip, 8000)
    except OSError:
        writer.close()
        return
    await asyncio.gather(pipe(reader, up_writer), pipe(up_reader, writer))


async def main():
    async with await asyncio.start_server(relay, "127.0.0.1", 8000) as server:
        await server.serve_forever()


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
