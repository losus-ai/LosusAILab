#!/usr/bin/env python3
"""Run `opencode serve` in the offline container and relay 127.0.0.1:PORT to it.

Usage: panel_serve.py PORT ROOT OVERRIDE (started by panel.zsh). The container has no route
out and publishes no port; only this relay reaches it: on localhost, or on PANEL_BIND (web.zsh sets the Tailscale address).
"""
import asyncio, hashlib, os, signal, subprocess, sys

port, root, override = int(sys.argv[1]), sys.argv[2], sys.argv[3]
name = "nemotron-panel-" + hashlib.sha1(root.encode()).hexdigest()[:10] + f"-{port}"  # per project and port
docker = ["docker", "--context", "default"]
quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
bind = os.environ.get("PANEL_BIND", "127.0.0.1")


def stop_container():  # it runs with --rm, so stopping it is enough
    subprocess.run(docker + ["stop", "-t", "5", name], **quiet)


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()


async def main():
    stop_container()  # left running if the IDE killed an earlier relay
    env = [a for k in ("OPENCODE_SERVER_PASSWORD", "OPENCODE_SERVER_USERNAME", "OPENCODE_PASSWORD")
           if k in os.environ for a in ("-e", k)]  # by name, so values stay off the command line
    subprocess.run(docker + ["compose", "-f", "docker-compose.yml", "-f", override, "run", "-d",
                             "--rm", "--no-deps", "--name", name, "-w", root, *env, "opencode",
                             "serve", "--hostname", "0.0.0.0", "--port", "4096"],
                   check=True, stdout=sys.stderr)
    ip = subprocess.check_output(docker + ["inspect", "-f",
                                 "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", name],
                                 text=True).strip()
    for _ in range(60):
        try:
            (await asyncio.open_connection(ip, 4096))[1].close()
            break
        except OSError:
            await asyncio.sleep(0.5)
    else:
        sys.exit("the server in the container did not start")

    async def relay(reader, writer):
        try:
            up_reader, up_writer = await asyncio.open_connection(ip, 4096)
        except OSError:
            writer.close()
            return
        await asyncio.gather(pipe(reader, up_writer), pipe(up_reader, writer))

    # Not 4096: the plugin's browser keeps data per address, and what an earlier OpenCode left
    # at :4096 may be why the web app said "No OpenCode server found".
    try:
        server = await asyncio.start_server(relay, bind, port or 47096)
    except OSError:
        if port:
            raise
        server = await asyncio.start_server(relay, bind, 0)
    print(f"server listening on http://{bind}:{server.sockets[0].getsockname()[1]}", flush=True)

    stop = asyncio.Event()
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        asyncio.get_running_loop().add_signal_handler(s, stop.set)
    parent = os.getppid()
    while not stop.is_set() and os.getppid() == parent:
        if subprocess.run(docker + ["inspect", name], **quiet).returncode:
            break
        try:
            await asyncio.wait_for(stop.wait(), 2)
        except asyncio.TimeoutError:
            pass
    server.close()


try:
    asyncio.run(main())
finally:
    stop_container()
