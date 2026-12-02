#!/usr/bin/env python3
"""偵測 ai-git-ignore-strategy 技能所依賴的「AI 工具路徑與機制」是否異動。

設計原則
--------
本技能的正確性不繫於工具版本號，而繫於一組**路徑事實**：
`.claude/settings.local.json` 這類檔案還在不在、Antigravity 到底用 `.agent/`
還是 `.agents/`、Claude Code 的對話紀錄是否仍在 `~/.claude/projects/`。

因此監控目標是官方文件裡出現的**路徑 token 集合**，而非版本字串：

* 版本號每天 patch bump → token 集合不變 → 不告警（消除日常噪音）
* 官方把 `.agent/` 改成 `.agents/` → token 集合變動 → 告警（真正該知道的事）

版本號僅作為報告中的參考資訊；只有 **major 版號**跳動才視為機制可能重構而告警
（Antigravity 1.x → 2.0 把 `.agent/` 改名為 `.agents/` 就是這種情況）。

輸出
----
Markdown 報告寫到 stdout，並在結尾印出給 CI grep 的訊號：
`[SIGNAL: UPDATE_DETECTED]` / `[SIGNAL: CHECK_FAILED]`
"""

import argparse
import gzip
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zlib
from datetime import date
from html.parser import HTMLParser
from typing import NamedTuple
from urllib.parse import parse_qs, urljoin, urlsplit

# Windows 主控台預設可能是 cp950／cp1252；本腳本的 Markdown 報告包含
# ↔、⚠️、❌ 等字元。若不先固定輸出編碼，檢查邏輯即使成功也會在 print 階段崩潰，
# 甚至連例外處理本身都可能因 ❌ 再次觸發 UnicodeEncodeError。
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

_HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE_PATH = os.path.join(_HERE, "last_checked.json")
# 路徑主張帳本；異動時用來標出「本次觸及哪幾條已登記的主張」
CLAIMS_PATH = os.path.join(_HERE, os.pardir, "skills", "ai-git-ignore-strategy",
                           "verification", "CLAIMS.md")
SCHEMA_VERSION = 2

USER_AGENT = "Mozilla/5.0 (compatible; dev-ai-skills-watch/2.0; +https://github.com/ldsAS/dev-ai-skills)"
TIMEOUT = 25
RETRIES = 3

# 路徑監控與產品版本共用當輪此 URL 的原文／失敗結果。
ANTIGRAVITY_CHANGELOG = "https://antigravity.google/docs/changelog.md"
# 產品（hub）發行記錄所在的 H2 區段名稱，現行名稱排第一。
# 2026-10-14 官方把「Antigravity 2.0」改名為「Antigravity App」（當天為小寫 app，
# 其後改為 App）；版本號由 2.22.0 接續到 2.29.x、release link 仍是 tab=hub，
# 證明是同一條產品線改名，不是主版本更替。舊名保留，讓歷史快照仍可解析。
# 只列已取證的名稱：出現清單外的名稱（例如 Antigravity 3.0）仍必須可見失敗。
ANTIGRAVITY_PRODUCT_SECTIONS = ("Antigravity App", "Antigravity 2.0")

# --------------------------------------------------------------------------
# 監控來源：每一筆都是「技能引用過的路徑事實」的權威出處
# --------------------------------------------------------------------------
SOURCES = [
    # Claude Code — 官方文件的 .md 端點回傳原始 markdown，最穩定
    ("claude-code", "settings", "https://code.claude.com/docs/en/settings.md"),
    ("claude-code", "memory", "https://code.claude.com/docs/en/memory.md"),
    ("claude-code", "skills", "https://code.claude.com/docs/en/skills.md"),
    ("claude-code", "hooks", "https://code.claude.com/docs/en/hooks.md"),
    ("claude-code", "desktop", "https://code.claude.com/docs/en/desktop.md"),
    ("claude-code", "claude-directory", "https://code.claude.com/docs/en/claude-directory.md"),
    # 2026-10-21 起 claude-directory 的檔案表改用不帶 `.claude/` 前綴的相對名稱，
    # C-105 的兩個 agent-memory 路徑因此失去見證；sub-agents 頁的 memory scope 表仍逐字列出。
    ("claude-code", "sub-agents", "https://code.claude.com/docs/en/sub-agents.md"),
    # 專案層 output style 的專頁（C-122）：逐字列出 Project: `.claude/output-styles`。
    # claude-directory 頁的寫法反覆在完整路徑與相對名稱之間切換，不能只靠它見證。
    ("claude-code", "output-styles", "https://code.claude.com/docs/en/output-styles.md"),
    ("claude-code", "changelog", "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"),
    # Codex — repo 內的 docs/*.md 多已改為導向連結；官方文件已自
    # developers.openai.com 搬遷至 learn.chatgpt.com（舊網址仍 302 導向，
    # 但直接指向正式位置以免日後斷鏈）。2026-08-03 由 Codex 實機回覆指出。
    ("codex", "config-reference", "https://learn.chatgpt.com/docs/config-file/config-reference"),
    ("codex", "config-basic", "https://learn.chatgpt.com/docs/config-file/config-basic"),
    ("codex", "changelog", "https://learn.chatgpt.com/docs/changelog"),
    ("codex", "skills", "https://learn.chatgpt.com/docs/build-skills"),
    ("codex", "hooks", "https://learn.chatgpt.com/docs/hooks"),
    # Gemini CLI — repo docs 內容完整，直接讀 raw markdown
    ("gemini-cli", "settings", "https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/settings.md"),
    ("gemini-cli", "gemini-md", "https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-md.md"),
    ("gemini-cli", "skills", "https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/skills.md"),
    ("gemini-cli", "ignore", "https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/cli/gemini-ignore.md"),
    # Antigravity — 官方文件站在 /docs/<section> 之下（索引頁 /docs 只是 stub，
    # 2026-07-30 曾因此誤判為「沒有公開文件站」）。
    # skills.md 包含 2.0、CLI、IDE 三個 surface（C-110／C-111）。
    # 舊 ide/skills 與 /changelog 已成 meta-refresh 空殼；changelog.md 含五個 surface
    # （App／CLI／IDE Extensions／SDK／IDE；產品版本只取 App 區段，見 ANTIGRAVITY_PRODUCT_SECTIONS）。
    ("antigravity", "changelog", ANTIGRAVITY_CHANGELOG),
    ("antigravity", "skills", "https://antigravity.google/docs/skills.md"),
    ("antigravity", "subagents", "https://antigravity.google/docs/subagents.md"),
    ("antigravity", "hooks", "https://antigravity.google/docs/hooks.md"),
    ("antigravity", "rules", "https://antigravity.google/docs/rules.md"),
    ("antigravity", "plugins", "https://antigravity.google/docs/plugins.md"),
    ("antigravity", "gcli-migration", "https://antigravity.google/docs/cli/gcli-migration.md"),
    # 四種 discovery manifest 與「工作區 .agents/ 應提交」的政策出處（C-120／C-121）。
    # 本頁把 `.agents/` 與檔名分開書寫，逐字能抽出的完整路徑只有 `.agents/skills.json`；
    # 其餘 manifest 的完整路徑由 derived_path_notes() 依本頁的兩句明文推導。
    ("antigravity", "customization-discovery", "https://antigravity.google/docs/customization-discovery.md"),
    # VS Code / GitHub Copilot
    ("copilot", "customization", "https://code.visualstudio.com/docs/copilot/customization/overview"),
    ("copilot", "prompt-files", "https://code.visualstudio.com/docs/copilot/customization/prompt-files"),
    ("copilot", "agent-skills", "https://code.visualstudio.com/docs/copilot/customization/agent-skills"),
    # 2026-12-01 起 agent-skills 頁把技能目錄表搬到 reference 頁，只留「See Skill locations」連結；
    # C-74（~/.copilot/skills/）與 C-75（.github/skills/）因此失去唯一見證（Issue #56）。
    ("copilot", "agent-skills-reference", "https://code.visualstudio.com/docs/agents/reference/agent-skills-reference"),
    # 2026-11-05 起 customization 總覽頁不再列出 `*.agent.md`，C-73 成為盲區；
    # custom-agents 頁仍以 `.github/agents/<name>.agent.md` 範例說明。
    ("copilot", "custom-agents", "https://code.visualstudio.com/docs/copilot/customization/custom-agents"),
    ("copilot", "hooks", "https://code.visualstudio.com/docs/copilot/customization/hooks"),
    ("copilot", "repo-instructions",
     "https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions"),
]

