# Phase 0 執行清單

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

依使用者完整規格直接執行，僅初始化與文件，不新增應用程式功能。使用目前 Workspace，不另建工作樹；不安裝、不推送、不提交。此清單是本次初始化任務紀錄，沒有啟動後續階段。

- [x] 盤點空工作區與既有 Git 狀態。
- [x] 盤點 Skills，讀取適用規範與相關參考。
- [x] 執行 Python、Git、Node.js、npm、GPU 基本檢測，區分已登錄與可執行。
- [x] 建立規格、架構、設計、開發規範與證據紀錄機制。
- [x] 建立目錄與安全環境範本，不寫真實金鑰。
- [ ] 建立本機 Git repository：本次 git init 被環境拒絕，仍為阻礙。
- [x] 執行初始化驗證並記錄真實結果：73 項，61 通過、12 受阻、0 失敗，退出碼 1。
- [x] 對照需求檢查文件，記錄未全數通過結論；停止於 Phase 0。

驗證：python scripts/verify_phase0.py；人工逐項比對 PROJECT_SPEC.md、ARCHITECTURE.md、DESIGN_GUIDELINES.md、PROGRESS.md。若 Git 不可用，不能宣稱 Phase 0 全數通過。

## 重新開啟工作區複驗

- [x] 讀取既有文件與適用 Skills，保留專案成果。
- [x] 正式桌面路徑的一般檔案建立、修改、移除實測成功。
- [x] 重試 Git 初始化：仍受 .git 寫入限制。
- [x] 重測 Python 3.11：launcher 與直接路徑均不可執行。
- [ ] Python 3.11 專案 .venv 與 pip：前提未成立，未執行。
- [x] 重跑既有驗證：73 項，61 通過、0 失敗、12 受阻。
- [x] 更新紀錄並停止；Phase 0 尚未正式通過。

## 最終驗收狀態（取代先前清單狀態）

- [x] Git repository、phase-0、status 及原先 12 項 Git 檢查由 Codex 獨立通過。
- [x] 41 條 ignore 代表案例均由 Git 實測通過。
- [x] .venv 存在；Python 3.11.9／pip 24.0 由使用者外部 PowerShell 確認。
- [x] 相同 73 項斷言以 PowerShell 獨立複核通過，來源明確標記。
- [ ] 原 Python 驗證工具在正式 .venv 完整執行：Codex 啟動受 Sandbox 限制，待外部結果。
- [x] 更新紀錄，停止於 Phase 0；Playwright 與 GPU 模型推論延後。


## 版本保存待辦

Phase 0 已正式通過。第一個本機 Commit 未完成：git add 與 git commit 均因 .git/index.lock 寫入拒絕而退出 128；沒有 HEAD／Commit Hash，phase-0 工作樹仍有未追蹤檔案。詳見 DEVELOPMENT_LOG.md。本項不改寫已通過的驗收結果，也不授權 Phase 1。
