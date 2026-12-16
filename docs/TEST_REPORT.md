# 初始化驗證報告

## 2026-12-16 Phase 2 回應驗證

使用者一般 PowerShell 執行 pytest，67 passed，1 warning，0.48 秒，無跳過，含舊回應重播與拒絕測試。既有 Starlette / AnyIO 棄用警告。其後一次真實請求 PHASE 2 REAL PASS，兩款皆 100%。Codex 已核對新舊檔案雜湊及內容。


## 2026-12-16 Phase 2 回應驗證

v2 外部實測檔 outputs/phase2/20261216T084811027859Z/real.json，SHA-256 ccd628931da3e00f2deee2ed97ff09089a28cfe0e25b15e50b3a8bed75b72756。HTTP 200。原始 JSON 可直接解析，未觸發修復。白色佳人與一款創意特調，後者五項共 220 ml，全部在庫存內。


## 2026-12-16 Phase 2 回應驗證

使用者外部 pytest 65 passed，1 warning，0.46 秒。真實 iAI HTTP 200，invalid_recipe。outputs/phase2/20261216T083219597243Z/real.json SHA-256 d5a0299620fe382b82d12fc4ef0538587eb54653c3668e73757dbcf760c66677。PowerShell 核對 474 字元，13 個左大括號、12 個右大括號。索引 237 起重複外層欄位，兩段內容完全相同。擷取完整副本後解析出 5 項，合計 285 ml，含酒精材料 75 ml。這是靜態核對。新版 pytest 與真實測試另記。


## Phase 2

PowerShell 靜態核對 20 款酒譜的 ml 順序、用量與材料名稱，未發現差異。git diff --check 通過。沙箱無法啟動 .venv。tests/test_phase2.py 僅使用離線 Mock。scripts/check_phase2.py 使用一次真實模型請求，要求白色佳人與創意特調均符合庫存。兩項執行結果待回傳。


## Phase 1 結案

使用者於 Python 3.11.9 執行 pytest，54 passed，1 warning，1.27 秒。Starlette TestClient 引用已棄用的 anyio.abc.BlockingPortal。


## Phase 1 外部證據複核

2026-12-13 的本機 /health 回傳 HTTP 200，內容符合預期。三次獨立 Chat 各回傳 HTTP 200，JSON、Schema、材料限制均通過。Furen-max 18.434 秒，Furen-large 8.724 秒，Furen-std 3.303 秒。每款只測一次。

Codex 閱讀三份原文後確認配比一致，步驟均可操作。max 較簡短，large 風味描述混用檸檬與萊姆，std 有分量與攪拌次數，但「自然上浮」不宜當作必要操作。採用使用者指定的 Furen-std。這是 AI 複核，未取得獨立人工評分。


## 本次模型政策修改的驗證狀態

證據來源明確區分：使用者一般 PowerShell 已完成原本版本的 requirements 安裝、pip check（No broken requirements found）、pytest（38 passed、1 warning、1.20 秒）、真實 GET models（HTTP 200、12 個模型、0.838 秒）。Codex 本次只讀取既有模型 JSON 核對；warning 內容未提供，原因不判定。

這些是修改前的真實結果；不將 38 passed 套用到本次新增／修改測試。依已知 Sandbox 限制，本次沒有重試 Python、重裝套件或呼叫模型。修改後測試尚未執行，無新的通過數字；三模型生成、品質評估與實際 FastAPI Health Check 均待外部執行。

新增／修正的離線測試涵蓋：Furen 與其他清單 ID 不受 GPT 字樣限制、未列 ID 仍拒絕、JSON fence 不悄悄移除、欄位型別／額外欄位、材料庫存合計超量、缺必要材料、三模型使用相同 Prompt 且一次請求、認證失敗即停止、JSON 驗證失敗仍比較其他模型、截斷原文保留但不通過。Mock 明確標示，不能當作真實生成。

本次驗收方式：一般 PowerShell 執行 pytest -ra，通過才執行 compare_iai_models.py；回傳 comparison.json、comparison.md 與 warning 原文。執行中 /health 由 check_phase1_health.py 保存 HTTP 與精確回應比對，不呼叫學校 API。不得補造截圖、模型文字、Usage 或速度。