# npm 版本（僅供參考；預設只有 major 版號跳動才告警）
NPM_PACKAGES = {
    "claude-code": "@anthropic-ai/claude-code",
    "codex": "@openai/codex",
    "gemini-cli": "@google/gemini-cli",
}

# 各工具偏離預設值的版本告警門檻 override。
# 預設 major：路徑事實以官方文件監控為主，版本號只是低頻輔助訊號。
# 目前沒有例外；不要用工具是否存在於此 map 判斷報告提示。
ALERT_LEVEL = {}

# --------------------------------------------------------------------------
# 路徑 token 抽取
# --------------------------------------------------------------------------
# 長名仍排在短名前面，讓 alternation 優先命中最具體的已知名稱。
# 另在 dot-name 分支尾端加右邊界：即使未來出現尚未列入清單的更長名稱，
# 也不能靜默截成已知前綴。2026-08-22 起 `.antigravityignore` 曾因此被存成
# `.antigravity`，baseline 保存的不是官方原文的檔名（2026-08-26 補強）。
# tests/test_check_updates.py 同時守住已知長名順序與未知長名的右邊界。
DOT_NAMES = "|".join([
    "claude-plugin", "claude",
    "codex-plugin", "codexignore", "codex",
    "geminiignore", "gemini",
    "antigravity-cli", "antigravitycli", "antigravityignore", "antigravity",
    "agents", "agent",
    "aiexclude", "aiignore",
    "copilot",
])

WINDOWS_PROFILE_NAME = r"[^\\/:*?\"<>|`\x00-\x1f]{1,64}"

TOKEN_RE = re.compile(
    # 前置不可為單字字元 —— 這一條 lookbehind 負責擋掉網域名，
    # 例如 docs.claude.com 的 `.claude` 前面是 `s`，直接不視為路徑。
    r"(?<![\w-])"
    r"(?:"
    # Copilot 的自訂檔型別（prompt / instructions / agent）必須排在 dot-dir 之前，
    # 否則 `*.agent.md` 會先被 DOT_NAMES 的 `agent` 吃掉、只留下 `.agent`。
    r"[\w.\-]*\.(?:prompt|instructions|agent)\.md"
    # `%USERPROFILE%` 是 Windows 版的 `~`（官方：`~/.claude` resolves to
    # `%USERPROFILE%\.claude`）。不保留這個前綴，家目錄路徑會被截成專案路徑。
    # `C:\Users\<name>` 同理；不保留時會被誤判成專案層 `.claude/settings.json`（C-02）。
    # 帳戶目錄名可含空白等字元（`Jane Doe`），只排除 Windows 檔名禁用字元、控制字元與
    # 反引號（Markdown code span 的邊界），長度設上限以免吞進整段行文。
    r"|(?:(?:~|\$HOME|%USERPROFILE%|[A-Za-z]:\\+Users\\+" + WINDOWS_PROFILE_NAME
    + r"|\.{1,2})?(?:/|\\+))?"
    rf"\.(?:{DOT_NAMES})"
    # 反斜線可連續出現：JSON 字串裡的 Windows 路徑會跳脫成 `\\`。
    r"(?:(?:/|\\+)[\w.\-]+)*(?:/|\\+)?"
    # 右側不可緊接檔名字元：否則 `.agentsfoo` 會被誤抓成 `.agents`，
    # `.antigravityignore.bak` 也會被誤當成 `.antigravityignore`。
    # 單獨的句尾 `.` 可接在 token 後；但 `.` 後若還有檔名字元（如 `.bak`）則阻擋。
    r"(?![\w\-]|\.[\w\-])"
    # Copilot 的專案層自訂目錄全在 .github/ 底下（官方 monorepo 範例：
    # .github/{copilot-instructions.md, instructions/, prompts/, agents/}，另有 skills/ 與 hooks/）
    r"|\.github[/\\](?:prompts|skills|hooks|instructions|agents)(?:[/\\][\w.\-]+)*[/\\]?"
    r"|(?:CLAUDE|AGENTS|GEMINI|QWEN)\.(?:local\.)?md"
    r"|copilot-instructions\.md"
    # Claude Code 的專案層 MCP 設定，位於 repo 根目錄而非 .claude/ 底下（C-61）
    r"|\.mcp\.json"
    r"|settings\.local\.json"
    r")"
)

