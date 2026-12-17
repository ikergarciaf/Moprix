"""Shell completion scripts. Usage: eval "$(reconza completion bash)"."""

BASH = r"""_reconza() {
    local cur prev
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    if [ "$COMP_CWORD" -eq 1 ]; then
        COMPREPLY=( $(compgen -W "quick ports headers subdomains tls all completion --version -h --help" -- "$cur") )
        return
    fi
    case "$prev" in
        -o|--output|-w|--wordlist) COMPREPLY=( $(compgen -f -- "$cur") ); return ;;
        completion) COMPREPLY=( $(compgen -W "bash zsh" -- "$cur") ); return ;;
    esac
    COMPREPLY=( $(compgen -W "-p --ports -t --timeout --threads --no-banner --insecure -w --wordlist --port -o --output --json -q --quiet --no-color --i-have-permission --include-subdomains -h --help" -- "$cur") )
}
complete -F _reconza reconza
"""

ZSH = r"""#compdef reconza
_reconza() {
    local -a cmds
    cmds=(
        'quick:Quick reconnaissance'
        'ports:TCP port scan with banner grabbing'
        'headers:HTTP security header audit'
        'subdomains:DNS subdomain discovery'
        'tls:TLS and certificate inspection'
        'all:Run standard modules (subdomains opt-in)'
        'completion:Print shell completion script'
    )
    _arguments -C '1:command:->cmd' '*::arg:->args'
    case $state in
        cmd)
            _describe 'command' cmds
            ;;
        args)
            _arguments \
                '--i-have-permission[confirm authorization]' \
                '--include-subdomains[include DNS subdomain discovery]' \
                '--json[print JSON to stdout]' \
                '--no-color[disable colors]' \
                '--no-banner[skip banner collection]' \
                '*:target:'
            ;;
    esac
}
_reconza "$@"
"""

SCRIPTS = {"bash": BASH, "zsh": ZSH}
