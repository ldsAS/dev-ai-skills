# 路徑主張查核與交接機制

本 skill 的正確性建立在一組**路徑事實**上：`.claude/settings.local.json` 是不是個人檔、
Antigravity 到底用 `.agent/` 還是 `.agents/`、對話紀錄在不在專案內。
這些事實會隨工具改版而變，且**多數無法從本機推斷**——必須到裝了該工具的環境實查。

本資料夾記錄每一條路徑主張的依據、取證時間、驗證者與狀態。

> 📌 本資料夾**不會被 `install.sh` 安裝**到使用者環境。
> 安裝器只複製 `skills/<name>/<variant>/` 底下的內容（見 `install.sh` 的 `install_skill_variant`）。

---

## 三種漂移，三種解法

| 漂移 | 誰負責發現 | 機制 |
| :--- | :--- | :--- |
| (a) 官方文件**改內容** | 自動 | `.github/workflows/check-updates.yml` 每日比對路徑 token，異動即開 issue |
| (b) 官方文件**搬家／下架** | 自動 | 同上，抓取失敗會標記 `CHECK_FAILED` |
| (c) 官方文件與**實機行為不符**，或版本落差 | **人工交接** | 本資料夾 |

自動機制只能證明「官方**文件**怎麼寫」。文件可能落後於實作、可能描述的是新版而你跑舊版。
(c) 類差異只有把問題送到實際裝了該工具的環境才問得出來。

---

## 為什麼要存摘錄，不能只存連結

URL 會爛、頁面會改版、同一段說明會搬到別的章節。只留連結的話，半年後回頭看
「當初依據什麼下這個判斷」就無從查證。

因此 [`CLAIMS.md`](./CLAIMS.md) 的「來源」欄一律要有**引述摘錄**，
而 `scripts/last_checked.json` 則保存了機器可比對的 token 快照。兩者互補：
摘錄給人看懂語意，token 給機器偵測異動。

---

## 最關鍵的一欄：工具版本

每一筆實機驗證**必須記錄回報者的工具版本號**。

沒有版本號的答案是不可證偽的：日後若官方文件與紀錄不符，無法判斷是
「文件寫錯」「當時版本較舊」還是「後來改掉了」。缺版本號的紀錄一律視為 `未驗證`。

---

## 狀態定義

| 狀態 | 意義 |
| :--- | :--- |
| `已驗證` | 有明確依據（官方文件摘錄，或含版本號的實機回報） |
| `待實查` | 需要到裝有該工具的環境確認，尚未進行 |
| `有疑` | 已有依據但彼此矛盾，或依據強度不足（例如僅 AI 自我回報、無檔案系統佐證） |
| `結構性` | 不是對外部事實的主張，而是讓白名單得以生效的規則（如 `.claude/*`），無需外部依據 |
| `被取代` | 已被新結論推翻，標註 `被取代→C-XX` 並**保留原列不刪除** |

> 結論改變時**新增一列**並把舊列標為 `被取代`，不要直接覆寫。
> 同一條路徑隔半年答案不同是常態，保留歷史才看得出變化軌跡。

---

## 一輪交接怎麼跑

```text
1. 從 CLAIMS.md 撈出 status = 待實查／有疑 的項目
2. 依 rounds/TEMPLATE.md 產生交接包  → rounds/YYYY-MM-DD-<tool>.md
3. 把交接包整份貼給該工具（它沒有本專案的任何上下文，包必須自帶背景）
4. 工具回填結果             → rounds/YYYY-MM-DD-<tool>.reply.md
5. 依回覆更新 CLAIMS.md，需要時同步修改五版 SKILL.md
6. commit：一輪一個 commit，訊息註明輪次與工具
```

交接包**必須同時附上「官方文件怎麼說」與「目前 skill 怎麼寫」**。
只問「這個檔案存在嗎」，工具無從判斷你要的是哪一版的行為；
把文件說法一起給它，它才能回答「我的環境跟文件不符」——這正是 (c) 類漂移唯一的抓取方式。

---

## 帳本與監控是連動的

`scripts/check_updates.py` 會讀取 [`CLAIMS.md`](./CLAIMS.md)，把偵測到的路徑異動
對應回帳本編號。偵測到異動時，issue 會直接寫出：

```text
- ❌ 消失：`~/.claude/projects/` → `C-07`

## 📒 受影響的帳本主張
- **C-07** `~/.claude/projects` — 狀態 已驗證，取證日 2026-07-29
  - 觸發：`~/.claude/projects/` 消失
  - 原主張：對話紀錄與 memory 在家目錄，不在專案內
```

不必再人工比對「這條 token 動了、到底影響哪些判斷」。
**路徑消失比新增更嚴重** —— 代表原依據可能已不成立，該條主張要重驗。

