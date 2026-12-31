# Jihoox에서 Jsh 사용하기

Jihoox 안에서 파일을 살펴보고, 프로그램 이름으로 실행하거나 Jihoop 코드를
검사하고 실행할 수 있습니다. 명령 구문 분석, 환경 변수 처리, 오버플로를
검사하는 정수 연산은 Linux와 macOS용 Jsh와 같은 코드를 사용합니다.

## 셸 열기

`/bin/jsh`가 들어 있는 Jihoox 이미지에서 `jihoox>` 프롬프트에
`jihoox.jsh_ko()`를 입력하세요. 영어로 열려면 `jihoox.jsh()`를 쓰세요.
데스크톱 이미지에서 터미널 창으로 열려면 같은 프롬프트에 다음 식을 입력하세요.
Jsh를 종료하면 창도 닫힙니다.

```jihoop
jihoox.launch("/bin/jterm", ["--ko", "--no-hold", "--", "/bin/jsh", "--ko"])
```

`jsh>` 프롬프트에 다음 명령을 한 줄씩 입력해 보세요.

```sh
pwd
cd /examples
ls
n=6; echo $((n * 7))
run arguments.jhp 'two words' '' 42
check welcome.jihoop && run welcome.jihoop 'Ada Lovelace'
status
exit 0
```

첫 번째 프로그램은 두 번째 인자가 빈 문자열인지, 인자가 정확히 세 개인지
확인합니다. 다음 프로그램은 검사를 통과하면 인사말을 출력하고 42를 반환합니다.
`status`로 종료 코드를 확인하세요. 검사에 실패하면 뒤의 `run`은 건너뜁니다.

## Jterm에서 명령 편집하기

**좌우 방향키**, **Delete**, **Backspace**로 한글이나 악센트가 붙은 글자도
한 글자씩 이동하고 지울 수 있습니다. **Home**과 **End**로 줄의 처음과 끝으로
이동합니다. **위아래 방향키**로 최근 명령 여덟 개를 살펴보고 작성 중인 줄로
돌아올 수 있습니다. 명령 기록은 셸을 종료할 때 사라집니다.

**Ctrl-C**로 입력을 취소하고 빈 줄에서 **Ctrl-D**로 종료합니다. 터미널이
붙여넣기 구간을 알려주면 줄바꿈을 공백으로 바꾸고 Enter를 기다립니다.
4096바이트가 넘는 줄은 전체를 거부합니다. Jsh는 자식 프로그램을 시작하기 전에
터미널 설정을 복원합니다. 직접 콘솔을 쓰면 Jihoox의 기본 줄 편집기를 사용합니다.

## 명령 하나만 실행하기

`jihoox>` 프롬프트에서 다음 식을 한 줄씩 입력하세요. 목록의 문자열 하나가
인자 하나입니다. 공백이 들어 있는 문자열과 빈 문자열도 그대로 전달합니다.

```jihoop
jihoox.launch("/bin/jsh", ["-c", "echo $1", "demo", "two words"])
jihoox.launch("/bin/jsh", ["-n", "/examples/welcome.jihoop"])
jihoox.launch("/bin/jsh", ["/examples/arguments.jhp", "two words", "", "42"])
```

`-c`에서 명령 문자열 바로 다음 인자가 `$0`입니다. `"$@"`를 단독으로 쓰면
그 뒤의 인자를 하나씩 그대로 전달합니다. `-n -c`는 명령 목록을 실행하지 않고
검사합니다. 파일에 `-n`을 쓰면 컴파일러로 검사합니다. `run`과 `check`는
`JIHOOP`에 지정한 실행 파일을 사용하고, 값이 없으면 `PATH`에서 `jihoop`을
찾습니다. `.jhp`와 `.jihoop` 파일 모두 오프라인으로 처리합니다.

기본 명령은 `echo`, `export`, `unset`, `pwd`, `cd`, `ls`, `cat`입니다.
`cat`은 파일 하나당 최대 4 MiB의 일반 파일을 읽습니다. 다른 프로그램은
포그라운드에서 하나씩 실행합니다. 명령을 `;`, `&&`, `||`로 연결하고
`$?`로 마지막 종료 코드를 확인하세요. `*`, `?`, `[`를 문자 그대로 쓰려면
따옴표로 감싸세요.

Jsh는 첫 번째 명령을 실행하기 전에 건너뛸 분기까지 포함해 전체 구문을
검사합니다. 파이프라인, 리다이렉션, 백그라운드 작업, 복합 명령, 파일 이름
패턴, 명령 치환, 매개변수 연산자를 쓰면 오류를 표시합니다. 게스트 셸은 로그인
스크립트나 시작 설정을 읽지 않습니다. 미리보기와 작업 제어는 Linux와 macOS용
셸에서 사용할 수 있습니다.

## JX64 실행 파일 빌드하기

Jihoop 0.30.0 이상에서 이 저장소에 고정된 TUI 패키지를 한 번 받아 두고
Jihoox용으로 교차 컴파일하세요. Jihoop 표준 라이브러리로 빌드합니다.

```sh
jihoop fetch --locked
jihoop build jihoox --offline -O3
jihoop test --offline foreground
```

빌드 결과인 `out/jsh-jihoox`를 게스트 이미지에 `/bin/jsh`로 넣으세요.
Jsh를 의존성으로 등록한 Jihoop 프로젝트에서도 다음 진입점을 쓸 수 있습니다.
자식 프로그램이 환경 변수를 올바르게 상속하도록 처음 받은 인자를 그대로 넘깁니다.

```jihoop
import jsh.jihoox as shell

fn main(argc: i64, argv: **u8) -> i64 { shell.run(argc, argv) }
```
