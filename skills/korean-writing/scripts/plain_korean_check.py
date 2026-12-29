"""어색한 한국어 표현 검사. korean-writing 스킬의 항목 가운데 기계로 찾을 수 있는 것만 확인한다.

SessionStart    SKILL.md 의 「핵심 원칙」 절을 대화에 넣는다. 글을 쓰기 전부터 원칙이 적용된다.
Stop            그 차례에 Claude 가 쓴 답변에서 찾는다. 그 차례에 바뀐 HTML 문서도 전체를 검사한다.
                있으면 고쳐 쓰게 한다.
PostToolUse     Write·Edit 로 쓴 .html 의 새 글에서 찾는다. 있으면 고치라고 알린다.
--file 경로     문서 전체를 줄번호와 함께 검사한다.
--self-check    검사가 제대로 동작하는지 확인한다.

«…» 안의 인용, 코드, <script>·<style>·<pre>·<code> 안은 보지 않는다.
<!-- HISTORY-START --> 와 <!-- HISTORY-END --> 사이의 이력 표는 맨 위 줄만 본다. 지난 기록은 고칠 수 없기 때문이다.
RULES 는 자주 나오는 예시다. 여기에 없는 표현도 SKILL.md 의 원칙으로 판단한다. 넓히면 바른 말까지 잡히므로 좁게 둔다.
"""
import json
import os
import re
import sys
from datetime import datetime

