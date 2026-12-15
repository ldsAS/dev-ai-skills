# 路徑主張帳本 (Claims Ledger)

本 skill 對外部工具行為所做的每一條路徑主張，及其依據、取證時間與狀態。
狀態定義與維護規則見 [`README.md`](./README.md)。

**最後更新**：2026-12-15（Issue #60：新增 C-124 取代 C-116，五版改為預設放行 `.gemini/config.json`，共 105 列。前次 2026-12-02：Issue #56：VS Code 把技能目錄表搬到 Agent Skills reference 頁，新增監控來源 `copilot/agent-skills-reference`，C-74／C-75 恢復見證；主張與範本不變。前次 2026-11-26：Issue #50～#52：新增 C-123，裸家目錄 token 不再向下扇出；C-64／C-79 補記 Antigravity CLI 讀取 `~/.agents/skills/`，共 104 列。前次 2026-11-17：Issue #47：新增 C-122，五版放行 `.claude/output-styles/`，共 103 列；新增監控來源 `claude-code/output-styles`。前次 2026-11-10：Issue #43：新增 C-120／C-121，五版精準放行 `.agents/agents.json`／`.agents/plugins.json`，共 102 列；新增監控來源 `antigravity/customization-discovery`，其 manifest 完整路徑為推導見證（PR #44 review）。前次：G5 CLI 實測確認 C-110／C-119 的版本限定行為；C 批：七列恢復表格，C 批摘要同步 99 列；D 批新增 C-119 後為 100 列；被取代 status 不參與現行候選比對，C-117 政策範例移到主張欄，所有歷史證據保留。）

**整合來源**：M0／M1（PR #18）、Rules（PR #19）及 changelog（PR #22）已合併 main；本輪基底 `d49a0d6`。C 批修復在獨立分支，尚未合併。各輪歷史交接的當時狀態保留。

| 狀態 | 數量 |
| :--- | ---: |
| 已驗證 | 91 |
| 結構性 | 4 |
| 移出範圍 | 3 |
| 被取代 | 7 |
| 有疑 | 0 |
| **總計** | **105** |

---

