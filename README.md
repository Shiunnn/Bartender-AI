# Bartender AI

基於生成式 AI 的智慧調酒推薦與視覺化系統

Bartender AI — A Generative AI-Based Cocktail Recommendation and Visualization System

研究所生成式 AI 課程期末專案。協助居家調酒者依現有材料與偏好取得最多三款酒譜，並主動生成成品示意圖。

目前僅有 Phase 0 文件與目錄；Git 已初始化於 phase-0。Phase 0 已正式通過（Passed / Completed）：使用者於一般 PowerShell 以專案 .venv 執行原工具，73/73 通過，退出碼 0；Codex 獨立檢查另行記錄，詳見測試報告。沒有可啟動的 Web 應用程式。學校 API 尚未確認，沒有真實模型輸出或圖像成果。

## 文件入口

- [專案規格](docs/PROJECT_SPEC.md)
- [架構](docs/ARCHITECTURE.md)
- [設計規範](docs/DESIGN_GUIDELINES.md)
- [進度與下一階段條件](docs/PROGRESS.md)
- [環境](docs/ENVIRONMENT.md)及 [Skills 檢查](docs/SKILLS_AUDIT.md)
- [測試報告](docs/TEST_REPORT.md)、[開發紀錄](docs/DEVELOPMENT_LOG.md)、[AI 使用紀錄](docs/AI_USAGE_LOG.md)
- [證據管理](docs/EVIDENCE_GUIDE.md)

## 固定技術

Windows／Python／FastAPI／Pydantic；HTML5、CSS3、Vanilla JavaScript；JSON 經典酒譜；學校 iAI API 的 GPT；ComfyUI 與 SDXL；Git、GitHub、Playwright。GPU 目標 RTX 4060。

## 本階段操作

在專案根目錄執行 `.\.venv\Scripts\python.exe scripts/verify_phase0.py` 驗證初始化。此命令不安裝套件、不連網、不呼叫模型。Git 已初始化，`git status --short` 可正常執行；第一個本機 Commit 已獲授權，但本工作階段因 .git/index.lock 寫入限制而未完成；詳見開發紀錄。未建立遠端或上傳 GitHub。

requirements.txt 僅保留說明，尚未選定或安裝版本。.env.example 的外部設定全部留空，不代表已支援某種 API。正式後端固定使用 Python 3.11.9 與專案 .venv；套件一律用 `.\.venv\Scripts\python.exe -m pip`。Phase 1 先確認學校介面，再於該環境建立可重現依賴；目前不要依 README 嘗試啟動服務。

## 目錄用途

app/ 為後端預留；frontend/ 為前端預留；data/ 存 JSON 與來源；prompts/ 保留 Prompt；workflows/ 存 ComfyUI API 工作流；scripts/ 為維護工具；tests/ 為後續測試；outputs/ 為本機生成原檔；docs/ 為規格、紀錄與經審查證據。空目錄以 .gitkeep 保留。



