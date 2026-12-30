# claude-korean-writing

Claude Code가 한국어 보고서와 답변을 쓸 때 **지어낸 표현, 비유, 번역체를 쓰지 않게** 하는 플러그인입니다.

금지할 낱말을 하나씩 추가하는 방식으로는 어색한 표현을 모두 막을 수 없습니다. 그래서 이 플러그인은 글을 쓰기 전에 원칙을 먼저 적용합니다.

| Claude가 자주 쓰는 문장 | 이 플러그인이 요구하는 문장 |
|---|---|
| 접수 프로그램과 기록 장부를 만듭니다. | 게이트웨이(요청을 받아 알맞은 서버로 전달하는 서버)와 감사 로그(누가 언제 무엇을 했는지 남긴 기록)를 만듭니다. |
| 두 처방은 서로 반대로 당깁니다. | 두 방안은 함께 적용하기 어렵습니다. |
| 새벽 작업이 조용히 실패합니다. | 새벽 작업은 실패해도 담당자에게 알림이 가지 않습니다. |
| 결정 1·3·4가 필요합니다. | 환불 기한, 배송비 부담, 자동 답장 문구를 먼저 정해야 합니다(결정 1, 3, 4). |
| 회원 탈퇴는 40건입니다. | 회원 탈퇴는 40건으로, 지난달 50건보다 20% 줄어 개선됐습니다. |
| 두 모델은 2.7% 차이가 납니다. | 두 모델의 정확도는 92.1%와 89.4%로 2.7%p 차이가 나, 하루 문의 1,000건 가운데 오답이 27건 늘어납니다. |

## 핵심 원칙

1. 이미 쓰이는 이름만 씁니다. 새 이름을 짓지 않습니다.
2. 쉽게 쓰려고 용어를 바꾸지 않습니다. 용어는 그대로 쓰고 설명을 더합니다.
3. 영어 문장을 옮기지 않고, 사실을 정리한 뒤 한국어로 새로 씁니다.
4. 업무 문서에서 흔히 쓰는 낱말과 정확한 동사를 고릅니다.
5. 무엇의 무엇이 어떻게 되는지, 무엇과 비교한 것인지 씁니다.
6. 숫자와 상황은 의미까지 한 문장으로 쓰고 끝냅니다. 값만 묻는 질문에는 값만 답합니다.
7. 번호나 기호로 줄이지 않고 문장으로 씁니다.
8. 메일, 요청서, 보고서는 첫 문단에 보내는 이유와 결론을 함께 씁니다.

전체 내용은 [SKILL.md](skills/korean-writing/SKILL.md)에 있습니다.

## 설치 전에 필요한 것

