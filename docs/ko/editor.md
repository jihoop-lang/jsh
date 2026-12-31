# 편집기와 단축키

터미널에서 `jsh`를 열고 `help`를 입력하면 주요 키를 볼 수 있습니다.
프롬프트에는 작업 디렉터리와 확인 가능한 Git 브랜치가 표시됩니다.
경로가 길면 현재 폴더부터 화면에 들어가는 만큼 상위 폴더를 함께 보여 줍니다.
명령이 실패하면 종료 코드가 붙습니다. `[1|0]`처럼 보인다면 파이프라인 앞 단계가 실패한 것입니다.

## 실행 전에 편집하기

`echo hello | tr a-z A-Z > greeting.txt`를 입력하고 **Ctrl-G**를 누르세요.
`>`를 `>>`로 바꾸면 파일 동작이 `append`로 바뀝니다. **Esc**로 미리보기를 닫고 **Ctrl-C**로 입력을 취소하세요. Enter를 누르면 실제로 실행됩니다.

## 자동 완성과 명령 제안

- 빈 줄에서 **Alt-C**를 누르면 최근 방문한 디렉터리를 고를 수 있습니다. `z 검색어` 뒤에서 Tab으로 범위를 좁히고 Enter로 이동하세요.
- **Alt-U**로 `../`를 입력합니다. 빈 줄에서는 `cd ../`가 됩니다. `mkcd DIR`은 디렉터리를 만들고 이동합니다. `jihoop tool`의 `run`, `doctor`, `info`, `path`, `update`, `remove` 뒤에서는 설치한 도구 이름을 완성합니다.
- **Tab**은 명령 위치에 맞춰 명령 이름, 경로, 환경 변수와 `git`과 `jihoop`의 일부 하위 명령을 완성합니다. `git che`나 `echo $HO` 뒤에서 Tab을 눌러 보세요.
- 후보가 여러 개라면 글자나 이스케이프를 중간에서 자르지 않고 공통 부분까지 완성합니다. 예를 들어 파일이 `job-👩‍⚕️`와 `job-👩‍💻`라면 `cat jo` 뒤에서 **Tab**을 눌렀을 때 `cat job-`까지만 채웁니다. **Tab**과 **Shift-Tab** 또는 화살표 키로 후보를 고르세요. **Esc**를 누르면 이전 입력으로 돌아갑니다.
- 입력줄 중간에서도 이름을 완성할 수 있습니다. 후보가 `report.txt` 하나라면 `cat "rep.txt"`에서 `rep` 바로 뒤로 커서를 옮기고 **Tab**을 누르세요. 이미 입력한 `.txt`가 한 번만 남고 뒤의 인자는 그대로 유지됩니다.
- 파일 이름의 공백은 자동으로 이스케이프합니다. `cd` 뒤에서는 디렉터리를 제안합니다. 오타가 난 명령을 실행하면 비슷한 이름을 알려주기도 합니다. 수정할지는 직접 결정합니다.
- 흐리게 보이는 뒷부분은 성공했던 [명령 기록](history.md)에서 가져옵니다. 줄 끝에서 **오른쪽 화살표**나 **Ctrl-F**를 누르면 전부 채워집니다. **Alt-F**는 한 단어만 채웁니다.

## Git 워크트리

프롬프트에는 각 워크트리의 브랜치가 표시됩니다. 브랜치에서 분리된 상태라면
커밋 ID 앞 여덟 글자가 보입니다. `JSH_GIT_STATUS=0`을 설정하면 이 표시를
유지하면서 백그라운드 상태 조회를 건너뜁니다.

`git switch ` 뒤에서 **Tab**을 누르면 로컬 브랜치를 고를 수 있습니다.
연결된 워크트리는 기본 작업 디렉터리와 브랜치 목록을 공유합니다. 자동 완성은
개별 참조 파일과 `packed-refs`의 처음 1 MiB를 직접 읽습니다.
`git switch -c new `나 `git worktree add ../review ` 뒤에서도 시작점으로
쓸 브랜치를 완성할 수 있습니다.

