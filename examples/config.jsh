# Copy the lines you want to ~/.config/jsh/config.jsh.
alias ll='ls -lah'
alias recent='history --here'
fn lines {
    if [ "$#" -ne 1 ]; then
        echo "usage: lines FILE" >&2
        return 2
    fi
    wc -l < "$1"
}

# Uncomment to propagate the rightmost nonzero pipeline status.
# set -o pipefail
