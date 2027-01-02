#!/usr/bin/env zsh
# The `opencode` command on the host: everything goes to the offline, secret-hiding container.
# Install:  ln -s <this file> ~/.local/bin/opencode
#   opencode [run "..."]   root.zsh on the current folder
#   opencode serve ...     panel.zsh, for the JetBrains Web Panel
here=${0:A:h}
case $1 in
  serve|service|--version|-v|--help|-h) exec zsh $here/panel.zsh "$@" ;;
esac
ROOT=$PWD exec zsh $here/root.zsh "$@"