`git -C project -C src checkout ma`에서는 `project/src`부터 저장소를 찾습니다.
상대 경로로 지정하는 파일도 여기서 찾습니다. 파일 경로만 완성하려면
`git checkout -- `를 입력하세요. `>log` 같은 셸 리다이렉션에는 기존 셸의
작업 디렉터리를 사용합니다.

## 프로그램 인자 완성

`git commit `처럼 공백까지 입력하면 입력줄 아래에 후보가 최대 6개 표시됩니다. **Tab**으로 후보가 하나면 바로 채우고, 여러 개면 목록을 엽니다. 다음 예시에서 마지막 글자 뒤에 Tab을 눌러 보세요.

| 입력 | 완성 결과 |
| --- | --- |
| `tar --extr` | `--extract` |
| `codex exec --js` | `--json` |
| `codex resume --las` | `--last` |
| `git commit --ame` | `--amend` |
| `jihoop help ru` | `run` |
| `jihoop help --ko cub` | `cubical` |
| `jihoop lea` | `learn` |
| `jihoop test --gr` | `--groups` |
| `jihoop test --rep` | `--report-json` |
| `jihoop test --fai` | `--failed-from` |
| `jihoop deps --ca` | `--cache` |
| `jihoop fetch --lock` | `--locked` |
| `jihoop ci --lis` | `--list` |
| `jihoop tool ru` | `run` |
| `jihoop tool sea` | `search` |
| `jihoop tool update --al` | `--all` |
| `jihoop tool outdated --of` | `--offline` |
| `jihoop add demo pa` | `path` |
| `jihoop add demo git example.git br` | `branch` |
| `jihoop ch` | `check` |
| `jihoop check --sta` | `--static-safety` |
| `jihoop run --ver` | `--verified` |
| `jihoop check --deny-trust nlin` | `nlinarith` |
| `jihoop learn --ko ch` | `challenge` |
| `jihoop learn 1 --sou` | `--source` |
| `jihoop doc --ko cub` | `cubical` |
| `jihoop doc --ko scr` | `script` |
| `jihoop eval --ty` | `--type` |
| `jihoop run --ru` | `--runtime-errors` |
| `jihoop build -c -fP` | `-fPIC` |
| `jihoop fmt --wr` | `--write` |
| `jihoop fmt --di` | `--diff` |
| `jihoop build --target aa` | `aarch64` |
| `jihoop build --target ma` | `macos` |
| `jihoop build --target wi` | `windows` |
| `jihoop build --target ji` | `jihoox` |
| `jihoop init --ch` | `--checked` |
| `jihoop build --ce` | `--certified` |
| `ls --color=al` | `--color=always` |
| `curl -X PO` | `POST` |

`jihoop -C project run src/ma`에서 Tab을 누르면 `project/src` 안에서 파일을 찾아 `src/main.jhp`처럼 입력합니다. `>log` 같은 리다이렉션은 셸의 현재 디렉터리를 기준으로 완성합니다. `alias jc='jihoop -C project'`처럼 별칭을 써도 마찬가지입니다. `jihoop add demo path `, `jihoop update demo --local `, `jihoop fetch --local demo ` 뒤에서는 디렉터리만 제안합니다.

Jihoop 0.26.0은 기본적으로 컴파일 시점에 인덱스 범위와 정수 나눗셈을 검사합니다.
WebAssembly에서 `--static-safety`를 지정하면 스택 사용량의 상한도 증명해야 합니다.
`jihoop build -g`와 `jihoop cc -g`는 리눅스 실행 파일과 WASI 모듈에 함수
이름과 소스 줄 정보를 추가합니다. `jihoop build -g --target wa` 뒤에서
**Tab**을 누르면 `wasm32`로 완성됩니다. `jihoop build --help`나
`jihoop cc --help`로 설치된 컴파일러의 옵션을 확인하세요.
`test --report-json` 뒤에서는 새 파일 이름을
입력할 수 있도록 디렉터리만 제안합니다. `test --failed-from` 뒤에서는
기존 결과 파일 이름을 완성합니다. `--` 뒤에서는 일반 파일도 다시 완성합니다.