| 프로그램 | 확인 명령 | 필요한 이유 |
|---|---|---|
| Claude Code | `claude --version` | 플러그인을 실행합니다. |
| Git | `git --version` | GitHub에서 플러그인을 내려받습니다. Windows에서는 [Git for Windows](https://git-scm.com/download/win)를 설치합니다. |
| Python 3.7 이상 | `python --version` 또는 `python3 --version` | 자동 적용과 자동 검사를 실행합니다. 추가로 설치할 Python 패키지는 없습니다. |

## 설치

### 방법 1. 플러그인으로 설치 (권장)

터미널에서 두 명령을 차례로 실행합니다. Windows, macOS, Linux에서 같습니다.

```bash
claude plugin marketplace add hanbroz/claude-korean-writing
claude plugin install korean-writing@claude-korean-writing
```

Claude Code 대화창에서 설치하려면 다음 두 명령을 차례로 입력합니다.

```
/plugin marketplace add hanbroz/claude-korean-writing
/plugin install korean-writing@claude-korean-writing
```

설치한 뒤 Claude Code를 새로 시작합니다. 설치한 PC의 모든 프로젝트에 적용됩니다.

### 방법 2. 스킬만 복사

자동 적용과 자동 검사 없이, 글을 쓸 때 참고하는 스킬만 필요하면 이 방법을 사용합니다. **방법 1과 함께 사용하지 않습니다.** 같은 스킬이 두 번 등록됩니다.

macOS, Linux, Git Bash:

```bash
git clone https://github.com/hanbroz/claude-korean-writing
mkdir -p ~/.claude/skills
cp -r claude-korean-writing/skills/korean-writing ~/.claude/skills/
```

Windows PowerShell:

```powershell
git clone https://github.com/hanbroz/claude-korean-writing
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse claude-korean-writing\skills\korean-writing "$HOME\.claude\skills\"
```

## 설치 확인

```bash
claude plugin list
```

목록에 `korean-writing@claude-korean-writing`이 있고 상태가 `enabled`이면 설치가 끝난 것입니다.

Claude Code를 새로 시작한 뒤 다음과 같이 물어볼 수도 있습니다.

> 지금 적용 중인 한국어 글쓰기 핵심 원칙을 알려 줘.

여덟 가지 원칙을 답하면 자동 적용이 동작하는 것입니다.

## 사용 방법

### 따로 명령하지 않아도 적용되는 것

| 시점 | 하는 일 |
|---|---|
| Claude Code를 시작할 때 | 핵심 원칙 여덟 가지를 Claude에게 전달합니다. 모든 한국어 답변에 적용됩니다. |
| Claude가 HTML 파일을 저장할 때 | 새로 쓴 내용에서 어색한 표현을 찾고, 있으면 Claude에게 고치게 합니다. |
| Claude가 답변을 마칠 때 | 답변과 그 답변에서 수정한 HTML 파일을 검사하고, 있으면 고치게 합니다. |

### 보고서를 쓸 때

평소처럼 요청합니다. Claude가 스킬을 읽고 이유와 용어 정리, 초안, 검토, 검사 순서로 진행합니다. 보내는 이유를 함께 알려 주면 첫 문단에 씁니다. 자료에서 이유를 찾지 못하면 초안에 «[보내는 이유를 적어 주십시오]»라고 표시합니다. 읽는 사람이 누구인지 함께 알려 주면 용어와 설명의 수준을 그 사람에게 맞춥니다.

> 이 회의록으로 팀장님께 드릴 보고서를 써 줘.

Claude가 스킬을 사용하지 않으면 직접 지정합니다.

```
/korean-writing:korean-writing 이 회의록으로 팀장님께 드릴 보고서를 써 줘.
```

방법 2로 설치했으면 `/korean-writing`을 입력합니다.

### 이미 쓴 문서를 고칠 때

> korean-writing 스킬로 report.html의 어색한 문장을 찾아 고쳐 줘. 고친 문장은 전과 후를 표로 보여 줘.

### 어색한 표현을 발견했을 때

그 문장을 그대로 알려 줍니다.

> «두 처방은 서로 반대로 당깁니다»는 무슨 뜻인지 모르겠어. 고쳐 줘.

Claude는 그 문장이 어긴 원칙을 찾고, 문서에서 같은 원칙을 어긴 표현을 모두 고칩니다. 지적한 내용은 `~/.claude/korean-writing/corrections.md`에 기록하고 다음 문서를 쓸 때 다시 읽습니다. 이 파일은 그 PC에만 저장되며, 플러그인을 업데이트해도 지워지지 않습니다. 다른 PC에서도 쓰려면 파일을 복사합니다.

### 검사 프로그램만 실행할 때

저장소를 내려받은 폴더에서 실행합니다. HTML, Markdown, 텍스트 파일을 검사할 수 있습니다. macOS에서는 `python` 대신 `python3`를 입력합니다.

```bash
python skills/korean-writing/scripts/plain_korean_check.py --file report.html
```

어색한 표현이 있으면 줄 번호와 고치는 방법이 나옵니다.

```
12줄 「되어진」(이중 피동) → «~된 · ~됩니다»
```

## 업데이트

```bash
claude plugin marketplace update claude-korean-writing
claude plugin update korean-writing@claude-korean-writing
```

업데이트한 뒤 Claude Code를 새로 시작합니다.

## 잠시 끄기와 삭제

```bash
# 잠시 끄기
claude plugin disable korean-writing@claude-korean-writing

# 다시 켜기
claude plugin enable korean-writing@claude-korean-writing

# 삭제
claude plugin uninstall korean-writing@claude-korean-writing
claude plugin marketplace remove claude-korean-writing
```

`~/.claude/korean-writing/corrections.md`는 삭제되지 않습니다. 필요 없으면 직접 지웁니다.

## 문제 해결

| 증상 | 해결 방법 |
|---|---|
| 설치했는데 적용되지 않습니다. | Claude Code를 새로 시작합니다. `claude plugin list`에서 상태가 `enabled`인지 확인합니다. |
| 훅 오류가 나옵니다. | `python --version`이나 `python3 --version`이 실행되는지 확인합니다. Windows에서는 Git for Windows가 설치돼 있어야 합니다. |
| 올바른 표현인데 고치라고 나옵니다. | 인용한 말이면 «»로 묶습니다. «» 안과 코드 안은 검사하지 않습니다. 계속 잘못 찾으면 `plain_korean_check.py`의 `RULES`에서 그 줄을 지웁니다. |

## 한계

- 자동 검사는 자주 나오는 표현만 찾습니다. 처음 보는 어색한 표현은 Claude가 원칙에 따라 스스로 검토해야 하므로 일부 남을 수 있습니다.
- 자동 검사는 Claude의 답변과 HTML 파일에만 실행됩니다. Markdown과 Word 문서는 검사 명령을 직접 실행하거나 Claude에게 검사를 요청합니다. Word 문서는 텍스트로 바꾼 뒤 검사합니다.

## 파일 구성

```
.claude-plugin/plugin.json                              플러그인 정보
.claude-plugin/marketplace.json                         설치 목록 정보
hooks/hooks.json                                        자동으로 실행할 시점
skills/korean-writing/SKILL.md                          원칙과 작성 순서
skills/korean-writing/references/patterns.md            유형별 고치기 전과 후 예문
skills/korean-writing/scripts/plain_korean_check.py     검사 프로그램
```

규칙을 수정한 뒤에는 검사 프로그램이 제대로 동작하는지 확인합니다.

```bash
python skills/korean-writing/scripts/plain_korean_check.py --self-check
```

## 라이선스

[MIT 라이선스](LICENSE)를 적용합니다. 저작권 표시와 라이선스 문구를 남기면 누구나 사용, 수정, 재배포할 수 있습니다.
