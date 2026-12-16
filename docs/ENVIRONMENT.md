# 環境檢查

## 外部驗證更新與本次操作限制

使用者一般 PowerShell 已成功安裝 requirements.txt，pip check 為 No broken requirements found，原本測試為 38 passed、1 warning、1.20 秒。沒有收到 pip list，故不捏造實際安裝版本或遞移依賴；既有 requirements 不變，本次不新增套件、不重裝。

Python 3.11.9／現存 .venv 不變。Codex Sandbox 的 Python 啟動限制已知，本次不再嘗試。執行測試只需一般 PowerShell 使用 .\.venv\Scripts\python.exe，不改全域 Python／PATH／安全設定。

LLM_MODEL／IAI_MODEL_ID 可設定實際授權的 iAI 文字模型；不限定 GPT，不自動改寫使用者 .env。候選 Furen-max／Furen-large／Furen-std 依官方用途與實際清單選入實驗，最終 ID 待品質及延遲評估。可選的 LLM_TIMEOUT_SECONDS 同一終端套用三者（1–120 秒），不代表官方效能承諾。

## 本次模型選型變更前的紀錄（歷史，已由上方狀態取代）

## Phase 1 正式環境與安裝狀態

Python 3.11.9／專案 .venv／pip 24.0 沿用使用者外部 PowerShell 的既有實測，不重新診斷。正式命令 .\.venv\Scripts\python.exe；套件使用同一直譯器 -m pip。ComfyUI 後續獨立環境不受此後端限制。

本次 .venv 啟動 pytest 失敗，退出碼 101；已知工作階段限制未解除，不代表 Python 安裝損壞。不改用系統 3.9、不重建 .venv、不改全域設定。

requirements.txt 選定：fastapi 0.115.12、uvicorn 0.34.2、pydantic 2.11.5、python-dotenv 1.1.0、httpx 0.28.1、pytest 8.3.5。這些是待安裝及驗證的版本，不宣稱最新版、已安裝、已通過相依或安全掃描。外部執行 pip install 後需 pip check 及 pip list 回傳實際解析版本；遞移依賴尚未鎖版。

不安裝 openai（SDK 相容性未驗證）、pydantic-settings（以 dotenv + Pydantic 即可滿足本階段）、ComfyUI／PyTorch／SDXL／Playwright。設定來源優先序為程序環境 > 專案 .env，同來源 LLM_* > IAI_*；不輸出設定物件中的金鑰。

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

檢查日期：2026-12-13（Asia/Taipei）。僅記錄本次工具可觀測結果，不代表使用者其他終端環境相同。

| 項目 | 實際結果 | 判定 |
| --- | --- | --- |
| PowerShell | 7.7.0 | 可執行 |
| Windows | Microsoft Windows NT 10.0.26300.0 | CIM 查詢權限不足，未確認產品版本名稱 |
| Python 預設 | 3.9.7；Python39/python.exe | 可執行；尚未驗證未來依賴相容性 |
| py launcher | 登錄 3.11-64，但 py -3.11 --version 無法建立程序 | 3.11 不可用；不能以登錄資訊宣稱可執行 |
| Git | 2.49.0.windows.1 | 可執行 |
| Node.js | v26.15.0 | 可執行 |
| npm.cmd | 11.21.3 | 可執行；不調整執行原則 |
| npm 全域清單 | 僅 npm@11.21.3 | 未見 Playwright |
| GPU | NVIDIA GeForce RTX 4060 | nvidia-smi 可辨識 |
| GPU 驅動 | 610.88 | 可查詢 |
| GPU 記憶體 | 8188 MiB | 裝置回報；不是 SDXL 實測 |
| Playwright CLI | Get-Command 無結果 | PATH 未找到 |
| Python Playwright | 預設 Python 的 pip show 找不到套件 | 未安裝於此直譯器 |
| rg | 命令不存在 | 改用 PowerShell 檔案列舉 |

未建立虛擬環境、未安裝依賴、未執行 GPU 運算、未確認 CUDA／PyTorch／ComfyUI／SDXL 相容性。Phase 1 須先決定可執行的 Python 版本，僅在專案虛擬環境安裝依賴。Node/npm 是後續 Playwright 工具候選，非前端框架依賴。

## 2026-12-13 工作區重新開啟後複驗（Asia/Taipei）

正式工作區為 `C:\Users\User\Desktop\Bartender AI`。本次延續既有成果，未重建專案。根目錄測試檔實際建立、讀取、改寫、再次讀取及刪除均成功。一般檔案寫入權限已可用，但不代表 `.git` 亦可寫入。

`git init -b phase-0` 仍回報 `C:/Users/User/Desktop/Bartender AI/.git: Permission denied`；`git rev-parse --show-toplevel` 失敗，未建立 `.git`、分支或遠端。工作區權限設定明列 `.git` 為唯讀；本次執行環境的 sandbox_approval 類別自動拒絕，因此沒有可用的提權申請途徑。未修改 ACL、安全設定、全域 PATH，未改用其他 Git metadata 位置繞過限制。

Python 預設版本實測為 3.9.7。`py -0p` 列出 3.11，但 `py -3.11 --version` 無法建立程序；登錄的 WindowsApps 實體路徑直接執行回報存取被拒，使用者 WindowsApps 別名直接執行回報系統無法存取該檔案。不能據此判定 Python 安裝損壞。Python 3.11 未證實可執行，因此依本次條件未建立 `.venv`，專案 Python／pip 未驗證；未以 3.9 替代，未重裝或安裝依賴。

既有 `python scripts/verify_phase0.py` 已重新執行（實際使用 Python 3.9.7）：73 項，61 通過、0 失敗、12 受阻，退出碼 1；輸出更新於 `docs/phase0_verification.json`。原本 12 項解除數為 0：repository 根目錄 1 項、ignore 8 項、可追蹤例外 3 項仍受阻。Python／虛擬環境及寫入探針不在這 73 項內，另行記錄，不混入計數。

逐行人工檢查 `.gitignore`，保留既有規則；每條非註解規則各選一個代表路徑執行 Git 真實匹配，全部因無 repository 而受阻，詳見 `docs/phase0_ignore_recheck.json`。這不能視為規則已通過驗證，也不代表所有可能檔名已窮舉。

本次已重新讀取 Natural Content 主檔與 prose／web-content 參考、Humanizer 4.0.0、Find Skills，以及本機 Superpowers 7.1.0 的適用規範。只採文件編修、既定任務追蹤與證據先於結論；未安裝或更新 Skills、未線上搜尋、未派子代理。使用者本次明確範圍優先於通用工作樹、提交及交接流程。

Phase 0 尚未正式通過。需讓正式工作區 `.git` 可由正常授權寫入，並提供可實際啟動的 Python 3.11 執行環境，才能重試 Git、虛擬環境及 pip 驗證。未進入 Phase 1；未呼叫學校 API、未安裝模型或 Playwright、未上傳 GitHub。
