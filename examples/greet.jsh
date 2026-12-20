# Run with ./out/jsh examples/greet.jsh Ada "Grace Hopper"
fn greet {
    echo "Hello, $1!"
}

if [ "$#" -eq 0 ]; then
    greet world
else
    for name in "$@"; do
        greet "$name"
    done
fi
