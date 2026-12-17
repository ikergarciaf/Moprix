"""Shell completion scripts. Usage: eval "$(reconkit completion bash)"."""

BASH = r"""_reconkit() {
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
complete -F _reconkit reconkit
"""

ZSH = r"""#compdef reconkit
_reconkit() {
    local -a cmds
    cmds=(
        'quick:Quick reconnaissance'\n        'ports:TCP port scan with banner grabbing'
        'headers:HTTP security header audit'
        'subdomains:DNS subdomain brute force'
        'tls:TLS and certificate inspection'
        'all:Run standard modules (subdomains opt-in)'
        'completion:Print shell completion script'
    )
    _arguments -C '1:command:->cmd' '*::arg:->args'
    case $state in
        cmd) _describe 'command' cmds ;;
        args)
            case $words[1] in
                completion) _values 'shell' bash zsh ;;
                *) _arguments \
                    '(-p --ports)'{-p,--ports}'[ports, e.g. 22,80,8000-8100]:ports:' \
                    '(-t --timeout)'{-t,--timeout}'[connect timeout in seconds]:seconds:' \
                    '--threads[worker threads]:threads:' \
                    '--no-banner[skip banner grabbing]' \
                    '--insecure[skip TLS verification (headers)]' \
                    '(-w --wordlist)'{-w,--wordlist}'[wordlist file]:file:_files' \
                    '--port[TLS port]:port:' \
                    '(-o --output)'{-o,--output}'[write report (.json/.md/.html)]:file:_files' \
                    '--json[print JSON to stdout]' \
                    '(-q --quiet)'{-q,--quiet}'[suppress status messages]' \
                    '--no-color[disable colors]' \
                    '--i-have-permission[confirm you are authorized]' \
                    '*:target:' ;;
            esac ;;
    esac
}
_reconkit "$@"
"""

SCRIPTS = {"bash": BASH, "zsh": ZSH}