# 抽到 0 個 token 但基準線原有 ≥ 這個數量時，視為抓取異常而非「路徑全被刪除」
EMPTY_SUSPICION_THRESHOLD = 3


def fetch(url):
    """取回 URL 內容；失敗時重試，全數失敗才拋出。"""
    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
    last_error = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read()
                encoding = (resp.headers.get("Content-Encoding") or "").lower()
                if encoding == "gzip":
                    raw = gzip.decompress(raw)
                elif encoding == "deflate":
                    raw = zlib.decompress(raw, -zlib.MAX_WBITS)
                return raw.decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001 — 任何失敗都要重試並保留原因
            last_error = exc
            if attempt < RETRIES - 1:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{type(last_error).__name__}: {last_error}")


def normalize(body):
    """把 HTML / JS 序列化內容壓成純文字，讓路徑 token 能被穩定抽出。"""
    if re.search(r"(?i)<(!doctype html|html[ >])", body[:2000]):
        body = re.sub(r"(?is)<(style|svg)[^>]*>.*?</\1\s*>", " ", body)
        body = re.sub(r"(?s)<!--.*?-->", " ", body)
        body = re.sub(r"(?s)<[^>]+>", " ", body)
        body = html.unescape(body)
    # Next.js 等框架會把文件內容以 JSON 字串內嵌，需還原跳脫序列。
    # 只有前面是偶數個反斜線的 `\` 才是跳脫字元的開頭：`\\name` 是跳脫後的
    # 反斜線加上 `name`，不是 `\n` + `ame`。否則 Windows 路徑裡以 n／t／u 開頭的
    # 目錄會被拆斷（`%USERPROFILE%\\.claude\\new.json` 曾被截成 `~/.claude/`）。
    escape = r"(?<!\\)((?:\\\\)*)\\"
    body = re.sub(escape + r"u([0-9a-fA-F]{4})", lambda m: m.group(1) + chr(int(m.group(2), 16)), body)
    body = re.sub(escape + r"[nt]", lambda m: m.group(1) + " ", body)
    body = re.sub(escape + r'(["/])', lambda m: m.group(1) + m.group(2), body)
    # class 名稱純屬版面雜訊，且改版時會整批變動
    body = re.sub(r'"className":"[^"]*"', " ", body)
    return body


def redirect_diagnostic(body, source_url):
    """只解讀已取得的 HTML；目標是未驗證的文件宣告，絕不跟隨。"""
    class RefreshParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.entries = []

        def handle_starttag(self, tag, attrs):
            if tag != 'meta':
                return
            values = dict(attrs)
            if (values.get('http-equiv') or '').strip().lower() == 'refresh':
                # 重複屬性沒有唯一解釋，不任選第一／最後一個。
                self.entries.append(None if len(values) != len(attrs) else values.get('content'))

    parser = RefreshParser()
    parser.feed(body)
    targets = []
    for content in parser.entries:
        match = re.fullmatch(r'\s*\d+(?:\.\d+)?\s*;\s*url\s*=\s*(.*?)\s*', content or '', re.I)
        target = match.group(1) if match else ''
        if len(target) >= 2 and target[0] == target[-1] and target[0] in "\"'":
            target = target[1:-1]
        try:
            resolved = urljoin(source_url, target)
            url = urlsplit(resolved)
            valid = (bool(target) and not re.search(r'[\s\x00-\x1f\x7f]', target) and
                     url.scheme in ('https', 'http') and bool(url.hostname) and
                     url.username is None and url.password is None)
        except ValueError:
            valid = False
        targets.append(resolved if valid else '無效／不安全目標：' + (content or '缺少 content／屬性重複'))
    if not targets:
        return ''
    status = '歧義（多個宣告），' if len(targets) > 1 else ''
    return '；文件宣告的導向目標（未另行取證）：' + status + '、'.join(targets)


def canonical_token(token):
    """Windows 寫法統一成 POSIX 寫法，讓同一路徑只有一種 token。

    `%USERPROFILE%\\.claude\\settings.json` 與 `~/.claude/settings.json` 是同一個
    家目錄檔案。舊版直接保存 `\\.claude\\settings.json`：前綴被切掉、分隔符又不是 `/`，
    既對不到 C-112，還被當成單段 token 標上錯誤的 C-99 說明（2026-11-04 報告）。
    """
    token = re.sub(r"\\+", "/", token)
    return re.sub(r"^(?:%USERPROFILE%|[A-Za-z]:/Users/[^/]+)(?=/)", "~", token)


def iter_token_matches(text):
    """逐一回傳清理後的 token 與原文 match span。"""
    for match in TOKEN_RE.finditer(text):
        token = canonical_token(match.group(0).strip().rstrip("`\"'.,;:!?)]}"))
        if len(token) <= 2 or "://" in token:
            continue
        yield token, match.start(), match.end()


def extract_tokens(text):
    """從正規化後的文字抽出路徑 token 集合。"""
    return {token for token, _start, _end in iter_token_matches(text)}


# --------------------------------------------------------------------------
# 來源專屬的推導見證
# --------------------------------------------------------------------------
# Customization discovery 頁把位置與檔名分兩句寫：
#   「... each have their own manifest: `skills.json`, `rules.json`, `agents.json`, and `plugins.json`.」
#   「Put a manifest in a `.agents/` folder for one project, ...」
# 逐字抽取因此得不到 `.agents/agents.json`、`.agents/plugins.json`（C-120／C-121），
# 官方日後把某個 manifest 改名或移除時監控不會響（PR #44 review）。
#
# 這裡只在**同一頁同時出現這兩句**時，才把清單裡的檔名接到 `.agents/` 之下。
# 與 C-118「單獨檔名不推導成完整路徑」不衝突：那一條針對沒有交代位置的公告，
# 這裡的位置是本頁明文。限定單一來源，是因為別處的同名檔另有所指 ——
# changelog 裡外掛根目錄的 `agents.json` 就不是工作區 manifest。
# 任一句被改寫或移除，推導即停止，對應 token 會以「消失」告警，交由人工複核。
DISCOVERY_MANIFEST_SOURCE = "antigravity/customization-discovery"
MANIFEST_PLACEMENT_RE = re.compile(r"(?i)\bput\s+a\s+manifest\s+in\s+an?\s+`\.agents/`\s+folder\b")
MANIFEST_LIST_RE = re.compile(r"(?i)\bmanifest:\s*((?:(?:and\s+)?`[\w.\-]+\.json`[\s,]*)+)")
DERIVED_NOTE = "推導見證"