## Claude Code

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `.claude/*` | 擋直接子項，讓下方白名單得以生效 | 結構性 | — | — | 結構性 |
| C-02 | `.claude/settings.json` | 團隊共用設定（權限、hooks），應提交 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-03 | `.claude/settings.local.json` | 個人本機設定，應排除。📌 官方 settings 頁改版後會抽出**裸 token** `settings.local.json`（無目錄前綴），那是本條的**語彙別名**，不是新路徑，**不需新增規則或主張** | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-04 | `.claude/commands/`、`.claude/agents/` | 團隊共用，應提交　📌 **2026-09-11 佐證（Issue #12 追加訊號）**：skills 頁新增「command name source」表格，其中一列為「File in a subdirectory of `.claude/commands/` — Subdirectory path relative to `commands/` with each `/` replaced by `:`, then the file name without extension — `.claude/commands/frontend/component.md` → `/frontend:component`」。→ **子目錄內的 command 檔屬既有機制**，CHANGELOG **1.0.45** 即有同一個例子逐字出現（原文用 **Restored**，故機制更早於此）。範本實測：`.claude/commands/deploy.md` 與 `.claude/commands/frontend/component.md` **皆放行**，`!.claude/commands/` 的白名單涵蓋得到巢狀檔案 → **無需異動**。⚠️ 本次告警的真正成因與本條主張無關，而是**逐來源比對**：該 token 早已存在於 `claude-code/changelog` 的 baseline，官方只是把同一個例子複製進 skills 頁（見 C-101） | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-05 | `.claude/rules/` | 團隊共用分檔規則，應提交 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-06 | `.claude/skills/` | 需逐案確認（CLI 安裝 vs 自撰） | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-07 | `~/.claude/projects/` | 對話紀錄與 memory 在家目錄，不在專案內 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-08 | `.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` | 外掛／市集清單檔，官方定位為「Sharing with teammates, distributing to community」。**若本 repo 本身就是 plugin 或 marketplace，必須提交**。現行規則不擋（正確），已補進 🟢 清單 | 官方文件 | 2026-07-30 | — | 已驗證 |
| C-09 | `.claude/workflows/`、`.claude/worktrees/` | **兩者相反**。`workflows/` 有 user-scope（`~/.claude/workflows/`）與 project-scope 兩層，屬團隊共用 → **已放行**。`worktrees/` 是 git worktree 實體工作目錄，且官方修過「repository-committed symlink at `.claude/worktrees` 可在 repo 外建檔」的逃逸問題 → **已 explicit 排除** | 官方 CHANGELOG | 2026-07-30 | — | 已驗證 |
| C-83 | `.claude/launch.json` | Claude Code 的**開發伺服器啟動設定**：以具名 configuration 記錄啟動指令（`runtimeExecutable`／`runtimeArgs`／`port`），供工具直接跑起專案。**範本預設不放行（白名單為註解狀態）** —— 可能寫入個人絕對路徑，且「要不要公開建置方式」屬專案決定。地位等同 `.vscode/launch.json`，而本 skill 早已將後者列為團隊共用可保留 —— 先前**漏了 Claude Code 的對應檔**，被 `.claude/*` 靜默擋下。Claude Code 的個人層檔案一律走 `.local.json` 後綴（見 C-03），此檔無該後綴。⚠️ 殘留風險：launch.json 可能寫入個人絕對路徑，提交前應確認為相對路徑。**發現經過**：比對 PM-tools-Dashboard-docker 的實際運作情況時，在該專案發現此檔存在、內容為三組專案級啟動設定（Docker Compose／Flask／Gunicorn），但被 `.claude/*` 擋下且未追蹤 | 工具文件（launch 設定格式）＋實地觀察 | 2026-08-07 | — | 已驗證 |
| C-90 | `~/.claude/sessions/`、`~/.claude/backups/` | **家目錄的執行期狀態與設定備份，不寫入專案** → 五版範本**無需新增任何規則**。官方 CHANGELOG：「Fixed headless sessions not cleaning up stale entries in `~/.claude/sessions` left by sessions that exited uncleanly」；官方 settings 頁：「`~/.claude.json` can't be parsed. Claude Code copies the broken file to `~/.claude/backups/.claude.json.corrupted.<timestamp>`」。⚠️ **2026-08-26 更正措辭**：初版寫「實查比文件更廣」，**那是錯的** —— 完整描述其實存在，只是在**當時未納入監控**的官方 `.claude` 目錄頁：「`backups/` — Earlier versions of `~/.claude.json`, copied when Claude Code rewrites the file. **Claude Code keeps the five newest**, plus a copy of any version it couldn't parse」，與本機實查的 5 個 `.claude.json.backup.<epoch_ms>` 完全吻合。受監控的 settings 頁只描述損毀複本那一種情境。**正確的教訓不是「官方文件不完整」，而是「我們的監控來源不完整」** —— 見文末〈監控來源缺口〉。`~/.claude/sessions/` 為 per-process 狀態檔（`<pid>.json`、`<pid>.<hash>.key`），**與 C-07 的 `~/.claude/projects/`（對話紀錄與 memory）不是同一回事**，勿互相套用 | 官方 CHANGELOG＋官方 settings 頁＋本機實查 | 2026-08-26 | 2.1.246 | 已驗證 |
| C-91 | `~/.claude/plugins/known_marketplaces.json` | 家目錄的**已知外掛市集註冊表**，供 `claude plugin install <name>` 解析市集名稱；位於家目錄 → **無需專案規則**。官方 CHANGELOG：「Fixed `claude plugin install <name>` exiting silently (or hanging in a terminal) instead of reporting an error when `~/.claude/plugins/known_marketplaces.json` is empty or corrupted」。⚠️ **本條最大的誤讀風險是與另兩條混淆，三者位置與用途皆不同**：① 本條＝**使用者層**註冊表；② `.claude-plugin/marketplace.json`（C-08）＝**專案層**，當本 repo 自己就是 marketplace 時必須提交；③ `.agents/plugins/marketplace.json`（C-14）＝**Codex 專案層**團隊共用市集。本機 `~/.claude/plugins/` 尚未建立（未安裝任何外掛） | 官方 CHANGELOG（修復說明中的附帶提及，非路徑規格）＋本機實查 | 2026-08-26 | 2.1.246 | 已驗證 |
| C-92 | `~/.claude/skills/synced/`、`.claude/skills/synced/` | **`synced` 是保留名稱，不只是家目錄路徑。** 官方 skills 頁：「The folder name `synced` is **reserved in the enterprise, personal, and project skills locations**, in any capitalization. Claude Code downloads the skills you enable on claude.ai into `~/.claude/skills/synced/` when `CLAUDE_CODE_SYNC_SKILLS` is set in non-interactive mode, and **skips a skill you author at that name**」。→ 兩層意義：① 下載內容落在**家目錄**，不進專案，**無需新增規則**；② **專案層 `.claude/skills/synced/` 也是保留名**，自撰技能取此名會被工具**靜默略過** —— 本 skill 建議 scoped allowlist 時（`!.claude/skills/<project-skill>/`），`synced` 是**不可用的名稱**。現行範本以 `.claude/skills/*` 擋下，行為已正確（專案層不該出現此目錄），故**範本無需異動** | 官方文件 skills 頁 | 2026-08-26 | 2.1.246 | 已驗證 |
| C-53 | `.claude/skills/verify/SKILL.md` | `/verify` 把可用的建置指令自動寫入 repo root（monorepo 則寫入被動到的套件目錄），官方定位「so later runs and **other agents** follow the same steps」＝設計上要共享 → **已放行**。屬「自動產生但意圖共享」的第三類，補足了原本 CLI 安裝／自撰的二分法 | 官方文件（**由排程監控於 2026-07-30 自動偵測**） | 2026-07-30 | — | 已驗證 |
| C-61 | `.mcp.json` | Claude Code 的**專案層 MCP server 設定**，官方層級表列於 Project 欄（User 為 `~/.claude.json`）＝團隊共用 → **應提交**。位於 repo 根目錄而非 `.claude/` 底下，現行規則不擋（正確），已補進 🟢 清單。⚠️ 與 Antigravity 的 `.agents/mcp_config.json`（C-58）**檔名與位置皆不同**，不可互相類比 | 官方文件 `settings.md` 層級表 | 2026-08-03 | — | 已驗證 |
| C-62 | `.claude`（路徑本身作為 symlink） | 官方修復紀錄：「Fixed workflow saves and scheduled-task writes following a symlink at `.claude`, which could redirect writes outside the project」。**比 C-09 的 `.claude/worktrees` 範圍更廣** —— 是 `.claude` 這個路徑本身。已修復但舊版仍受影響：**不要提交 `.claude` 或 `.claude/worktrees` 的 symlink** | 官方 CHANGELOG | 2026-08-03 | — | 已驗證 |
| C-97 | `.claude/settings.local.json`（monorepo 子目錄位置）、`.claude/skills/`（官方 Nested 位置） | **monorepo 子目錄的 `.claude/` 完全不在根目錄那組規則的射程內。** gitignore 語意：含中段 `/` 的 pattern 錨定在 `.gitignore` 所在層級，因此 `.claude/settings.local.json` 碰不到 `apps/web/.claude/settings.local.json` —— 實測（git 2.55.0.windows.3）該路徑**放行**，五版皆然。→ 範本改用不錨定的 `**/.claude/settings.local.json`，並在 `verify_gitignore_template.py` 補 4 個 nested 案例（移除修正後 5 版皆轉紅）。官方寫進 global git excludes 的正是同一個 pattern：「it adds `**/.claude/settings.local.json` to your global git excludes file」，且明示「If you created the file by hand and Claude Code hasn't written to it yet, add it to `.gitignore` yourself」。⚠️ **刻意不誇大暴露面**：Claude Code **自己不會**在子目錄建這個檔 —— 同頁明載「If you start Claude Code in a subdirectory of a git repository, it reads and writes that file at the repository root」，風險僅限**手動建立**的情境（而官方在該情境正是要求自行加 `.gitignore`）。📌 **本輪刻意不處理的殘留**：nested `.claude/skills/`（官方 Nested 位置，CHANGELOG 2.1.178 起）在範本中**完全放行**，與根目錄「`.claude/skills/*` 擋下、需 scoped allowlist」不對稱。維持現狀的理由是 nested 專案技能依官方定位就是**團隊共享**（monorepo 子專案自帶技能），且尚無證據顯示任何 CLI 會把第三方技能裝進子目錄；比照 C-94 的處置 —— 位置與分享定位未定者，本輪只登記、不改規則。**發現經過**：Issue #12 分類 `/.claude/skills/` 候選 token 時，順著官方 Nested 列查到子目錄情境，才發現範本的錨定盲區 | 官方 skills 頁＋settings 頁＋官方 CHANGELOG 2.1.178／2.1.211／2.1.260＋`git check-ignore --no-index` 實測 | 2026-09-10 | claude-code 2.1.266 | 已驗證 |
| C-103 | `.claude/CLAUDE.md` | 與根目錄 `CLAUDE.md` 同為團隊專案指令。舊範本被 `.claude/*` 擋下；五版加入精準例外，仍排除 `.claude/CLAUDE.md.bak` 等其他檔名 | 官方 memory 文件＋五版 Git 邊界實測；摘錄見下 | 2026-09-21 | 文件快照；Git 實測 | 已驗證 |
| C-104 | `.claude/hooks/` | 官方範例將專案 hook 腳本放於此處，由團隊 `.claude/settings.json` 引用。範本預設放行，避免共享設定缺少腳本；**放行是本 skill 的追蹤政策，不是官方保證每個腳本都應公開**。提交前逐檔審查；只供私人設定引用的腳本另列精準排除。既有 `.env`、`*.log` 規則仍生效 **執行界線（09-24 文件複閱）**：腳本只有被已啟用的 hook 設定引用才會執行，放進本目錄不等於自動執行；VS Code Local harness 的 Claude 格式相容載入另需 `chat.useClaudeHooks`，不代表所有 VS Code harness 皆須使用 Local。見 C-77 及 [VS Code hooks](https://code.visualstudio.com/docs/copilot/customization/hooks)。 | 官方 hooks 文件＋五版 Git 邊界實測 | 2026-09-21 | 文件快照；Git 實測 | 已驗證 |
| C-105 | `.claude/agent-memory/`、`.claude/agent-memory-local/` | **M1 與 C-102 已於 09-23 經 PR #18 合併（403a3f5）**：`claude-code/claude-directory` 含兩個目錄的精準 token。此前父目錄導致的假涵蓋與來源缺口已分別修正；歷史分支驗收見 M1／M0 紀錄。前者是 project-scope subagent 記憶，官方定位為團隊共享，範本放行但仍審查內容。`memory: local` 使用後者，範本以 `**/.claude/agent-memory-local/` 排除根目錄與子目錄中的同名目錄；子目錄案例驗證規則邊界，不宣稱工具必然自動在子目錄產生它。主 session 的家目錄 auto memory 是另一機制 | 官方 claude-directory 文件＋五版 Git 邊界實測 | 2026-09-21 | 文件快照；未執行 Claude runtime | 已驗證 |
| C-106 | `CLAUDE.local.md` | 官方定位為個人專案指令並要求加入 gitignore，子目錄同名檔也可能被按需載入。範本使用不含斜線的 `CLAUDE.local.md`，保護根目錄與任意子目錄；不排除 `CLAUDE.local.md.example` 或共享 `CLAUDE.md` | 官方 memory 文件＋五版 Git 邊界實測 | 2026-09-21 | 文件快照；Git 實測 | 已驗證 |
| C-107 | `.claude/scheduled_tasks.json` | 官方 2.1.273 修復複製此檔至其他資料夾／worktree 後於錯誤 session 執行任務的問題，證明它承載與執行情境相關的排程狀態。本 skill 將其列為本機狀態；根目錄既有 `.claude/*` 已擋下，本輪只補帳本與回歸案例，不新增同義規則 | 官方 CHANGELOG 2.1.273＋五版 Git 邊界實測 | 2026-09-21 | claude-code 2.1.273 修復紀錄 | 已驗證 |
| C-108 | `~/.claude/skills/.trash/` | 停止同步後，已同步技能會移到此處且不再載入；可在 retention sweep 清除前復原。家目錄機制，不新增專案 gitignore 規則 **09-23 佐證**：官方 CHANGELOG 2.1.280 修正 manifest 列名時將技能誤移到此回收位置的行為；不是新增專案路徑，未推翻預期同步回收用途。 | 官方 skills 文件；摘錄見下 | 2026-09-21 | 文件快照 | 已驗證 |
| C-109 | `AGENTS.md`、`.claude/AGENTS.md` | Claude Code 2.1.277 起且功能可用時支援。預設目前目錄及上層沒有 `CLAUDE.md`、`.claude/CLAUDE.md` 或 `CLAUDE.local.md` 才讀 AGENTS 指令；Project instructions 可改為兩者都讀。功能受 feature flags、provider、首次升級 session、hook／內建 plugin 設定等限制，**不宣稱所有 session 都可用**。官方此節明示不讀 `AGENTS.local.md`、`AGENTS.override.md` 或 `.agents/` 下的指令檔；這不改變其他工具的行為。根目錄 `AGENTS.md` 原已放行，本輪補 `.claude/AGENTS.md` 精準例外。C-50 是 Antigravity 主張，未被本次新增支援推翻 **2026-09-22 維護者政策決定（F2）**：維持 `AGENTS.local.md` 現行未排除狀態，需依實際內容、工具用途及專案追蹤決定處理；未被 ignore 不代表建議提交。不得僅由 `.local.md` 命名推定一律排除。`AGENTS.override.md`、`GEMINI.local.md` 亦未在本輪新增排除，官方不讀取的事實與維護者追蹤政策分開記錄。 | 官方 memory 文件與 CHANGELOG 2.1.277＋五版 Git 邊界實測 | 2026-09-21 | 功能起點 2.1.277；未執行 Claude runtime | 已驗證 |

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-112 | `~/.claude/settings.json`、`~/.claude/skills/`、`~/.claude/agent-memory/`、`~/.claude/workflows/`、`~/.claude/output-styles/`、`~/.claude/plugins/`、`~/.claude/plugins/synced/` | 新接 hooks／desktop／claude-directory 來源中的使用者層設定、技能、subagent 記憶、workflow、output style 與外掛資產；預設位於家目錄，不能把同尾名推導成專案產物。這是人工位置分類，並非全都可刪或全都應忽略；`CLAUDE_CONFIG_DIR` 可改變根目錄，重定位至 repo 時需重新檢核。專案同名路徑仍依各自既有主張判定，不新增 ignore 規則 | [官方 directory](https://code.claude.com/docs/en/claude-directory.md)＋[hooks](https://code.claude.com/docs/en/hooks.md)＋[desktop](https://code.claude.com/docs/en/desktop.md)；[逐 token 分類](./rounds/2026-09-22-codex.m1.md) | 2026-09-22 | 文件快照；未執行 runtime | 已驗證 |
| C-113 | `~/.claude/debug/`、`~/.claude/history.jsonl`、`~/.claude/file-history/`、`~/.claude/paste-cache/`、`~/.claude/uploads/`、`~/.claude/plans/`、`~/.claude/session-env/`、`~/.claude/shell-snapshots/`、`~/.claude/cache/changelog.md`、`~/.claude/policy-limits.json`、`~/.claude/remote-settings.json`、`~/.claude/stats-cache.json`、`~/.claude/tasks/`、`~/.claude/usage-data/`、`~/.claude/feedback-bundles/`、`~/.claude/feedback/drafts/`、`~/.claude/plugins/.trash/`、`~/.claude/todos/`、`~/.claude/statsig/`、`~/.claude/logs/`、`~/.claude/image-cache/` | directory 頁列出的家目錄狀態、紀錄、快取、回饋與已移除外掛暫存位置；todos／statsig／logs／image-cache 明列為舊版遺留，不宣稱現行版本仍會產生。僅登記預設位置及人工分類，不推導清理安全性、保存期限或專案 ignore 規則；路徑 root 可受 `CLAUDE_CONFIG_DIR` 影響。backups、projects、skills/.trash 仍分別依 C-90、C-07、C-108 **09-23 佐證**：官方 CHANGELOG 2.1.280 記錄 Windows 背景清理對重定位此類家目錄的 symlink／junction 修正；不新增專案 ignore 規則。 | [官方 directory](https://code.claude.com/docs/en/claude-directory.md)；[逐 token 分類](./rounds/2026-09-22-codex.m1.md) | 2026-09-22 | 文件快照；未執行 runtime | 已驗證 |
| C-122 | `.claude/output-styles/` | **專案層 output style 屬團隊共用 → 應提交。** 官方 claude-directory 頁的 `.claude/output-styles/` 一節：“Put a style here if your team shares it, like a review mode everyone uses.”，同頁檔案表 `output-styles/*.md` 的 Scope 為 Project and global、Commit 欄為 ✓；output-styles 頁列出 “Project: `.claude/output-styles`”，並說明 working directory 到 repository root 之間每一層的 `.claude/output-styles/` 都會載入。五版原本只因 `.claude/*` 而排除此目錄，帳本僅登記家目錄版本（C-112），現比照 `rules/`、`agents/` 放行；名稱相近的目錄不放行。個人 style 放 `~/.claude/output-styles/`；每個人選用哪個 style 由選單寫入 `.claude/settings.local.json`（C-03，仍排除）。output style 會改寫 Claude 的指令，放行不代表內容免審。**缺口早於本次偵測**：官方表格先前即列出此項，但以不帶 `.claude/` 的相對名稱書寫，監控抽不到完整路徑；2026-11-17 頁面改寫出完整路徑才被偵測（Issue #47）。僅文件證據，未執行 Claude runtime | [claude-directory](https://code.claude.com/docs/en/claude-directory.md)；[output-styles](https://code.claude.com/docs/en/output-styles.md)；下方 2026-11-17 摘錄；五版 Git 邊界實測；Issue #47 | 2026-11-17 | 文件快照；未執行 Claude runtime | 已驗證 |

## Codex

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-10 | `.codex/*` | 擋直接子項 | 結構性 | — | — | 結構性 |
| C-11 | `.codex/config.toml` | 專案層設定覆寫，官方明示放進 repo，應提交 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-12 | `.codex/skills/` | ~~需逐案確認~~ → **不是官方 REPO 路徑**。官方 skills scope 表列的是 `$CWD/.agents/skills`、`$CWD/../.agents/skills`、`$REPO_ROOT/.agents/skills`（REPO）、`$HOME/.agents/skills`（USER）、`/etc/codex/skills`（ADMIN）—— `.codex/skills` 在該表**出現 0 次**。保留為舊版相容路徑，範本已加註；專案技能請優先用 `.agents/skills/` | 官方文件 build-skills | 2026-08-03 | — | 已驗證 |
| C-13 | `.agents/skills` | Codex 從 CWD 逐層往上掃到 repo root | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-14 | `.agents/plugins/marketplace.json` | 專案層外掛市集，官方定位為團隊共用，應提交　📌 **2026-09-10 佐證（Issue #12 同日追加訊號）**：Codex `config-reference` 新增 `marketplaces.*` 設定鍵，明載「`marketplaces.<name>.source` — Git repository location or local marketplace root directory. Use an absolute path for a local source; **the directory contains `.agents/plugins/marketplace.json`**」，並在 `sparse_paths` 補上「Include the marketplace catalog **and any local plugin directories it references**」。→ 本條**未被推翻，且被加強**：manifest 路徑不變，外掛本體確實另存於它引用的 local plugin directories。範本三段式規則與官方文字一致，**無需異動**。另注意 local 市集的 `source` 要求絕對路徑，市集根目錄可完全位於專案之外（同 C-91 情境，不產生專案層規則需求） | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-15 | `.agents/plugins/*` | 官方寫明專案層只放 `.agents/plugins/marketplace.json`，**外掛本體另存於 repo-local 目錄（如 `./plugins/`）**，不在 `.agents/plugins/` 底下。現行「放行 manifest、擋其餘」的三段式規則正確　📌 **2026-09-10 佐證（Issue #12 同日追加訊號）**：Codex `config-reference` 新增 `marketplaces.*` 設定鍵，明載「`marketplaces.<name>.source` — Git repository location or local marketplace root directory. Use an absolute path for a local source; **the directory contains `.agents/plugins/marketplace.json`**」，並在 `sparse_paths` 補上「Include the marketplace catalog **and any local plugin directories it references**」。→ 本條**未被推翻，且被加強**：manifest 路徑不變，外掛本體確實另存於它引用的 local plugin directories。範本三段式規則與官方文字一致，**無需異動**。另注意 local 市集的 `source` 要求絕對路徑，市集根目錄可完全位於專案之外（同 C-91 情境，不產生專案層規則需求） | 官方 changelog | 2026-07-30 | — | 已驗證 |
| C-16 | `.codex-plugin/plugin.json` | 外掛必備清單檔（`Every plugin is a folder with a required .codex-plugin/plugin.json manifest`）。與 C-08 同性質，若本 repo 是外掛則必須提交。現行規則不擋（正確），已補進 🟢 清單 | 官方 changelog | 2026-07-30 | — | 已驗證 |
| C-17 | `.codex/hooks.json`、`.codex/hooks/`、`.codex/rules/` | **原規則誤殺三項**：三者都是官方列出的專案層設定層（未信任專案會跳過這些 layer），屬團隊共用 → **已放行**。⚠️ **2026-08-03 更正**：先前把 `.codex/rollout.jsonl` 列為專案層 session 紀錄並加了排除規則 —— **那是錯的**。該 token 取自官方 hooks 文件中傳給 hook 的**範例 payload**（`"transcript_path": "/workspace/.codex/rollout.jsonl"`），不是真實預設路徑。實際 rollout 位於 `$CODEX_HOME/sessions/YYYY/MM/DD/rollout-<ts>-<id>.jsonl`（`CODEX_HOME` 預設 `~/.codex`），本機實查一致。誤植規則已自五版移除 | 官方文件＋Codex 實機回覆＋本機實查 | 2026-08-03 | 0.146.0-alpha.9.2 | 已驗證 |
| C-93 | `~/.codex/hooks/post_tool_use.py` | **文件範例中的使用者自撰腳本路徑，不是工具產物。** 原文出自官方 hooks 頁的 `hooks.json` 範例：`{"type":"command","command":"python3 ~/.codex/hooks/post_tool_use.py","async":true,...}`。→ 它示範的是「使用者把自己寫的 hook 腳本放在家目錄」，Codex **不會自動建立此檔**；位於家目錄且非自動產物，**無需任何專案規則**。⚠️ 與 C-17 的 `.codex/rollout.jsonl` 屬**同一類陷阱**（自文件範例抽出的 token），差別在那次的 `/workspace/` 是虛構前綴而被誤判為真實路徑，本次已先讀上下文再分類 —— **token 是線索，不是結論** | 官方文件 hooks 頁（範例 payload，非路徑規格） | 2026-08-26 | — | 已驗證 |
| C-94 | `.antigravityignore` | 官方 changelog：「Fixed `@` file path completion showing files that were in your `.antigravityignore`」，只足以證實 Antigravity 會依此檔排除 `@` 檔案路徑補全的候選。**現行範本沒有阻擋此名稱；因位置與分享定位未定，本輪維持現狀、不新增規則，五版無需異動**。⚠️ **殘留未知，勿以類比補齊**：8 個 Antigravity 官方文件來源中**僅 changelog 一處提及**，該行是修復說明而非規格；**檔案位置（專案根目錄／家目錄）、是否團隊共用、與 `.geminiignore` 的關係皆未載明**，`/docs/cli/gcli-migration` 頁全文 0 次提及 ignore。本機亦尚未出現此檔。**發現經過**：2026-08-22 偵測到的 token 因抽取器漏列長名而被截短成 `.antigravity`（見 C-95），2026-08-26 修正後才還原成正確檔名並完成有限分類 | 官方 changelog（修復說明中的附帶提及，非路徑規格）＋8 來源全文檢索 | 2026-08-26 | 2.10.0 | 已驗證 |
| C-63 | Codex 官方文件站位置 | 文件已自 `developers.openai.com/codex/*` **搬遷至** `learn.chatgpt.com/docs/*`（舊網址仍 302 導向）。監控來源已改指正式網址並補上 `build-skills`、`hooks` 兩頁 | Codex 實機回覆＋重導向實測 | 2026-08-03 | — | 已驗證 |
| C-64 | `~/.agents/skills/` | Codex 官方 USER scope 路徑；亦為 Gemini CLI 與 Copilot 的使用者層技能位置，屬**跨工具共用**。本專案安裝器原本只寫 `~/.codex/skills`（該路徑實查僅有我方寫入的內容，屬 C-48 同型的循環證據），已補上此路徑。**2026-11-26 補記**：Antigravity CLI 1.5.16 起也讀取此目錄，同名時 `~/.gemini` 內的技能優先（見下方摘錄） | 官方文件 build-skills | 2026-08-03 | — | 已驗證 |
| C-85 | Codex 的實際 skill root 清單 | **實機確認**：目前 task 登記的 root 為 `r0 = ~/.agents/skills`、`r1 = ~/.codex/skills/.system`，本技能自 `r0/ai-git-ignore-strategy/SKILL.md` 載入（實體目錄，非 symlink）。→ 2026-08-07 刪除 `~/.codex/skills/ai-git-ignore-strategy` 後**技能未消失**，該次移除安全。另確認 `.codex/skills` **父目錄未出現在 root 清單**，不應再視為現行 USER 安裝路徑（呼應 C-12；`.system/` 子目錄則確實在用，見 C-82）。⚠️ 回報者主動聲明：本輪未在 `~/.codex/skills/` 放探針技能，故**不宣稱**所有版本與啟動模式都無 legacy fallback —— 但對本次刪除的安全性，有實際載入成功可直接證明 | Codex 實機回覆＋官方 scope 表 | 2026-08-09 | Codex Desktop 26.803.5235.0／bundled runtime 0.147.0-alpha.6.5（task metadata 為 0.146.0-alpha.9.2） | 已驗證 |

## Gemini CLI

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-20 | `.gemini/*` | 擋直接子項 | 結構性 | — | — | 結構性 |
| C-21 | `.gemini/settings.json` | Workspace 設定，與 `.claude/settings.json` 同性質，應提交 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-22 | `.agents/skills/` | 為 `.gemini/skills/` 的別名，且**優先權高於**後者 | 官方文件 | 2026-07-29 | — | 已驗證 |
| C-23 | `.geminiignore`、`.aiexclude` | AI 忽略規則檔，官方明示「similar to `.gitignore`」，與 `.gitignore` 同性質 → **應提交**。現行規則不擋（正確），已補進 🟢 清單 | 官方文件 | 2026-07-30 | — | 已驗證 |
| C-24 | `~/.gemini/tmp/`（session 實際位置） | Session 存於 **家目錄** `~/.gemini/tmp/<project_hash>/chats/`，不寫入專案。專案內 `.gemini/` 以 `settings.json`、`skills/` 等共享內容為主，無需額外 cache 排除規則 **人工複驗盲區**：本條包含正向儲存位置事實；即使不寫入專案，仍須核對上游搬移，不能視為純反向主張而移出監控需求。 | 官方文件 | 2026-07-30 | — | 已驗證 |

## VS Code / GitHub Copilot

> 2026-08-03 建立。此前這個工具**完全沒有監控來源、也沒有任何主張** ——
> 但它是維護者實際使用的四個工具之一，且早有 `vscode/` 變體。

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-70 | `copilot-instructions.md`（位於 `.github/`） | 專案指令檔，由 `/init` 產生；官方列為 always-on instructions（與 `AGENTS.md`、`CLAUDE.md` 並列）→ **應提交**。現行規則不擋（正確） | 官方文件 | 2026-08-03 | — | 已驗證 |
| C-71 | `.github/prompts`、`.prompt.md` | 共享 prompt files，官方：Workspace scope 的預設位置為 `.github/prompts` → **應提交**。現行規則不擋（正確） | 官方文件 | 2026-08-03 | — | 已驗證 |
| C-72 | `.instructions.md`（位於 `.github/instructions/`） | 針對特定語言／框架／資料夾的指令檔，官方列為四種自訂檔型別之一 → **應提交**。skill 原本完全未提及 | 官方文件 | 2026-08-03 | — | 已驗證 |
| C-73 | `.agent.md`（位於 `.github/agents/`） | 自訂 agent 定義檔，官方列為四種自訂檔型別之一 → **應提交**。skill 原本完全未提及 | 官方文件 | 2026-08-03 | — | 已驗證 |
| C-74 | `~/.copilot/skills/` | 使用者層技能安裝路徑（`install.sh` 的 vscode 目標），在家目錄不影響專案 | 官方文件 agent-skills 頁 | 2026-08-03 | — | 已驗證 |
| C-75 | `.github/skills/` | Copilot 專案層技能位置之一（官方另列 `.claude/skills/`、`.agents/skills/`）→ **應提交**。現行規則不擋（正確） | 官方文件 agent-skills 頁 | 2026-08-03 | — | 已驗證 |
| C-76 | `.github/hooks/*.json` | Copilot 工作區 hooks，官方列為 Workspace 預設位置 → **應提交**（與 `.github/workflows` 同性質）。⚠️ 內含可執行指令，提交前應審查 | 官方文件 hooks 頁 | 2026-08-03 | — | 已驗證 |
| C-77 | Copilot 跨工具讀取 `.claude/`、`.agents/` | 官方明載 Copilot 會讀 `.claude/skills/`、`.agents/skills/`、`~/.claude/skills/`、`~/.agents/skills/`，以及 Claude 格式的 `.claude/settings.json`、`.claude/settings.local.json`（hooks）。**`.claude/` 並非 Claude Code 專屬** —— 繼 C-60 的 `.agents/` 之後，`.claude/` 同樣是跨工具目錄。`.claude/skills/*` 的 scoped allowlist 因此同時影響 Copilot **2026-09-24 hooks 範圍補註**：透過 VS Code **Local harness** 載入上述 Claude 格式 hooks 設定時，需 `chat.useClaudeHooks`（預設關閉），並受 Local 執行開關與 workspace trust 等條件控制；Agent Host 的各 harness 另有實作，事件／payload／matcher 不保證相容。本限制只修飾 hooks 相容功能，不能套到前述 skills 讀取。來源：[VS Code hooks](https://code.visualstudio.com/docs/copilot/customization/hooks)，文件證據，未執行 runtime。 | 官方文件 agent-skills／hooks 頁 | 2026-08-03 | — | 已驗證 |
| C-84 | Copilot「Agent Host」的使用者層讀取位置 | 官方：「When Agent Host is enabled, the agent reads user-level customizations from harness-agnostic folders like `~/.copilot` (Copilot) and `~/.claude` (Claude), rather than from your VS Code profile user data.」→ **非預設**（"when enabled"），且**全屬家目錄，無專案層路徑** → **本 skill 無需新增任何 `.gitignore` 規則**。⚠️ 但影響安裝決策：本頁**未提及 `~/.agents`**（該路徑的依據來自 agent-skills 頁，見 C-77）。2026-08-07 我方已移除 `~/.copilot/skills` 的複本 —— 即使 Agent Host 情境下 `~/.agents/skills` 未被讀取，`~/.claude/skills` 仍留有本技能（claude 變體），故移除不致使技能消失。仍待 Copilot 實機確認實際載入來源（見 2026-08-04 交接包） | 官方文件 customization overview（**由排程監控於 2026-08-06 自動偵測**） | 2026-08-07 | — | 已驗證 |
| C-79 | 跨工具共用路徑 vs 逐工具變體 | `~/.agents/skills/` 由 Codex（C-64）、Gemini CLI（C-22）、Copilot（C-77）共同讀取；`~/.claude/skills/` 由 Claude Code **與 Copilot** 共同讀取（C-77）。本 skill 提供逐工具變體，**放進共用路徑會讓其他工具讀到不屬於自己的工具名**。Codex 官方文件明載同名技能不合併。⚠️ **2026-08-09 更正依據**：原記「實查本機：Copilot 同時看得到兩份同名技能」—— 那是**由「兩個目錄都存在」推論的，不是 catalog 觀察**，與 C-48、C-74 同型的循環證據。Copilot 實機回覆顯示：兩份同名實體複本（`~/.agents` generic ＋ `~/.claude` claude）在 active session 的 catalog 中**只出現一個項目**，來源為 `.agents`（見 C-86）。→ **結論不變，理由改為更強的版本**：同名時哪一份勝出**沒有已驗證的規則**，把工具專屬變體放進共用路徑等於擲骰子，故一律放 `generic` 變體（與上游 `uipro init --ai universal` 同解法）。**2026-11-26 補記**：Antigravity CLI 1.5.16 起也讀取 `~/.agents/skills/`，官方明載同名時 `~/.gemini` 內的技能優先 —— 這是第一個有官方明文勝出規則的讀取方。安裝器同時把 antigravity 變體裝進 `~/.gemini/config/skills/`，所以 Antigravity CLI 用到的是自己的變體；若只安裝 codex 目標，則會載入 generic 變體。結論不變（見下方摘錄） | 帳本交叉推導；原「本機實查」部分已由 C-86 更正 | 2026-08-09 | — | 已驗證 |
| C-86 | Copilot 的實際 skill catalog 來源 | **實機確認**：active agent host 注入的 skill catalog 直接列出 `C:\Users\LdsFi\.agents\skills\ai-git-ignore-strategy\SKILL.md`（generic 變體），不是來自工作區或 `.copilot/skills/`。→ 2026-08-07 移除 `~/.copilot/skills/` 後**技能未消失**，該次移除安全。⚠️ **重要且推翻我方原依據**：檔案系統有**兩份**同名實體技能（`~/.agents` generic ＋ `~/.claude` claude），但 catalog **只出現一個項目**，來源為 `.agents` —— C-79 原稱「Copilot 同時看得到兩份」是由目錄存在推論的，非 catalog 觀察，已更正。⚠️ 但**不可反向外推**：回報者明確指出「不能據此推論 Copilot 不掃 `~/.claude/skills/`，也不能推論 `.agents` 永遠優先」；官方文件列出三條 Personal 路徑（`~/.copilot`、`~/.agents`、`~/.claude`）卻**未定義同名 collision 的優先順序**，runtime log 亦無 discovery／dedup 事件。本輪未建立探針技能、未重載 VS Code 做破壞性實驗，故**同名優先權維持未驗證**。另更正一項措辭：`~/.copilot/` 父目錄仍存在（其下有 `ide/*.lock`），只有 `skills/` 子目錄被移除；`~/.copilot/skills/` 亦**非**無效或廢棄路徑，官方仍列為 Personal skill 位置 | Copilot 實機回覆（active agent host catalog）＋本機實查 | 2026-08-09 | VS Code 1.125.1／Copilot Chat 0.53.1（build 1） | 已驗證 |
| C-78 | `User/workspaceStorage/<workspace-id>/`、`User/globalStorage/github.copilot-chat/`（均相對於 VS Code user-data root） | VS Code Copilot Chat 的 session、transcript、debug log、editing state 與 tool-embeddings cache 寫入 **VS Code user data**，不是 repository。active session 實查確認 workspace storage 對應目前 repo、其下出現 `chatSessions/`、`chatEditingSessions/`、`GitHub.copilot-chat/transcripts/`、`GitHub.copilot-chat/debug-logs/`；同時 repo Git 狀態沒有新的 Copilot runtime 檔。**不應新增專案層 `.copilot/`、cache、log 或 session ignore 規則。** **人工複驗盲區**：包含正向的 user-data 路徑及 runtime 行為；上述日期／版本是證據範圍，不能因不在 repo 就省略後續複驗。 | [Windows 實機回覆](./rounds/2026-08-03-vscode-copilot.reply.md)＋已安裝 extension package | 2026-08-03 | VS Code 1.125.1／Copilot Chat 0.53.1 | 已驗證 |

## Cursor（已移出維護範圍）

> 🚫 **2026-08-03 移出**：維護者未使用 Cursor，為降低維護負擔已自五版範本移除
> `.cursor/*` 相關規則、自監控來源移除 `cursor.com/docs`。
> 下列三條**保留作為歷史紀錄**（帳本原則：不刪除，只改狀態）。
> 若日後要重新納入，規則與依據可直接由此還原。

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-30 | `.cursor/*` | 擋直接子項 | 結構性 | — | — | 移出範圍 |
| C-31 | `.cursor/rules/` | 團隊規則，官方建議 commit | 官方文件 | 2026-07-29 | — | 移出範圍 |
| C-32 | `.cursor/rules/imported/` | Cursor 會自其他 repo pull and sync 規則並放到 `.cursor/rules/imported/<repoName>`，屬可重新取得的鏡像 | 官方文件 | 2026-07-29 | — | 移出範圍 |

## Antigravity

> ✅ **2026-08-03 更正**：Antigravity **有完整的官方文件站**（80+ 頁），
> 涵蓋 `/docs/skills`、`/docs/subagents`、`/docs/hooks`、`/docs/rules-workflows`、
> `/docs/plugins`、`/docs/cli/*`、`/docs/ide/*` 等。
>
> ⚠️ 先前判定「沒有公開文件站」**是錯的** —— 當時只測了索引頁 `antigravity.google/docs`
> 拿到 345 bytes 的 stub 就下結論，沒有跟著頁面連結往下追。實際文件在 `/docs/<section>` 之下。
>
> 產品家族為 **Antigravity 2.0**（套件版本）下轄 **Antigravity CLI**（`agy`，自身版本 1.x）、
> **Antigravity IDE**、**Antigravity SDK**；官方另有 `/docs/cli/gcli-migration`
> 說明如何自 Gemini CLI 遷移過來。這解釋了先前 `2.4.3` 與 `agy --version 1.0.13` 的差異 ——
> 兩個都是真的版本號，分屬套件與 CLI 元件。
>
> 已於 2026-08-03 納入 7 個官方文件來源，本區原本 6 條監控盲區**全數消除**。

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-40 | `.agents/*` | 擋直接子項 | 結構性 | — | — | 結構性 |
| C-41 | `.agents/AGENTS.md` | **以下為 agy 1.0.13／當時受檢環境的歷史觀察，不是現行版本的無條件結論。2026-09-24 現行文件與政策見 C-115。** ~~專案級設定，應提交~~ → **不存在**；Antigravity 只讀根目錄的 `AGENTS.md`。**2026-08-04 白名單規則已自五版移除**：agy 1.0.13 二進位中 `{workspace}/.agents/` 的路徑模板完整清單只有 `skills`、`agents`、`ORIGINAL_REQUEST.md` 三條，本條不在內；本機五個實際專案的 `.agents/` 亦 0 次出現。原先保留為「防禦性白名單」，但為不存在的路徑留規則會讓讀者誤以為該路徑有效 —— 同 `.codex/rollout.jsonl` 的處置 | 實機＋維護者複驗 | 2026-08-04 | 1.0.13 | 被取代→C-115 |
| C-42 | `.agents/settings.json` | **以下為 agy 1.0.13／當時受檢環境的歷史觀察，不是現行版本的無條件結論。2026-09-24 現行文件與政策見 C-116。** ~~專案級設定，應提交~~ → **不存在**；專案設定實存於 `~/.gemini/config/projects/<uuid>.json`。**2026-08-04 白名單規則已自五版移除**：agy 1.0.13 二進位中 `{workspace}/.agents/` 的路徑模板完整清單只有 `skills`、`agents`、`ORIGINAL_REQUEST.md` 三條，本條不在內；本機五個實際專案的 `.agents/` 亦 0 次出現。原先保留為「防禦性白名單」，但為不存在的路徑留規則會讓讀者誤以為該路徑有效 —— 同 `.codex/rollout.jsonl` 的處置 | 實機＋官方 changelog（雙重佐證） | 2026-08-04 | 1.0.13 | 被取代→C-116 |
| C-43 | `.agents/settings.local.json` | ~~個人本機設定~~ → **不存在**，係誤類比 Claude Code；規則已移除 **否定結論僅限 agy 1.0.13 與當時受檢環境；本輪未取得新反證，不推定所有後續版本都不存在。** | 實機＋維護者複驗 | 2026-07-29 | 1.0.13 | 已驗證 |
| C-44 | `.agents/hooks.json` | 工作區層級 hooks；**會合併多個 hooks.json 檔**（二進位字串 `loaded %d named hooks from %d hooks.json file(s)` 為複數）。信任狀態以工作區絕對路徑為 key 存於家目錄 `~/.gemini/trusted_hooks.json` —— 此設計意味 hooks 定義可來自他人 commit 的 repo，故**屬可共享檔**；是否提交屬專案決策，非待驗事實 | 二進位字串分析＋`trusted_hooks.json` 結構 ；2026-09-21 補官方 hooks.md 的工作區位置佐證（見下方摘錄，不追加 precedence 推論） | 2026-07-30 | 1.0.13 | 已驗證 |
| C-45 | `.antigravitycli/` | 舊版工作區對應檔，現行版本不再產生；規則保留供舊專案 | 官方 changelog＋實機 | 2026-07-29 | 1.0.13 | 已驗證 |
| C-46 | `.agent/` | 舊版佈局的專案工作區暫存，現行版本不再產生；規則保留供舊專案 | 實機＋維護者複驗 | 2026-07-29 | 1.0.13 | 已驗證 |
| C-47 | `~/.gemini/config/skills/` | **Antigravity CLI** 的全域 skills 路徑（官方 `/docs/skills`）；實查含工具自身的 `.datacloud_skills_manifest` 與 22 個內建技能。與 C-48 的 IDE 路徑並存  **2026-09-21 被取代→C-110；原文保留供追溯。** | 官方文件＋實機 | 2026-08-03 | 2.x | 被取代→C-110 |
| C-48 | `~/.gemini/antigravity/skills/` | ~~死路徑，已不掃描~~ → **是 Antigravity IDE 的全域 skills 路徑，仍然有效**。官方 `/docs/ide/skills` 與 `/docs/skills` 兩頁文字幾乎相同，只差一行：IDE 用 `~/.gemini/antigravity/skills/`、CLI 用 `~/.gemini/config/skills/`，**兩者並存而非新舊關係**。2026-07-30 的探針實驗是在子代理（CLI 情境）跑的，只證明「CLI 不讀這條」，卻被推論成「沒人讀」—— **實驗範圍比結論窄**。安裝器已還原雙路徑寫入  **2026-09-21 被取代→C-111；原文保留供追溯。** | 官方文件 `/docs/ide/skills` | 2026-08-03 | 2.x | 被取代→C-111 |
| C-49 | Antigravity 對話紀錄位置 | 在家目錄 `~/.gemini/antigravity/conversations/`（實查 21 項）與 `~/.gemini/antigravity-cli/conversations/`（1 項），**不寫入專案** | 實機＋維護者複驗 | 2026-07-29 | 1.0.13 | 已驗證 |
| C-50 | `AGENTS.md`（根目錄） | Antigravity 已支援讀取，與 `GEMINI.md` 並列 2026-09-24 文件另外列出目錄層與 `.agents/` 內規則（C-115），不推翻本條根目錄的正向事實，也不表示只讀根目錄。 | 官方 changelog＋實機 | 2026-07-29 | 1.0.13 | 已驗證 |
| C-51 | 技能觸發語法 | `@skill-name` **已不適用**；技能由 Agent 依任務自動掃描載入 | 實機（回報） | 2026-07-29 | 1.0.13 | 已驗證 |
| C-52 | 專案目錄自動產生物 | ~~不在專案目錄產生任何 cache／log~~ → **回報有誤**：對話紀錄確實在家目錄，但 agent 會寫入 `.agents/ORIGINAL_REQUEST.md`（見 C-55） | 二進位字串分析**推翻**回報結論 | 2026-07-30 | 1.0.13 | 已驗證 |
| C-54 | `.agents/agents/<name>/agent.json` | 工作區層級自訂子代理定義。**2026-08-07 起範本預設不放行（白名單改為註解狀態）** —— 路徑事實明確，但「該不該提交」的依據是內容推測而非官方明文，故交由開發者確認後啟用。依據為二進位中的**明確路徑模板**：`{workspace}/.agents/agents/{agent_name}/agent.json`（另有全域對應 `{appDataDir}/agents/{agent_name}/agent.json`）—— 不是類比、也不只是架構對稱。`writing agent.json`／`marshaling agent.json` 顯示為使用者發起的持久化宣告，執行期狀態另有去處（C-56 與家目錄 `brain/`）。**殘留未知**：實體檔案內容尚無人目視，且本機五個實際專案的 `.agents/` 皆未出現 `agents/`（工具支援但使用者未用過）。**2026-08-09 Antigravity 回覆後仍維持註解狀態**：欄位結構已由二進位 protobuf 定義佐證為純角色宣告（C-87），但依 2026-08-07 確立的門檻，白名單要「啟用」需**官方明文定位為團隊共用**；欄位性質證明的是內容，不是官方的分享定位，且 (a) 無人目視實體檔案、(b) 「目錄下還有沒有其他檔案」仍未回答、(c) 實際 key 命名未定。為單一條目破例會讓該門檻失效 | 二進位字串分析（明確路徑模板） | 2026-08-04 | 1.0.13 | 已驗證 |
| C-55 | `.agents/ORIGINAL_REQUEST.md` | agent 會把使用者訊息**逐字**附加至此檔（含 UTC 時間戳），亦有 `.agents/<agent_folder>/ORIGINAL_REQUEST.md` 變體。**屬敏感內容，必須排除** 本輪保留 1.0.13 二進位證據，未重跑 runtime。monorepo 子目錄 `.agents/` 的同名檔防禦政策另列 C-117，不把規則驗證誤當實際寫入證據。 | 二進位字串分析 | 2026-07-30 | 1.0.13 | 已驗證 |
| C-56 | `.agents/<type>_<milestone>[_<N>][_gen<N>]/` | 子代理在**專案內**建立的工作目錄命名規則（二進位字串），內含 `ORIGINAL_REQUEST.md` 等記錄。已被 `.agents/*` 完整涵蓋 | 二進位字串分析 | 2026-07-30 | 1.0.13 | 已驗證 |
| C-80 | Antigravity 的 worktree 處理 | 2.5.0 changelog 提到「environment selector 記住上次使用的 worktree」「側欄可依 worktree 排序」，但二進位中 worktree 相關字串全是 git 操作（`gitdir:`、`rev-parse`、`worktree list`、`repo root`），查無 `.agents/worktree*` 或 `~/.gemini/*/worktree*`。→ **Antigravity 讀取標準 git worktree，不自建工具管理的 worktree 目錄**，與 Claude Code 的 `.claude/worktrees/`（C-09）不同，**本 skill 無需為其新增規則** | 官方 changelog＋二進位字串分析 | 2026-08-04 | 2.5.0 | 已驗證 |
| C-87 | `.agents/agents/<name>/agent.json` 的欄位結構 | Antigravity 回覆**誠實聲明無實機資料**（agy 1.0.13 為 headless，該檔通常由桌面端 GUI「Create New Agent」建立或人工編寫），並提供一份社群 schema。**維護者以二進位獨立複驗，結果比回覆自身的依據更強**：`customAgentSpec`(7)、`systemPromptSections`(2)、`toolNames`(4)、`customAgent`(15) 皆存在，且是 **protobuf 訊息定義**而非零星字串 —— 例：`protobuf:"bytes,2,opt,name=custom_agent_spec,json=customAgentSpec,proto3"`。欄位集合為 `name`／`displayName`／`description`／`hidden`／`customAgentSpec{customAgent{systemPromptSections, toolNames}}`，**全屬靜態角色宣告**，無 session／時間戳／對話等執行期欄位。→ 支持「性質適合提交」。⚠️ **仍不足以啟用白名單**（見 C-54）：(1) **無人目視過實體檔案**；(2) 交接包 Q3「目錄下還有沒有其他檔案」回覆自陳「無法由系統生成結果斷定」＝**未回答**；(3) **新發現的未決點** —— Go 結構標籤是 `json:"custom_agent_spec,omitempty"`，以 `encoding/json` 封送會輸出 **snake_case**，`customAgentSpec` 只是 protobuf JSON 名。回覆給的 camelCase schema 可能取自 protobuf JSON 形式而非磁碟實際內容，**實際 key 命名未定**。另：二進位有 `creating agent directory`、`writing agent.json`、`marshaling agent.json` 與 9 處 `AgentsCreatePath`，顯示寫入機制存在，但查無對應的使用者層子命令字串 | Antigravity 回覆（社群 schema，自陳無實機）＋維護者二進位複驗（protobuf 定義） | 2026-08-09 | agy 1.0.13 | 已驗證 |
| C-81 | `.agent/skills/<name>/` | 舊佈局的專案技能目錄。**官方向後相容只明載 `.agent/rules`**（見 C-57），**未提及 skills**；現行 agy 1.0.13 二進位對 `.agent/` 0 命中。本條規則的真實依據是**實地觀察**：`PM-tools-Dashboard-docker` 存在 `.agent/skills/ui-ux-pro-max/`，由第三方安裝器（`uipro init --ai antigravity`）寫入，非 Antigravity 自身產生。⚠️ 依此，規則的正當性是「使用者刻意放的技能應提交」，**不是**「工具會讀這個路徑」—— 後者無依據，勿據以推論。範本已加註，無此目錄的專案可整組刪除 | 實地觀察（第三方安裝器產物）＋二進位反證 | 2026-08-04 | 1.0.13 | 被取代→C-114 |
| C-82 | `~/.codex/skills/.system/` | Codex **內建系統技能**的存放處（含 `.codex-system-skills.marker`，底下有 `imagegen`、`skill-creator`、`review-agent` 等）。意義：`~/.codex/skills/` 這個目錄**永遠存在**，不論使用者有沒有裝過第三方技能。⚠️ 因此安裝器判斷「舊版相容路徑要不要續寫」時，**不能用「目錄是否存在」當判準** —— 否則使用者手動刪掉的舊複本會在下次安裝時復活。判準已改為「該目錄裡是否已有本專案裝過的技能」 | 本機實查 | 2026-08-04 | 0.146.0-alpha.9.2 | 已驗證 |
| C-57 | `.agents/rules/`、`.agent/rules/` | 工作區／目錄層的共享規則目錄，五版放行。09-24 官方 Rules 文件列出 `.agents/rules/*.md` 及相容的 `.agent/rules/*.md`；巢狀 rules 須以 `.agents/rules.json` 登記（C-115），不能把 Git 放行當作工具一定載入。08-03 舊 rules-workflows 文件的證據保留於歷史交接。 | [官方 Rules](https://antigravity.google/docs/rules.md)；原 `/docs/rules-workflows` 已搬頁 | 2026-09-24 | 現行文件快照；未執行 runtime | 已驗證 |
| C-58 | `.agents/mcp_config.json` | 工作區層級 MCP server 定義，官方：「Workspace servers: `.agents/mcp_config.json`」（全域版為 `~/.gemini/config/mcp_config.json`）→ **應提交（已放行）**。原被 `.agents/*` 誤殺 | 官方文件 `/docs/cli/gcli-migration` | 2026-08-03 | 2.x | 已驗證 |
| C-59 | `~/.gemini/config/sidecars/`、`~/.gemini/config/plugins/<name>/sidecars/` | Sidecar 設定檔為 **`sidecar.json`（單數）**，官方明載只有這兩個位置、**都在家目錄**；專案層無此概念 → 本 skill **無需新增規則**。2026-08-03 回報曾稱專案 `.agents/` 下可能有 `sidecars.json`，經查二進位與官方文件皆無，不予採納 | 官方文件 `/docs/sidecars` | 2026-08-03 | 2.x | 已驗證 |
| C-110 | `~/.gemini/config/skills/`、`~/.gemini/antigravity-cli/skills/` | **2026-10-01 CLI 1.2.14 隔離實測**：名稱獨特的 `config/skills/` 探針可載入；`antigravity-cli/skills/` 探針在同輪測試未載入。隨機碼、實際 view_file 路徑、陰性與移除對照一致；限本版本、此 Windows 帳號與 `agy -p --mode plan`，不推論同名 precedence、app／IDE 或所有版本。installer 已覆蓋本輪可載入的 config 位置，無需改路徑。**09-21／09-24 當時的疑點與狀態（歷史原文）：** 取代 C-47 的無條件 CLI 路徑結論。現行 skills 文件將 CLI 全域技能寫成 `antigravity-cli/skills/`；歷史 CLI changelog 卻曾將全域 agents／plugins 的位置修正至 `config/`。這些是相關子系統的證據，**不是對現行 skills discovery 的直接驗證**。09-21 取證的 changelog 至 1.2.7，仍不足以證實哪個 skills 路徑會載入；狀態有疑，需記錄版本與 active catalog 的雙位置探針。安裝器先不改 **2026-09-24 相關資料點**：[Rules 的 CLI 段落](https://antigravity.google/docs/rules.md) 列 `~/.gemini/antigravity-cli/rules/`、`~/.gemini/antigravity-cli/plugins/`，一般／CLI 段落亦列 `config/rules/`；前兩者已在舊 rules baseline，並非新 token。1.0.2 plugins 安裝到 `config/` 的 changelog 與現行 plugins 文件仍需實查釐清；不同子系統、版本與並存路徑不能直接合併成現行 skills discovery 的確定結論。C-110 維持有疑，installer 不變。 | 官方 skills 文件＋CLI CHANGELOG 1.1.0、1.0.2；見下方摘錄與計畫；[CLI 實測紀錄](./rounds/2026-10-01-codex.c110-runtime.md)／[逐檔證據](./rounds/2026-10-01-codex.c110-runtime-evidence.json) | 2026-10-01 | agy CLI 1.2.14／Windows／print plan；GUI 未驗 | 已驗證 |
| C-111 | `~/.gemini/config/skills/`、`~/.gemini/antigravity/skills/` | 取代 C-48 對 IDE 路徑的現行描述：官方整合後的 IDE 分頁以 `config/skills/` 為全域位置，並明示舊 `antigravity/skills/` 仍支援。此列只確認官方文件的現行說法；未驗證兩位置同名時的 precedence，不以目錄存在推論載入。舊 `/docs/ide/skills` 已是 meta-refresh 頁，來源遷移另列 plan | 官方 skills.md 的 Antigravity IDE skill locations | 2026-09-21 | 文件快照；未執行 IDE runtime | 已驗證 |

> 📌 **版本編號說明**（2026-08-03 更正）：Antigravity 有**兩套版本號** ——
> 產品版本走 2.x（changelog 的發行表：`2.4.3 July 28, 2026`、`2.3.1`、`2.3.0`⋯，最新 2.4.3），
> 而 `agy --version` 回傳的 `1.0.13` 是 CLI 執行檔自身的版號。
>
> ⚠️ 先前（2026-07-30）曾據 `agy --version` 與本機設定檔查無 `2.0` 字串，判定「1.x／2.0」標籤
> 無可觀察依據 —— **該判定有誤**。當時只查了本機檔案與二進位，卻沒查**已在監控清單中的
> changelog**，那裡就有正式的版本表。產品確實有 2.x 世代，回報自稱「2.0」並非杜撰。
>
> 路徑標籤仍維持「現行全域佈局／遷移前佈局」，但理由與版本無關：
> `~/.gemini/config/.migrated` 是可直接觀察的分界證據，比版本號更貼近實際行為（C-47、C-48）。
>
> 上述版號與「次版號跳動即告警」屬 2026-08-03 歷史快照。現行監控採 **major 門檻**；
> 2026-09-30 changelog 修復只解析產品區段，CLI／SDK／IDE 不混入此版本欄，見下方本輪補證與 README。

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-114 | `.agent/skills/`、`.agents/skills/` | 取代 C-81 的「官方未提及 skills」現行判斷。2026-09-22 官方整合 skills 頁明示預設使用 `.agents/skills` 並相容 `.agent/skills`；此段為總述，未逐 surface 說明版本或優先序，因此不能代替各 runtime 的 discovery 實測。保留 C-81 的 agy 1.0.13 歷史取證。五版既有 `.agent/skills/` 規則不變，只修正依據註解；09-22 當時 CLI 全域路徑 C-110 有疑；10-01 限定 CLI 實測見 C-110／G5 | [官方 skills](https://antigravity.google/docs/skills.md)；SHA 與 surface 核對見 [M1](./rounds/2026-09-22-codex.m1.md) | 2026-09-22 | 文件快照；未執行 runtime | 已驗證 |

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-115 | `.agents/AGENTS.md`、`.agents/GEMINI.md`、`.agents/rules.json` | 取代 C-41 的無版本限制否定。現行官方 Rules 的一般目錄層段落列出前兩檔；`rules.json` 可登記巢狀 rules 與共用設定，未登記的巢狀 `.md` 不在預設平坦掃描範圍。五版精準放行三檔。**分享殘留風險**：官方範例用 `../` 引用共用規則，須核對實際解析位置與隊友環境可用性；`../` 本身不保證指 repo 外。若內容含私人絕對路徑，提交前調整或精準排除，不把放行當成整份適合分享的保證。**只驗證文件及 Git 規則，未驗證各 surface／版本 runtime；歷史觀察保留 C-41。** | [官方 Rules](https://antigravity.google/docs/rules.md)＋五版 Git 邊界測試；來源指紋與分類見 [09-24 實作](./rounds/2026-09-24-codex.rules-followup-implementation.md) | 2026-09-24 | 文件快照（產品 2.17.0 時期）；未執行 runtime | 已驗證 |
| C-116 | `.gemini/config.json` | 取代 C-42 的無版本限制否定。產品 2.17.0 公告說 repository customization 改讀此檔，舊 `.agents/settings.json` 不再讀取；不推定中間版本或 CLI 1.x 支援情況。公告提到 `personal_customization_dir`，完整內容未必適合共享，因此五版預設排除，提供註解式 opt-in；先看內容及專案分享政策。**不新增巢狀 config 排除**：本輪只有 repo 根目錄用途依據；與 C-117 已有逐字 prompt 性質證據的防禦政策不同，不為形式對稱擴大規則。 | [官方 changelog 2.17.0](https://antigravity.google/changelog)＋五版預設／opt-in Git 邊界測試 | 2026-09-24 | 產品 2.17.0 文件；未驗證 CLI／runtime | 被取代→C-124 |
| C-124 | `.gemini/config.json` | **取代 C-116 的預設排除 → 五版預設放行。** 官方 Customization discovery 頁的〈Personal folders in a shared repository〉一節：“Some teams keep a folder for each person inside a shared repository. To make Antigravity load each person’s customizations from their own folder, add a `.gemini/config.json` file at the repository root”，範例 `{"personal_customization_dir": "people/{user}"}`；`{user}` 由各人執行時的 `USER`（Windows 為 `USERNAME`）或 OS 帳號名稱展開，路徑自 repo 根目錄解析、讀取其中的 `.agents/`。檔案內容因此是共用模板，不是某個人的路徑；不提交的話隊友讀不到，功能靜默失效。C-116 的兩個顧慮都已由官方回答：①「可能含個人路徑」→ 官方設計用 `{user}` 模板；②「不能外推 CLI」→ 該頁標明適用 Antigravity App、CLI、IDE extensions（VS Code、Visual Studio、Eclipse）與 Antigravity IDE。**防呆**：只用 `{user}` 模板、不寫死某個人的路徑（寫死等於把一個人的路徑釘進共用 repo）；個人資料夾名稱要與各人帳號一致，否則展開後對不上，同樣靜默失效；提交前先看內容。**優先序**：個人資料夾內的自訂優先於專案自己的 `.agents/`（官方〈Which customization wins〉：同名技能或自訂 agent 衝突時，repo 內個人資料夾排第 1 順位，其次才是 workspace），是設計而非缺陷。`.gemini/config.json.bak` 等變形仍排除；不新增子目錄規則（沿用 C-116 的判斷）。這段說明最晚在 2026-11-10 已出現在同一頁（`3d8eb0c` 的測試快照與 `0c3fb68` 的基準線都記錄了此 token），當時查證 C-120／C-121 時未回頭檢討 C-116。僅文件證據，未執行 runtime | [Customization discovery](https://antigravity.google/docs/customization-discovery.md)；下方 2026-12-15 摘錄；五版 Git 邊界實測；Issue #60 | 2026-12-15 | 官方文件（App／CLI／IDE extensions／IDE）；非 runtime | 已驗證 |
| C-117 | 防禦性追蹤政策（非外部路徑主張） | 範例：`apps/web/.agents/ORIGINAL_REQUEST.md`、`apps/web/.agents/x/ORIGINAL_REQUEST.md`。 **防禦性追蹤政策，非 runtime 寫入主張**：C-55 的逐字 prompt 性質與現行目錄層 `.agents/` 用途，支持用 `**/.agents/**/ORIGINAL_REQUEST.md` 排除同名檔。未取得工具在 monorepo 子目錄寫入的證據。保留根目錄兩條既有防護；啟用 rules／skills／plugins／agents 白名單時亦應排除 prompt。`docs/ORIGINAL_REQUEST.md`、相似目錄及 `.example` 檔不受此規則影響。 | C-55 歷史證據＋C-115 文件範圍＋五版 Git 邊界與 opt-in 測試 | 2026-09-24 | 政策／Git 實測；子目錄寫入未驗 | 已驗證 |

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-118 | `.agents/skills/` | **Antigravity CLI 1.2.10 文件的載入語意**：公告以此目錄作對照，說明 `skills.json`、`rules.json`、`agents.json`、`plugins.json` 的目錄登記改成只載入直接子項；巢狀項目須以 `include_only` 指定。這些單獨檔名不推導成完整路徑；Git 放行不等於 runtime 會遞迴探索。僅驗證公告，未執行 CLI；不修改五版範本。`.agents/skills.json` 的位置與分享政策另由 #21 處理 | [官方 changelog CLI 1.2.10](https://antigravity.google/docs/changelog.md)；下方短摘錄及 [本輪紀錄](./rounds/2026-09-29-codex.changelog-recovery-implementation.md) | 2026-09-30 | CLI 1.2.10 公告；非 runtime | 已驗證 |

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-119 | `.agents/skills.json` | agy 1.2.14 內嵌官方文件明示此為團隊可提交的技能登記檔，entries 的 path 可指 repo 內共用技能目錄。五版精準放行此檔；不類推 agents.json／plugins.json。path 可為絕對、家目錄或 repo 相對參照，分享前逐一核對解析後位置與隊友可用性；允許追蹤不等於自動適合分享。此列先確認版本限定的文件定位／分享依據；實際載入另見 G5 CLI 實验，不推論 app／IDE 或跨版本。 **G5 補證（CLI 1.2.14）**：暫存 Git repo 的非預設 `tools/probe-skills/` 內探針，未登記時不可用；依上述 schema 登記後回傳唯一隨機碼並 view_file 該 repo 內 SKILL.md；移除 registry 後不可用。只驗 repo 相對 entries.path 的此案例，未驗 `include_only`、絕對／家目錄參照或其他 surface。 | agy update 官方更新器驗證成功；agy.exe SHA256 `07f7ed55654b7066886c7390d3f5e245dbe4ede425c005909342cfc90333f2f8`；完整路徑 byte offsets 58359752、58360081，見 [D1 紀錄](./rounds/2026-10-01-codex.batch-d-implementation.md)；[G5 實測](./rounds/2026-10-01-codex.c110-runtime.md) | 2026-10-01 | agy CLI 1.2.14 文件／Git 邊界／repo 相對 registry runtime | 已驗證 |
| C-120 | `.agents/plugins.json` | **補上 C-119 當時刻意不類推的另外兩個登記檔。** 官方 Customization discovery 頁把四種 discovery manifest（`skills.json`、`rules.json`、`agents.json`、`plugins.json`）並列，說明可放在專案的 `.agents/` 資料夾，並明示工作區 `.agents/` 的檔案應提交以與團隊共享 → 五版比照 `skills.json` 精準放行這兩個檔名；`.bak` 等變形仍排除。CLI 1.5.2 公告另指出 `.agents/plugins.json`／`.agents/skills.json` 的 entries 只從工作區或 repo root 內載入，以絕對路徑、`../` 或 symlink 指向外部者會被略過。放行的是登記檔本身：entries 指向的 agent／外掛目錄（外掛可含 hooks 與 MCP server）不因此放行，`.agents/agents/` 與 `.agents/plugins/*` 的既有 opt-in 不變；提交前仍須核對 entries 的解析位置與內容。僅文件證據，未執行 App／CLI 驗證載入行為。**監控見證**：changelog 逐字寫出完整路徑；Customization discovery 頁把 `.agents/` 與檔名分兩句寫，由 `check_updates.py` 的 `derived_path_notes()` 推導出完整路徑（條件與限制見 C-121） | [Customization discovery](https://antigravity.google/docs/customization-discovery.md)；[官方 changelog CLI 1.5.2](https://antigravity.google/docs/changelog.md)；下方 2026-11-10 摘錄；Issue #43 | 2026-11-10 | 官方文件（App／CLI）；CLI 1.5.2 公告；非 runtime | 已驗證 |
| C-121 | `.agents/agents.json` | 與 C-120 同一依據、同一判定（五版精準放行；只放行登記檔本身，`.agents/agents/` 的既有 opt-in 不變），獨立成列是因為見證方式不同。**監控見證為推導，非官方逐字路徑**：官方頁面只以單獨檔名 `agents.json` 書寫，沒有任何來源逐字含此完整路徑。`derived_path_notes()` 只在 Customization discovery 頁**同時**出現「manifest 放在 `.agents/` 資料夾」與 manifest 檔名清單這兩句時，才把清單內的檔名接到 `.agents/` 之下；任一句被改寫或移除、或檔名自清單消失，token 即以「消失」告警，交人工複核。與 C-118「單獨檔名不推導成完整路徑」不衝突：C-118 針對未交代位置的公告，此處位置為同頁明文。推導限定此單一來源：changelog 中外掛根目錄的 `agents.json` 是另一個檔案，不可當作見證。僅文件證據，未執行 App／CLI 驗證載入行為 | [Customization discovery](https://antigravity.google/docs/customization-discovery.md)；下方 2026-11-10 摘錄；Issue #43；PR #44 review | 2026-11-10 | 官方文件（App／CLI）；非 runtime | 已驗證 |

### 2026-09-30 changelog 補證（保留歷史與未決項）

取證來源：[整合 changelog](https://antigravity.google/docs/changelog.md)，正文 hash 及逐 token 比較見 [實作紀錄](./rounds/2026-09-29-codex.changelog-recovery-implementation.md)。三個新增 token 在其他來源已有對應，這次分類關注新增公告的語意。

- **C-54／C-87**：CLI 1.2.11 的 `.agents/agents/` 修復摘錄為 “not being found or selectable”，涉及 Desktop 建立／信任的工作區、指定 agent 與 headless 等情境。此為現行 discovery 修復的相關文件證據，不能補證 agy 1.0.13 歷史 JSON 欄位、目錄完整內容或官方團隊分享定位；註解式白名單維持。
- **C-118**：CLI 1.2.10 的目錄登記摘錄為 “only the items directly inside the directory”。巢狀內容可能需要 `include_only`，此語意變更不能只靠路徑 token 集合監控，需人工追蹤。
- **C-110 相關資料點**：CLI 1.2.11 說直接放在 `~/.gemini/config/plugins`、且 MCP 需要設定變數的外掛 “starts disabled until you enable it”。屬家目錄 plugins 啟用政策，不是 skills discovery 或實際載入驗證；**09-30 當時 C-110 維持有疑、installer 不變；10-01 CLI 實測另見 G5**。

## 跨工具

| ID | 路徑 | 主張 | 依據 | 取證日 | 版本 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-60 | `.agents/` | **非 Antigravity 專屬**，是 Codex／Gemini CLI／Antigravity 共用的跨工具目錄 | 官方文件（三方交叉） | 2026-07-29 | — | 已驗證 |
| C-95 | 抽取器的長名與右側邊界（**非路徑主張**，故不列入監控涵蓋率） | `TOKEN_RE` 的 alternation 取**最先命中者**。2026-08-22～08-26 期間 `.antigravityignore` 因長名漏列而被存成 `.antigravity`，baseline 保存的不是官方原文檔名。第一輪已補入長名與**排序不變式**，但那只能保護清單內已知名稱；Codex 第二次複驗仍可重現 `.agentsfoo` → `.agents`、`.antigravityignore.bak` → `.antigravityignore` 等錯誤。→ dot-name 分支已補**右側邊界**：直接連接字元、連字號，或 `.` 後再接檔名字元時不得命中；單獨句尾 `.` 仍可由後處理清除。此邊界也揭露 baseline 中 5 個既有假 token：`./.codex` 來自 `./.codex-log`，4 個 `.copilot` 為完整家目錄路徑或 HTML class 的前綴殘留；已取原文上下文確認後精準移除。回歸測試同時覆蓋正向完整檔名、合法嵌套路徑、已知長名順序與 6 個未知長名負向案例 | 程式碼實測＋官方來源上下文＋回歸測試 | 2026-08-26 | — | 已驗證 |
| C-96 | 比較語彙與上下文取用（**非路徑主張**，故不列入監控涵蓋率） | **① 目錄尾斜線不構成路徑機制異動。** 2026-08-28 Issue #10 把 `.claude/skills`、`~/.claude/skills` 報成新增，實查官方 skills 頁後確認兩者各只有**一處**命中，都出自新增的指令範例「`claude plugin validate .claude/skills` for project skills or `claude plugin validate ~/.claude/skills` for personal skills」，是既有 `.claude/skills/`、`~/.claude/skills/` 的**尾斜線別名**，不是新儲存位置 → 告警比較改以 `token.rstrip("/\\")` 為鍵，**baseline 仍保存原文拼法**。C-06／C-53／C-62／C-92 均未被推翻，五版 SKILL.md 零異動。⚠️ **刻意接受的靈敏度損失（比照 D5 的取捨聲明）**：等價之後，**文件把某路徑從檔案改寫成目錄（或反之）將永遠不會告警** —— 實測 `.codexignore` → `.codexignore/` 完全無聲。判斷依據是散文中的斜線本來就不是可靠證據，且該情境機率極低；但這是**損失，不是沒有損失**。反斜線與正斜線**不**等價（`~\.claude\` vs `~/.claude/` 仍告警），目前無來源使用 Windows 表示法。另注意上游同頁常同時使用兩種拼法（全帳本 11 個 key 有雙拼法，皆為文件用語習慣），故上游日後若只留一種拼法，舊拼法會**永久留在 baseline** —— 不誤報，屬可接受殘留。**② 上下文必須取自實際 match span。** 原 `context_for()` 用 `text.find(token)`，短 token 會先命中較長路徑的子字串：Issue #10 為 `.claude/skills` 附上的竟是 `.claude/skills/deploy/SKILL.md` 那段「Custom commands have been merged into skills」，**錯的上下文會直接導向錯的分類決定**（D6 的第一步就出錯）。→ 改為走 `iter_token_matches()` 比對完整 token 後取 match span。依 C-89 驗證斷言有效：停用尾斜線等價 → 3 個測試轉紅且精確重現 Issue #10 假警報原文；還原 `find()` 實作 → 上下文測試轉紅 | 官方 skills 頁實查＋回歸測試（26 項）＋遠端 E2E run | 2026-08-28 | claude-code 2.1.250 | 已驗證 |
| C-98 | token 的前導斜線正規化（**非路徑主張**，故不列入監控涵蓋率） | **`_norm_path()` 原本只做 `rstrip("/")`，前導斜線一律留著 → 這類 token 永遠對不到任何主張。** 官方文件常以佔位符前綴書寫路徑，佔位符被 `TOKEN_RE` 切掉後只剩分隔用的 `/`：skills 頁的 `<subdir>/.claude/skills/<skill-name>/SKILL.md` 抽出來就是 `/.claude/skills/`。Issue #12 因此把一條**早已登記的 C-06 路徑**列進「帳本查無對應主張的新路徑」，讓維護者重複分類。實測 baseline 共 **13 個**前導斜線 token（跨 5 個來源），**全部** match 0 條；去掉前導斜線後**每一個**都對上既有主張（C-06／C-03／C-62／C-13／C-22／C-44／C-11／C-17）。→ 改為 `strip("/")`。⚠️ **只動主張比對，不動異動偵測**：`token_comparison_key()` 維持原樣，baseline 仍以原文拼法比對，因此「文件新增一個帶佔位符前綴的寫法」照樣會告警 —— 修的是**歸屬**，不是靈敏度。副作用經實測為純增益：涵蓋率不變（50／盲區 2／共 52），僅 C-44 多認得一個來源（antigravity/changelog） | baseline 全量重跑＋回歸測試（還原 `rstrip` 則 3 項轉紅） | 2026-09-10 | claude-code 2.1.266 | 已驗證 |
| C-99 | 單段 token 不向下扇出（**非路徑主張**，故不列入監控涵蓋率） | **單段目錄 token 經雙向前綴比對會命中它底下的每一條主張。** Issue #12 中官方 skills 頁只是改寫行文、每一處 `.claude` 都帶了更長後綴、不再出現裸 `.claude/`，就讓 C-02、C-03、C-04、C-05、C-06、C-09、C-53、C-62、C-83、C-92 **十條**同時被標成「原依據可能已不成立」。實際上 `.claude/` 仍存在於另外三個 claude-code 來源的 baseline（changelog、memory、settings）—— 它只是離開了 skills 頁，沒有離開官方文件。`_claim_paths()` 早就把單段目錄逐出**帳本側**比對範圍（理由：範圍過寬會失去指向性），但 **token 側沒有對稱規則**。→ `claims_for_token()` 對單段 token 只做等值比對，報告並加註「單段目錄語彙訊號：僅比對同名主張，不代表其下各主張失效」。⚠️ **刻意接受的靈敏度損失（比照 C-96 的取捨聲明）**：若官方日後真的整個移除某工具目錄，報告只會標到「以該目錄本身為主張」者（如 `.claude` 的 C-62），不再自動列出其下全部主張；維護者需自行往下追。判斷依據是**單段目錄的存在與否，本來就不是其下各路徑是否成立的證據** —— 但這是損失，不是沒有損失。等值比對仍保留單段**檔名**主張（`.geminiignore`、`.mcp.json`）的命中 | 多來源 baseline 交叉比對＋回歸測試（移除守衛則 3 項轉紅） | 2026-09-10 | claude-code 2.1.266 | 已驗證 |
| C-100 | 單段**主張路徑**不被深層 token 往上命中（**非路徑主張**，故不列入監控涵蓋率） | **C-99 只收斂了 token 側，帳本側是同一個問題的鏡像。** C-62 的主張路徑是單段的 `.claude`，於是**任何** `.claude/**` 多段 token 都會前綴命中它 —— 實測 baseline 156 個 token 中有 **26 個**命中 C-62，其中 **24 個純屬噪音**（`.claude/settings.json`、`.claude/skills/`、`.claude/commands/frontend/component.md`⋯⋯）。`.claude/skills/` 的變動不構成「`.claude` 這個路徑本身可否為 symlink」的證據。→ 前綴比對改為要求**雙方都是多段路徑**，單段的一方只做等值比對。修正後命中 C-62 的只剩 `.claude`、`.claude/` 兩個。⚠️ **刻意接受的損失**：若上游把整個 `.claude/` 改名，C-62 仍會由等值比對命中（裸 token 會消失），但「`.claude` 底下某個檔被改名」不再牽動 C-62 —— 那本來就不是它的證據。單段**檔名**主張（`.geminiignore`、`.mcp.json`、`AGENTS.md` 等 9 條）不受影響，因為它們本來就不存在「更深的 token」 | baseline 全量實測＋回歸測試（移除守衛則 1 項轉紅） | 2026-09-11 | claude-code 2.1.268 | 已驗證 |
| C-101 | 跨來源存在性必須在報告中說明（**非路徑主張**，故不列入監控涵蓋率） | **比對是逐來源進行的，所以官方把同一段說明換頁會被讀成機制變動。** 兩個實例：① Issue #12 的 `.claude/` 報「消失」，但它**仍存在於** `claude-code/changelog`、`claude-code/memory`、`claude-code/settings` 三個來源；② 2026-09-11 的 `.claude/commands/frontend/component.md` 報「新增」，但它**早已存在於** `claude-code/changelog` 的 baseline（即 CHANGELOG 1.0.45 的同一個例子）—— 兩次都讓維護者重新分類一條已知路徑。→ 報告在消失項加註「此路徑目前仍出現在 …」（2026-09-23 修正：只查 `verified_sources`，即本輪成功抓取且通過空集合檢查者；先前查 `new_sources` 會把失敗時沿用的舊 baseline 誤說成目前仍存在，此 P2 已修正），在新增項加註「此路徑在本次之前已存在於 …」（查 `baseline_sources`，故**兩個來源同時新增**仍會被當成真正的新候選）。⚠️ **刻意只註記、不抑制**：偵測與 baseline 寫回行為完全不變，因為「某頁開始／停止提到某路徑」本身仍可能有意義（例如官方正式棄用某位置）；改的是**報告怎麼說**，不是要不要報 | Issue #12 的兩則實例＋baseline 交叉比對＋回歸測試（移除註記則 2 項轉紅，另有一項保證真正的新 token 不被加註） | 2026-09-11 | claude-code 2.1.268 | 已驗證 |
| C-102 | 涵蓋率報表與告警歸屬必須同規則（**非路徑主張**，故不列入監控涵蓋率） | **`report_coverage()` 自己內嵌了一份比對邏輯，與 `claims_for_token()` 分家 —— 於是「有涵蓋」長期被高估。** 寬鬆規則會把「不可能見證該路徑變動」的來源也算進去：`.agents/ORIGINAL_REQUEST.md`(C-55) 只因為某來源有一個裸 `.agents/` token 就被算成有涵蓋，但上游改掉那個檔名時裸 `.agents/` 不會變，監控不會響。→ 改為直接呼叫 `claims_for_token()`。**結果：盲區由 2 條修正為 7 條（涵蓋 51 → 46／共 53）**，新浮現的 5 條為 **C-83** `.claude/launch.json`、**C-41** `.agents/AGENTS.md`、**C-42** `.agents/settings.json`、**C-43** `.agents/settings.local.json`、**C-55** `.agents/ORIGINAL_REQUEST.md`。📌 **監控並沒有變差，是報表變誠實了**：這 5 條的依據本來就不是受監控的官方頁 —— C-41／C-42 主張的是「此檔**不存在**」（上游無物可watch，盲區在此屬恆真而非缺口），C-83 與 C-55 皆由**實地觀察**取證（見各條的「發現經過」），C-43 的規則已移除。→ 真正的行動項只有「這 5 條的複驗不能依賴排程」，已記入〈監控來源缺口〉 | 統一前後全量比對（24 條主張的涵蓋來源清單改變）＋回歸測試（還原內嵌比對則 1 項轉紅） | 2026-09-11 | claude-code 2.1.268 | 已驗證 |
| C-123 | 家目錄前綴不算一段（**非路徑主張**，故不列入監控涵蓋率） | **C-99／C-100 的「單段」判斷原本只看有沒有 `/`，於是 `~/.gemini`、`~/.claude` 這類裸家目錄被當成兩段，照樣往下擴散。** 兩個實例：① 2026-11-25 的 #51 只因 Antigravity changelog 提到 `~/.gemini`，就把 C-24、C-59、C-110、C-111 全標成受影響；② 同一份 baseline 讓涵蓋率把 C-24（`~/.gemini/tmp`）算成有涵蓋 —— 唯一的見證是裸 `~/.gemini`，它見證不了 `tmp/` 底下的任何變動（同 C-102 的假涵蓋）。→ `_is_single_segment_path()` 先去掉 `~/` 或 `$HOME/` 再判斷，token 側與主張路徑側共用同一個判斷，Windows 的 `%USERPROFILE%`、`C:\Users\<name>` 已由 `canonical_token()` 轉成 `~`。裸家目錄因此和裸專案目錄一樣只做等值比對，報告附上 C-99 的單段說明；更深的家目錄路徑（`~/.gemini/tmp/...`、`$HOME/.claude/remote/`）照常前綴比對。修正後 C-24 回到盲區（盲區 4 條），其餘主張的涵蓋不變 | 現行 baseline 全量比對（修正前後只有 C-24 的涵蓋改變）＋回歸測試 | 2026-11-26 | — | 已驗證 |
| C-88 | CI 斷言的寫法（**非路徑主張**，故不列入監控涵蓋率） | **原結論只修正 `! cmd` 與 `-v`，仍漏掉 index 行為。** 顯式 `check()` 雖避免 `set -e` 靜默通過，但普通 `git check-ignore -q` 預設不回報已追蹤檔案；GitHub Actions checkout 後，應放行檔即使白名單被刪除仍可能回傳 1，被錯判為正常。 | bash 手冊＋端對端實測 | 2026-08-09 | — | 被取代→C-89 |
| C-89 | CI ignore-policy 斷言（**非路徑主張**，故不列入監控涵蓋率） | 判定 `.gitignore` 規則行為必須使用 `git check-ignore --no-index -q -- <path>`，將 exit 0／1／其他錯誤分別處理為 ignored／allowed／command error；不得靠 `!` 反轉。`allowed` 與 `tracked` 是不同維度，如需確認納入版控，另以 `git ls-files --error-unmatch -- <path>` 斷言。2026-08-11 以 PM-tools-Dashboard-docker 四個實際已追蹤的放行檔重驗：普通模式全回傳 1，`--no-index` 才能在移除白名單時看見 ignore 規則。已同步五版與範本驗證器。 | `git check-ignore -h`（`--no-index: ignore index when checking`）＋實際 index 重驗 | 2026-08-11 | Git 2.x | 已驗證 |

---

## 依據摘錄

> 引述自各工具官方文件／changelog，取證日 2026-07-29。
> 機器可比對的 token 快照見 [`scripts/last_checked.json`](../../../scripts/last_checked.json)。

**C-05** `.claude/rules/` — [docs.claude.com/en/docs/claude-code/memory](https://docs.claude.com/en/docs/claude-code/memory)
> For larger projects, you can organize instructions into multiple files using the `.claude/rules/`
>
> The dialog protects you from files other people commit to a shared project.

**C-07** `~/.claude/projects/` — 同上
> Each project gets its own memory directory at `~/.claude/projects/<project>/memory/`

**C-11** `.codex/config.toml` — [developers.openai.com/codex/config-basic](https://developers.openai.com/codex/config-basic)
> To scope settings to a specific project or subfolder, add a `.codex/config.toml` file in your repo.

**C-13** `.agents/skills` — [developers.openai.com/codex/skills](https://developers.openai.com/codex/skills)
> For repositories, Codex scans `.agents/skills` in every directory from your current working directory up to the repository root.

**C-14** `.agents/plugins/marketplace.json` — [developers.openai.com/codex/changelog](https://developers.openai.com/codex/changelog)
> You can install plugins for just yourself with `~/.agents/plugins/marketplace.json` and `~/.codex/plugins/`, or for everyone on a project with `.agents/plugins/marketplace.json`

**C-21** `.gemini/settings.json` — [gemini-cli docs/cli/settings.md](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/settings.md)
> **Workspace settings**: `your-project/.gemini/settings.json` … Workspace settings override user settings.

**C-22** `.agents/skills/` — [gemini-cli docs/cli/skills.md](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md)
> Within the same tier (user or workspace), the `.agents/skills/` alias takes precedence over the `.gemini/skills/` directory.

**C-32** `.cursor/rules/imported/` — [cursor.com/docs/context/rules](https://cursor.com/docs/context/rules)
> `.cursor/rule/imported/<repoName>/dir/rule.mdc`
> Cursor will pull and sync the rule(s) into your project. Rules will be placed in `.cursor/rules/imported/<repoName>`

**C-08** — [docs.claude.com/en/docs/claude-code/plugins](https://docs.claude.com/en/docs/claude-code/plugins)
> **Plugins** (self-contained directories with skills, agents, hooks, or a `.claude-plugin/plugin.json` manifest) … Sharing with teammates, distributing to community, versioned releases, reusable across projects

**C-09** — [claude-code CHANGELOG](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)
> project-scope workflow saves now target the closest existing `.claude/workflows/`
>
> Fixed worktree creation following a repository-committed symlink at `.claude/worktrees`, which could create files outside the repository

**C-53** — [docs.claude.com/en/docs/claude-code/skills](https://docs.claude.com/en/docs/claude-code/skills)
> it writes what worked to `.claude/skills/verify/SKILL.md` at the repo root, or in the touched package directory in a monorepo, so later runs and other agents follow the same steps

**C-15／C-16** — [developers.openai.com/codex/changelog](https://developers.openai.com/codex/changelog)
> for everyone on a project with `.agents/plugins/marketplace.json` and a repo-local plugin directory such as `./plugins/`
>
> Every plugin is a folder with a required `.codex-plugin/plugin.json` manifest

**C-17** — [developers.openai.com/codex/hooks](https://developers.openai.com/codex/hooks)、[/rules](https://developers.openai.com/codex/rules)
> the four most useful locations are: `~/.codex/hooks.json` … `<repo>/.codex/…`
>
> Create a `.rules` file under a `rules/` folder next to an active config layer (for example, `~/.codex/rules/default.rules`)
>
> Untrusted projects skip project-scoped `.codex/` layers, including project-local config, hooks, and rules.

**C-23** — [gemini-cli docs/cli/gemini-ignore.md](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-ignore.md)
> Gemini CLI includes the ability to automatically ignore files, similar to `.gitignore` (used by Git) and `.aiexclude` (used by Gemini Code Assist).

**C-24** — [gemini-cli docs/cli/session-management.md](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/session-management.md)
> Sessions are stored in `~/.gemini/tmp/<project_hash>/chats/`

**C-44** `.agents/hooks.json` — [antigravity.google/changelog](https://antigravity.google/changelog)
> Fixed workspace-local hooks defined in `/.agents/hooks.json` not loading after trusting a folder

**C-45** `.antigravitycli/` — 同上
> Decoupled project discovery from local `.antigravitycli` workspace directories. The CLI now stores workspace-to-project mappings in a centralized `~/.gemini/antigravity-cli/cache/projects.json` file, eliminating repository clutter

**C-47** `~/.gemini/config/` — 同上
> Fixed the /agents panel's "Create New Agents" section displaying the wrong global configuration directory (`~/.gemini/antigravity-cli/` instead of `~/.gemini/config/`)

**C-50** `AGENTS.md` — 同上
> Added support for reading rules from `AGENTS.md` in addition to `GEMINI.md`

**C-44／C-54／C-55** — `agy.exe` 1.0.13 二進位字串（`%LOCALAPPDATA%\agy\bin\agy.exe`，152 MB）
> `{workspace}/.agents/skills/{skill_name}/SKILL.md`
> `{workspace}/.agents/agents/{agent_name}/agent.json`
> `- Path: ".agents" (relative to the workspace root)`
> `loaded %d named hooks from %d hooks.json file(s)`
> `Maintain an **ORIGINAL_REQUEST.md** file that captures user requests verbatim.`
> `append it to .agents/ORIGINAL_REQUEST.md with a UTC timestamp header`
> `append it to .agents/<your_folder>/ORIGINAL_REQUEST.md with a UTC timestamp header`

**C-54** — 同上，agents／skills 的建立路徑函式對稱（各 3 次出現）
> `{workspace}/.agents/agents/{agent_name}/agent.json`
> `{appDataDir}/agents/{agent_name}/agent.json`
> `store.(*Manager).GetAgentsCreatePath` ／ `store.(*Manager).GetGlobalAgentsCreatePath`
> `store.(*SkillsManager).GetSkillsCreatePath` ／ `GetGlobalSkillsCreatePath`
> `writing agent.json` ／ `marshaling agent.json`

**C-78** — [VS Code / GitHub Copilot 實機回覆](./rounds/2026-08-03-vscode-copilot.reply.md)
> 同一個 active Copilot agent session 的 workspace storage metadata 對應到目前 repository；
> session 內容、transcript、debug log 與 editing state 均存於 `<VS Code user-data>/User/workspaceStorage/<workspace-id>/`。
>
> global storage 另有 `github.copilot-chat/toolEmbeddingsCache.bin`；實查期間 repository 的 Git 狀態保持乾淨。

---

### 2026-09-21 補充取證

- **C-103／C-106／C-109** — [Claude memory](https://code.claude.com/docs/en/memory.md)：專案定位原文 “Team-shared instructions for the project”；個人指令要求 “add to `.gitignore`”。AGENTS.md 一節列出 `.claude/AGENTS.md`、預設 fallback 與功能不可用條件，不能只讀 changelog 第一行。
- **C-104** — [Claude hooks](https://code.claude.com/docs/en/hooks.md)：專案範例使用 `${CLAUDE_PROJECT_DIR}/.claude/hooks/block-rm.sh`，另有 PowerShell 範例；scope 表將 `.claude/settings.json` 列為可提交的設定。據此修正範本，私人腳本仍需個別排除。
- **C-105** — [Claude directory](https://code.claude.com/docs/en/claude-directory.md)：project 記憶原文 “meant to be shared with your team”；同段將 `memory: local` 對應到 `.claude/agent-memory-local/`。
- **C-107** — [Claude CHANGELOG](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)：2.1.273 的 `.claude/scheduled_tasks.json` 修復記錄涉及複製資料夾後 “running in the wrong session”。本機狀態分類是依此上下文作出的追蹤判斷。
- **C-108** — [Claude skills](https://code.claude.com/docs/en/skills.md)：停止同步後移至 `~/.claude/skills/.trash/`，原文 “no longer loads them”；另一段說明 retention sweep 前可復原。
- **C-44 補充** — [Antigravity hooks](https://antigravity.google/docs/hooks.md) 三個 surface 均列 `.agents/hooks.json`，原文 “Workspace level”。這直接佐證位置，不拿它補證尚未檢查的合併優先順序；範本仍按專案決策維持註解白名單。
- **C-110／C-111** — [Antigravity skills](https://antigravity.google/docs/skills.md)：CLI 列 `~/.gemini/antigravity-cli/skills/`；IDE 列 `~/.gemini/config/skills/` 並註 “legacy `~/.gemini/antigravity/skills/` is also supported”。[CLI CHANGELOG](https://github.com/google-antigravity/antigravity-cli/blob/main/CHANGELOG.md) 1.1.0 的 agents 修復與 1.0.2 的 plugin 修復則指向 `~/.gemini/config/`；保留子系統、版本與文件三者的差異，不定論為文件寫錯。

### 2026-11-09 監控見證來源轉移（主張與範本不變）

官方改版後，原依據頁不再逐字列出下列路徑；機制本身仍在官方文件中，故只轉移監控來源，不改判定。

- **C-105** — 2026-10-21 起 [Claude directory](https://code.claude.com/docs/en/claude-directory.md) 的檔案表改寫為不帶 `.claude/` 前綴的 `agent-memory/<name>/`，且不再提及 `agent-memory-local`。[Claude sub-agents](https://code.claude.com/docs/en/sub-agents.md) 的 memory scope 表仍逐字列出：`project` → `.claude/agent-memory/<name-of-agent>/`，原文 “shareable via version control”；`local` → `.claude/agent-memory-local/<name-of-agent>/`，原文 “shouldn't be checked into version control”。與五版範本（前者放行、後者排除）一致；已加入監控來源 `claude-code/sub-agents`。
- **C-73** — 2026-11-05 起 [Copilot customization 總覽](https://code.visualstudio.com/docs/copilot/customization/overview) 不再列出 `*.agent.md`。[Custom agents](https://code.visualstudio.com/docs/copilot/customization/custom-agents) 頁仍以 `.github/agents/planner.agent.md` 等範例說明工作區自訂 agent；已加入監控來源 `copilot/custom-agents`。

### 2026-11-10 discovery manifest 取證（Issue #43）

- **C-120／C-121** — [Customization discovery](https://antigravity.google/docs/customization-discovery.md)（Available on: Antigravity App, Antigravity CLI）：scope 說明原文 “**Workspace**: the `.agents/` folder in your project, plus `AGENTS.md` and `GEMINI.md` files. Commit these files to share them with your team.”；manifest 說明原文 “Skills, rules, custom agents, and plugins each have their own manifest: `skills.json`, `rules.json`, `agents.json`, and `plugins.json`.” 與 “Put a manifest in a `.agents/` folder for one project, or in `~/.gemini/config/` for all your projects.”。[changelog](https://antigravity.google/docs/changelog.md) CLI 1.5.2（2026-11-06）原文 “plugins and skills listed in a workspace's `.agents/plugins.json` or `.agents/skills.json` now load only from inside the workspace or its repository root”。同頁也佐證 C-119 與 C-115 的 `rules.json`；C-119 的版本限定實測紀錄不變。
- **推導見證的範圍** — 上述第二、三句是 `derived_path_notes()` 的兩個必要條件，測試 fixture 逐字保存這兩句。推導結果為 `.agents/skills.json`、`.agents/rules.json`、`.agents/agents.json`、`.agents/plugins.json`；同頁表格中的 `hooks.json`、`mcp_config.json` 不在 manifest 清單內，不推導（另見 C-44、C-58）。報告中新增的推導 token，前後文會標示「推導見證」。

### 2026-11-17 專案層 output style 取證（Issue #47）

- **C-122** — [claude-directory](https://code.claude.com/docs/en/claude-directory.md) 的 `.claude/output-styles/` 一節原文 “Each Markdown file defines an output style, a set of instructions that adjusts how Claude works. Put a style here if your team shares it, like a review mode everyone uses.”；同頁檔案表列 `output-styles/*.md`｜Project and global｜Commit ✓。[output-styles](https://code.claude.com/docs/en/output-styles.md) 原文 “Project: `.claude/output-styles`” 與 “Project output styles load from every `.claude/output-styles/` between the working directory and the repository root.”；同頁說明選用的 style 由指令與選單存入 `.claude/settings.local.json`。
- **同一次改版的其他路徑** — claude-directory 頁於 2026-11-17 把完整路徑寫回各節標題，一次新增 20 個 token。其中專案層的 `agents/`、`commands/`、`rules/`、`settings.json`、`settings.local.json`、`skills/`、`workflows/`、`agent-memory/` 都是既有主張（C-02～C-06、C-09、C-105），五版 Git 邊界實測與帳本判定一致；其餘為家目錄路徑。C-105 因此在 claude-directory 與 sub-agents 兩個來源都有見證。

### 2026-11-26 Antigravity CLI 讀取使用者層 Agent Skills（Issue #51）

- **C-64／C-79** — [Antigravity changelog](https://antigravity.google/docs/changelog.md) CLI 1.5.16（2026-11-24）原文 “Added discovery of user-global skills in `~/.agents/skills`, so cross-tool Agent Skills appear in `/skills`, `/` autocomplete, and agent turns, with skills in `~/.gemini` taking precedence on name collisions.”。只確認官方公告，未執行 CLI。
- **同輪其他路徑** — `~/.gemini/antigravity-cli/conversations`（CLI 改為保留全部對話）為家目錄，不需專案規則；Claude desktop 頁的 `.claude/skills/` 出自企業版系統管理目錄（如 `/etc/claude-code/.claude/skills/<skill-name>/SKILL.md`），不是專案路徑。

### 2026-12-02 監控見證來源轉移（Issue #56，主張與範本不變）

- **C-74／C-75** — 2026-12-01 起 [Copilot agent-skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills) 頁不再列出技能目錄，改為 “For project and personal skill directories, see Skill locations”，連到 [Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)。該頁原文 “Store project skills in the repository when you want to share them with contributors. Store personal skills in your home directory to use them across workspaces.”，並以表格列出 Copilot Project `.github/skills/`、Personal `~/.copilot/skills/`（另列 Claude 的 `.claude/skills/`、`~/.claude/skills/` 與 Codex 的 `.agents/skills/`、`~/.agents/skills/`）。C-75 應提交、C-74 位於家目錄的判定不變；已加入監控來源 `copilot/agent-skills-reference`，並**只監控該表的 Copilot 列**：同頁已停用的 Local 列與 Codex 段落也重複提到這兩個路徑，整頁的 token 集合看不出 Copilot 列的變化（PR #57 review）。範圍限定後，路徑改名會同時報告舊路徑消失；整列消失則報告檢查失敗、保留舊基準。其餘四個目錄原本就有其他來源見證。
- **同輪其他路徑** — `~/.claude/skills/codebase-visualizer/...` 是 Claude skills 頁的家目錄範例技能，移除不影響判定；desktop 頁單獨出現的 `settings.local.json` 是 C-03 的語彙別名。Issue #55 的 `~/.claude/projects/`（desktop 頁新增）屬 C-07，判定不變。

### 2026-12-15 `.gemini/config.json` 重新評估（Issue #60，C-116 → C-124）

- **C-124** — [Customization discovery](https://antigravity.google/docs/customization-discovery.md) 頁首 “Available on: Antigravity App, Antigravity CLI, IDE extensions (VS Code, Visual Studio, Eclipse), Antigravity IDE”。〈Personal folders in a shared repository〉原文 “Some teams keep a folder for each person inside a shared repository. To make Antigravity load each person’s customizations from their own folder, add a `.gemini/config.json` file at the repository root”，範例 `"personal_customization_dir": "people/{user}"`；“Antigravity replaces `{user}` with your user name from the `USER` environment variable (`USERNAME` on Windows), or with your operating system account name if that variable isn’t set. It resolves the path from the repository root and reads the `.agents/` folder inside it”；“Customizations in that folder take priority over the project’s own `.agents/` folder.”（§Which customization wins 第 1 順位亦同）。Antigravity skills、subagents、rules 三頁也各有一句交叉說明，例如 skills 頁 “Shared repositories can also set `personal_customization_dir` in `.gemini/config.json` at the repository root (with a `{user}` placeholder) to load per-user skills from a repository folder”。
- **重新評估的經過** — Issue #60 分類時發現此依據；外部複核（Muse）逐字核對原頁後同意翻案，並要求補上兩個防呆條件（只用 `{user}` 模板、資料夾名稱與帳號一致）與優先序說明，均已寫入五版範本註解與本帳本。

## 交接輪次紀錄

| 日期 | 工具 | 涵蓋項目 | 交接包 | 回覆 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-09-30 | Codex changelog 修復 | #20、N1～N4、#15 分類、C-118 | [計畫](./rounds/2026-09-29-codex.changelog-recovery-plan.md) | [實作與驗收紀錄](./rounds/2026-09-29-codex.changelog-recovery-implementation.md)；本機修復，正式恢復待發布後驗證；C-110／#21 保留後續 |
| 2026-09-23 | Codex 整合與 P2 修正 | PR #14／#17／M1 的後續待修項 | [收尾紀錄](./rounds/2026-09-23-codex.m0-followup.md) | 95 列主張保留；「目前仍存在」只接受本輪成功來源，失敗 baseline 保留、異動與 CHECK_FAILED 訊號不變；55 項測試通過；同輪 live 新增兩個 changelog token 已分類為 C-108／C-113 的佐證 |
| 2026-09-22 | Codex M0 審查與 M1 本機實作 | 來源搬遷、C-105 雙路徑、dry-run 隔離 | [Claude M1 交接](./rounds/2026-09-22-claude.to-codex-m1.md)（原件保留） | [M1 驗收](./rounds/2026-09-22-codex.m1.md)：28 來源／344 token；新增 C-112～C-114，C-81 保留歷史；PR #14 P2 與合併衝突待處理，未部署 |
| 2026-09-22 | Codex 複驗 Claude review | F1～F3 與 plan 順序 | [Claude 2026-09-22 review](./rounds/2026-09-22-claude.review-of-codex.md)（原件保留） | [回覆與修訂紀錄](./rounds/2026-09-22-codex.review-response.md)；F1／F3 以目前資料獨立重現，F2 依維護者決定維持現況；只補文件與 plan，未修改監控程式 |
| 2026-09-21 | Codex 獨立複驗與本機修正 | C-103～C-111；Issue #15／#16 | [Claude 2026-09-18 交接](./rounds/2026-09-18-claude.to-codex.md)＋GitHub 最新留言 | [修正紀錄](./rounds/2026-09-21-codex.issue-fixes.md)；五版範本與案例已修改，監控機制另列 [待確認計畫](./rounds/2026-09-21-codex.monitor-plan.md)，未部署或關閉遠端 issue |
| 2026-07-29 | Antigravity 1.0.13 | C-41～C-49（新增 C-51、C-52） | [交接包](./rounds/2026-07-29-antigravity.md) | [回覆](./rounds/2026-07-29-antigravity.reply.md)　已回填；其中 C-44、C-48 經維護者複驗後**未採信**回報結論 |
| 2026-07-30 | Antigravity 1.0.13 | C-48、C-54（Q1 為實驗題） | [交接包](./rounds/2026-07-30-antigravity-round2.md) | [回覆](./rounds/2026-07-30-antigravity-round2.reply.md)　C-48 結案（實驗方法正確）；C-54 與自由敘述的 4 條路徑未採信，C-54 改由二進位對稱設計自行結案 |
| 2026-07-30 | 官方文件研究（無需交接） | C-08、C-09、C-15～C-17、C-23、C-24、C-32、C-53 | — | 九項全部由官方文件直接定案，未動用交接輪次 |
| 2026-08-04 | Codex、Copilot（＋Antigravity 可選） | 移除舊安裝路徑後的載入實查；C-54 實體檔案 | [交接包](./rounds/2026-08-04-load-path-check.md) | Codex [已實機回覆](./rounds/2026-08-04-codex.reply.md)（**全部採用**，新增 C-85：確認自 `~/.agents/skills/` 載入，移除舊複本後技能未消失；並抓出我方三處文件缺失，其中 `README.md` 的檢查指令含兩個 `0x07` 控制字元而**實際跑不出正確結果**）。Copilot [已實機回覆](./rounds/2026-08-04-vscode-copilot.reply.md)（**全部採用**，新增 C-86：同樣確認自 `~/.agents/skills/` 載入；並**推翻我方 C-79 的一項依據** —— 兩份同名實體複本在 catalog 中只出現一個項目，原稱「同時看得到兩份」是由目錄存在推論的循環證據）。Antigravity [已回覆](./rounds/2026-08-04-antigravity.reply.md)（**部分採用**，新增 C-87：誠實聲明無實機資料，所提社群 schema 經維護者以二進位 protobuf 定義獨立佐證成立；但「白名單完全正確且必要」的**強度不採用** —— 仍無人目視實體檔案、Q3 自陳無法斷定、且 key 命名 snake_case／camelCase 未定，故 `!.agents/agents/` **維持註解狀態**）。**本輪三工具全部回覆完畢** |
| 2026-08-26 | 排程偵測 → 維護者分類（無需交接） | Issue #7 累積的四批候選 token | [分類紀錄](./rounds/2026-08-26-claude.candidate-triage.md) | **全數歸檔為 C-90～C-93，五版 SKILL.md 零異動**（皆為家目錄路徑或文件範例）。三個發現：`synced` 是**專案層也適用的保留名稱**（C-92）；官方文件只描述 `backups/` 的損毀複本用途，實查發現實際是例行備份 —— **只憑 token 登記會把用途寫窄**（C-90）；`post_tool_use.py` 與 C-17 同屬「自文件範例抽出 token」的陷阱（C-93）。另核對 08-22 的 17 條「消失」為官方頁面改版，涵蓋率未降、無主張失去監控。Issue #7 曾據此結案 —— **但 Codex 複驗發現漏一項**：`.antigravityignore` 被抽取器**靜默截短**成 `.antigravity`（C-95），該候選從未以正確檔名出現在報告中。已補修已知長名不變式與未知長名右側邊界、補登 C-94／C-95、更正 C-90 措辭、同輪寫回 baseline，Issue #7 再次結案。詳見分類紀錄第八節 |
| 2026-08-28 | 排程偵測 → Codex 修正 → Claude 複驗 | Issue #10 的兩個候選 token | [複驗紀錄](./rounds/2026-08-28-claude.slash-alias-review.md) | **判定為假陽性，機制修正而非帳本修正 —— 五版 SKILL.md 與既有主張零異動。**兩個「新增」token 是既有目錄的尾斜線別名，實查官方頁確認各只有一處命中、都出自新增的 `claude plugin validate` 指令範例。Codex 一併抓到 `context_for()` 用 `text.find()` 會讓短 token 的上下文**指向較長路徑**（Issue #10 正是受害者）→ 新增 **C-96**。複驗獨立確認：兩 token 的精確命中位置、`.claude/commands/` 五版皆有白名單（C-04）故「commands 已併入 skills」不推翻任何主張、26 項測試、遠端 run 各步驟正確跳過、涵蓋率維持 50／2。**本輪是自動追蹤機制第一次走完「偵測 → 分類 → 修機制 → E2E 驗證 → 結案」的完整循環** |
| 2026-09-10 | 排程偵測 → Claude 分類與修正 | Issue #12 的兩個候選 token | [分類紀錄](./rounds/2026-09-10-claude.candidate-triage.md) | **兩個訊號皆判定為語彙假陽性，10 條受影響主張全數未被推翻** —— `.claude/` 只是離開 skills 頁（仍在另外三個來源），`/.claude/skills/` 是 `<subdir>/` 佔位符殘留、正確歸屬 C-06，且 nested skills 機制早在 CHANGELOG 2.1.178 就存在，本次變的是文件把它寫進表格。分類過程另外查出一條**範本實質缺口**：monorepo 子目錄的 `.claude/settings.local.json` 未被根目錄錨定規則涵蓋（→ **C-97**，五版皆改）。兩個監控缺陷同步修掉（→ **C-98** 前導斜線、**C-99** 單段扇出），回歸測試 26 → 33 項、範本邊界案例 47 → 51 個，兩者皆以「還原修正即轉紅」驗證過斷言有效。同日 06:01 追加的第三個訊號（Codex `config-reference` 的 `.agents/plugins/marketplace.json`）**判定為佐證非異動** —— C-14、C-15 均被官方新增的 `marketplaces.*` 設定鍵加強，範本無需異動 |
| 2026-09-11 | 排程偵測 → Claude 分類與修正 | Issue #12 的 2026-09-11 追加訊號 | [分類紀錄](./rounds/2026-09-11-claude.cross-source-triage.md) | **判定為文件範例，C-04 未被推翻、範本零異動** —— skills 頁新增命名表，把 CHANGELOG 1.0.45 的既有例子 `.claude/commands/frontend/component.md` 複製進來；該 token 早已在 `claude-code/changelog` 的 baseline 裡。分類過程循 C-62 的噪音往下查，發現三件事：**C-100** 帳本側單段路徑同樣會誤命中（24/26 為噪音）、**C-101** 逐來源比對會把換頁讀成異動（Issue #12 的兩個訊號都是這一類）、**C-102** 涵蓋率報表與告警歸屬用了兩套規則，**盲區由 2 條修正為 7 條**。回歸測試 33 → 41 項，四種還原情境皆確認轉紅 |
| 2026-08-12 | Codex（實作修正）→ Claude 複驗 | Windows CP950 輸出、generic YAML fence | [Codex 交接](./rounds/2026-08-12-codex.reply.md) | [Claude 複驗](./rounds/2026-08-12-claude.review.md)　**兩項皆通過**。CP950 以「修正前必須崩潰」的雙向測試證實重現環境有效（`↔` U+2194 → `❌` U+274C 二次崩潰，與回報一致）；generic 兩段 YAML 與其餘四版逐字一致，C-89 的 `--no-index` 判定未被更動。**不需異動本帳本** —— 兩項均為實作與 Markdown 結構修正，未新增或推翻外部工具路徑事實 |
| 2026-08-07 | 比對 PM-tools-Dashboard-docker 實際運作 | 該專案 `.gitignore` 與現行範本的落差 | — | 發現 `.claude/launch.json` 被 `.claude/*` 靜默擋下 → 新增 **C-83**。另記該專案 `.gitignore` 自 2026-07-11 起未再更新，`.codex/`、`.gemini/` 的整包封殺已與 C-17、C-21 不符（目前該專案兩目錄為空，屬潛在而非現行誤殺） |
| 2026-08-04 | 維護者自查（縱向稽核） | 全範本每條規則的依據強度 | [稽核紀錄](./rounds/2026-08-04-speculation-audit.md) | 三條篩出：C-54 依據**被低估**（實為明確路徑模板，非對稱推論）；`.agent/skills/` 缺主張且規則寬於官方向後相容範圍 → 新增 C-81；`!.agents/AGENTS.md`／`!.agents/settings.json` 為**不存在的檔案**留白名單 → **已自五版移除**。另記三條假陽性係帳本路徑欄索引不足所致 |
| 2026-08-03 | **四工具交叉檢視** | 全部主線工具 | [交叉檢視文件](./rounds/2026-08-03-cross-tool-review.md) | Antigravity [已回覆](./rounds/2026-08-03-antigravity.reply.md)（6 項中 3 項複驗未採用，新增 C-59）；Claude Code [已自答](./rounds/2026-08-03-claude-code.reply.md)（新增 C-61、C-62）；Codex 與 Copilot 的文件端問題已由 [docs 查證](./rounds/2026-08-03-codex-copilot.docs.md) 定案（新增 C-75～C-77）；Copilot [已實機回覆](./rounds/2026-08-03-vscode-copilot.reply.md)（新增 C-78，無需新增 project `.gitignore` 規則）；Codex [已實機回覆](./rounds/2026-08-03-codex.reply.md)（**推翻我方 C-17 的 rollout 誤植**，新增 C-63、C-64）；四工具交叉檢視全部完成 |

---

## 監控來源缺口

**2026-08-26 發現。** `SOURCES` 目前納入 4 個 claude-code 來源（`settings`、`memory`、
`skills`、`changelog`），但官方另有一份**未納入監控**的 `.claude` 目錄參考頁：

```
https://docs.claude.com/en/docs/claude-code/claude-directory.md
```

該頁是 `~/.claude/` 的完整佈局說明。實測抽出的 token 中，**有 24 個是目前 baseline 沒有的**：

```
~/.claude/agent-memory/     ~/.claude/cache/changelog.md   ~/.claude/debug/
~/.claude/feedback-bundles/ ~/.claude/file-history/        ~/.claude/image-cache/
~/.claude/logs/             ~/.claude/output-styles/       ~/.claude/paste-cache/
~/.claude/plans/            ~/.claude/plugins/             ~/.claude/policy-limits.json
~/.claude/remote-settings.json  ~/.claude/session-env/     ~/.claude/stats-cache.json
~/.claude/statsig/          ~/.claude/todos/               ~/.claude/uploads/
~/.claude/usage-data/       （另有 4 條為文件中的相對路徑範例）
```

### 為什麼值得記

C-90 初版把「settings 頁只描述損毀複本」誤寫成「官方文件不完整」。實際上該頁
**完整描述了例行備份**（「keeps the five newest」），與本機實查的 5 個檔完全吻合 ——
**問題不在官方文件，在我們選的來源。**

24 條全屬家目錄，**不影響任何專案層 `.gitignore` 規則**，因此這不是誤殺風險；
但它意味著「盲區」的實際範圍比 `--coverage` 報的更大 ——
coverage 只能回答「已登記的主張有沒有來源涵蓋」，**回答不了「有沒有該登記卻沒登記的路徑」**。

### 附帶盲點：dot-name 直接接副檔名的檔名無法被表示（2026-08-26 補記）

`TOKEN_RE` 的 dot-name 分支要求名稱後接 `/` 才能向下延伸，因此 `~/.claude.json`
這種「dot-name 後直接接副檔名」的檔名**從來就無法以完整檔名抽出**
（`.mcp.json`、`settings.local.json` 是各自寫死的字面例外）。
C-95 的右側邊界補上後，此類檔名的行為從「**靜默截短**成 `~/.claude`」變成「**靜默不抽**」——
後者較安全（不會把錯的值存進 baseline），且在現行 26 個來源上實測新舊差異為 0。

與本缺口直接相扣：claude-directory 頁提及 `~/.claude.json` 共 **9 次**。
該頁若日後納入 `SOURCES`，這個檔名會完全不出現在報告與 baseline 中。
實質影響小（家目錄檔案，與 C-90 同類，專案範本本來就不需要規則），
但**決定納入該頁時需一併處理**，例如比照 `.mcp.json` 增列字面 token。

### 尚未處理

是否把該頁納入 `SOURCES` 屬**監控機制的調整**，與本輪的候選分類是不同性質的決定，
依 D9 的拆分原則**不在本輪一併處理**。納入時需注意：

- 新來源會走 bootstrap 路徑（測試矩陣已涵蓋：建立來源 baseline、不誤報為異動）
- 24 條新 token 需逐一分類，工作量與本輪相當
- `~/.claude.json` 需以字面 token 增列（見上方附帶盲點），否則該頁最常出現的檔名反而進不了 baseline
