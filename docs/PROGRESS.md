# 專案進度

## 2026-12-16 Phase 2 回應驗證

Phase 2 驗收通過。使用者執行 67 項測試全過，真實 iAI 測試通過。Git 需於一般 PowerShell 提交。Phase 3 未開始。下方為歷史紀錄。


## Phase 2 推薦 API

已寫入 20 款 IBA 經典酒譜、44 種材料、推薦 API、測試及驗證工具。Phase 2 尚待一般 PowerShell 回報 pytest 與真實測試結果，未提交。Phase 3 未開始。


## 2026-12-16

Phase 1 驗收通過，使用者授權 Phase 2。Git index.lock 寫入遭拒，尚未提交。以下為歷史紀錄。


## Phase 1 接續：模型政策已變更，比較實驗待外部執行

文字採學校現有通用 LLM，不限定 OpenAI GPT，核心架構不變。Phase 0 維持通過，Phase 1 持續進行，Phase 2 未開始。

使用者外部實測已完成：requirements 安裝成功、pip check 無破損相依、舊版 pytest 38 passed／1 warning／1.20 秒、真實 GET models HTTP 200／12 個模型／0.838 秒。Codex 已讀本機模型證據核對，沒有自行重跑 API。

已移除 GPT 名稱過濾與錯誤訊息，單模型工具仍需 ID 在真實清單中。新增三個 Furen 模型固定案例比較、嚴格 JSON／材料界限評估、原文保存、人工品質欄位及本機 Health Check 工具。安全與錯誤處理保留，未新增依賴。

尚待：修改後單元測試、warning 原文、三模型真實生成與人工評估、最終模型選擇、執行中的 FastAPI /health、Phase 1 最終安全審查與 Commit。Codex 不再重試受阻 Python，不要求重裝或重查 models。完整外部命令見 README。

## 本次模型選型變更前的紀錄（歷史，已由上方狀態取代）

## Phase 1：已授權，實作已寫入，驗收待執行

Phase 0 Passed / Completed，第一個本機 Commit 已存在：ba30df0 chore: complete Phase 0 project initialization。使用者於本次對話正式啟動 Phase 1，取代下方歷史紀錄的未授權狀態；Phase 2 未開始。

已寫入環境載入、FastAPI /health 與僅供本機的 /api/models、httpx iAI Service、Pydantic Schema、錯誤映射、離線 HTTP Mock 單元測試、分步真實 API 驗證及 PowerShell 操作工具。沒有完整酒譜邏輯、前端或圖像生成。

實際執行 .venv Python -m pytest 時無法建立基礎 WindowsApps Python 程序，退出碼 101；測試未收集、未執行，不能標示通過。未安裝套件、未取得真實帳號模型清單、未選定 GPT、未呼叫真實對話或 JSON 測試。不得以先前 Phase 0 的 73/73 或程式中單元測試的假回應替代 Phase 1 實證。

下一步依 README 在一般 PowerShell 安裝 requirements、pip check、執行 pytest 與 --step models；先回傳安全摘要，取得 GPT ID 後再各執行一次 chat／json。若無 GPT，停止並交由使用者決定。真實操作截圖由使用者保留，勿含 API Key。

Phase 1 未通過驗收，尚未建立對應 Commit；待真實與離線測試均通過後，才檢查暫存差異與建立本機 Commit，不 push。Playwright、GPU 模型推論仍 Deferred。

## 先前階段紀錄（歷史）

## Phase 0 正式結案：Passed / Completed

2026-12-13（Asia/Taipei）接獲使用者提供的正式驗收結果。使用者在 `C:\Users\User\Desktop\Bartender AI` 的一般 Windows PowerShell，使用專案 Python 3.11.9 虛擬環境執行：

```powershell
& .\.venv\Scripts\python.exe scripts\verify_phase0.py
$LASTEXITCODE
```

實測摘要：total 73、passed 73、failed 0、blocked 0，Exit Code 0。證據來源為使用者本次訊息；不是 Codex 本工作階段重新執行 Python 的結果，未取得完整逐項原始輸出，不補造 checks、執行時間或截圖。摘要保存於 `docs/phase0_verification.json`，前次結果保留於 previous_result。

先前 Codex 獨立複核為初始化項目 73/73、Git ignore 規則代表案例 41/41，原先 12 項 Git 受阻檢查全部解除。這些是不同且重疊的驗證範圍，不合併成單次測試總數。正式初始化測試為 73 項、73 通過、0 失敗、0 受阻；Playwright 與 GPU 模型推論兩類維持 Deferred，未列入 73 項。

正式後端使用 Python 3.11.9 與 `.venv`，pip 24.0；直譯器命令固定為 `.\.venv\Scripts\python.exe`，套件命令為 `.\.venv\Scripts\python.exe -m pip`。不使用系統 Python 3.9.7 或全域 pip。ComfyUI 後續可使用獨立 Python 環境。