def derived_path_notes(key, text):
    """回傳要附加到來源文字後面的推導說明；不適用時回傳空字串。

    以文字而非 token 的形式附加，抽取流程不需要特例，報告中新增 token 的
    前後文也會直接顯示「推導見證」，讀者不會把它誤認為官方逐字寫出的路徑。
    說明文字刻意不含任何其他路徑寫法，以免自己製造 token。
    """
    if key != DISCOVERY_MANIFEST_SOURCE or not MANIFEST_PLACEMENT_RE.search(text):
        return ""
    names = sorted({name for listing in MANIFEST_LIST_RE.findall(text)
                    for name in re.findall(r"`([\w.\-]+\.json)`", listing)})
    return "".join(
        f"\n〔{DERIVED_NOTE}〕 .agents/{name} ：本頁明示 manifest 放在專案的工作區資料夾，"
        "且 manifest 清單列有此檔名。"
        for name in names)


# 來源專屬的範圍限定：只監控頁面中的指定片段。
# VS Code 的 Agent Skills reference 頁同時在 Copilot 列、已停用的 Local 列與 Codex 段落
# 提到 `.github/skills/`／`~/.copilot/skills/`（PR #57 review）。整頁的 token 集合因此
# 看不出 Copilot 列的變化：整列拿掉時毫無訊號，改名時也只抓得到新增那一半。
# 改為只監控 Copilot 那一列；其他列的目錄另有來源見證。找不到唯一的一列時拋出例外，
# 走既有的 CHECK_FAILED 路徑（保留舊基準、報告可見），由人工核對 C-74／C-75。
SCOPED_SOURCES = {
    "copilot/agent-skills-reference": (
        re.compile(r"\bCopilot\s+Project:\s*\S+\s+Personal:\s*\S+"),
        "Skill directories 表的 Copilot 列",
        "C-74／C-75",
    ),
}


def scope_source_text(key, text):
    """回傳要抽取 token 的文字；指定來源只保留唯一的目標片段。"""
    rule = SCOPED_SOURCES.get(key)
    if rule is None:
        return text
    pattern, label, claims = rule
    matches = pattern.findall(text)
    if len(matches) != 1:
        raise ValueError(f"找不到唯一的{label}（實得 {len(matches)} 個）；"
                         f"頁面可能改版，本次保留舊基準，請人工核對 {claims}")
    return matches[0]


def token_comparison_key(token):
    """比較用語彙鍵：目錄尾斜線有無不構成路徑機制異動。"""
    return token.rstrip("/\\")


def token_changes(current, previous):
    """回傳具語意的新增／消失 token，忽略純尾斜線表示差異。"""
    current_by_key = {}
    previous_by_key = {}
    for token in sorted(current, key=lambda value: (len(value), value)):
        current_by_key.setdefault(token_comparison_key(token), token)
    for token in sorted(previous, key=lambda value: (len(value), value)):
        previous_by_key.setdefault(token_comparison_key(token), token)

    added = sorted(
        current_by_key[key] for key in current_by_key.keys() - previous_by_key.keys()
    )
    removed = sorted(
        previous_by_key[key] for key in previous_by_key.keys() - current_by_key.keys()
    )
    return added, removed


def context_for(text, token, window=120):
    """取 token 在原文中的一段前後文，讓 issue 能說明「改了什麼」。"""
    for matched, match_start, match_end in iter_token_matches(text):
        if matched != token:
            continue
        start = max(0, match_start - window)
        end = min(len(text), match_end + window)
        return re.sub(r"\s+", " ", text[start:end]).strip()
    return ""


CLAIM_ROW_RE = re.compile(
    r"^\|\s*(C-\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$",
    re.M,
)


def _norm_path(value):
    """比對用正規化：去掉引號與**前後**的斜線。

    前導斜線必須一起去掉（C-98）。官方文件常以佔位符前綴書寫路徑
    （`<subdir>/.claude/skills/<skill-name>/SKILL.md`、`$CODEX_HOME/.codex/hooks.json`），
    佔位符被 `TOKEN_RE` 切掉後只剩分隔用的 `/`，抽出的 token 就變成 `/.claude/skills/`。
    這種 token 與 `.claude/skills/` 指的是同一個機制，只是書寫脈絡不同 ——
    不做正規化的話它永遠對不到任何主張，異動時會被誤丟進「帳本查無對應主張」區。
    """
    return value.strip().strip("`").strip("/")


def _claim_paths(cell):
    """從帳本「路徑」欄抽出可比對的路徑。

    兩種情況會被丟掉，因為比對範圍過寬會把整個工具目錄底下的異動
    全部算成同一條主張：

    * 含 `<name>` / `[_<N>]` 佔位符者截到第一個佔位符為止，截完只剩單段時丟掉
      （例：`.agents/<type>_<milestone>/` → `.agents`）
    * 指向單一段**目錄**者丟掉（例：`.agents/`、`.claude/*`）；
      單段**檔名**則保留（例：`.geminiignore`、`.aiexclude`）
    """
    paths = []
    for raw in re.findall(r"`([^`]+)`", cell):
        value = raw.strip()
        is_dir = value.endswith("/") or value.endswith("/*")
        cuts = [i for i in (value.find("<"), value.find("[")) if i >= 0]
        if cuts:
            value = value[:min(cuts)]
            is_dir = True
        value = _norm_path(value.rstrip("*"))
        if not value or value.startswith("http"):
            continue
        if is_dir and "/" not in value:
            continue
        paths.append(value)
    return paths


def is_current_claim(status):
    """歷史列只供追溯；有疑保留，不從主張散文猜正向／負向。"""
    status = status.strip()
    return status != "移出範圍" and not re.fullmatch(r"被取代(?:\s*→\s*C-\d+)?", status)


def load_claims():
    """讀取路徑主張帳本；讀不到就回空清單，監控本身不受影響。"""
    if not os.path.exists(CLAIMS_PATH):
        return []
    try:
        with open(CLAIMS_PATH, encoding="utf-8") as handle:
            text = handle.read()
    except OSError:
        return []
    claims = []
    for match in CLAIM_ROW_RE.finditer(text):
        cid, path_cell, brief, _basis, dated, _version, status = match.groups()
        # 已移出維護範圍者不參與比對，也不列入涵蓋率 ——
        # 它們保留在帳本裡只是歷史紀錄，算進盲區會讓報表失真。
        if not is_current_claim(status):
            continue
        paths = _claim_paths(path_cell)
        if not paths:
            continue
        claims.append({
            "id": cid,
            "label": paths[0],
            "paths": paths,
            "brief": re.sub(r"\s+", " ", brief)[:100],
            "date": dated.strip(),
            "status": status.strip(),
        })
    return claims