## 本次模型選型變更前的紀錄（歷史，已由上方狀態取代）

## Phase 1 測試狀態

日期：2026-12-13（Asia/Taipei）。本次未取得任何 Phase 1 Python 執行成功證據。

| 範圍 | 實際狀態 |
| --- | --- |
| .venv Python -m pytest | 程序啟動受阻，退出碼 101；未收集、未執行，通過／失敗數均不適用 |
| 套件安裝與 pip check | 未執行，交由一般 PowerShell |
| 離線單元測試 | 已編寫；HTTP Mock 明確標示，不能作為真實串接證據 |
| 真實模型清單 | 未執行，帳號模型 ID 未知 |
| 真實 GPT 一句話 | 未執行，模型尚未確認 |
| 真實 JSON 能力 | 未執行；原生 JSON Mode／Structured Outputs 未驗證 |
| PowerShell 工具語法 | 已用 PowerShell Parser 檢查，0 個語法錯誤；未執行工具流程 |
| Git ignore | .env、.venv/Scripts/python.exe、outputs/phase1/probe.json 實際忽略 |
| git diff --check | 退出碼 0（已追蹤變更）；新增檔另外檢查 UTF-8 與敏感內容 |
| 基本敏感內容檢查 | 首輪 15 個變更／新增檔未發現真實本機金鑰或私鑰模式；不是專業掃描器保證 |

離線測試涵蓋：設定優先序、缺少 key／model、目的地限制、Health Check、模型清單回應解析、405 唯一回退、401／403／404／429／5xx、不重試、網路／逾時、無效 JSON、過大回應、redirect、缺失／截斷文字、嚴格 JSON 欄位、GPT 家族初篩、缺少模型清單證據、金鑰遮蔽與遠端存取拒絕。沒有聲稱看見測試 RED／GREEN。

外部完整驗收命令見 README 與 commands.txt。只回傳測試摘要與 probe 工具的脫敏 JSON，不傳 .env 或原始認證請求。實際套件清單、JUnit、模型／Prompt／生成結果保存 outputs/phase1（Git 忽略）。取得使用者實測後再更新統計，未捏造時間、速度、Token Usage、回應文字或截圖。

Phase 0 73/73 為歷史初始化驗收；其工具包含不得存在 app/main.py 的 Phase 0 條件，Phase 1 不再用它作通過門檻，保留原工具及證據不改。Phase 1 尚未通過，不 commit。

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

日期：2026-12-13（Asia/Taipei）。本階段只驗證初始化；應用程式、學校 API、ComfyUI、SDXL、Playwright、UI 與生成品質均未測試。

## 實際結果

`python scripts/verify_phase0.py`：73 項，61 通過、0 失敗、12 受阻，exit code 1。受阻為 repository 根目錄確認 1 項與 Git ignore／可追蹤判定 11 項；共同原因是 `git init -b phase-0` 寫入 .git 被環境拒絕。受阻不算通過。原始檢查輸出為 phase0_verification.json。

本次已實際檢查資料夾存在、必要檔案非空、UTF-8 可解碼且無替代字元、範本所有外部設定值留空、沒有 app/main.py 或 frontend/index.html，以及規格包含固定技術。這些檢查不能證明未實作功能正確。

另以 Python 讀取全部 13 份 Markdown，檢查相對 Markdown 連結：缺少目標 0。人工依使用者規格核對功能、技術、階段及禁止事項；未發現文件間技術或範圍衝突。Git 初次失敗後已移除 README／開發紀錄中誤寫的初始化成功敘述，統一為受阻。

## 本次 19 項交付核對

