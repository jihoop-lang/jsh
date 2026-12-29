# Job control

## Start a background job

Finish a pipeline with `&` to get the prompt back immediately. `$!` is the process ID of its last stage. Save this value before starting a second background job.

```jsh
sleep 1 &
jobs
wait $!
echo "$?"
```

`jobs` shows job numbers and state. In an interactive shell a completion notification leaves the line you are editing in place.

When a background pipeline finishes, the reported status follows the same [exit policy](pipelines.md) as `wait`. For `false | true &`, the default display is `done 0 [1|0]`. With `pipefail` enabled it is `done 1 [1|0]`. The numbers in brackets are the individual stage codes.

## Suspend and resume

At a fresh prompt run `sleep 60` and press **Ctrl-Z**. Use the number shown by `jobs`. In a fresh session this is normally `%1`.

```jsh
jobs
bg %1
fg %1
```

`bg` lets the job continue while you type. `fg` gives the job the terminal. Now **Ctrl-C** interrupts the foreground program. Without a number, `fg` and `bg` pick the newest unfinished job. Both need a controlling terminal.

## Collect a result

```jsh
echo hi | tr a-z A-Z &
wait $!
why
```

`wait %1` or `wait PID` waits for one job and returns its pipeline status. Use `why` immediately afterwards to see the stages. With no argument, `wait` waits for running jobs, returning zero on normal completion. Wait for a specific job promptly if you need its result. Only a limited number of finished jobs are retained.

In an interactive session, **Ctrl-C** interrupts a pending `wait` with status 130. The background job keeps running. Check `jobs` and use `fg` to bring it back to the foreground.

## Terminal ownership

On Linux and macOS, an interactive pipeline has a process group. Each
stage restores its signal settings before jsh gives the group the
terminal. **Ctrl-C** and **Ctrl-Z** can then reach the whole pipeline
even as the programs start. jsh restores its own terminal settings
afterwards.

A background program that reads the terminal can stop until resumed
with `fg`. In scripts, background input defaults to `/dev/null` unless redirected.

When an interactive session with job control closes, jsh sends SIGHUP and SIGCONT to unfinished groups. Use a dedicated process supervisor for programs that must survive terminal closure.