# 家目錄前綴是位置標記，不是路徑段。`canonical_token()` 已把 Windows 的
# `%USERPROFILE%` 與 `C:\Users\<name>` 轉成 `~`。
HOME_PREFIX_RE = re.compile(r"^(?:~|\$HOME)/")


def _is_single_segment_path(value):
    """正規化後的路徑是否只有一段；家目錄前綴算進第一段。

    `~/.gemini` 與 `.gemini/` 一樣只是一個目錄。若把 `~/` 當成一段，
    裸家目錄 token 會往下擴散到底下每一條主張（C-123）：2026-11-25 的 #51 只因
    changelog 提到 `~/.gemini`，就把 C-24、C-59、C-110、C-111 全標成受影響；
    涵蓋率也把只有裸 `~/.gemini` 見證的 C-24（`~/.gemini/tmp`）算成有涵蓋。
    """
    return "/" not in HOME_PREFIX_RE.sub("", value)


def is_single_segment(token):
    """token 正規化後是否只剩單一路徑段（如 `.claude/`、`.codex`、`~/.gemini`）。"""
    return _is_single_segment_path(_norm_path(token))


def claims_for_token(token, claims):
    """找出哪些主張涵蓋這個 token（雙向前綴比對）。

    **單段 token 只做等值比對**（C-99）。`_claim_paths()` 早就把單段目錄逐出帳本側的
    比對範圍，理由是「比對範圍過寬會把整個工具目錄底下的異動全部算成同一條主張，
    失去指向性」—— 但 token 側原本沒有對稱規則：Issue #12 中官方 skills 頁只是改寫
    行文、不再出現裸 `.claude/`，就讓 10 條主張同時被標成「原依據可能已不成立」。

    等值比對仍會命中**以該單段路徑本身為主張**者（`.claude` 作為 symlink 的 C-62、
    `.geminiignore` 這類單段檔名），失去的只有「往下擴散到子路徑主張」這一段。
    """
    value = _norm_path(token)
    hits = []
    for claim in claims:
        if not is_current_claim(claim.get("status", "")):
            continue
        for path in claim["paths"]:
            if value == path:
                hits.append(claim)
                break
            # 前綴比對要求**雙方都是多段路徑**。單段的一方不帶指向性：
            #   * token 單段（C-99）：`.claude/` 不代表其下每條主張都失效
            #   * 主張路徑單段（C-100）：`.claude/skills/` 的變動不構成「`.claude`
            #     這個路徑本身可否為 symlink」(C-62) 的證據。實測 baseline 156 個
            #     token 中有 26 個命中 C-62，其中 24 個純屬這種往上擴散的噪音
            #   * 家目錄前綴不算一段（C-123）：`~/.gemini` 同樣是單段
            if _is_single_segment_path(value) or _is_single_segment_path(path):
                continue
            if value.startswith(path + "/") or path.startswith(value + "/"):
                hits.append(claim)
                break
    return hits


def fetch_npm_version(package):
    body = fetch(f"https://registry.npmjs.org/{package}/latest")
    return json.loads(body).get("version")


class AntigravityRelease(NamedTuple):
    """所選產品發行記錄的原文證據；不把 baseline 或常數當解析結果。"""

    version: str
    section: str
    released_on: str
    line: int


def report_text(value, limit=240):
    """外部顯示文字單行化；limit=None 保留完整 context 視窗。

    先壓平控制字元與空白、限制文字長度，再 escape HTML、方括號及反引號。
    原始報告因而不含外部輸入的 [SIGNAL: 標記或可跳出顯示範圍的換行。
    """
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", str(value))
    text = " ".join(text.split())
    if limit is not None and len(text) > limit:
        text = text[:limit] + "…（已截斷）"
    return (html.escape(text).replace("[", "&#91;").replace("]", "&#93;")
            .replace("`", "&#96;"))


def _changelog_error(reason, line=None, heading=None):
    location = f"第 {line} 行：{report_text(heading)}；" if line is not None else ""
    return ValueError(f"{ANTIGRAVITY_CHANGELOG}：{location}{reason}")


def _changelog_visible_lines(lines):
    """只處理本契約的 fenced code；保留原始行號，日期仍按原始行定位。"""
    visible = []
    fence = None
    for number, line in enumerate(lines, 1):
        if fence is not None:
            marker = fence[0]
            if re.fullmatch(r" {0,3}" + re.escape(marker[0]) +
                            "{" + str(len(marker)) + r",}[ \t]*", line):
                fence = None
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if opening:
            fence = (opening.group(1), number, line)
        else:
            visible.append((number, line))
    if fence is not None:
        _marker, number, line = fence
        raise _changelog_error("程式碼 fence 未閉合", number, line)
    return visible


