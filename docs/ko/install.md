# 설치와 실행

jsh 0.3.0은 Linux(x86-64, AArch64)와 macOS(Apple Silicon)에서 실행 파일 하나로 동작합니다.
`ls`, `tr`, `git` 같은 외부 프로그램은 `PATH`에서 찾습니다.

대화형 셸은 단독으로 실행할 수 있습니다. `.jhp` 파일을 실행하거나 검사하고
시작 설정을 불러오려면 `jihoop`을 `PATH`에 추가하거나 `JIHOOP`에 절대 경로를 지정하세요.

## Jihoop으로 설치하기

Git과 Jihoop을 `PATH`에 추가하세요. `jsh`라는 짧은 이름으로 설치하려면
[최신 Jihoop](https://jihoop-lang.github.io/jihoop/#install)을 내려받거나
[`main` 브랜치](https://github.com/jihoop-lang/jihoop/tree/main)에서 빌드하세요.
`v0.19.0` 태그에는 도구 목록이 없습니다. 다음 명령은 로그인 셸을 유지하면서
새 세션을 엽니다.

```sh
jihoop install jsh
export PATH="$HOME/.local/bin:$PATH"
jsh
```

저장소 주소를 직접 지정하려면 첫 줄에
`jihoop install https://github.com/jihoop-lang/jsh.git`을 사용하세요.

`jihoop tool path jsh`와 `jsh --version`으로 설치 위치와 버전을 확인하세요.

## 비공개 세션 열기

빈 디렉터리를 새로 만들고 bash나 zsh 같은 셸에서 아래 명령을 실행하세요. `curl`과 함께 Linux에서는 `sha256sum`을, macOS에서는 `shasum`을 사용합니다. fish를 사용한다면 먼저 `sh`를 여세요. 내려받는 파일은 main 브랜치에서 마지막으로 빌드와 배포를 마친 결과물입니다.

```sh
(
  set -eu
  base=https://jihoop-lang.github.io/jsh/downloads
  case "$(uname -s)/$(uname -m)" in
    Linux/x86_64|Linux/aarch64) file="jsh-$(uname -m)-linux"; set -- sha256sum ;;
    Darwin/arm64) file=jsh-aarch64-macos; set -- shasum -a 256 ;;
    *) exit 1 ;;
  esac
  curl -fL -o jsh "$base/$file"
  expected=$(curl -fsSL "$base/SHA256SUMS" | awk -v name="$file" '$2 == name {print $1}')
  test -n "$expected"
  test "$expected" = "$("$@" jsh | awk '{print $1}')"
  chmod u+x jsh
  ./jsh --private --no-config
)
```

[체크섬 파일](https://jihoop-lang.github.io/jsh/downloads/SHA256SUMS)은 실행 파일과 함께 배포됩니다. 파일이 손상됐거나 서로 다른 빌드에서 왔는지 확인할 수 있습니다. 독립적인 전자 서명은 제공하지 않습니다.
이 세션은 설정 파일을 건너뛰고 명령 기록을 메모리에만 둡니다. 실행한 프로그램은 평소처럼 파일을 읽고 쓸 수 있습니다.

다음 명령을 한 줄씩 입력하세요. 첫 줄은 `HELLO`를 출력합니다. 둘째 줄에서는 첫 명령이 실패했는데도 전체 상태는 성공입니다. 마지막 줄에서 그 이유를 확인하세요.

```jsh
echo hello | tr a-z A-Z
false | true
why
```

`exit`을 입력하거나 빈 프롬프트에서 Ctrl-D를 누르면 원래 셸로 돌아갑니다.

## 내 계정에 설치하기

체크섬을 확인한 실행 파일을 홈 디렉터리에 설치할 수 있습니다. `~/.local/bin/jsh`가 이미 있다면 다른 이름을 고르세요. 로그인 셸 설정은 그대로 유지됩니다.

```sh
mkdir -p "$HOME/.local/bin"
install -m 755 ./jsh "$HOME/.local/bin/jsh"
"$HOME/.local/bin/jsh"
```

해당 디렉터리가 `PATH`에 있다면 `jsh`로 실행하세요. 설치한 실행 파일을 삭제하면 제거할 수 있습니다. 설정과 명령 기록은 별도로 남습니다.

## 소스에서 빌드하기

고정된 TUI 소스를 한 번 받으면 이후 빌드는 오프라인에서 실행할 수 있습니다.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jihoop fetch
jihoop build --offline
./out/jsh --version
jihoop run --offline -- examples/greet.jhp Ada "Grace Hopper"
jihoop test --offline platforms
```

예제는 `Grace Hopper`를 인자 하나로 전달합니다. `platforms` 그룹은 실행 파일
세 개를 검사하고 호스트에서 셸 명령을 실행합니다. Linux에서는
`jihoop test terminal/jobs terminal/read_wait`로 터미널 제어와 작업 관리를
검사하세요. Apple Silicon용으로 교차 컴파일하려면
`jihoop build --project --offline -O3 --target aarch64-macos -o out/jsh-aarch64-macos`를 실행하세요.

## 시작 파일 설정하기

`$XDG_CONFIG_HOME/jsh`에 `config.jhp`와 [jsh.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/jsh.jhp)를
함께 저장하세요. 기준 경로가 없거나 상대 경로라면 `~/.config/jsh`를 사용합니다.
대화형 셸이 시작할 때 실행하는 Jihoop 코드이므로 신뢰하는 파일만 사용하세요.

```jihoop
import "jsh.jhp" as jsh
jsh.alias("ll", "ls -lah")
jsh.bind_alt("g", "git status -sb")
```

기본 경로의 설정을 다시 읽으려면 `source ~/.config/jsh/config.jhp`를 실행하세요. 시작 파일을 건너뛰려면 `jsh --no-config`로 여세요. 명령 문자열, 스크립트 파일, 리다이렉트한 입력을 실행할 때는 자동으로 건너뜁니다. [설정 예제](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhp)와 [기록 설정](history.md)도 참고하세요.

## 로그인 셸로 사용하기

먼저 `jsh -l --private`로 시험하세요. 로그인 모드에서는 기존 `PATH`에 없는 `$JIHOOP_PREFIX/bin`(기본값 `~/.local/bin`) 디렉터리가 있으면 앞에 추가합니다. `PATH`가 비어 있으면 `/usr/local/bin:/usr/bin:/bin`으로 시작합니다. 일반 실행에서도 `JIHOOP`를 지정하지 않으면 `PATH` 다음에 Jihoop 설치 경로에서 컴파일러를 찾습니다.

로그인할 때는 `config.jhp`와 같은 디렉터리의 [profile.jhp](https://github.com/jihoop-lang/jsh/blob/main/examples/profile.jhp)를 먼저 읽습니다. 대화형 세션에서만 `config.jhp`도 읽습니다. 시작 파일의 표준 입력은 비어 있습니다. 설정에 오류가 있으면 해당 파일을 건너뜁니다. Bash의 시작 파일은 실행되지 않습니다. 데스크톱이나 원격 로그인에 필요한 환경 변수와 명령이 동작하는지 확인하세요.

예제 프로필은 `~/.elan/bin`, `~/.cargo/bin`, `~/bin` 중 실제로 존재하고
`PATH`에 없는 경로만 앞에 추가합니다. 다른 도구 경로가 필요하면 목록을
직접 편집하세요. 기존 항목의 순서는 유지합니다.

소스 저장소에서 `jihoop build`를 실행한 뒤 설치 도구를 사용하세요.

일반 사용자로 아래 명령을 실행하세요. [설치 도구](https://github.com/jihoop-lang/jsh/blob/main/install-login)는 시스템에 실행 파일을 복사하고 `/etc/shells`에 등록할 때만 sudo를 사용합니다. 계정 설정은 그대로 유지합니다.

```sh
./install-login out/jsh
/usr/local/bin/jsh -l --private
```

테스트 셸에서 `exit`으로 나온 뒤 기존 터미널을 열어 둔 채 `chsh -s /usr/local/bin/jsh`를 실행하세요. 다시 로그인해야 적용됩니다. 이전 셸이 Bash였다면 `chsh -s /bin/bash`로 되돌릴 수 있습니다. jsh를 다시 빌드한 뒤 시스템 복사본도 바꾸려면 설치 도구를 `--update`와 함께 다시 실행하세요.

## 호환성

기존 bash, zsh, fish 스크립트는 원래 인터프리터로 실행하세요. jsh에는 고유한 확장 규칙과 함수 문법이 있습니다. 다른 셸의 시작 파일을 읽지 않으며 POSIX 셸 언어의 일부만 지원합니다. 익숙해질 때까지 기존 셸과 함께 사용하세요.

## Jihoop 필터 설치하기

저장소에서 [단어 집계 예제](https://github.com/jihoop-lang/jsh/blob/main/examples/count.jhp)를 설치하고 파이프라인에 사용하세요.

```sh
jihoop install examples/count.jhp --name count-words
jsh --plan 'echo red blue red | count-words'
jsh -c 'echo red blue red | count-words'
```

마지막 명령은 `3`을 출력합니다. `jsh examples/count.jhp`로 소스 파일을 직접 실행할 수 있습니다.
