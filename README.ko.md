# jsh · Jihoop Shell

[Jihoop 프로젝트](https://jihoop-lang.github.io/ko/) · [기여 안내](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.ko.md)

[홈페이지](https://jihoop-lang.github.io/jsh/?lang=ko) ·
[한국어 문서](https://jihoop-lang.github.io/jsh/docs/ko/) ·
[English](README.md) ·
[Linux와 macOS 다운로드](https://jihoop-lang.github.io/jsh/?lang=ko#install)

jsh 0.6.0은 [jihoop](https://github.com/jihoop-lang/jihoop)으로 만든 Linux와 macOS용 실험적 네이티브 셸입니다.
Enter를 누르기 전에 명령을 살펴보고, 파이프라인에서 실패한 단계를 찾고, 지금 있는 디렉터리에서 썼던 명령을 검색할 수 있습니다.
입력 편집, 명령 해석과 프로세스 실행을 jsh가 직접 처리합니다.

대화형 셸은 단독으로 실행할 수 있습니다. 스크립트와 시작 설정은
Jihoop 코드로 작성합니다. `.jhp` 파일을 실행하거나 검사하려면 Jihoop 0.26.0 이상을
`PATH`에 추가하거나 `JIHOOP`에 실행 파일의 절대 경로를 지정하세요.
효과를 검사하는 `.jihoop` 스크립트와 설정에는 Jihoop 0.30.0 이상을 사용하세요.

`/bin/jsh`가 있는 Jihoox 이미지에서 `jihoox>` 프롬프트에 `jihoox.jsh_ko()`를
입력하세요. [콘솔이나 Jterm에서 Jsh를 열고](docs/ko/jihoox.md) 두 종류의
Jihoop 프로그램을 모두 검사하고 실행할 수 있습니다.

## Jihoop으로 설치하기

jsh를 설치하거나 빌드하려면 Git과 [Jihoop 0.30.0 이상](https://jihoop-lang.github.io/jihoop/#install)을
`PATH`에 추가하세요. 다음 명령은 로그인 셸을 유지하면서 새 세션을 엽니다.

```sh
jihoop install jsh
export PATH="$HOME/.local/bin:$PATH"
jsh
```

저장소 주소를 직접 지정하려면 첫 줄에
`jihoop install https://github.com/jihoop-lang/jsh.git`을 사용하세요.

`jihoop lea` 뒤에서 **Tab**을 누르세요. `jihoop learn --ko --list`로 연습
문제를 고르거나 `jihoop eval '6 * 7'`로 계산할 수 있습니다. Jsh는 컴파일러를
실행하지 않고도 [옵션과 설명서 항목](docs/ko/editor.md#프로그램-인자-완성)을
완성합니다. `jihoop test --gr`로 `--groups`를, `jihoop tool ru`로 `run`을 완성해 보세요.

## 프로젝트 셸로 사용하기

신뢰하는 저장소를 복제한 뒤 루트에서 설정 도우미와 예제를 설정 디렉터리에
복사하세요. 기존 파일은 보존합니다.

```sh
config="${XDG_CONFIG_HOME:-$HOME/.config}/jsh"
mkdir -p "$config"
cp -n examples/jsh.jhp examples/config.jhp examples/jp.jhp "$config/"
jsh
```

`jp ` 뒤에서 Tab을 누르면 `~/jihoop-project` 안의 프로젝트를 고를 수 있습니다.
`jp jsh`는 `~/jihoop-project/jsh`로 이동합니다. 다른 상위 디렉터리를 쓰려면
`JIHOOP_PROJECTS`를 설정하세요. Alt-G는 `git status -sb`를, Alt-T는
`jihoop test`를 입력합니다. Enter로 실행하세요.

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

Linux x86-64와 AArch64, Apple Silicon macOS에서 [단독 실행 파일](https://jihoop-lang.github.io/jsh/?lang=ko#install)을
받을 수 있습니다. 직접 빌드하려면 고정된 TUI 의존성을 한 번 받은 다음 오프라인에서 빌드하세요.

```sh
git clone https://github.com/jihoop-lang/jsh.git
cd jsh
jihoop fetch
jihoop build --offline
./out/jsh --version
./out/jsh --private --no-config
```

- 명령을 입력하면서 **Ctrl-G**를 누르면 인자, 패턴에 맞는 파일과 출력 경로가 보입니다.
- **Ctrl-W**로 단어를 연달아 잘라낸 뒤 **Ctrl-Y**로 한꺼번에 붙이세요. **Alt-Y**로 이전에 잘라낸 내용도 고를 수 있습니다.
- **Tab**으로 이름을 완성하고 줄 끝에서 **오른쪽 화살표**로 제안을 받아들입니다.
- [연결된 Git 워크트리](docs/ko/editor.md#git-워크트리)에서도 `git switch ` 뒤에 **Tab**을 누르면 로컬 브랜치를 완성합니다.
- **Ctrl-R**로 기록을 검색합니다. **Ctrl-S**는 실패한 명령, **Alt-H**는 현재 디렉터리로 범위를 좁힙니다.
- `jobs`, `fg`, `bg`, `wait`로 작업을 관리합니다. `help`로 더 많은 키를 볼 수 있습니다.
- `exit`으로 원래 셸로 돌아갑니다.

위 세션은 기록을 메모리에만 보관하고 시작 파일을 건너뜁니다.
평소에 사용할 설정은 [설치 안내](docs/ko/install.md)와 [설정 예제](examples/config.jhp)를 참고하세요.
기존 POSIX, bash, zsh, fish 스크립트는 각 인터프리터로 실행하세요.
새 [스크립트](docs/ko/scripts.md)는 Jihoop(`.jhp` 또는 `.jihoop`)으로 작성하세요.

## 개발과 검증

[테스트 그룹](tests/main.jhp)은 각 명령과 터미널 검사를 개발용·최적화
바이너리로 각각 실행합니다. 홈 디렉터리와 환경 변수를 분리합니다.
`platforms`는 Linux와 Apple Silicon에서 실행할 수 있습니다. `terminal`과
[벤치마크](docs/ko/benchmarks.md)는 Linux 가상 터미널을 사용합니다.

```sh
jihoop test --groups
jihoop test --offline platforms terminal/jobs terminal/read_wait
jihoop test --show terminal/editing
jihoop test --offline terminal/editing
jihoop test --offline terminal
jihoop ci --offline
jihoop run --offline -- examples/greet.jhp Ada "Grace Hopper"
jihoop build bench --offline -- --runs 61
```

`out/jsh -n examples/records.jihoop`으로 [행 집계 예제](examples/records.jihoop)를
검사한 뒤 `out/jsh examples/records.jihoop README.md`로 실행하세요.
`jihoop test --offline checked`는 인자 전달, 파일 읽기와 설정 적용을 검사합니다.

`jihoop test --list`에서 [선택 검사](tests/optional.jhp)를 포함한 전체 목록을
확인하세요. `jihoop ci pages`는 [영어·한국어 문서](site/README.md)를 빌드하고
예제와 링크를 검증합니다. [Pages 작업](.github/workflows/pages.yml)은 Apple Silicon
진입점을 포함해 다운로드 파일 세 개를 모두 검사하고 Linux 호스트용 파일을 실행합니다.

[Apache-2.0](LICENSE)으로 배포합니다. 글꼴 라이선스는 사이트의 글꼴 파일과 함께 있습니다.