Phase 0 驗收已正式通過並結案。歷史 Sandbox 限制保留於下方紀錄；它們是當時 Codex 工作階段的程序／寫入限制，不能描述為 Python 或 Git 安裝損壞。使用者已明確授權第一個本機 Commit：`chore: complete Phase 0 project initialization`；版本保存結果另記開發紀錄，不能將提交嘗試當作成功。

Phase 1 未開始；開始前仍須使用者明確啟動與學校 API 的 Base URL、路徑、HTTP 方法、認證方式、請求／回應格式、可用 model ID、相容性、配額／頻率與網路條件。金鑰僅由環境變數提供，不貼入文件。GitHub 上傳、模型下載、套件安裝與後續功能均未授權。

## 正式結案前的歷史紀錄

## 2026-12-13 最終驗收：目前狀態（Asia/Taipei）

本節為最新狀態；下方較早紀錄保留歷史，不能當作目前環境結論。

正式工作區：`C:\Users\User\Desktop\Bartender AI`。Codex 已獨立確認 Git repository 根目錄、分支 `phase-0`、`git status` 正常及 `.venv\Scripts\python.exe` 存在。未重新初始化 Git、未重建虛擬環境、未 commit、未安裝依賴或進入 Phase 1。

使用者已在一般 Windows PowerShell 實際確認 Python 3.11.9、專案 .venv Python 3.11.9、pip 24.0。這些是使用者提供的外部執行證據；Codex 本次執行 .venv 的版本、pip 與原始驗證工具時，仍遭 Sandbox 限制，回報無法啟動 WindowsApps 基礎 Python，原工具退出碼 101。這不表示 Git、Python 或 .venv 安裝損壞，也不撤銷使用者外部已完成的驗證。

正式後端環境固定為 Python 3.11.9 與專案 .venv。命令使用 `.\.venv\Scripts\python.exe`；套件命令使用 `.\.venv\Scripts\python.exe -m pip`。禁止使用系統 Python 3.9.7 或全域 pip。使用者訊息的 `..venv` 視為路徑筆誤，實際使用現存的 `.venv`。未來 ComfyUI 可以使用獨立環境。

驗證結果分開計數：

| 範圍與證據來源 | 總數 | 通過 | 失敗 | 受阻 | 延後 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex PowerShell 獨立複核原工具相同 73 項斷言 | 73 | 73 | 0 | 0 | 0 |
| Codex 原 Python 工具本次執行 | 73 | 0 | 0 | 73 | 0 |
| Codex Git ignore 每條規則代表案例 | 41 | 41 | 0 | 0 | 0 |
| 後續階段能力：Playwright、GPU 模型推論 | 2 | 0 | 0 | 0 | 2 |

上述範圍重疊，不得加總。原工具的 73 受阻表示程序未啟動、斷言未執行，並非 73 個專案缺陷。獨立複核不是 verify_phase0.py 的輸出。原先 12 項 Git 相關受阻檢查已全部由 Codex 獨立解除：repository 根目錄 1 項、ignore 8 項、可追蹤例外 3 項。

`.gitignore` 41 條規則各使用一個代表路徑；以非 verbose 的 `git check-ignore --no-index` 退出碼判定忽略與否，再以 `-v` 保存規則證據。verbose 對否定規則也可能回傳 0，不能用它的退出碼把例外誤判為被忽略。`.env.example` 與 `outputs/.gitkeep` 均確認可追蹤；實際 .venv Python 匹配第 13 行 `.venv/`。未窮舉所有可能檔名。完整結果見 phase0_verification.json 及 phase0_ignore_recheck.json，舊結果保留為 previous_result。

既有必要文件、15 個用途子目錄、UTF-8、空白外部設定及固定技術均通過獨立檢查；未重建專案或修改核心架構。Natural Content、Humanizer、Superpowers、Find Skills 原文已確認並按適用部分使用；未安裝、更新或線上搜尋 Skills。

Phase 0：靜態與 Git 驗收已通過，正式最終驗收暫待原工具由正式 .venv 完整執行。只需在一般 PowerShell 執行：

```powershell
cd 'C:\Users\User\Desktop\Bartender AI'
& .\.venv\Scripts\python.exe scripts\verify_phase0.py
$LASTEXITCODE
```

預期必須由真實輸出確認為 73 通過、0 失敗、0 受阻，退出碼 0；目前未收到此輪外部結果，不能標為已完成。

Phase 1 尚未開始，也尚未具備完整開始條件：除上述最終結果，仍須使用者明確啟動，並提供學校 API 的 Base URL、路徑／HTTP 方法、認證方式、請求／回應範例、model ID 與必要相容資訊。不得猜測或呼叫尚未確認的 API。Playwright 與 GPU 模型推論維持 Deferred。

