# jsh · Jihoop Shell

[Jihoop 프로젝트](https://jihoop-lang.github.io/ko/) · [기여 안내](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.ko.md)

[홈페이지](https://jihoop-lang.github.io/jsh/?lang=ko) ·
[한국어 문서](https://jihoop-lang.github.io/jsh/docs/ko/) ·
[English](README.md) ·
[Linux와 macOS 다운로드](https://jihoop-lang.github.io/jsh/?lang=ko#install)

jsh 0.3.0은 [jihoop](https://github.com/jihoop-lang/jihoop)으로 만든 Linux와 macOS용 실험적 네이티브 셸입니다.
Enter를 누르기 전에 명령을 살펴보고, 파이프라인에서 실패한 단계를 찾고, 지금 있는 디렉터리에서 썼던 명령을 검색할 수 있습니다.
입력 편집, 명령 해석과 프로세스 실행을 jsh가 직접 처리합니다.

스크립트를 실행하거나 검사하려면 `jihoop-script`를 `PATH`에 추가하거나 `JIHOOP_SCRIPT`에 실행 파일의 절대 경로를 지정하세요. 대화형 셸은 별도로 설치한 실행기 없이도 동작합니다.

## jpm으로 설치하기

[jpm](https://jihoop-lang.github.io/jpm/?lang=ko)을 설치하고 Git과 jpm이 `PATH`에 있는지 확인하세요. 아래 명령으로 새 셸을 엽니다. 로그인 셸은 변경되지 않습니다.

```sh
jpm install jsh
jsh
```

Jihoop Script가 있으면 단어 집계 도구도 써 보세요.

```sh
jpm install jtop
jsh --plan 'echo red blue red | jtop 1'
jsh -c 'echo red blue red | jtop 1'
```

마지막 명령은 `red 2`를 출력합니다. 소스 파일은 `jsh file.jhps`로
바로 실행하세요. `jihoop-script rep` 뒤에 Tab을 누르면 `repl`이 완성됩니다.

Jihoop 0.19를 설치했다면 `jihoop lea` 뒤에서 **Tab**을 누르세요.
`jihoop learn --ko --list`로 연습 문제를 고르거나 `jihoop eval '6 * 7'`로
계산해 보세요. 탭 완성은 컴파일러를 실행하지 않고도
[옵션과 설명서 항목](docs/ko/editor.md#프로그램-인자-완성)을 보여 줍니다.
jpm 0.3.0 설치 묶음을 쓴다면 `jpm learn`과 `jpm run .`을 쓰세요.
`jbuild ch` 뒤에서 Tab을 누르면 실행 전에 프로젝트를 검사하는
`jbuild check`가 완성됩니다.

## 프로젝트 셸로 사용하기

`@std/jsh.jhps`가 포함된 Jihoop Script가 필요합니다. 설치되어 있지 않으면 `jpm install jihoop-script`를 실행하세요. 이 저장소의 루트에서 기본 설정을 복사합니다. 기존 파일은 유지합니다.

```sh
config="${XDG_CONFIG_HOME:-$HOME/.config}/jsh"
mkdir -p "$config"
cp -n examples/config.jhps examples/jp.jhps "$config/"
jsh
```

`jp` 뒤에서 Tab을 누르면 `~/jihoop-project` 아래의 프로젝트를 고를 수 있습니다. `jp jsh`는 `jihoop-coreutils/jsh`로 이동합니다. Alt-G는 Git 상태 확인 명령을, Alt-T는 테스트 명령을 입력합니다. 실행하려면 Enter를 누르세요. 기존 셸 파일은 Jihoop Script로 옮겨야 합니다.

## 명령 미리보기

```sh
jsh --plan 'echo hello | tr a-z A-Z > greeting.txt'
jsh -c 'false | true; why'
```

첫 줄은 파일을 만들지 않고 실행 계획을 보여줍니다. `/usr/bin/tr`가 있고
`greeting.txt`가 아직 없다면 다음 결과가 나옵니다.

```text
1  builtin echo 'hello' |
2  /usr/bin/tr 'a-z' 'A-Z'
   stdout  create 'greeting.txt'
```

둘째 줄은 파이프라인을 실행하고 `false`가 실패했는데도 전체 종료 코드가 0이 된 이유를 표시합니다.
`set -o pipefail`을 켜면 오른쪽에서 처음 만나는 실패 코드가 전체 상태가 됩니다.
자세한 동작은 [파이프라인과 미리보기](docs/ko/pipelines.md)를 참고하세요.

## 세션 시작하기

`jpm install jsh`는 일치하는 GitHub 릴리스를 받거나 jbuild로 소스에서 빌드합니다.
0.3.0 바이너리를 설치하려면 `jpm install jsh --tag v0.3.0 --binary`를 실행하세요.

Linux(x86-64, AArch64) 또는 macOS(Apple Silicon)용 [실행 파일과 체크섬](https://jihoop-lang.github.io/jsh/?lang=ko#install)을 내려받을 수 있습니다.
소스에서 빌드하려면 Jihoop 0.19.0과 jbuild 0.3.0을 사용하세요.
빌드 도구는 `$JIHOOP`, `../jihoop/out/jihoop`, `../../jihoop/out/jihoop`, `PATH`의 `jihoop` 순서로 컴파일러를 찾습니다.
아래 예제는 Linux용 시드를 사용합니다. macOS에서는 두 도구를 `PATH`에 추가하고
jsh 저장소를 복제하는 단계부터 시작하세요.

```sh
git clone https://github.com/jihoop-lang/jihoop.git
git clone https://github.com/jihoop-lang/jbuild.git
./jbuild/bootstrap
export PATH="$PWD/jbuild/out:$PATH"
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jbuild build
./out/jsh --version
./out/jsh --private --no-config
```

- 명령을 입력하면서 **Ctrl-G**를 누르면 인자, 패턴에 맞는 파일과 출력 경로가 보입니다.
- **Tab**으로 이름을 완성하고 줄 끝에서 **오른쪽 화살표**로 제안을 받아들입니다.
- **Ctrl-R**로 기록을 검색합니다. **Ctrl-S**는 실패한 명령, **Alt-H**는 현재 디렉터리로 범위를 좁힙니다.
- `jobs`, `fg`, `bg`, `wait`로 작업을 관리합니다. `help`로 더 많은 키를 볼 수 있습니다.
- `exit`으로 원래 셸로 돌아갑니다.

위 세션은 기록을 메모리에만 보관하고 시작 파일을 건너뜁니다.
평소에 사용할 설정은 [설치 안내](docs/ko/install.md)와 [설정 예제](examples/config.jhps)를 참고하세요.
기존 POSIX, bash, zsh, fish 스크립트는 각 인터프리터로 실행하세요.
새 [스크립트](docs/ko/scripts.md)는 Jihoop Script(`.jhps`)로 작성하세요.

## 개발과 검증

아래 예제는 Linux와 [Jihoop Script 0.5.0](https://github.com/jihoop-lang/jihoop-script)을 사용합니다.
`platforms` 그룹은 Apple Silicon에서도 실행할 수 있습니다.
`terminal` 그룹은 고정된 버전의 tui에 포함된 Linux용 가상 터미널 도구를 사용합니다.

```sh
jbuild test --groups
jbuild test platforms terminal/jobs terminal/read-wait
jbuild test --show terminal/editing
jbuild test terminal/editing
jbuild test terminal
jbuild test
jbuild run -- examples/greet.jhps Ada "Grace Hopper"
jbuild run bench -- --runs 61
```

`jbuild test --list`로 [테스트 계획](build.jbuild)에 등록한 항목을 모두 볼 수 있습니다.
테스트는 개발용 `out/jsh`와 최적화한 `out/jsh-optimized`를 각각 별도 홈 디렉터리와 제어 터미널에서 실행합니다.
[벤치마크](docs/ko/benchmarks.md)는 대화형 명령의 첫 출력까지 걸리는 시간 등 작은 작업을 비교합니다.

[한국어 문서](docs/ko/README.md), [영어 문서](docs/README.md), [웹사이트](site/README.md)와
[Pages 배포 설정](.github/workflows/pages.yml)을 이 저장소에서 함께 관리합니다.
로컬 미리보기는 이미 게시된 다운로드 파일에 연결합니다. Pages 워크플로는 Linux에서
세 가지 다운로드 파일을 만들고 각각의 형식과 체크섬을 확인합니다. Apple Silicon용
파일은 Mach-O 구조를 검사하고, 호스트용 Linux 파일로 셸 명령을 실행합니다.

[Apache-2.0](LICENSE)으로 배포합니다. 오프라인 빌드에 필요한 [TUI 모듈 두 개](vendor/tui/README.md)를 포함합니다.
글꼴 라이선스는 사이트의 글꼴 파일과 함께 있습니다.