def parse_antigravity_changelog(body):
    """只選產品區段的最高 X.Y.Z；任何可辨識的損壞記錄都要可見失敗。"""
    lines = [line.removesuffix("\r") for line in body.split("\n")]
    if re.match(r"(?i)\s*(?:<!doctype\s+html|<html\b)", body):
        raise _changelog_error("預期 Markdown，卻收到 HTML／轉向頁", 1,
                               lines[0] if lines else "")
    visible = _changelog_visible_lines(lines)
    sections = []
    for number, line in visible:
        heading = re.fullmatch(r" {0,3}##[ \t]+(.+?)\s*", line)
        if heading:
            sections.append((number, heading.group(1), line))
    # 大小寫不構成改名（官方曾在數日內由 app 改為 App）；其餘必須逐字相符。
    accepted = {name.casefold() for name in ANTIGRAVITY_PRODUCT_SECTIONS}
    products = [item for item in sections if " ".join(item[1].split()).casefold() in accepted]
    if len(products) != 1:
        seen = "、".join(f"第 {number} 行 {report_text(raw)}"
                        for number, _name, raw in sections) or "無"
        current, *former = ANTIGRAVITY_PRODUCT_SECTIONS
        raise _changelog_error(
            f"預期唯一產品區段 {current}（舊名 {'、'.join(former)}），實得 {len(products)} 個；"
            f"實際 H2：{seen}。區段可能改名，需核對是否涉及產品主版本更名")
    start, section, section_heading = products[0]
    end = next((number for number, _name, _raw in sections if number > start), len(lines) + 1)
    months = {name: i for i, name in enumerate((
        "January", "February", "March", "April", "May", "June", "July", "August",
        "September", "October", "November", "December"), 1)}
    releases = []
    for number, raw in visible:
        if not start < number < end:
            continue
        h3 = re.fullmatch(r" {0,3}###[ \t]+(.+?)\s*", raw)
        if not h3:
            continue
        title = h3.group(1)
        # 辨認刻意寬於合格文法：無 v、無連結或 link 錯誤都不能靜默回退。
        if not (re.match(r"^\[?v?\d+\.\d+", title) or
                re.search(r"\]\([^)]*/releases", title)):
            continue
        release = re.fullmatch(
            r'''\[v([0-9]+\.[0-9]+\.[0-9]+)\]\(([^\s()]+)(?:[ \t]+(?:"[^"\r\n]*"|'[^'\r\n]*'))?\)''',
            title)
        if not release:
            raise _changelog_error("發行候選不符合 [vX.Y.Z](release-link) 格式", number, raw)
        version, link = release.groups()
        try:
            url = urlsplit(link)
        except ValueError:
            raise _changelog_error("release link 無法解析", number, raw) from None
        query = parse_qs(url.query, keep_blank_values=True)
        if (url.scheme or url.netloc or url.fragment or url.path != "/releases" or
                query.get("tab") != ["hub"] or query.get("version") != [version]):
            raise _changelog_error("release link 的路徑／tab／version 不符或重複", number, raw)
        # number 是一基 heading 行號，恰好是下一行的零基 index。
        index = number
        while index < end - 1 and not lines[index].strip():
            index += 1
        if index < end - 1 and lines[index].strip() == "Latest":
            index += 1
            while index < end - 1 and not lines[index].strip():
                index += 1
        date_text = lines[index].strip() if index < end - 1 else ""
        match = re.fullmatch(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})", date_text)
        try:
            if not match:
                raise ValueError("missing date")
            month, day, year = match.groups()
            date(int(year), months[month], int(day))
        except (ValueError, KeyError):
            raise _changelog_error("發行記錄開頭缺少有效英文日期", number, raw) from None
        releases.append(AntigravityRelease(version, section, date_text, number))
    if not releases:
        raise _changelog_error("產品區段沒有合格發行記錄", start, section_heading)
    return max(releases, key=lambda release: tuple(map(int, release.version.split("."))))


def fetch_antigravity_version(fetcher=None):
    """回傳本輪產品發行記錄；來源或格式失敗沿用 main 的 CHECK_FAILED 路徑。"""
    return parse_antigravity_changelog((fetcher or fetch)(ANTIGRAVITY_CHANGELOG))


def version_key(version, level):
    """取版本號中決定「是否告警」的前綴：major 取一段，minor 取兩段。"""
    parts = re.findall(r"\d+", version or "")
    if not parts:
        return None
    return ".".join(parts[:2] if level == "minor" else parts[:1])


def load_baseline():
    if not os.path.exists(BASELINE_PATH):
        return {}
    with open(BASELINE_PATH, "r", encoding="utf-8") as handle:
        try:
            return json.load(handle)
        except json.JSONDecodeError:
            return {}