不屬於任何主張的新路徑會另列一區（🆕），但它只是**待分類的候選訊號**。先判定是正式機制、
使用者自訂路徑、文件範例或無關字串；只有取得足夠依據後，才新增帳本條目。

### 比對規則

- 帳本「路徑」欄的反引號路徑會被抽出來比對，**雙向前綴**皆算命中
  （token `.claude/rules/security.md` 命中主張 `.claude/rules/`，反之亦然）
- 含 `<name>`／`[_<N>]` 佔位符者截到第一個佔位符為止
- **單一段的目錄會被忽略**（如 `.agents/`、`.claude/*`）—— 否則該目錄底下任何異動
  都會被算成同一條主張，失去指向性。單段**檔名**（`.geminiignore`）則保留
- **前綴比對要求雙方都是多段路徑**。單段的一方只做等值比對：token 單段時不往下擴散
  （C-99），帳本路徑單段時不被更深的 token 往上命中（C-100）
- **前導斜線不計入**（C-98）。官方常以佔位符前綴書寫路徑，`<subdir>/.claude/skills/…`
  抽出來是 `/.claude/skills/`，與 `.claude/skills/` 視為同一路徑
- **跨來源存在性會被註記**（C-101）。比對是逐來源進行的，所以官方把同一段說明換頁會被
  讀成「一邊消失、另一邊新增」；目前存在僅由本輪成功來源佐證，歷史存在則查 baseline。
  抓取失敗或空集合保護保留的舊資料，不能算成目前存在
- 所以新增主張時，「路徑」欄請填**具體路徑**而非描述文字，否則無法自動連動

### 新主張的證據與監控狀態

登記已查證的事實時，同步核對其取證來源是否列在 `SOURCES`，以及 baseline 是否有該具體路徑或有指向性的子路徑 token。**事實成立與自動監控涵蓋是兩件事**：可以先登記有依據但尚未監控的主張，不必等來源接入；主張欄必須明寫盲區、未納入的來源與後續處理計畫，不能只靠 `--coverage` 的綠色分類判定。

歷史實例（2026-09-22 修正前）：C-105 的兩個記憶目錄在 baseline 均無具體 token，當時 `--coverage` 卻把 `.claude/` 父目錄算成支持來源。C-102 修報表、M1 補精準來源，兩者已於 09-23 經 PR #18 合併。這說明**比對修正不會自動接入來源**；歷史過程見 [monitor plan](./rounds/2026-09-21-codex.monitor-plan.md)，09-24 新的來源與帳本修復見 [Rules 計畫](./rounds/2026-09-24-codex.rules-followup-plan.md)。

同樣地，`被取代→C-XX` 是歷史證據標記，不代表仍屬活躍主張。現行 `load_claims()` 尚未排除該狀態；修正前讀取涵蓋率及告警時，應人工辨識這些歷史列，不得將它們計成獨立的現行證據。

### 什麼時候該跑一輪交接？

版本號是**低頻輔助訊號**，不是日常更新通知。`check_updates.py` 預設只在 major 跨越
（例如 `2.x → 3.x`）時告警；patch 與 minor 變化只列在當次報告供參考，不會單獨開 issue、
寫回 baseline 或產生 bot commit。目前 Antigravity 也採相同的 major 門檻，因為它已有公開文件
來源，而且近期 minor 變動太頻繁，不適合直接等同於機制風險。
因此非告警版本差異是相對「上次有意義 baseline」的累積值，不一定是日對日差異。

major 告警會附上通用人工複驗提示，但**不代表機制一定改變**。維護者應先比對受影響工具的
既有主張與官方文件，再視語意風險決定是否依 `rounds/TEMPLATE.md` 做實機交接。
`check_updates.py` 的 `ALERT_LEVEL` 只保存偏離預設 major 的工具門檻 override；報告提示依本次
實際告警等級判定，不以工具是否出現在該 map 決定。

沒有版本或 token 訊號卻仍值得複驗的語意／實機盲區，應採低頻、以時間或明確風險為依據的
人工檢查；不要把每次 AI 工具版本更新都轉成提醒。