| 任務 | 結果 |
| --- | --- |
| 1 工作區 | 已盤點，起始為空目錄 |
| 2 Skills | catalog 與本機檔案已檢查，見 SKILLS_AUDIT.md |
| 3–4 環境及版本 | 已實測，見 ENVIRONMENT.md；3.11 無法啟動、CIM 受限均保留 |
| 5 資料夾結構 | 15 個用途子目錄存在，父目錄一併建立；空目錄 .gitkeep |
| 6 AGENTS.md | 已建立，含使用者 20 項原則及本次邊界 |
| 7 PROJECT_SPEC.md | 已建立 |
| 8 ARCHITECTURE.md | 已建立，屬未實作設計 |
| 9 DESIGN_GUIDELINES.md | 已建立，未宣稱視覺驗收 |
| 10 README.md | 已建立，明示無可啟動服務 |
| 11 DEVELOPMENT_LOG.md | 已建立 |
| 12 AI_USAGE_LOG.md | 已建立，未代稱使用者理解或虛構截圖 |
| 13 TEST_REPORT.md | 本文件及原始驗證輸出 |
| 14 PROGRESS.md | 已建立，Phase 1–7 未開始 |
| 15 .gitignore | 已建立且人工檢查；Git 實際匹配受阻 |
| 16 .env.example | 已建立，7 個設定值均留空 |
| 17 本機 Git | 未完成：.git 寫入權限拒絕 |
| 18 初始化驗證 | 已執行，受阻項未標成通過 |
| 19 文件一致性 | 已讀取與交叉核對，與目前受阻狀態一致 |

## 安全與一致性審查

.gitignore 包含 .env／環境變體、私鑰、虛擬環境、node_modules、測試產物、模型權重、原始輸出與私密證據；保留 .env.example 及 outputs/.gitkeep。僅人工檢查規則，Git 真實匹配待 repository 建立後重跑。不宣稱完成祕密掃描工具驗證。

規格保留最多三款、完整酒譜欄位、中英文別名、無酒精與額外材料限制、Python 符合度、可靠來源、主動生成、結構化視覺特徵與英文 Prompt、圖片失敗保留酒譜、AI 示意標記及課程證據清單。所有文件均將 GPT/iAI 與 ComfyUI/SDXL 列為固定技術，未知 API 與 GPT 版本維持未確認。

## 驗收結論

Phase 0 尚未全數通過：文件與目錄已就緒，本機 Git 初始化及其安全規則實測仍受權限阻擋。未修改 Windows 安全設定、未要求擴權、未改用其他 metadata 路徑繞過限制。後續在允許寫入 .git 的專案環境重跑 git init -b phase-0 及初始化驗證後，才能關閉此項。

Python 3.11 在當時 Codex 工作階段無法啟動、Playwright 未找到、CIM 查詢受限是已記錄的環境狀態，不代表本階段需要擅自修復。停止於 Phase 0。

## 2026-12-13 工作區重新開啟後複驗（Asia/Taipei）

正式工作區為 `C:\Users\User\Desktop\Bartender AI`。本次延續既有成果，未重建專案。根目錄測試檔實際建立、讀取、改寫、再次讀取及刪除均成功。一般檔案寫入權限已可用，但不代表 `.git` 亦可寫入。

`git init -b phase-0` 仍回報 `C:/Users/User/Desktop/Bartender AI/.git: Permission denied`；`git rev-parse --show-toplevel` 失敗，未建立 `.git`、分支或遠端。工作區權限設定明列 `.git` 為唯讀；本次執行環境的 sandbox_approval 類別自動拒絕，因此沒有可用的提權申請途徑。未修改 ACL、安全設定、全域 PATH，未改用其他 Git metadata 位置繞過限制。

Python 預設版本實測為 3.9.7。`py -0p` 列出 3.11，但 `py -3.11 --version` 無法建立程序；登錄的 WindowsApps 實體路徑直接執行回報存取被拒，使用者 WindowsApps 別名直接執行回報系統無法存取該檔案。不能據此判定 Python 安裝損壞。Python 3.11 未證實可執行，因此依本次條件未建立 `.venv`，專案 Python／pip 未驗證；未以 3.9 替代，未重裝或安裝依賴。

既有 `python scripts/verify_phase0.py` 已重新執行（實際使用 Python 3.9.7）：73 項，61 通過、0 失敗、12 受阻，退出碼 1；輸出更新於 `docs/phase0_verification.json`。原本 12 項解除數為 0：repository 根目錄 1 項、ignore 8 項、可追蹤例外 3 項仍受阻。Python／虛擬環境及寫入探針不在這 73 項內，另行記錄，不混入計數。