NOT_HANGUL = r"(?![가-힣])"
SOFTWARE = r"(?:검사|작업|프로그램|스케줄러|배치|수집기?|테스트|서버|코드|스크립트|훅)[가이은는]? (?:[가-힣]+ )?"
RULES = [
    (r"(?<!연락이 )(?<!손이 )(?<!발이 )닿(?:나|는|았|습|지|을|아|으|게|기)", "닿다", "적용되다 · 전달되다 · 도착하다"),
    (r"돕니다|" + SOFTWARE + r"(?:돈다" + NOT_HANGUL + r"|돌지 않)", "돌다(실행)", "실행되다 («돕니다»는 «돕다»로 읽힘)"),
    (r"(?:지를?|효과를|증분을|여부를) (?:잽니다|잰다" + NOT_HANGUL + ")", "재다(확인)", "확인하다 · 측정하다"),
    (r"박습니다|박는다|박아 (?:둔|넣|두)|박혀 있|박기" + NOT_HANGUL, "박다", "적다 · 넣다"),
    (r"(?<![가-힣])꼴(?:은|을|이|로|과|의|만)" + NOT_HANGUL, "꼴", "형식 · 형태 · 문자열"),
    (r"(?:검사|규칙|기준|조건|권한|정책)[을를은는이가]? (?:더 )?(?:조입니다|조인다" + NOT_HANGUL + r"|조이는)|조이는 쪽", "조이다", "더 엄격하게 하다"),
    (r"(?<![헷엇])(?<!의견이 )(?:갈립니다|갈린다" + NOT_HANGUL + ")", "갈리다", "서로 다르다 · 나뉘다"),
    (r"(?:화면|출력|로그|콘솔)에[^.\n]{0,15} 찍", "찍히다", "출력되다"),
    (r"(?:\d+\s*번|새|옛|이번|지금|다음)\s?판(?:[은이을과도]|" + NOT_HANGUL + r")", "판", "버전"),
    (r"(?:절차|단계|검사|흐름|경로|명령)(?:을|를) (?:탄다|탑니다|타서|타고|태워|태웁니다)", "타다(절차)", "거치다 · 실행하다"),
    (r"헛돈다|헛돌", "헛돌다", "효과 없이 되풀이되다"),
    (r"(?<!에 )어긋(?:나|났|날|남|난)", "어긋나다(지표)", "오차 · 차이 («예측 오차가 0.5%p 작았습니다»)"),
    (r"덜 [가-힣]*(?:났|했|됐)|덜 (?:차이|틀|어긋)", "덜 + 동사", "«더 작았다 · 더 적었다»"),
    (r"(?:값|숫자|평균|예측|결과|출력|안|범위|사이)(?:이|가|은|는|에서|까지)[^.\n]{0,8} 흔들(?:립|린다|려|렸|리는)", "흔들리다(값의 범위)", "«1.0~5.4%p 범위에서 달라집니다»"),
    (r"(?:값|숫자|매출|판매|주문|예약|가격|수요)[들은는이가도]{0,2} 함께 움직(?:이|인|여|였)", "함께 움직이다", "«주문이 함께 늘거나 줄어듭니다»"),
    (r"더 (?:틀리|맞히|맞추|크|작|높|낮|많|적|좋|나쁘|빠르|늦|정확하)지(?:는|도)? 않(?:았|습|는다)", "부정으로 돌려 말하기", "긍정문으로 («더 틀리지 않았다» → «같거나 더 작았다»)"),
    (r"기준선[^.\n]{0,8}(?:반대쪽|위쪽|아래쪽|안쪽|바깥)|(?:수익|손익|이익) 기준선|(?:같아지는|나뉘는) 선" + NOT_HANGUL, "기준선", "숫자의 뜻을 문장으로 («주문이 7%보다 많이 늘어야 매출이 늘어납니다»)"),
    (r"(?:답|값|숫자)[이가은는]? [^.\n]{0,30}(?:반대쪽|정반대)", "반대쪽", "두 답을 숫자로 쓰고 무엇이 달라지는지 쓴다 («18%가 맞으면 이익이고, 2%가 맞으면 손해입니다»)"),
    (r"차이[^.\n]{0,20}%[를을]? 가려(?:냅니다|낸다|낼 |내는|냈)", "가려내다(확률)", "«실제로 3% 차이가 있을 때 그것을 확인할 확률은 약 45%입니다»"),
    (r"승부가 (?:나지|나는|날)", "승부가 나다", "«누가 나은지 결론이 나지 않습니다»"),
    (r"(?:값|숫자|매출|주문|가운데)[이가로은는의]? 흩어(?:집니다|짐|지는|진 정도)", "흩어지다(값)", "«날마다 ±10% 달랐습니다»"),
    (r"(?:가격|수요|운|효과|고른)의 몫|두 몫", "몫(원인)", "«가격을 올려서 2%p 낮아졌습니다»"),
    (r"되어(?:진|집니|졌|지는|질)", "이중 피동", "«~된 · ~됩니다»"),
    (r"조용히 (?:실패|틀|죽|멈|낡|깨|사라|무시|넘어|건너|빠지|빠집)", "조용히(silently)", "«오류가 나도 알림이 가지 않습니다»"),
    (r"(?<![가-힣])견(?:줄 |줍니다|줘|주(?:다|어|었|지|면|기|고|려))|[와과를을] 견주는", "견주다", "비교하다"),
    (r"서로 반대(?:로|쪽으로| 방향으로) (?:당기|당깁|당긴)", "반대로 당기다", "«두 방안은 함께 적용하기 어렵습니다»"),
]
COMPILED = [(re.compile(p), name, fix) for p, name, fix in RULES]
SENTENCE = re.compile(r"(?<=[.?!])\s+|\n")
COMPARE = re.compile(r"더 (?:컸|작았|높았|낮았|많았|적었)")
TARGET = re.compile(r"보다|에 비해|대비|[과와] 같거나|[과와] 비교|가운데 |중 |\d[^\n]*[^\d.]\d")
NO_TARGET = ("비교 대상 없음", "무엇보다인지 같은 문장에 적는다 («같은 시간대 칸보다 0.2%p 컸습니다»)")


def strip_quotes_and_code(text, html=False):
    if html:
        text = re.sub(r"<(script|style|pre|code)\b.*?</\1>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", " ", text)
    return re.sub(r"«[^»\n]*»", " ", text)


def find(text, html=False, every=False):
    t = strip_quotes_and_code(text, html)
    hits = []
    for rx, name, fix in COMPILED:
        for m in rx.finditer(t) if every else filter(None, [rx.search(t)]):
            hits.append((m.group(0), name, fix))
    for s in SENTENCE.split(t):
        m = COMPARE.search(s)
        if m and not TARGET.search(s):
            hits.append((m.group(0),) + NO_TARGET)
            if not every:
                break
    return hits


HISTORY = re.compile(r"(<!-- [A-Z-]*HISTORY-START -->.*?</tr>)(.*?)(?=<!-- [A-Z-]*HISTORY-END -->)", re.S)


