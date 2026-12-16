# Phase 1 任務紀錄

使用者於本次對話明確授權 Phase 1。固定使用既有 Python 3.11.9／.venv、FastAPI、Pydantic、iAI 通用 LLM；不進入 Phase 2。

- [x] 確認 Phase 0 Commit ba30df0，.env 已忽略；API_RESEARCH.md 缺失，需補建。
- [x] 先建立離線單元測試，HTTP Mock 與真實 API 證據分開。
- [ ] 在正式 .venv 執行單元測試並取得真實結果。
- [ ] 真實查模型；只有 405 才從 GET 改試 POST。
- [ ] 比較 Furen-max／Furen-large／Furen-std 的真實 JSON 生成，再做人工品質評估。
- [ ] Phase 1 驗收通過後才做本機 Commit；不得 push。

已知 Sandbox 無法啟動 .venv 的基礎 WindowsApps Python；依本次人工協作規則不重複診斷。先寫測試及必要程式，測試交由一般 PowerShell 執行；未實際看見 RED／GREEN，不宣稱完成 TDD 或測試通過。

已寫入實作與交接命令；pytest 程序啟動退出 101，沒有測試執行結果。README、API_RESEARCH、環境／進度／測試／AI 紀錄已同步；Phase 1 Commit 與真實模型驗證仍未完成。

## 本次檔案範圍

新增：app/__init__.py、app/config.py、app/main.py、app/schemas/llm.py、app/services/iai.py、tests/test_phase1.py、pytest.ini、scripts/probe_iai.py、scripts/run_phase1.ps1、docs/API_RESEARCH.md、docs/PHASE1_PLAN.md、docs/phase1_verification.json。

修改：AGENTS.md、README.md、.env.example、requirements.txt、docs/PROJECT_SPEC.md、docs/ARCHITECTURE.md、docs/PROGRESS.md、docs/ENVIRONMENT.md、docs/TEST_REPORT.md、docs/DEVELOPMENT_LOG.md、docs/AI_USAGE_LOG.md、docs/commands.txt。

.env、既有 .venv、Phase 0 驗證工具與證據未改；沒有前端或圖像實作。

使用者已外部完成原版安裝、pip check、38 passed 及 GET 模型清單。本次新增 compare_iai_models.py、check_phase1_health.py、test_model_comparison.py，移除 probe_iai.py 的 GPT 判斷。修改後測試與比較／服務執行驗收仍待回傳。
