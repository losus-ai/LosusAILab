#!/usr/bin/env zsh
# panel.zsh for the JetBrains plugin, but listening on the Spark's Tailscale address instead of
# localhost, for an IDE window on another of your devices. The plugin's password still applies.
# Does not work with plugin 2.17.0: it did not accept the Tailscale address and gave up after 60 seconds.
export PANEL_BIND=$(tailscale ip -4)
[[ -n $PANEL_BIND ]] || { print -u2 "no Tailscale address"; exit 1 }
exec zsh ${0:A:h}/panel.zsh "$@"