def scan_file(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    html = path.lower().endswith((".html", ".htm"))
    if html:
        text = re.sub(r"<(script|style|pre|code)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"),
                      text, flags=re.S | re.I)
        text = HISTORY.sub(lambda m: m.group(1) + "\n" * m.group(2).count("\n"), text)
    return ["%d줄 「%s」(%s) → %s" % ((n,) + h)
            for n, line in enumerate(text.split("\n"), 1) for h in find(line, html, every=True)]


def turn(path):
    """그 차례에 Claude 가 쓴 글, 도구에 넘긴 입력, 차례가 시작된 시각."""
    parts, tools, start = [], [], None
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            content = (e.get("message") or {}).get("content")
            if e.get("type") == "user" and not e.get("isMeta"):
                if isinstance(content, str) or any(
                        isinstance(c, dict) and c.get("type") == "text" for c in content or []):
                    parts, tools, start = [], [], e.get("timestamp")
            elif e.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "text":
                        parts.append(c.get("text", ""))
                    elif isinstance(c, dict) and c.get("type") == "tool_use":
                        tools.append(json.dumps(c.get("input"), ensure_ascii=False))
    return "\n".join(parts), "\n".join(tools), start


HTML_PATH = re.compile(r"[^\s\"'<>|;=(),`]+\.html?\b", re.I)


def touched_docs(cwd, tools, start):
    """이 차례의 도구 입력에 경로가 적혀 있고, 차례가 시작된 뒤 바뀐 HTML 문서. 스크립트로 고친 문서를 잡는다."""
    if not (start and ".htm" in tools.lower()):
        return []
    t0 = datetime.fromisoformat(start.replace("Z", "+00:00")).timestamp()
    found = {}
    for raw in HTML_PATH.findall(tools.replace("\\\\", "/")):
        p = os.path.normpath(raw if os.path.isabs(raw) else os.path.join(cwd or "", raw))
        # 글에 적힌 //서버/공유 경로를 열면 Windows 가 그 서버로 로그인 정보를 보낸다. 드라이브 문자나 작업 폴더의 공유로 시작하는 경로만 연다.
        if os.name == "nt":
            drive, own = (os.path.normcase(os.path.splitdrive(os.path.normpath(x or "."))[0]) for x in (p, cwd))
            if not drive or not (re.fullmatch("[a-z]:", drive) or drive == own):
                continue
        if os.path.isfile(p) and os.path.getmtime(p) >= t0:
            found.setdefault(os.path.normcase(p), p)
    return list(found.values())


def report(hits, where):
    lines = ["%s에 어색하거나 비유로 빌려 쓴 말이 있습니다. 읽는 사람이 멈춰서 뜻을 풀어야 합니다." % where]
    lines += ["- 「%s」(%s) → %s" % h for h in hits]
    lines.append("낱말만 바꾸지 말고, 문장이 전하려는 사실을 처음부터 다시 쓰세요. 새 표현을 지어내지 마세요.")
    return lines


def emit(obj):
    sys.stdout.buffer.write(json.dumps(obj, ensure_ascii=False).encode("utf-8"))