## 先前檢查紀錄（歷史）

更新：2026-12-13（Asia/Taipei）。Phase 0 文件與目錄已建立；Git 初始化被 .git 寫入權限阻擋，因此 Phase 0 尚未全數通過。驗證細節見 TEST_REPORT.md。Phase 1–7 均未開始，尚無可操作 Web 應用程式。

## Phase 0 檢查範圍

工作區盤點、Skills 盤點與原文讀取、Python/Git/Node/npm/GPU 基本檢測、目錄、AGENTS、規格、架構、設計、README、開發及 AI 紀錄、測試及進度、安全 ignore、空白環境範本、本機 Git、初始化驗證與文件一致性檢查。

## Phase 1 開始前

需要學校官方 API 文件或有效範例，包含 Base URL、實際路徑與 HTTP 方法、認證方式、請求及回應 JSON、GPT 可用 model IDs、串流／結構化輸出支援、配額、頻率限制、逾時、校內網路或 VPN 需求。提供範例時先移除金鑰與個資；真實金鑰僅在本機環境變數設定，不貼入文件或對話。

先確認可正常執行的 Python 版本；3.11 目前無法由 launcher 啟動，3.9.7 雖可執行但未驗證未來依賴。後續僅於專案虛擬環境安裝選定版本。需使用者明確啟動 Phase 1，現階段不自行處理。

GitHub repository URL、部署方式、ComfyUI 位置、SDXL checkpoint 與工作流將於對應階段確認，不阻礙 Phase 0。Playwright 安裝與瀏覽器驗收尚未執行。

## 2026-12-13 工作區重新開啟後複驗（Asia/Taipei）

正式工作區為 `C:\Users\User\Desktop\Bartender AI`。本次延續既有成果，未重建專案。根目錄測試檔實際建立、讀取、改寫、再次讀取及刪除均成功。一般檔案寫入權限已可用，但不代表 `.git` 亦可寫入。

`git init -b phase-0` 仍回報 `C:/Users/User/Desktop/Bartender AI/.git: Permission denied`；`git rev-parse --show-toplevel` 失敗，未建立 `.git`、分支或遠端。工作區權限設定明列 `.git` 為唯讀；本次執行環境的 sandbox_approval 類別自動拒絕，因此沒有可用的提權申請途徑。未修改 ACL、安全設定、全域 PATH，未改用其他 Git metadata 位置繞過限制。

Python 預設版本實測為 3.9.7。`py -0p` 列出 3.11，但 `py -3.11 --version` 無法建立程序；登錄的 WindowsApps 實體路徑直接執行回報存取被拒，使用者 WindowsApps 別名直接執行回報系統無法存取該檔案。不能據此判定 Python 安裝損壞。Python 3.11 未證實可執行，因此依本次條件未建立 `.venv`，專案 Python／pip 未驗證；未以 3.9 替代，未重裝或安裝依賴。

既有 `python scripts/verify_phase0.py` 已重新執行（實際使用 Python 3.9.7）：73 項，61 通過、0 失敗、12 受阻，退出碼 1；輸出更新於 `docs/phase0_verification.json`。原本 12 項解除數為 0：repository 根目錄 1 項、ignore 8 項、可追蹤例外 3 項仍受阻。Python／虛擬環境及寫入探針不在這 73 項內，另行記錄，不混入計數。

逐行人工檢查 `.gitignore`，保留既有規則；每條非註解規則各選一個代表路徑執行 Git 真實匹配，全部因無 repository 而受阻，詳見 `docs/phase0_ignore_recheck.json`。這不能視為規則已通過驗證，也不代表所有可能檔名已窮舉。

本次已重新讀取 Natural Content 主檔與 prose／web-content 參考、Humanizer 4.0.0、Find Skills，以及本機 Superpowers 7.1.0 的適用規範。只採文件編修、既定任務追蹤與證據先於結論；未安裝或更新 Skills、未線上搜尋、未派子代理。使用者本次明確範圍優先於通用工作樹、提交及交接流程。

Phase 0 尚未正式通過。需讓正式工作區 `.git` 可由正常授權寫入，並提供可實際啟動的 Python 3.11 執行環境，才能重試 Git、虛擬環境及 pip 驗證。未進入 Phase 1；未呼叫學校 API、未安裝模型或 Playwright、未上傳 GitHub。



## 版本保存待辦

Phase 0 已正式通過。第一個本機 Commit 未完成：git add 與 git commit 均因 .git/index.lock 寫入拒絕而退出 128；沒有 HEAD／Commit Hash，phase-0 工作樹仍有未追蹤檔案。詳見 DEVELOPMENT_LOG.md。本項不改寫已通過的驗收結果，也不授權 Phase 1。