로컬 프로젝트 안의 프로그램을 고를 때는 `jihoop install ./project --entry src/ma` 뒤에서 Tab을 눌러 보세요. `./project`를 기준으로 디렉터리와 `.jhp`, `.jihoop` 파일을 제안합니다. `jihoop stage --entry`에서는 현재 프로젝트를 기준으로 찾습니다. Git URL이나 `@별칭`으로 설치할 때는 진입 파일 경로를 직접 입력하세요.

`jihoop tool --prefix ~/tools run ` 뒤에서 Tab을 누르면 `~/tools`에 설치한 도구 이름을 완성합니다. `--prefix`를 생략하면 `JIHOOP_PREFIX`나 `$HOME/.local`을 사용합니다. 명령 앞에 `JIHOOP_PREFIX`를 지정할 수도 있습니다. `--prefix` 뒤에 상대 경로를 입력하면 Tab으로 절대 경로를 완성합니다. 명령 치환을 실행해야 경로를 알 수 있는 경우에는 조회를 건너뜁니다.

`ls `나 `ls -la ` 뒤에서 **Tab**을 누르면 경로를 고릅니다. 옵션은 `ls -`나 `ls --`처럼 하이픈부터 입력하세요. `ls --col` 뒤에서 **Tab**을 누르면 `--color=`까지 채우고 값을 제안합니다.

`tar `에서는 압축 해제(`-xf`), 생성(`-czf`), 목록 확인(`-tf`)을 위한 묶음 옵션을 제안합니다. `tar -xf ` 뒤에서는 파일을, `tar -C `와 `codex --cd ` 뒤에서는 디렉터리를 고를 수 있습니다. `codex `에서는 하위 명령을 먼저 보여 줍니다.

jsh는 내장 목록과 [설정 파일](scripts.md)의 `jsh.complete`를 사용합니다. 등록한 `-`로 시작하는 옵션은 두 번째 이후 인자에서도 제안합니다. 최근 기록 256개 중 앞부분이 같은 성공한 명령에서도 `--`로 시작하는 옵션 이름을 찾습니다. `--name=value`에서는 이름만 가져옵니다.

자동 완성은 프로그램을 실행하지 않습니다. 목록에 없는 프로그램에서 `-`를 입력하면 일반적인 `--help`, `--version`을 제안할 수 있습니다. 실제 지원 여부는 프로그램에 따라 다릅니다. `--` 뒤에 공백을 넣으면 파일과 디렉터리만 완성합니다.

## 긴 목록과 기록 검색

자동 완성 후보가 한 화면을 넘으면 **Page Down**과 **Page Up**으로 이동하세요. 목록 위의 `7/9`는 후보 9개 중 일곱 번째를 선택했다는 뜻입니다.

**Ctrl-R**로 기록을 검색할 때도 같은 키로 페이지를 넘길 수 있습니다. **Tab**과 **Shift-Tab**으로 한 항목씩 이동하고 **Ctrl-W**로 검색어의 마지막 단어를 지우세요. **Enter**는 선택한 명령을 편집할 수 있게 입력줄에 넣습니다. **Esc**는 검색 전 입력으로 돌아갑니다. 좁은 창에서 `@`는 현재 디렉터리 필터, `!`는 실패 필터를 나타냅니다.

## 단축키 표

| 키 | 동작 |
| --- | --- |
| Ctrl-G 또는 Alt-P | [실행 계획](pipelines.md) 미리보기 열기와 닫기 |
| Page Up, Page Down | 자동 완성, 기록 검색, 실행 계획에서 페이지 이동 |
| 위, 아래 또는 Ctrl-P, Ctrl-N | 입력한 내용으로 시작하는 명령 찾기 |
| Ctrl-R | 기록 검색 열기 |
| Ctrl-S, Alt-H | 검색 중 실패한 명령 또는 현재 디렉터리 필터 전환 |
| Home, End 또는 Ctrl-A, Ctrl-E | 맨 앞이나 맨 뒤로 이동 |
| 왼쪽, 오른쪽 또는 Ctrl-B, Ctrl-F | 화면에 보이는 한 글자만큼 이동 |
| Alt-B, Alt-F 또는 Ctrl-왼쪽, Ctrl-오른쪽 | 셸 단어 단위로 이동 |
| Ctrl-W 또는 Alt-Backspace | 커서에서 단어의 시작까지 잘라내기 |
| Alt-D | 커서에서 단어의 끝까지 잘라내기 |
| Ctrl-U, Ctrl-K | 커서에서 맨 앞이나 맨 뒤까지 잘라내기 |
| Ctrl-Y | 마지막으로 잘라낸 내용 붙여넣기 |
| Alt-Y | Ctrl-Y 직후에 방금 붙인 내용을 이전에 잘라낸 내용으로 바꾸기 |
| Ctrl-_ | 마지막 편집 전후로 전환 |
| Ctrl-L | 화면을 지우고 다시 그리기 |
| Ctrl-C | 입력 취소 또는 포그라운드 작업 중단 |
| Ctrl-D | 커서 위치의 글자 삭제, 빈 입력에서는 종료 |
| Ctrl-Z | 포그라운드 프로그램 일시 정지 |