def core():
    """SKILL.md 의 「핵심 원칙」 절. 원칙은 그 파일 한 곳에만 적는다."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SKILL.md")
    with open(path, encoding="utf-8") as f:
        return re.search(r"^## 핵심 원칙.*?(?=^## |\Z)", f.read(), re.S | re.M).group(0).strip()


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except ValueError:
        return
    event = data.get("hook_event_name")
    if event == "SessionStart":
        emit({"hookSpecificOutput": {"hookEventName": event, "additionalContext":
              "한국어로 쓰는 모든 답변과 문서에 아래 원칙을 적용한다. "
              "남에게 보낼 문서를 쓰거나 고칠 때는 korean-writing 스킬을 먼저 읽는다.\n\n" + core()}})
    elif event == "Stop":
        if data.get("stop_hook_active") or not data.get("transcript_path"):
            return
        try:
            text, tools, start = turn(data["transcript_path"])
            docs = [(p, scan_file(p)) for p in touched_docs(data.get("cwd"), tools, start)]
        except (OSError, ValueError):
            return
        hits = find(text)
        docs = [(p, found) for p, found in docs if found]
        lines = []
        if hits:
            lines += report(hits, "방금 쓴 답")
            lines.append("그 표현이 든 문장만 평범한 말로 고쳐 짧게 다시 보여 주세요. 기준: 회의에서 동료에게 소리 내어 그대로 말하는 표현인가.")
        for p, found in docs:
            lines.append("이 차례에 고친 문서 %s 에 어색한 표현이 %d곳 있습니다. 문서를 고친 뒤 끝내세요." % (os.path.basename(p), len(found)))
            lines += ["- " + s for s in found[:15]]
        if lines:
            emit({"decision": "block", "reason": "\n".join(lines)})
    elif event == "PostToolUse":
        ti = data.get("tool_input") or {}
        path = ti.get("file_path") or ""
        if not path.lower().endswith((".html", ".htm")):
            return
        hits = find(ti.get("content") or ti.get("new_string") or "", html=True)
        if hits:
            lines = report(hits, "방금 쓴 문서(%s)" % path.replace("\\", "/").rsplit("/", 1)[-1])
            lines.append("문서에서 그 문장을 찾아 평범한 말로 고쳐 쓰세요.")
            emit({"decision": "block", "reason": "\n".join(lines)})


def self_check():
    bad = ["기존 프로젝트에 닿나", "검사가 늘 돕니다.", "원격에 닿았는지 잽니다.", "매 회차 박습니다.",
           "비밀값 꼴을 찾는다", "검사는 조입니다.", "값이 갈립니다.", "화면에 찍지 않는다",
           "지금 판은 v1.5", "절차를 탑니다", "자동 재시도가 헛돌면",
           "세 가지에서 0.2%p 더 어긋났고", "0.5%p 덜 차이가 발생했습니다", "한 가지에서 0.5%p 덜 어긋났습니다",
           "1.0~5.4%p 안에서 흔들립니다.", "같은 날의 주문은 함께 움직이기 때문입니다.",
           "다른 상품보다 더 틀리지 않았습니다.", "속도를 더 맞히지는 않았습니다.", "오차가 2.3%p 더 컸습니다.",
           "두 계산 방법의 답이 손익 기준선(5%)의 반대쪽에 있습니다.", "두 답이 반대쪽에 있습니다.", "매출이 같아지는 선 5%보다 높습니다.",
           "두 계산 방법의 답이 정반대였습니다.", "3% 차이를 약 45% 가려냅니다.", "실제로 5% 차이가 있으면 80%를 가려냅니다.",
           "승부가 나지 않을 수 있습니다.", "0을 가운데로 흩어집니다.", "20건만으로는 운의 몫이 큽니다.",
           "자동으로 생성되어진 파일입니다.", "두 방안은 서로 반대로 당깁니다.",
           "새벽 작업이 조용히 실패합니다.", "설정이 다르면 캐시가 조용히 낡습니다.", "견줄 상품이 없습니다.", "지난주와 견주면 줄었습니다."]
    good = ["여섯 자리 번호", "다음 판단을 기다린다", "창을 껐다 켭니다", "박기영 님", "«닿나»를 고쳤다",
            "`돕니다`", "검사를 실행합니다", "도와 드립니다", "돈다발", "판정 결과",
            "같은 시간대 칸보다 0.2%p 컸습니다.", "주문이 8건 이상인 상품보다 2.3%p 더 컸습니다.",
            "주문이 8건 이상인 상품과 같거나 더 작았습니다.", "더 이상 나오지 않습니다.", "«어긋남»과 같은 값입니다.",
            "덜 익은 과일", "예측 오차가 0.5%p 작았습니다.",
            "반대쪽 차로를 봅니다.", "화면을 가려 주십시오.", "마스크로 가리고 읽습니다.", "점선은 목표입니다.", "승패를 주문당 매출로 정합니다.", "자동으로 생성된 파일입니다.", "줄을 반대로 당깁니다.",
            "두 팀이 같은 자료를 쓰는 구조입니다.", "어느 번호가 맞는지 헷갈립니다.", "글꼴을 유지했습니다.", "하루 100명꼴로 가입합니다.",
            "모든 항목이 기준선(90%)을 넘었습니다.", "할인 효과만 가려낼 수는 없습니다.", "판매가 저조한 상품을 가려냅니다.",
            "지난 자료로는 어느 쪽이 맞는지 가릴 수 없습니다.", "금액을 다 채웠으면 더 환불하지 않습니다.", "발소리를 줄여 조용히 이동합니다.",
            "규정에 어긋나는 신청은 반려합니다.", "두 검토자의 의견이 엇갈립니다.", "전문가의 의견이 갈립니다.", "도로 표면이 갈라집니다.",
            "견주는 외출할 때 반려견에게 목줄을 채웁니다.", "연락이 닿지 않은 고객은 12명입니다.", "어린이 손이 닿지 않는 곳에 보관합니다.",
            "최신판을 내려받습니다.", "결과가 예상과 정반대였습니다.", "두 건물은 도로 반대쪽에 있습니다.", "이 검사는 불량품의 95%를 가려냅니다.",
            "출근하면 체온을 잽니다.", "나사를 시계 방향으로 조입니다.", "CCTV에 차량 번호가 찍힙니다.", "냉각팬이 돌지 않으면 전원을 끕니다.",
            "3월은 120건, 4월은 150건으로 4월이 더 많았습니다.", "두 방법 가운데 첫 번째 방법의 오차가 더 작았습니다.",
            "바람이 불면 간판이 흔들립니다.", "두 팀이 함께 움직입니다.", "행사가 끝나자 관객이 흩어집니다."]
    for s in bad:
        assert find(s), "잡아야 하는데 놓침: " + s
    for s in good:
        assert not find(s), "바른 말을 잡음: %s %r" % (s, find(s))
    assert find("<p>버전을 박습니다</p>", html=True)
    assert not find("<pre>닿나</pre><code>돕니다</code>", html=True)
    assert len(find("더 컸습니다. 또 더 컸습니다.", every=True)) == 2
    assert len(core()) > 200, "SKILL.md 에서 핵심 원칙 절을 찾지 못함"
    import tempfile
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "docs", "report"))
        doc = os.path.join(root, "docs", "report", "보고.html")
        with open(doc, "w", encoding="utf-8") as f:
            f.write("<p>0.5%p 덜 어긋났습니다.</p>\n")
        past, future = "2000-01-01T00:00:00.000Z", "2999-01-01T00:00:00.000Z"
        tools = json.dumps({"command": "python fix.py docs/report/보고.html"}, ensure_ascii=False)
        assert touched_docs(root, tools, past) == [os.path.normpath(doc)], "스크립트로 고친 문서를 놓침"
        both = tools + json.dumps({"file_path": doc.replace("/", "\\")}, ensure_ascii=False)
        assert len(touched_docs(root, both, past)) == 1, "같은 문서를 두 번 셈"
        assert touched_docs(root, tools, future) == [], "차례 전에 바뀐 문서를 잡음"
        assert touched_docs(root, '{"command": "ls"}', past) == [], "이름이 안 나온 문서를 잡음"
        if os.name == "nt":
            asked, real = [], os.path.isfile
            os.path.isfile = lambda p: bool(asked.append(p))
            try:
                text = r"<a href=//host/share/a.html> \\host\share\b.html //./pipe/c.html //?/UNC/host/share/d.html"
                text += r" /??/UNC/host/share/e.html \??\UNC\host\share\f.html"
                for base in (root, "", r"\\work\share\docs"):
                    touched_docs(base, json.dumps({"content": text}), past)
                asked = [p for p in asked if not re.match(r"[A-Za-z]:\\|\\\\work\\share\\", p)]
            finally:
                os.path.isfile = real
            assert not asked, "외부 서버 경로에 접근함: %r" % asked
        assert len(scan_file(doc)) == 2
        row = "<tr><td>매 회차 박습니다.</td></tr>\n"
        with open(doc, "w", encoding="utf-8") as f:
            f.write("<!-- HISTORY-START -->\n" + row * 3 + "<!-- HISTORY-END -->\n<p>박습니다.</p>\n")
        assert [s.split("줄")[0] for s in scan_file(doc)] == ["2", "6"], "이력 표는 맨 위 줄만, 표 밖은 그대로 봐야 함"
    print("self-check 통과 (잡아야 할 %d건 · 지나가야 할 %d건)" % (len(bad), len(good)))


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        self_check()
    elif "--file" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        found = scan_file(sys.argv[sys.argv.index("--file") + 1])
        print("\n".join(found) if found else "어색한 표현을 찾지 못했습니다.")
        sys.exit(1 if found else 0)
    else:
        main()
