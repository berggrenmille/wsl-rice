#!/bin/bash
# Invoked as an argv vector by tmux, never as interpolated project text.
export PELAGIC_PANE="$1"
if [[ $1 == codex || $1 == claude ]]; then
    tmux set-option -p -t "$TMUX_PANE" @activity "CLI open"
    "$1"
    tmux set-option -p -u -t "$TMUX_PANE" @activity
    printf '\n%s closed. Type %s to reopen it here.\n' "$1" "$1"
fi
exec /bin/bash -i