逐行人工檢查 `.gitignore`，保留既有規則；每條非註解規則各選一個代表路徑執行 Git 真實匹配，全部因無 repository 而受阻，詳見 `docs/phase0_ignore_recheck.json`。這不能視為規則已通過驗證，也不代表所有可能檔名已窮舉。

本次已重新讀取 Natural Content 主檔與 prose／web-content 參考、Humanizer 4.0.0、Find Skills，以及本機 Superpowers 7.1.0 的適用規範。只採文件編修、既定任務追蹤與證據先於結論；未安裝或更新 Skills、未線上搜尋、未派子代理。使用者本次明確範圍優先於通用工作樹、提交及交接流程。

Phase 0 尚未正式通過。需讓正式工作區 `.git` 可由正常授權寫入，並提供可實際啟動的 Python 3.11 執行環境，才能重試 Git、虛擬環境及 pip 驗證。未進入 Phase 1；未呼叫學校 API、未安裝模型或 Playwright、未上傳 GitHub。

完整性複核：本次修改前 SHA-256 清單共 34 個既有檔案，遺失 0 個；變更僅限本次紀錄與驗證輸出：docs\AI_USAGE_LOG.md, docs\commands.txt, docs\DEVELOPMENT_LOG.md, docs\ENVIRONMENT.md, docs\PHASE0_PLAN.md, docs\PROGRESS.md, docs\SKILLS_AUDIT.md, docs\TEST_REPORT.md。AGENTS、PROJECT_SPEC、ARCHITECTURE、DESIGN_GUIDELINES、README、.gitignore、.env.example、requirements.txt 及既有驗證工具均未變更。一般測試暫存檔已移除；.git 與 .venv 均未建立。




## 本機版本保存結果

Phase 0 功能範圍的正式驗收維持 Passed / Completed；本次追加的第一個本機 Git Commit 尚未完成。

提交前候選清單為 `git ls-files --cached --others --exclude-standard` 列出的 35 個文件、驗證工具與空目錄保留檔。已檢查內容與路徑，UTF-8 可讀；.env.example 的外部設定全部留空。未發現真實 API Key／私鑰特徵、電子郵件／電話／身分證特徵、憑證、大型模型、快取、截圖、.env、.venv 或應排除的 outputs 原檔。一般本機環境路徑保留作問題追蹤。這是候選內容審閱與基本模式檢查，不是專業祕密掃描工具的保證。

`git add --` 明確指定 Phase 0 檔案時，無法建立 `.git/index.lock`，回報 Permission denied，退出碼 128。實際暫存區清單及 diff 為空，`git diff --cached --check` 為 0；空暫存區的檢查不代表已完成待提交內容的暫存差異驗證。

已依授權執行 `git commit -m "chore: complete Phase 0 project initialization"`，同樣因 `.git/index.lock` Permission denied 而退出 128。`git rev-parse --verify HEAD` 退出 128（Needed a single revision），沒有第一個 Commit，也沒有 Commit Hash。目前分支 phase-0，工作樹仍有未追蹤的既有專案檔案，暫存區為空。

阻礙是本工作階段 .git 寫入限制；沒有調整全域 Git 身分／設定、Windows 安全設定、分支或 metadata 位置。現有執行授權不提供可用的 Sandbox 提權途徑。待在可寫入 .git 的正常環境完成暫存、實際差異安全審查與相同 Commit；不得僅依候選審閱直接宣稱已提交。未建立遠端或上傳 GitHub。Phase 1 未開始。


Phase 1 最終靜態複核：24 個變更／新增檔的 UTF-8 與禁止路徑／本機金鑰比對未發現問題，PowerShell Parser 仍為 0 錯誤。文件末尾空行經修正後重新執行 git diff --check；實際結果以本次工具輸出為準。這些不能替代 Python 語法、依賴、單元或整合執行測試。

本次靜態複核：27 個候選變更／新增檔的 UTF-8、禁止路徑與本機金鑰比對未發現問題；.env 與比較輸出仍由 Git 忽略，git diff --check 為 0。沒有 Python 語法或執行測試成功證據；未重新執行已知受阻的指令。