`echo one 'two words' 셋`을 입력한 뒤 **Ctrl-W**를 두 번 누르세요.
**Ctrl-Y**를 누르면 두 인자가 원래 순서대로 돌아옵니다. 잘라내는 방향을
바꿔도 연달아 잘라낸 부분은 하나로 묶입니다.

현재 프롬프트에서 잘라낸 내용은 최대 여덟 개까지 기억합니다. **Ctrl-Y**를
누른 직후에 **Alt-Y**를 반복해서 누르면 이전에 잘라낸 내용을 차례로
붙여넣습니다. **Ctrl-_**로 붙여넣기 전체를 한 번에 취소할 수 있습니다.
커서를 움직이거나 글자를 입력하면 선택이 끝납니다. 명령을 실행하거나
입력을 취소하면 잘라낸 내용도 지워집니다. **Alt-Y**에 직접 지정한
단축키가 있으면 그 설정을 우선합니다.

Tab으로 `report\ one.txt`를 완성한 뒤 **Ctrl-W**를 누르면 파일 이름 전체가 잘립니다.
단어 단위로 편집하거나 **Alt-F**로 제안을 받아들일 때는 따옴표로 묶은 문자열,
역슬래시로 공백을 이스케이프한 이름, `$(echo two words)` 같은 명령 치환을 한 단어로
취급합니다. 커서를 옮길 때 명령 치환을 실행하지 않습니다. `echo hi|cat`에서
**Ctrl-W**를 누르면 `cat`만 잘리고 파이프는 남습니다. 기록 검색에서는 따옴표 안의
공백도 검색어를 나누는 기준이 됩니다.

## 여러 줄 입력과 터미널

긴 명령을 입력하다가 터미널 폭을 줄여도 커서는 화면에 남습니다.
`‹`와 `›`는 화면 밖에 글자가 더 있다는 뜻입니다. **Ctrl-A**나 **Ctrl-E**로
맨 앞이나 맨 뒤를 확인할 수 있습니다. jterm처럼 저장한 커서 위치도
창 크기에 맞춰 조정하는 터미널에서는 입력을 지우면 이전 줄로 밀려난
글자도 함께 지워집니다.

따옴표나 블록이 닫히지 않았거나 파이프라인이 끝나지 않았다면 Enter로 다음 줄을 이어 씁니다. 브래킷 붙여넣기를 지원하는 터미널에서는 여러 줄을 한 번의 편집으로 넣고 줄바꿈을 화면에 표시합니다. Enter 한 번에 여러 명령이 실행될 수 있으니 내용을 먼저 확인하세요.

편집기는 한글처럼 폭이 넓은 글자, 결합 문자와 일반적인 이모지 조합을 처리합니다. 예를 들어 `👩‍⚕️` 뒤에서 **Backspace**를 한 번 누르면 이모지 전체가 지워집니다. 편집 중 두 글자가 하나로 합쳐지면 커서는 합쳐진 글자 뒤로 이동합니다. `🇰-🇷`에서 하이픈을 지우고 `!`를 입력하면 `🇰🇷!`가 됩니다.

터미널마다 표시 폭이 다를 수 있습니다. `NO_COLOR=1`로 색을 끄고 `TERM=dumb`로 단순한 한 줄 입력 모드를 사용할 수 있습니다. 터미널에서도 스크립트 입력으로 받으려면 `jsh -`를 실행하세요.
