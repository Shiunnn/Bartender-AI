# 開發紀錄

## 2026-12-16 Phase 2 回應驗證

原先 Plan.model_validate_json 在 JSON 結尾即失敗，尚未進入材料正規化。單一 invalid_recipe 掩蓋了失敗位置。v2 改用單一巢狀範例。解析器只對語法錯誤且兩段完全相同的特定重複結構取完整副本，記錄警告，不補材料或改用量。拒絕重複鍵，重新執行嚴格 Schema 與原配方規則。錯誤僅顯示欄位或位置及受限原因。


## 2026-12-16 Phase 2

使用者授權範圍止於推薦 API。沿用 IAIService.chat、現有環境及依賴。選擇可用 ml 表示的經典酒譜，避開任意換算少許、滴數。模型只回經典 ID 與一款可選的新配方，以限制用量並避免自由文字步驟偷偷加入材料。沙箱拒絕寫入 .git/index.lock，需外部提交。


## 2026-12-16 Phase 1

依使用者決定選 Furen-std。保留原始比較，更新 phase1_verification.json。沙箱無法啟動 WindowsApps 的 Python 3.11，測試需使用一般 PowerShell。


## 2026-12-13 Phase 0

- 使用者提供完整規格，授權本機初始化並限制停止於 Phase 0。
- 初始工作區無檔案、無 Git repository。採目前工作區作專案根目錄，避免重複 Bartender_AI 子目錄。
- 檢查 Skills 與環境，讀取規範，建立文件、空目錄、安全範本與初始化檢查工具。
- 嘗試 git init -b phase-0，因 .git 寫入權限被拒絕而失敗；repository 與分支均未建立。未 commit、未設定遠端、未 push，未另選路徑繞過限制。
- 問題：rg 不可用，使用 PowerShell；CIM 查詢受限，不調整系統；Python 3.11 launcher 在當時 Codex 工作階段無法啟動，不修全域安裝；Playwright 未找到，未安裝。
- 取捨：requirements.txt 暫無依賴鎖版，待 Phase 1 確認 Python/API 後選定；不建立假 FastAPI 入口或假前端。
- 驗證與完整指令摘要見 TEST_REPORT.md、commands.txt；沒有模型或 Web 功能測試。

## 2026-12-13 工作區重新開啟後複驗（Asia/Taipei）

正式工作區為 `C:\Users\User\Desktop\Bartender AI`。本次延續既有成果，未重建專案。根目錄測試檔實際建立、讀取、改寫、再次讀取及刪除均成功。一般檔案寫入權限已可用，但不代表 `.git` 亦可寫入。

`git init -b phase-0` 仍回報 `C:/Users/User/Desktop/Bartender AI/.git: Permission denied`；`git rev-parse --show-toplevel` 失敗，未建立 `.git`、分支或遠端。工作區權限設定明列 `.git` 為唯讀；本次執行環境的 sandbox_approval 類別自動拒絕，因此沒有可用的提權申請途徑。未修改 ACL、安全設定、全域 PATH，未改用其他 Git metadata 位置繞過限制。

Python 預設版本實測為 3.9.7。`py -0p` 列出 3.11，但 `py -3.11 --version` 無法建立程序；登錄的 WindowsApps 實體路徑直接執行回報存取被拒，使用者 WindowsApps 別名直接執行回報系統無法存取該檔案。不能據此判定 Python 安裝損壞。Python 3.11 未證實可執行，因此依本次條件未建立 `.venv`，專案 Python／pip 未驗證；未以 3.9 替代，未重裝或安裝依賴。

既有 `python scripts/verify_phase0.py` 已重新執行（實際使用 Python 3.9.7）：73 項，61 通過、0 失敗、12 受阻，退出碼 1；輸出更新於 `docs/phase0_verification.json`。原本 12 項解除數為 0：repository 根目錄 1 項、ignore 8 項、可追蹤例外 3 項仍受阻。Python／虛擬環境及寫入探針不在這 73 項內，另行記錄，不混入計數。

逐行人工檢查 `.gitignore`，保留既有規則；每條非註解規則各選一個代表路徑執行 Git 真實匹配，全部因無 repository 而受阻，詳見 `docs/phase0_ignore_recheck.json`。這不能視為規則已通過驗證，也不代表所有可能檔名已窮舉。

本次已重新讀取 Natural Content 主檔與 prose／web-content 參考、Humanizer 4.0.0、Find Skills，以及本機 Superpowers 7.1.0 的適用規範。只採文件編修、既定任務追蹤與證據先於結論；未安裝或更新 Skills、未線上搜尋、未派子代理。使用者本次明確範圍優先於通用工作樹、提交及交接流程。

