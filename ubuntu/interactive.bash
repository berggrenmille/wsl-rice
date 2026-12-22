# Interactive Bash only. Keep scripts and non-interactive SSH sessions untouched.
[[ $- == *i* ]] || return
_pelagic="$HOME/.local/share/pelagic"
export STARSHIP_CONFIG="$_pelagic/starship.toml"
export SHELL=/bin/bash
export GIT_PAGER="delta --dark --paging=auto --syntax-theme=Nord"
export BAT_THEME=Nord
export LG_CONFIG_FILE="$_pelagic/lazygit.yml"
alias lg='lazygit'
alias ll='eza -lah --git --group-directories-first --icons=auto'
alias tree='eza --tree --level=2 --icons=auto'

for _bin in "$HOME/.local/share/fnm" "$HOME/.local/bin" "$_pelagic/tools/usr/bin"; do
    [[ -d $_bin && :$PATH: != *:"$_bin":* ]] && PATH="$_bin:$PATH"
done
if [[ -d $HOME/.local/share/pnpm ]]; then
    export PNPM_HOME="$HOME/.local/share/pnpm"
    [[ :$PATH: == *:"$PNPM_HOME":* ]] || PATH="$PNPM_HOME:$PATH"
fi
export PATH
if command -v fnm >/dev/null; then
    eval "$(fnm env --use-on-cd --shell bash)"
fi
export FZF_DEFAULT_OPTS="--height=45% --layout=reverse --border=rounded --info=inline --prompt='❯ ' --color=fg:#d4e6f4,bg:#071320,hl:#50e3d3,fg+:#f1fbff,bg+:#14314a,hl+:#9ef9ee,info:#95ceff,prompt:#50e3d3,pointer:#50e3d3,marker:#f6c580,border:#29526b"
export FZF_CTRL_T_COMMAND='fd --hidden --exclude .git --exclude node_modules --type f'
export FZF_ALT_C_COMMAND='fd --hidden --exclude .git --exclude node_modules --type d'
export FZF_DEFAULT_COMMAND="$FZF_CTRL_T_COMMAND"
source "$_pelagic/tools/usr/share/bash-completion/completions/fd.bash"
source "$_pelagic/tools/usr/share/bash-completion/completions/rg"
if [[ -t 0 && -t 1 && $TERM != dumb && ! $BLE_VERSION && ! $BASH_EXECUTION_STRING ]]; then
    source "$_pelagic/tools/usr/share/blesh/ble.sh" --noattach
fi
eval "$(zoxide init bash)"
if [[ $BLE_VERSION ]]; then
    ble-import -d integration/fzf-key-bindings
    ble-import -d integration/zoxide
    bleopt prompt_eol_mark=
    bleopt exec_errexit_mark=
    ble-face -s command_builtin fg=#50e3d3
    ble-face -s command_file fg=#50e3d3
    ble-face -s syntax_quoted fg=#94f4c9
    ble-face -s syntax_comment fg=#829eb5
    ble-face -s syntax_error fg=#ff8196
    ble-face -s auto_complete fg=#708da4
else
    eval "$(fzf --bash)"
fi
command -v starship >/dev/null && eval "$(starship init bash)"
pelagic() { /usr/bin/python3 "$HOME/.local/share/pelagic/pelagic.py" "$@"; }
if [[ -t 0 && -t 1 && $TERM != dumb && ! $BASH_EXECUTION_STRING && ! ${PELAGIC_PANE-} && ${PELAGIC_GREETING_TTY-} != "$(tty)" ]]; then
    export PELAGIC_GREETING_TTY="$(tty)"
    /usr/bin/python3 "$_pelagic/welcome.py" "Bash ${BASH_VERSINFO[0]}.${BASH_VERSINFO[1]}"
fi
unset _bin _pelagic
if [[ $BLE_VERSION ]]; then ble-attach; fi
