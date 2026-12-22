# Loaded after Fish's migrated colors and before the user's config.fish.
status is-interactive; or return
set -gx STARSHIP_CONFIG "$HOME/.local/share/pelagic/starship.toml"
function fish_greeting
    if isatty stdin; and isatty stdout; and test "$TERM" != dumb; and test "$PELAGIC_GREETING_TTY" != (tty)
        set -gx PELAGIC_GREETING_TTY (tty)
        /usr/bin/python3 "$HOME/.local/share/pelagic/welcome.py" "Fish $version"
    end
end
set -g fish_color_normal d4e6f4
set -g fish_color_command 50e3d3 --bold
set -g fish_color_param d4e6f4
set -g fish_color_option 95ceff
set -g fish_color_quote 94f4c9
set -g fish_color_comment 829eb5 --italics
set -g fish_color_autosuggestion 708da4
set -g fish_color_error ff8196
set -g fish_color_operator b4acff
set -g fish_color_escape f6c580
set -g fish_color_redirection 66adff
set -g fish_color_end 50e3d3
set -g fish_color_selection f1fbff --background=194c67
set -g fish_color_search_match f1fbff --background=194c67
set -g fish_pager_color_prefix 50e3d3 --bold
set -g fish_pager_color_completion d4e6f4
set -g fish_pager_color_description 95ceff
set -g fish_pager_color_selected_background --background=194c67

function pelagic --description 'Display system details or restore the desktop'
    /usr/bin/python3 "$HOME/.local/share/pelagic/pelagic.py" $argv
end