Phase 0 尚未正式通過。需讓正式工作區 `.git` 可由正常授權寫入，並提供可實際啟動的 Python 3.11 執行環境，才能重試 Git、虛擬環境及 pip 驗證。未進入 Phase 1；未呼叫學校 API、未安裝模型或 Playwright、未上傳 GitHub。

完整性複核：本次修改前 SHA-256 清單共 34 個既有檔案，遺失 0 個；變更僅限本次紀錄與驗證輸出：docs\AI_USAGE_LOG.md, docs\commands.txt, docs\DEVELOPMENT_LOG.md, docs\ENVIRONMENT.md, docs\PHASE0_PLAN.md, docs\PROGRESS.md, docs\SKILLS_AUDIT.md, docs\TEST_REPORT.md。AGENTS、PROJECT_SPEC、ARCHITECTURE、DESIGN_GUIDELINES、README、.gitignore、.env.example、requirements.txt 及既有驗證工具均未變更。一般測試暫存檔已移除；.git 與 .venv 均未建立。

## 2026-12-13 最終驗收與正式環境確認

依本次使用者授權驗收現有專案。正式後端採 Python 3.11.9／.venv，pip 24.0 為使用者一般 PowerShell 實測結果。Codex 自行確認 Git 根目錄、phase-0、status 與 .venv 存在；Sandbox 中 .venv 的 Python／pip／原驗證工具仍無法啟動，屬工作階段執行限制，非安裝損壞。本次未使用系統 Python 3.9.7 或全域 pip。

Codex 以 PowerShell 獨立複核原工具相同的 73 項斷言，73 通過、0 失敗、0 受阻；41 條 ignore 代表案例全部通過。原先 Git 相關 12 項全部獨立解除。原 Python 工具本次程序啟動受阻（exit 101），不冒充 73 項 Python 實測通過。JSON 保留來源與前次結果，詳見 TEST_REPORT.md。

已更新環境、進度、測試、命令與驗證證據，並同步 README、Phase 0 清單、Skills 紀錄。只做必要文件修訂，保留歷史；舊紀錄中「登錄失效」應修正為當時 Codex 程序啟動受限，不能推論安裝損壞。未改架構、Git、.venv、全域設定或安全設定，未 commit／push，未安裝套件、未呼叫 API、未下載模型。

Phase 0 暫待一般 PowerShell 使用 .venv 完整執行原工具；Phase 1 未授權啟動，學校 API 資訊仍待提供。Playwright 與 GPU 模型推論延後。本次 AI 輔助為驗收與紀錄編修，使用者原始指示保留於對話；未產生模型實驗或截圖，未代稱使用者已閱讀理解。底層模型版本未確認。


## 2026-12-13 Phase 0 正式結案與首次版本保存授權

使用者提供正式 .venv（Python 3.11.9）在一般 PowerShell 執行 verify_phase0.py 的真實摘要：73 項、73 通過、0 失敗、0 受阻，退出碼 0。依此將 Phase 0 標記 Passed / Completed；Codex 先前自行驗證的 73 項、41 條 ignore 與原先 12 項解除分別保留，不混算數量。先前 Sandbox 限制保留為歷史，未再次診斷或推論軟體損壞。

本次 AI 輔助範圍為結案文件、驗收摘要及 Git 提交前檢查；Prompt 來源為本次對話。未補造逐項 Python 輸出、截圖或執行時間；使用者理解未代為宣稱。已確認 Natural Content、Humanizer、Superpowers、Find Skills 適用規範，未安裝或更新 Skills。使用者明確授權本機 Commit，優先於舊文件本次不提交的歷史限制；不啟動通用工作樹、多代理或後續開發流程。

預定 Commit 訊息：chore: complete Phase 0 project initialization。提交狀態須以實際 Git 命令與 HEAD 驗證為準；尚不宣稱成功。未安裝套件、未呼叫 API、未下載模型、未建遠端或上傳 GitHub，Phase 1 未開始。

## 本機版本保存結果

Phase 0 功能範圍的正式驗收維持 Passed / Completed；本次追加的第一個本機 Git Commit 尚未完成。

提交前候選清單為 `git ls-files --cached --others --exclude-standard` 列出的 35 個文件、驗證工具與空目錄保留檔。已檢查內容與路徑，UTF-8 可讀；.env.example 的外部設定全部留空。未發現真實 API Key／私鑰特徵、電子郵件／電話／身分證特徵、憑證、大型模型、快取、截圖、.env、.venv 或應排除的 outputs 原檔。一般本機環境路徑保留作問題追蹤。這是候選內容審閱與基本模式檢查，不是專業祕密掃描工具的保證。

