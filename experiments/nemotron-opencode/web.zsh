#!/usr/bin/env zsh
# The guarded OpenCode web app for a browser on another of your Tailscale devices.
# Run it from the project folder you want open; Ctrl-C stops it. The password is new each run.
# Anyone your tailnet rules let reach this port still needs that password.
set -e
here=${0:A:h}
port=47097
ip=$(tailscale ip -4)
password=$(python3 -I -c 'import secrets; print(secrets.token_hex(12))')

print -r -- "
Wait below for 'server listening', then open on the Mac (Tailscale on):
  http://$ip:$port/?password=$password
"
PANEL_BIND=$ip OPENCODE_SERVER_PASSWORD=$password OPENCODE_PASSWORD=$password \
  exec zsh $here/panel.zsh serve --hostname 127.0.0.1 --port $port