def report_coverage():
    """列出每條主張是否有對應的監控 token —— 沒有的就是自動偵測的盲區。"""
    claims = load_claims()
    baseline = load_baseline()
    tokens = {}
    for key, entry in baseline.get("sources", {}).items():
        for token in entry.get("tokens", []):
            tokens.setdefault(_norm_path(token), set()).add(key)

    # 比對規則必須與告警時的歸屬完全一致（C-102）。本函式原本自己內嵌了一份
    # 寬鬆的雙向前綴比對，於是「有涵蓋」其實包含了**不可能見證該路徑變動**的來源：
    # 例如 `.agents/ORIGINAL_REQUEST.md`(C-55) 只因為某來源有一個裸 `.agents/` token
    # 就被算成有涵蓋 —— 但上游改掉那個檔名時，裸 `.agents/` 不會變，監控不會響。
    # 改為直接呼叫 claims_for_token()，兩邊永遠同一套規則。
    by_claim = {}
    for value, srcs in tokens.items():
        for claim in claims_for_token(value, claims):
            by_claim.setdefault(claim["id"], set()).update(srcs)

    covered, blind = [], []
    for claim in claims:
        hits = by_claim.get(claim["id"], set())
        (covered if hits else blind).append((claim, sorted(hits)))

    print("# 帳本 ↔ 監控涵蓋率\n")
    print(f"可自動偵測 {len(covered)} 條／盲區 {len(blind)} 條／"
          f"共 {len(claims)} 條有路徑的主張\n")

    if blind:
        print("## ⚠️ 監控盲區（路徑異動不會被自動偵測）\n")
        for claim, _ in blind:
            print(f"- **{claim['id']}** `{report_text(claim['label'])}` — 狀態 {report_text(claim['status'])}")
        print()

    print("## ✅ 有監控涵蓋\n")
    for claim, srcs in covered:
        print(f"- **{claim['id']}** `{claim['label']}` ← {', '.join(srcs)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="不寫回基準線，僅輸出報告")
    parser.add_argument("--coverage", action="store_true",
                        help="列出帳本主張與監控 token 的涵蓋關係後結束（不連網）")
    args = parser.parse_args()

    if args.coverage:
        report_coverage()
        return

    raw_baseline = load_baseline()
    # schema 1（僅記錄版本號）視為未建立 token 基準，走 bootstrap 流程
    is_bootstrap = raw_baseline.get("schema") != SCHEMA_VERSION
    baseline_sources = {} if is_bootstrap else raw_baseline.get("sources", {})
    baseline_versions = raw_baseline.get("versions", {})
    if is_bootstrap and "claude_code" in raw_baseline:
        baseline_versions = {"claude-code": raw_baseline["claude_code"]}

    new_sources = {}       # 下次 baseline，包含失敗時保留的舊資料
    verified_sources = {}  # 本輪成功抽取，才能作為「目前仍存在」的證據
    changes = []       # (tool, source, added, removed, text)
    failures = []      # (label, reason)
    bootstrapped = []  # 首次納入監控的來源

    # 生命周期只在這一次 main()：失敗也共用，避免兩個消費者各重試三次。
    changelog_result = {}

    def source_body(url):
        if url != ANTIGRAVITY_CHANGELOG:
            return fetch(url)
        if not changelog_result:
            try:
                changelog_result['body'] = fetch(url)
            except Exception as exc:
                changelog_result['error'] = exc
        if 'error' in changelog_result:
            raise changelog_result['error']
        return changelog_result['body']

    for tool, source, url in SOURCES:
        key = f"{tool}/{source}"
        try:
            raw = source_body(url)
            text = normalize(raw)
            text += derived_path_notes(key, text)
            text = scope_source_text(key, text)
        except Exception as exc:  # noqa: BLE001
            failures.append((key, str(exc)))
            # 抓取失敗時保留舊基準，下次再檢查，避免誤判為「路徑消失」
            if key in baseline_sources:
                new_sources[key] = baseline_sources[key]
            continue

        tokens = extract_tokens(text)
        previous = set(baseline_sources.get(key, {}).get("tokens", []))

        if not tokens and len(previous) >= EMPTY_SUSPICION_THRESHOLD:
            failures.append((key, f"抓取成功但一個路徑都沒抽到（基準線原有 {len(previous)} 個），"
                                  f"疑似頁面改版或內容未載入，本次保留舊基準" + redirect_diagnostic(raw, url)))
            new_sources[key] = baseline_sources[key]
            continue

        new_sources[key] = {"tokens": sorted(tokens)}
        verified_sources[key] = new_sources[key]

        if key not in baseline_sources:
            bootstrapped.append((key, len(tokens)))
            continue

        added, removed = token_changes(tokens, previous)
        if added or removed:
            changes.append((tool, source, added, removed, text))

    # ---- 版本（僅供參考；major 跳動才告警） ----
    new_versions = dict(baseline_versions)
    version_alerts = []
    version_notes = []
    version_observations = []  # 本輪 getter 結果，不能從保留 baseline 的 new_versions 推論
    version_sources = [(tool, pkg, lambda p=pkg: fetch_npm_version(p))
                       for tool, pkg in NPM_PACKAGES.items()]
    version_sources.append(("antigravity", ANTIGRAVITY_CHANGELOG,
                            lambda: fetch_antigravity_version(fetcher=source_body)))

    for tool, label, getter in version_sources:
        try:
            observation = getter()
        except Exception as exc:  # noqa: BLE001
            version_observations.append((tool, label, None, "未取得（失敗）"))
            failures.append((f"version/{label}", str(exc)))
            continue
        version_observations.append((tool, label, observation, "未取得（空值）"))
        # 保留字串 getter 相容性，但只有解析器的結構化結果才提供區段／日期證據。
        version = observation.version if isinstance(observation, AntigravityRelease) else observation
        if not version:
            continue
        old = baseline_versions.get(tool)
        new_versions[tool] = version
        if old and old != version:
            level = ALERT_LEVEL.get(tool, "major")
            if version_key(old, level) != version_key(version, level):
                version_alerts.append((tool, label, old, version, level))
            else:
                version_notes.append((tool, old, version))

    # ---- 產生報告 ----
    has_update = bool(changes or version_alerts)
    lines = []

    if is_bootstrap or bootstrapped:
        lines.append("## 🌱 基準線建立")
        if is_bootstrap:
            lines.append("偵測到舊版 schema，已重新建立路徑基準線（本次不告警）。")
        for key, count in bootstrapped:
            lines.append(f"- `{report_text(key)}`：納入監控，記錄 {count} 個路徑 token")
        lines.append("")

    if changes:
        lines.append("## 🚨 偵測到 AI 工具路徑異動")
        lines.append("")
        lines.append("偵測到官方來源中的候選路徑變動。請先判定它是正式機制、使用者自訂路徑、"
                     "文件範例或無關字串，再決定是否更新 `verification/CLAIMS.md` 與五個變體的 SKILL.md。")
        lines.append("")
        claims = load_claims()
        affected = {}      # claim id -> (claim, [觸發說明])
        orphan_tokens = []  # 帳本查無對應主張的新增路徑

        def _tag(token):
            hits = claims_for_token(token, claims)
            return "".join(f" `{c['id']}`" for c in hits), hits

        def _other_sources(token, table, exclude_key):
            """這個路徑還出現在哪些**別的**來源裡（C-101）。

            比對是**逐來源**進行的，所以官方把同一段說明從 A 頁搬到 B 頁、
            或複製到 B 頁，會在 B 頁報成「新增」、在 A 頁報成「消失」——
            兩者都不是機制變動。Issue #12 的 `.claude/` 與 2026-09-11 的
            `.claude/commands/frontend/component.md` 都是這一類。
            """
            key = _norm_path(token)
            found = []
            for src_key, payload in table.items():
                if src_key == exclude_key:
                    continue
                if any(_norm_path(other) == key for other in payload.get("tokens", ())):
                    found.append(src_key)
            return sorted(found)

        # 單段 token 只做等值比對（C-99）。它多半是行文用語的變化，
        # 而非儲存位置搬移，報告必須把這個限制講明，否則讀者會把「沒標到主張」
        # 誤讀成「這個目錄底下的主張都沒事」或「依據全沒了」。
        segment_note = ("  > ℹ️ 單段目錄語彙訊號：僅比對同名主張，"
                        "**不代表其下各主張失效**；請確認其他來源是否仍涵蓋該目錄（C-99）")

        def _srcs(keys):
            return "、".join(f"`{report_text(k)}`" for k in keys)

        for tool, source, added, removed, text in changes:
            key = f"{tool}/{source}"
            lines.append(f"### `{report_text(tool)}` — {report_text(source)}")
            lines.append("")
            for token in removed:
                tag, hits = _tag(token)
                lines.append(f"- ❌ **消失**：`{report_text(token)}`" + (f" →{tag}" if tag else ""))
                elsewhere = _other_sources(token, verified_sources, key)
                if elsewhere:
                    lines.append(f"  > ℹ️ **此路徑目前仍出現在** {_srcs(elsewhere)}："
                                 "它離開的是本頁，不是官方文件整體 —— "
                                 "原依據未必失效，請先比對該來源（C-101）")
                if is_single_segment(token):
                    lines.append(segment_note)
                for c in hits:
                    affected.setdefault(c["id"], (c, []))[1].append(f"`{report_text(token)}` 消失")
            for token in added:
                context = context_for(text, token)
                tag, hits = _tag(token)
                lines.append(f"- ✅ **新增**：`{report_text(token)}`" + (f" →{tag}" if tag else ""))
                if context:
                    lines.append(f"  > {report_text(context, limit=None)}")
                elsewhere = _other_sources(token, baseline_sources, key)
                if elsewhere:
                    lines.append(f"  > ℹ️ **此路徑在本次之前已存在於** {_srcs(elsewhere)}："
                                 "不是全新候選，較可能是官方把同一段說明複製或搬到本頁；"
                                 "該來源的既有分類結論通常可直接沿用（C-101）")
                if is_single_segment(token):
                    lines.append(segment_note)
                for c in hits:
                    affected.setdefault(c["id"], (c, []))[1].append(f"`{report_text(token)}` 新增")
                if claims and not hits:
                    orphan_tokens.append(f"{report_text(tool)}/{report_text(source)}: `{report_text(token)}`")
            lines.append("")

        if affected:
            lines.append("## 📒 受影響的帳本主張")
            lines.append("")
            lines.append("本次異動觸及下列已登記主張。**路徑消失代表原依據可能已不成立**，"
                         "請依 `verification/CLAIMS.md` 重新確認，必要時新增一列並將舊列標為「被取代」。")
            lines.append("")
            for cid, (claim, reasons) in sorted(affected.items()):
                lines.append(f"- **{cid}** `{report_text(claim['label'])}` — 狀態 {report_text(claim['status'])}"
                             f"，取證日 {report_text(claim['date'])}")
                lines.append(f"  - 觸發：{'、'.join(sorted(set(reasons)))}")
                if claim["brief"]:
                    lines.append(f"  - 原主張：{report_text(claim['brief'])}")
            lines.append("")

        if orphan_tokens:
            lines.append("## 🆕 帳本中查無對應主張的新路徑")
            lines.append("")
            lines.append("下列路徑不屬於任何已登記主張，只是待分類的候選訊號；"
                         "取得正式機制依據後，才決定是否新增帳本條目。")
            lines.append("")
            for item in orphan_tokens:
                lines.append(f"- {item}")
            lines.append("")

    if version_alerts:
        lines.append("## ⬆️ 版本跳動（機制可能重構）")
        lines.append("")
        for tool, label, old, new, level in version_alerts:
            scope = "主版號" if level == "major" else "次版號"
            lines.append(f"- **{tool}**：`{report_text(old)}` → `{report_text(new)}`（{scope}變動；來源 {report_text(label)}）")
        lines.append("")
        if any(level == "major" for _tool, _label, _old, _new, level in version_alerts):
            lines.append("> ⚠️ **主版號跨越是低頻人工複驗訊號，不代表機制一定變更。** "
                         "請針對受影響工具重新確認官方文件與現行實機行為。")
            lines.append(">")
            lines.append("> 1. 比對受影響工具的既有主張與目前官方文件")
            lines.append("> 2. 執行 `python scripts/check_updates.py --coverage` 確認自動監控範圍與盲區")
            lines.append("> 3. 必要時依 `verification/rounds/TEMPLATE.md` 產生交接包並做實機複驗")
            lines.append("> 4. 獨立複驗完成後，才更新帳本或 skill 規則")
            lines.append("")

    if failures:
        lines.append("## ⚠️ 檢查失敗的來源")
        lines.append("")
        lines.append("以下來源本次未能取得，**不代表沒有異動**，基準線已保留待下次重試。")
        lines.append("")
        for label, reason in failures:
            lines.append(f"- `{report_text(label)}`：{report_text(reason)}")
        lines.append("")

    if not has_update and not failures and not (is_bootstrap or bootstrapped):
        total = sum(len(v.get("tokens", [])) for v in new_sources.values())
        lines.append("## ✅ 無異動")
        lines.append("")
        lines.append(f"已檢查 {len(SOURCES)} 個來源、比對 {total} 個路徑 token，全數與基準線相符。")
        lines.append("")

    if version_notes:
        lines.append("<details><summary>版本參考（非告警項）</summary>")
        lines.append("")
        lines.append("以下差異是相對上次有意義 baseline 的累積值；不會因這些版本變化單獨寫回基準線。")
        lines.append("")
        for tool, old, new in version_notes:
            lines.append(f"- {tool}: `{report_text(old)}` → `{report_text(new)}`")
        lines.append("")
        lines.append("</details>")
        lines.append("")

    lines.append("<details><summary>本輪版本取得結果</summary>")
    lines.append("")
    for tool, label, observation, missing in version_observations:
        if isinstance(observation, AntigravityRelease):
            value = (f"`{report_text(observation.version)}`（{report_text(observation.released_on)}；"
                     f"區段 {report_text(observation.section)}；發行標題第 {report_text(observation.line)} 行）")
        elif observation:
            value = f"`{report_text(observation)}`"
        else:
            value = missing
        lines.append(f"- {report_text(tool)}: {value}；來源 {report_text(label)}")
    lines.append("")
    lines.append("</details>")
    lines.append("")

    print("\n".join(lines).rstrip())

    # ---- 寫回基準線 ----
    payload = {"schema": SCHEMA_VERSION, "versions": new_versions,
               "sources": dict(sorted(new_sources.items()))}
    source_set_changed = set(new_sources) != set(baseline_sources)
    meaningful_baseline_change = (
        is_bootstrap or source_set_changed or bool(changes) or bool(version_alerts)
    )
    baseline_changed = meaningful_baseline_change and payload != raw_baseline
    if baseline_changed and not args.dry_run:
        # 明確指定 newline="\n"：本檔在 Windows 本機與 Linux runner 都會被寫入，
        # 不鎖死行尾的話 Windows 端會寫出 CRLF，與 .gitattributes 的 eol=lf 打架。
        with open(BASELINE_PATH, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False, sort_keys=False)
            handle.write("\n")

    # ---- 給 CI grep 的訊號 ----
    print()
    if baseline_changed:
        print("[SIGNAL: BASELINE_CHANGED]")
    if has_update:
        print("[SIGNAL: UPDATE_DETECTED]")
    if failures:
        print("[SIGNAL: CHECK_FAILED]")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 — 未預期例外也必須讓 CI 看得見
        import traceback
        print("## ❌ 檢查腳本未預期地中止\n")
        print("```")
        for line in traceback.format_exc().split("\n"):
            print("diagnostic: " + report_text(line, limit=None))
        print("```")
        print("\n[SIGNAL: CHECK_FAILED]")
        sys.exit(1)
