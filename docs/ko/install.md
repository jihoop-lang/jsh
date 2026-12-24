# 설치와 실행

jsh 0.2.0은 Linux(x86-64, AArch64)와 macOS(Apple Silicon)에서 실행 파일 하나로 동작합니다.
`ls`, `tr`, `git` 같은 외부 프로그램은 `PATH`에서 찾습니다.

스크립트를 실행하거나 검사하려면 `jihoop-script`를 `PATH`에 추가하거나 `JIHOOP_SCRIPT`에 실행 파일의 절대 경로를 지정하세요. 대화형 셸은 별도로 설치한 실행기 없이도 동작합니다.

## jpm으로 설치하기

[jpm](https://jihoop-lang.github.io/jpm/?lang=ko)을 설치하고 Git과 jpm이 `PATH`에 있는지 확인하세요. 아래 명령으로 새 셸을 엽니다. 로그인 셸은 변경되지 않습니다.

```sh
jpm install jsh
jsh
```

릴리스를 지정하려면 `jpm install jsh --tag v0.2.0 --binary`를 실행하고
`jsh --version`이 `jsh 0.2.0`을 출력하는지 확인하세요. 해당 태그의 소스로 빌드하려면 `--source`를 사용하세요.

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

[jbuild 0.2.0](https://github.com/jihoop-lang/jbuild)과 [Jihoop 0.16.1](https://github.com/jihoop-lang/jihoop)을 설치하세요. 빌드 스크립트는 `$JIHOOP`, `../jihoop/out/jihoop`, `../../jihoop/out/jihoop`, `PATH`의 `jihoop` 순서로 컴파일러를 찾습니다. 빌드는 오프라인으로 진행합니다.
인사 예제와 테스트를 실행하려면 Jihoop Script 0.2.0을 설치하세요. 테스트는 여기에 포함된 `check_image`로 실행 파일 형식을 검사합니다.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jbuild build
./out/jsh --version
jbuild run -- examples/greet.jhps Ada "Grace Hopper"
jbuild test platforms
```

`platforms` 그룹은 세 대상의 실행 파일을 검사하고 현재 환경에서 셸 명령을 실행합니다.
Linux에서는 `jbuild test terminal/jobs terminal/read-wait`로 터미널 제어권 이전과 작업 중단·재개도 확인할 수 있습니다. 이 테스트는 Git으로 고정된 버전의 tui 가상 터미널 라이브러리를 받습니다.
Apple Silicon용으로 교차 컴파일하려면 `jihoop build --offline -O3 --target aarch64-macos -o out/jsh-aarch64-macos`를 실행하세요.

예제는 두 사람에게 각각 인사합니다. `Grace Hopper`는 인자 하나로 전달됩니다. 현재 디렉터리를 유지한 채 빌드하고 실행하려면 `jbuild run -- --private`를 쓰세요.

## 시작 파일 설정하기

대화형 셸은 `$XDG_CONFIG_HOME/jsh/config.jhps`를 읽습니다. 기준 경로가 없거나 상대 경로라면 `~/.config/jsh/config.jhps`를 사용합니다. 아래 예제에는 `@std/jsh.jhps`를 제공하는 Jihoop Script가 필요합니다.

```jhps
import "@std/jsh.jhps" as jsh
jsh.alias("ll", "ls -lah")
jsh.bind_alt("g", "git status -sb")
```

기본 경로의 설정을 다시 읽으려면 `source ~/.config/jsh/config.jhps`를 실행하세요. 시작 파일을 건너뛰려면 `jsh --no-config`로 여세요. 명령 문자열, 스크립트 파일, 리다이렉트한 입력을 실행할 때는 자동으로 건너뜁니다. [설정 예제](https://github.com/jihoop-lang/jsh/blob/main/examples/config.jhps)와 [기록 설정](history.md)도 참고하세요.

## 로그인 셸로 사용하기

먼저 `jsh -l --private`로 시험하세요. 로그인 모드에서는 기존 `PATH`에 없는 `$JPM_PREFIX/bin`(기본값 `~/.local/bin`) 디렉터리가 있으면 앞에 추가합니다. `PATH`가 비어 있으면 `/usr/local/bin:/usr/bin:/bin`으로 시작합니다. 일반 실행에서도 `JIHOOP_SCRIPT`를 지정하지 않으면 `PATH` 다음에 jpm 설치 경로에서 실행기를 찾습니다.

로그인할 때는 `config.jhps`와 같은 디렉터리의 [profile.jhps](https://github.com/jihoop-lang/jsh/blob/main/examples/profile.jhps)를 먼저 읽습니다. 대화형 세션에서만 `config.jhps`도 읽습니다. 시작 파일의 표준 입력은 비어 있습니다. 설정에 오류가 있으면 해당 파일을 건너뜁니다. Bash의 시작 파일은 실행되지 않습니다. 데스크톱이나 원격 로그인에 필요한 환경 변수와 명령이 동작하는지 확인하세요.

예제 프로필은 `~/.elan/bin`, `~/.cargo/bin`, `~/bin` 중 실제로 존재하고
`PATH`에 없는 경로만 앞에 추가합니다. 다른 도구 경로가 필요하면 목록을
직접 편집하세요. 기존 항목의 순서는 유지합니다.

로그인 셸 설치 도구는 소스 저장소에 있습니다. 바이너리만 설치해 `jpm path jsh`로
소스 경로를 찾을 수 없으면 먼저 `jpm update jsh --source`를 실행하세요.
일반 사용자로 아래 명령을 실행하세요. [설치 도구](https://github.com/jihoop-lang/jsh/blob/main/install-login)는 시스템에 실행 파일을 복사하고 `/etc/shells`에 등록할 때만 sudo를 사용합니다. 계정 설정은 그대로 유지합니다.

```sh
"$(jpm path jsh)/install-login"
/usr/local/bin/jsh -l --private
```

테스트 셸에서 `exit`으로 나온 뒤 기존 터미널을 열어 둔 채 `chsh -s /usr/local/bin/jsh`를 실행하세요. 다시 로그인해야 적용됩니다. 이전 셸이 Bash였다면 `chsh -s /bin/bash`로 되돌릴 수 있습니다. jpm으로 업데이트한 뒤 시스템 복사본도 바꾸려면 설치 도구를 `--update`와 함께 다시 실행하세요.

## 호환성

기존 bash, zsh, fish 스크립트는 원래 인터프리터로 실행하세요. jsh에는 고유한 확장 규칙과 함수 문법이 있습니다. 다른 셸의 시작 파일을 읽지 않으며 POSIX 셸 언어의 일부만 지원합니다. 익숙해질 때까지 기존 셸과 함께 사용하세요.

## Jihoop Script 도구

Jihoop Script가 있으면 단어 집계 도구도 써 보세요.

```sh
jpm install jtop
jsh --plan 'echo red blue red | jtop 1'
jsh -c 'echo red blue red | jtop 1'
```

마지막 명령은 `red 2`를 출력합니다. 소스 파일은 `jsh file.jhps`로
바로 실행하세요. `jihoop-script rep` 뒤에 Tab을 누르면 `repl`이 완성됩니다.