> 📌 Antigravity 的產品、CLI、SDK、IDE 各有版本。`versions.antigravity` 只記錄
> [changelog Markdown](https://antigravity.google/docs/changelog.md) 的 `Antigravity 2.0` 產品區段；
> 歷史 `agy --version` 的 `1.0.13` 是 CLI 版本，不可混入產品欄。CLI major 目前沒有獨立版本告警。

09-30 本機修復後，每輪報告固定列「本輪版本取得結果」。Antigravity 的版號、區段及發行日期
來自所選記錄的解析結果；只有版本字串時不補造區段／日期。解析失敗保留 baseline 並輸出
`CHECK_FAILED`，錯誤附來源、標題與原始行號。新增診斷先壓平控制字元／空白、限制 240 個文字
字元，再 escape HTML、方括號及反引號，防止被當成 CI 訊號；這沒有修復既有摘錄的通用問題。
解析器精確選區段，未知發行格式或區段改名會可見失敗，不回退較舊版號。路徑與版本目前各抓一次，
摘要不證明兩者使用同一份正文。詳見 [實作紀錄](./rounds/2026-09-29-codex.changelog-recovery-implementation.md)。

CLI 1.2.10 的目錄登記改成平坦載入，巢狀項目可能需 `include_only`（C-118）；CLI 1.2.11 的
agents discovery／plugins 啟用修復亦已人工分類。這些語意不能因 token 已存在就視為沒有變化。
共用正文、CLI major 監控、`analyze_report()` 只認獨立成行訊號，以及 [#21](https://github.com/ldsAS/dev-ai-skills/issues/21)
的範本／登記檔問題，仍依 [計畫第 7 節](./rounds/2026-09-29-codex.changelog-recovery-plan.md#7-留待後續的工作與回復策略) 分案處理。

### 本機測試與手動 dry-run

```bash
python -m pip install -r tests/requirements.txt
python -m unittest discover -s tests -p 'test_*.py'
python scripts/check_updates.py --dry-run
```

M1 的 `workflow_dispatch` 預設 `dry_run: true`，使用同一份規則式報告，保留 job summary 與
失敗狀態，跳過 AI 摘要、Issue 通知、恢復關閉及 baseline commit／push。只有排程，或手動
明確選擇 `dry_run: false` 才允許這些寫入。未知／缺少的模式輸入會停留在 dry-run。
這項保護要在該 workflow 版本已存在於執行 ref 時才生效；不應 dispatch 尚未更新的版本。
本機測試直接解析 workflow 條件並執行 checker 的 Bash 步驟（fixture 取代網路 checker）；
它不等同 GitHub runner E2E。M1 部署狀態及取證見 [本輪紀錄](./rounds/2026-09-22-codex.m1.md)。

### 查監控盲區

```bash
python scripts/check_updates.py --coverage
```

列出每條主張是否有監控 token 涵蓋。**沒有涵蓋的就是路徑 token 自動偵測照不到的地方**。
歷史快照（2026-09-23）：整合 C-100～C-114 與 M1 baseline 後為 **59 條涵蓋、6 條盲區／共 65 條有路徑主張**。09-24 新增 C-115～C-117 後的輸出見 [實作紀錄](./rounds/2026-09-24-codex.rules-followup-implementation.md)，不得沿用舊數字當現況。
C-105 兩個記憶目錄與 C-83 已分別接入精準來源。歷史數字（09-11）為 46／7；請以實際執行輸出為準。
目前 loader 仍會納入被取代列，工具 scope 與反向主張也尚未獨立分類，這些限制列於 M2 計畫；
本數字不是「65 條有效且獲語意驗證的主張」。

> ⚠️ **2026-09-11 修正：此處的數字在那之前被高估。** `report_coverage()` 原本自己內嵌了一份
> 比對邏輯，比告警時的歸屬寬鬆，於是把「不可能見證該路徑變動」的來源也算成涵蓋 ——
> 例如 `.agents/ORIGINAL_REQUEST.md`(C-55) 只因為某來源有一個裸 `.agents/` token 就被算成
> 有涵蓋，但上游改掉那個檔名時裸 `.agents/` 不會變，監控不會響。兩邊統一後，盲區由 2 條
> 變成 7 條（見 C-102）。**監控本身沒有變差，是報表變誠實了。**

目前需人工辨識的證據類型（不等於 `--coverage` 自動計數分類；M2 尚未實作）：

| 盲區 | 為什麼照不到 |
| :--- | :--- |
| C-24 `~/.gemini/tmp/`、C-78 `User/workspaceStorage/` | 含正向位置事實，移動時仍需人工複驗；不因位於 repo 外就算純反向主張 |
| C-55 `.agents/ORIGINAL_REQUEST.md` | 歷史二進位取證，現有官方來源無精準 token；C-117 的子目錄排除是防禦政策，尚無寫入證據 |
| C-41 `.agents/AGENTS.md`、C-42 `.agents/settings.json` | 保留 1.0.13 歷史；現行文件／政策分別由 C-115／C-116 取代（C-116 於 2026-12-15 再由 C-124 取代）。即使歷史列被新 token 命中，也不代表舊否定結論重新成立 |
| C-43 `.agents/settings.local.json` | 負向讀取主張只限受檢版本；未有新反證，仍需人工複驗。Git 排除成立不證明檔案存在或不存在 |
| C-110 CLI 全域探索 | 此歷史輪次維持有疑；10-01 的 CLI 1.2.14 限定實測見下方 G5，不改 installer |
| IDE Workflows 的時間／機制文字 | [新頁](https://antigravity.google/docs/ide/workflows.md) 09-24 取得 2,181 bytes 正文，現有抽取器 0 token；文件規劃於 2026-11-01 前轉向 skills。已人工複閱，不加入零 token 來源假裝涵蓋；後續複驗節奏／監控方式由 M2／M3 設計 |

→ 行動項只有一條：**這幾條的複驗不能依賴排程**，要靠時間或明確風險觸發的人工檢查。

即使顯示「有涵蓋」，也只表示官方來源中能比對到相符 token，不代表路徑用途、內容結構或
實機行為已被自動驗證。

---

## 相關檔案

| 檔案 | 用途 |
| :--- | :--- |
| [`CLAIMS.md`](./CLAIMS.md) | 主帳本，唯一真相來源 |
| [`ADJUSTMENT-PLAN.md`](./ADJUSTMENT-PLAN.md) | 安裝範圍與機制邊界的調整規劃（含與其他 skill 的重疊檢核） |
| [`rounds/TEMPLATE.md`](./rounds/TEMPLATE.md) | 交接包模板 |
| `rounds/YYYY-MM-DD-<tool>.md` | 送出的交接包 |
| `rounds/YYYY-MM-DD-<tool>.reply.md` | 收回的結果 |
| `../../../scripts/last_checked.json` | 官方文件的 token 快照（機器可比對） |
| `../../../.github/workflows/check-updates.yml` | 每日自動偵測 (a)(b) 類漂移 |

## 2026-10-01 通知交付修正（A／G1）

更新報告按 repository＋run id 歸屬 issue；同 run attempt 重試只查同一張，查找包括已關閉項及所有分頁，不再按舊 #15 的標題追加。failure issue 的原處理不變。比較規則式報告的 SHA，AI 摘要與 footer 不參與；closed 且報告相同可視為已交付，closed 但內容不同則失敗並禁止 baseline 寫回，需人工核查。create 回應不明只重新查找，不盲目 create。所有必要通知完成後才允許寫回 baseline；這不是跨 run 語意去重，也不自動關閉既有更新 issue。

## 現行候選涵蓋率（2026-10-01 C 批）

`被取代`／`被取代→C-N` 與 `移出範圍` 留在帳本供追溯，現行載入／token 歸屬／coverage 排除它們。「有疑」保留待驗；不從「不讀」等散文推測語意。C-117 是防禦政策，例子在主張欄，Git 邊界由範本測試保障，不以官方有沒有出現該範例衡量。coverage 是文字候選可對應度，不等於工具語意或 runtime 已驗證；M2 的 glob、同名工具 scope、負向欄位仍未完成。

CLI major 尚無自動監控欄位；人工觀察到 CLI 主版號跨越時才觸發 M3 §4.3 提前複驗，不能期待現有每日產品版號監控必定通知。G2 未核准；不新增排程。

## #21 的文件依據與精準例外（D1）

agy 1.2.14 內嵌文件仍明示提交 `.agents/skills.json` 及 repo 內團隊 skills（C-119）；五版放行精準檔名，`.bak`、`agents.json`、`plugins.json` 不類推。提交前確認 entries.path 的解析位置：repo 相對可落在庫外、绝對／`~/` 參照可能屬個人環境。D1 只確認文件定位與分享依據；#21 的 CLI 實際載入另看 G5 隔離實驗，不將同一份文件當 runtime 證據。裸檔名抽取 G3 未做，仍是已知自動監控缺口。

## G5 CLI 隔離實測（2026-10-01）

agy 1.2.14 在本 Windows 帳號、`-p --mode plan` 下，`~/.gemini/config/skills/` 的獨特探針載入，`~/.gemini/antigravity-cli/skills/` 的獨特探針未載入；config 陰性／移除對照均不可用，正例 stream-json 的 view_file 指向 config 的實體 SKILL.md 並回傳 prompt 未提供的隨機碼。現有 installer 已含 config 目標，本輪不改 installer 路徑。不是同名技能 precedence 結論，app／IDE 未測。C-110 改為版本／環境／模式限定的已驗證，歷史疑點保留。

#21 的 repo 內相對 entries.path 也通過 registry 新增／移除對照；C-119 補入此單一 CLI 行為範圍。三個全域 skills 目錄逐檔清單／hash 與升級前完全一致，所有探測技能和自建目錄已移除。詳見 [實測紀錄](./rounds/2026-10-01-codex.c110-runtime.md) 與 [可核對證據](./rounds/2026-10-01-codex.c110-runtime-evidence.json)。