`git add --` 明確指定 Phase 0 檔案時，無法建立 `.git/index.lock`，回報 Permission denied，退出碼 128。實際暫存區清單及 diff 為空，`git diff --cached --check` 為 0；空暫存區的檢查不代表已完成待提交內容的暫存差異驗證。

已依授權執行 `git commit -m "chore: complete Phase 0 project initialization"`，同樣因 `.git/index.lock` Permission denied 而退出 128。`git rev-parse --verify HEAD` 退出 128（Needed a single revision），沒有第一個 Commit，也沒有 Commit Hash。目前分支 phase-0，工作樹仍有未追蹤的既有專案檔案，暫存區為空。

阻礙是本工作階段 .git 寫入限制；沒有調整全域 Git 身分／設定、Windows 安全設定、分支或 metadata 位置。現有執行授權不提供可用的 Sandbox 提權途徑。待在可寫入 .git 的正常環境完成暫存、實際差異安全審查與相同 Commit；不得僅依候選審閱直接宣稱已提交。未建立遠端或上傳 GitHub。Phase 1 未開始。

## 2026-12-13 Phase 1 後端基礎與受阻交接

已確認 Phase 0 第一個 Commit ba30df0 存在，未把 Phase 1 混入初始化版本；未切換分支或改寫 Git 歷史。本次使用者明確授權 Phase 1，並要求遇限制先完成可進行工作。

API_RESEARCH.md 原本不存在，依先前實讀官方教材及本次提供規格補建。採 httpx 直接組官方 URL，無 OpenAI SDK 相容假設；GET models 僅遇 405 才 POST，其他錯誤停止。沒有實際帳號模型清單，因此不選型、不以 Furen 替代 GPT。真實 probe 分 models／chat／json，後兩步受本機真實證據閘門限制；JSON 只做 Prompt 約束及 Pydantic 驗證。

先寫離線測試再寫程式，但 .venv pytest 啟動受 Sandbox 限制，退出碼 101，未完成可執行的 RED／GREEN 循環，不宣稱 TDD 完成。未再次測全域 Python、Launcher、ACL 或修改安全設定；未嘗試在其他環境執行 Python 繞過限制。套件與真實 API 測試待使用者一般 PowerShell 執行。

開發輔助：讀取 Natural Content、Humanizer、Find Skills、Superpowers 的適用原文及測試／驗證原則，查閱官方 httpx 與 FastAPI 測試文件。未搜尋安裝新 Skills、未派子代理；本次以使用者明確範圍和人工協作規則優先。Prompt 來源為本對話 Phase 1 指示；AI 產出為程式、測試、操作工具與文件。模型生成實驗尚無，未虛構使用者理解或截圖。

已讀取本機 .env 的內容僅用於不輸出值的安全比對；檔案受 ignore 保護，未改寫、未列印金鑰。沒有執行真實模型呼叫；沒有建立 Phase 1 Commit 或 push，驗收仍待執行。提醒使用者保存真實操作介面截圖並檢查敏感資訊。

## 2026-12-13 Phase 1 改採 iAI 通用 LLM 與三模型實驗

使用者正式授權取消 OpenAI GPT 限定。同步現行規格與工具，保留舊紀錄作歷史；不將 Furen 描述為 GPT，不推測底層架構、精確參數量或訓練資料。保留 API、httpx、FastAPI、Pydantic、原生前端、ComfyUI／SDXL，未新增依賴。

已接獲外部 PowerShell 的成功結果：requirements 安裝、pip check 無破損相依、原測試 38 passed／1 warning／1.20 秒、GET models HTTP 200／12 個／0.838 秒。Codex 另只讀既有 outputs/phase1/models_latest.json 核對上述模型查詢欄位，未再次執行。warning 原文尚無，不能推測原因。

本次實際讀取 Natural Content、Humanizer、Find Skills 與 Superpowers 適用驗證原則，採用忠實文件與來源區分；未安裝 Skills、未派子代理。官方模型頁透過瀏覽器查閱，三者用途寫入 API_RESEARCH.md，宣傳不當作性能實證。

新增比較工具以相同固定輸入各請求 Furen-max／Furen-large／Furen-std 一次；先寫離線驗證測試，再寫實驗工具。已知 Sandbox 不允許啟動 .venv，故本次未跑 RED／GREEN、不宣稱新測試通過。HTTP 錯誤即停止，schema 失敗則保存文字後測下一候選；截斷原文可被實驗保存但不通過。所有輸出在 Git 忽略的 outputs/phase1 新資料夾，無實驗結果時不填分數或排名。

AI 輔助內容為工具、測試、規格同步及人工操作文件；原始任務來源為本對話。實際生成、Usage、耗時及人工酒譜／中文品質評估待使用者外部操作，未代寫模型結果或使用者理解，未捏造截圖。沒有進入 Phase 2，沒有 Commit 或 push。
