# 스크립트 작성

## Jihoop으로 인자 받기

[Jihoop 0.26.0 이상](https://jihoop-lang.github.io/jihoop/#install)을 `PATH`에 추가하거나
`JIHOOP`에 실행 파일의 절대 경로를 지정하세요. 다음
[예제](https://github.com/jihoop-lang/jsh/blob/main/examples/greet.jhp)를 `greet.jhp`로 저장하세요.

```jihoop
#!/usr/bin/env jsh
import std.arena { release }
import std.task { context }

fn greet(name: str) { println(f"Hello, {name}!") }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    if ctx.args.len == 0 { greet("world") }
    for name in ctx.args { greet(name) }
    release(ctx.mem)
}
```

```sh
jsh -n greet.jhp
jsh greet.jhp Ada "Grace Hopper"
```

첫 명령은 실행 없이 검사합니다. 둘째 명령은 `ctx.args`에 두 이름을 전달합니다. `Grace Hopper`는 한 인자입니다. 표준 입력은 스크립트가 읽을 수 있고 종료 코드는 호출한 쪽에 그대로 전달됩니다.

## 실행 전에 효과 검사하기

Jihoop 0.30.0 이상을 사용해 jsh 저장소에서 다음 두 명령을 실행하세요.

```sh
out/jsh -n examples/records.jihoop
out/jsh examples/records.jihoop README.md
```

첫 명령은 입력 파일을 열지 않고 스크립트를 검사합니다. 둘째 명령은 줄바꿈 없이
끝나는 마지막 행까지 셉니다. 스크립트는 `getArgs()`로 파일 이름을 받습니다.
복사본의 효과 목록에서 `Files`를 지운 뒤 `jsh -n`으로 검사하면
`readFile`에 이 효과가 필요한 이유를 확인할 수 있습니다.

`source`에는 신뢰하는 코드만 사용하세요. `.jihoop`에서도 시스템 코드와 같은
형식으로 설정을 출력할 수 있습니다. 셸은 스크립트가 성공해야 설정을 한꺼번에
적용합니다. 시작 파일 이름은 기존의 `profile.jhp`와 `config.jhp`를 유지합니다.

## 셸 문법을 사용하는 경우

셸 문법은 대화형 입력, `-c`와 표준 입력에 사용합니다. 파일은 Jihoop로 작성하세요. 기존 셸 코드는 문법을 변환해야 합니다. 파일 이름만 바꿔서는 실행할 수 없습니다.

```jsh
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
```

반복문은 셸에 전달된 인자를 순회합니다. `"$@"`를 단독으로 쓰면 각 인자가 별도 단어로 전달됩니다. `greet` 안에서 `$1`은 함수의 첫 번째 인자입니다. 함수가 끝나면 위치 인자는 원래대로 돌아오며 다른 변수는 호출한 쪽과 공유합니다. 조건 검사 명령 `[`는 `PATH`에서 찾으므로 인자 양쪽에 공백을 넣으세요.

## 단어 경계 유지하기

```jsh
name="two words"
printf '<%s>\n' $name "$name" '$name'
pattern='*.txt'
echo $pattern
echo "${GREETING:-hello}, $name"
```

앞의 두 값은 `<two words>`로, 세 번째는 `<$name>`으로 출력됩니다. 큰따옴표 안에서는 변수가 확장되고 작은따옴표 안에서는 문자 그대로 유지됩니다. jsh는 따옴표가 없어도 변수의 내용을 한 단어로 전달합니다. 공백으로 나누거나, 변수에 담긴 와일드카드를 파일 목록으로 바꾸거나, 내용을 셸 문법으로 다시 해석하지 않습니다.

파일을 찾으려면 `for file in src/*.jhp; do echo "$file"; done`처럼 패턴을 직접 쓰세요. 일치하는 파일이 없으면 확장 오류가 납니다. 와일드카드 자체를 전달하려면 따옴표로 감싸세요.

## 출력 저장과 계산

```jsh
word=$(echo hello | tr a-z A-Z)
n=0
while [ "$n" -lt 3 ]; do
    echo "$n $word"
    n=$((n + 1))
done
```

`$(...)`는 표준 출력을 저장하고 끝의 줄바꿈을 제거합니다. 표준 오류는 따로 연결하지 않으면 터미널로 갑니다. `$((...))`는 정수식을 계산합니다. 이 반복문은 `0 HELLO`, `1 HELLO`, `2 HELLO`를 출력합니다.

산술식은 부호 있는 64비트 정수를 씁니다. 범위는 `-9223372036854775808`부터
`9223372036854775807`까지입니다. 리터럴이나 변수의 값 또는 연산 결과가
범위를 벗어나거나 0으로 나누면 확장에 실패하고 상태 1을 반환합니다.
예를 들어 `echo $((9223372036854775807 + 1)) > result`는 `result`를
열기 전에 덧셈 오버플로를 보고합니다. `${value:-word}`에서 기본값이
필요 없을 때는 여전히 `word`를 계산하지 않습니다.

[정수 검사 함수](../../src/integer.jihoop)는 작업 번호와 종료 상태 같은
십진수 항목도 확인합니다. `jihoop check --offline tests/integer.jihoop`으로
십진수 범위, 덧셈, 뺄셈, 부호 변경에 관한 증명을 검사할 수 있습니다.
`expressions/products`는 곱셈의 범위 검사를 경곗값에서 독립적인 나눗셈
결과와 대조합니다.

조건이 실패하는 동안 반복하려면 `until`을 사용하세요. `break`는 반복문을 끝내고 `continue`는 다음 반복으로 넘어갑니다. 어떤 명령이든 조건으로 쓸 수 있습니다. 종료 코드가 0이면 `then`의 본문을 실행하고, 실패하면 이어지는 `elif`와 `else`를 확인합니다.

## 입력 받기

```jsh
read -r -p '이름? ' name && echo "안녕하세요, $name"
```

`-p`는 표준 입력이 터미널일 때 표준 오류에 줄바꿈 없이 질문을 표시합니다.
파이프나 파일 또는 `<<<`로 답을 넘기면 질문은 표시하지 않습니다.
답에 포함된 공백과 역슬래시는 그대로 남습니다. 대화형 셸에서는 명령을
입력한 직후 바로 답을 입력하고 Enter를 눌러도 됩니다. Ctrl-C로 입력을
취소할 수 있습니다.

## 현재 셸에서 파일 읽기

마지막 줄도 줄바꿈으로 끝나는 텍스트 파일 `notes.md`를 만들고 비어 있지 않은 줄을 세어 보세요.

```jsh
count=0
while read -r line; do
    if [ -z "$line" ]; then continue; fi
    count=$((count + 1))
done < notes.md
echo "$count"
```

`count`를 현재 셸에 남기려면 반복문 전체에 입력을 연결하세요. 파이프라인에 들어간 `read`는 자식 프로세스에서 실행됩니다. `read`는 변수 하나를 받아 역슬래시를 그대로 보존하며 입력이 끝나면 실패를 반환합니다.

## 오류 처리하기

```jsh
fn lines {
    if [ "$#" -ne 1 ]; then
        echo "usage: lines FILE" >&2
        return 2
    fi
    wc -l < "$1"
}
lines notes.md || echo "Could not count lines" >&2
```

`&&` 다음의 파이프라인은 앞 명령이 성공할 때, `||` 다음은 실패할 때 실행됩니다. 함수에서 돌아갈 때는 `return`, 스크립트를 종료할 때는 `exit`을 씁니다. [파이프라인](pipelines.md) 앞 단계의 실패도 전체 실패로 처리하려면 `set -o pipefail`을 켜세요.

`source ./settings.jhp ARG`는 신뢰하는 설정 파일을 별도 프로세스에서
실행합니다. 인사 예제처럼 `ctx.args`에서 인자를 읽고 `ctx.mem`을 해제하세요.
알림은 `std.io.put(2, ...)`로 보내세요. 표준 출력은 설정 전용입니다.
종료 코드가 0이고 출력 전체가 유효해야 현재 셸에 반영합니다.
파일 쓰기 같은 외부 동작은 실패해도 유지됩니다.

```jihoop
import "jsh.jhp" as jsh
jsh.export_var("EDITOR", "vi")
jsh.bind_alt("t", "jihoop test")
jsh.pipefail(true)
```

한 번의 호출에서 `jsh.chdir(path)`로 한 번만 이동하세요. `jsh.command("jp", path)`로
절대 경로의 파일을 명령으로 등록합니다. [jsh.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jsh.jhp),
[config.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhp), [jp.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jp.jhp)를
설정 디렉터리에 복사하고 `jp jsh`를 입력해 보세요. 기본 경로 `~/jihoop-project`는
`JIHOOP_PROJECTS`로 바꿀 수 있습니다.
