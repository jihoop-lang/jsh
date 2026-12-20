# 스크립트 작성

## 함수에 인자 전달하기

아래 내용을 `greet.jsh`로 저장하거나 [저장소의 예제](https://github.com/jihoop-lang/jsh/blob/main/examples/greet.jsh)를 열어 보세요.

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

먼저 문법을 확인한 뒤 실행합니다.

```sh
jsh -n greet.jsh
jsh greet.jsh Ada "Grace Hopper"
```

반복문은 두 이름을 받습니다. `"$@"`를 단독으로 쓰면 각 인자가 별도 단어로 전달됩니다. `greet` 안에서 `$1`은 함수의 첫 번째 인자입니다. 함수가 끝나면 위치 인자는 원래대로 돌아오며 다른 변수는 호출한 쪽과 공유합니다. 조건 검사 명령 `[`는 `PATH`에서 찾으므로 인자 양쪽에 공백을 넣으세요.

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

조건이 실패하는 동안 반복하려면 `until`을 사용하세요. `break`는 반복문을 끝내고 `continue`는 다음 반복으로 넘어갑니다. 어떤 명령이든 조건으로 쓸 수 있습니다. 종료 코드가 0이면 `then`의 본문을 실행하고, 실패하면 이어지는 `elif`와 `else`를 확인합니다.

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

`&&` 다음의 파이프라인은 앞 명령이 성공할 때, `||` 다음은 실패할 때 실행됩니다. 함수나 불러온 파일에서 돌아갈 때는 `return`, 스크립트를 종료할 때는 `exit`을 씁니다. [파이프라인](pipelines.md) 앞 단계의 실패도 전체 실패로 처리하려면 `set -o pipefail`을 켜세요.

신뢰하는 파일을 현재 셸로 불러오려면 `source ./helpers.jsh`를 실행하세요. 해당 파일에서 변수, 함수와 작업 디렉터리를 바꿀 수 있습니다. `jsh helpers.jsh`로 실행하면 별도 프로세스에서 동작합니다.
