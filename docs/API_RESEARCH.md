# 高科大 iAI API 調查

## 現行文字模型政策與實證

使用者已正式授權改採高科大 iAI 現有通用 LLM，不限定 OpenAI GPT。其餘 iAI API／httpx／FastAPI／Pydantic／原生前端／ComfyUI／SDXL 不變。Furen 系列不可描述成 OpenAI GPT，不猜底層架構、精確參數量或訓練資料。

使用者一般 PowerShell 實測：GET https://www.iai.nkust.edu.tw/aihub/v1/models 回傳 HTTP 200，耗時 0.838 秒，12 個模型。Codex 本次僅讀取已存在的 outputs/phase1/models_latest.json，核對 method、http_status、elapsed_seconds 及 ID；沒有再次發請求。此證據解決了本帳號 GET／POST 的方法疑義；405 回退僅保留作相容錯誤處理，不代表已實測 POST。

實際清單：Asr、Speaker、Embedding、Pic-large、Furen-reranker、Furen-coder、Furen-std、Furen-omni、Nkust、Pic-small、Furen-max、Furen-large。

## 官方模型定位

本次透過瀏覽器實際讀取 [官方模型頁](https://www.iai.nkust.edu.tw/models)，三者均列在大型語言模型（LLM）類別，標示 Chat Completions。

| 候選 ID | 官方用途摘要 | 本次如何使用 |
| --- | --- | --- |
| Furen-max | 長上下文、複雜對話、知識推理與指令執行 | 一次固定酒譜 JSON 生成測試 |
| Furen-large | 長文本分析、上下文理解與複雜指令遵循 | 同一輸入、同一請求欄位 |
| Furen-std | 開放領域對話、知識問答與一般文字生成 | 同一輸入、同一請求欄位 |

用途宣傳不是本專案品質實證。官方頁沒有可供本次獨立驗證的完整模型卡、精確上下文長度、訓練資料或底層模型映射；均標未知，不依名稱或頁面概括的規模說法判定品質。帳號實際計費與剩餘額度也尚無資料。JSON Mode／Structured Outputs 未確認，不宣稱支援。

## 比較實驗規格

scripts/compare_iai_models.py 是 Phase 1 本機固定案例，不是 Phase 2 推薦系統。每個模型一次，共最多三次 POST /v1/chat/completions，固定 SYSTEM、USER_PROMPT、Gin 60 ml／Tonic Water 180 ml／Lime Juice 15 ml／足量冰塊與清爽微酸、不額外加糖的需求。Gin／Tonic 必用，Lime 可選，要求標記創意特調，不新增材料或裝飾。JSON 需 name、recipe_type、flavor、ingredients、steps、glass、ice。

三者均只送 model 與 messages，不猜測支援 temperature、seed、max_tokens、response_format。請求欄位一致不等於伺服器內部生成預設相同，這是比較限制。共用同一個本機 timeout，單次結果不具統計代表性。

實驗版本 phase1-furen-recipe-v1；每次結果記錄 Prompt、SHA-256、實際 model ID／response model、HTTP、耗時、Usage（若有）、僅經敏感資訊遮蔽的原始文字、JSON 與嚴格 Pydantic 結果。截斷原文仍保留但不得判通過；schema 輸入錯誤只保存欄位路徑與錯誤型別，避免洩漏輸入。

Python 只自動檢查結構化材料名稱、必要材料及重複項合計是否超量，不宣稱完整語意驗證。步驟偷加材料、比例／風味合理性、實際可製作完整性及繁體中文自然度留給使用者讀原文評估。comparison.md／comparison.json 與各模型 raw_text.txt 保存於 Git 忽略的新輸出資料夾，逐次寫入避免丟失先前結果。API／網路錯誤停止，不重試；只有 JSON／材料驗證失敗可繼續下一個候選。

## 本次狀態

三個模型的生成實驗尚未執行，沒有品質排名或採用結論。舊版單元測試由使用者外部驗證 38 passed、1 warning、1.20 秒；修改後測試待外部重跑，warning 內容尚未提供，原因未知。已知 Sandbox 無法啟動正式 Python，未再次嘗試，不重新安裝套件、不重新查模型。FastAPI 執行中 Health Check 仍待外部驗收。

## 本次模型選型變更前的紀錄（歷史，已由上方狀態取代）

查閱紀錄：2026-12-13（Asia/Taipei）。來源為先前實際讀取的官方教材與網站，以及使用者本次明確提供的 API 規格；本次未重新呼叫學校 API。

- [官方教學中心](https://www.iai.nkust.edu.tw/setting)
- [官方請求格式教材](https://docs.google.com/document/d/1BaG1DVN6YbeyDoT4Z0uw_ocCa71txZB-fNgA4LZ0Cso/edit)
- [官方可用模型頁](https://www.iai.nkust.edu.tw/models)
- [官方 FAQ](https://www.iai.nkust.edu.tw/faq)

| 項目 | 文件確認狀態 |
| --- | --- |
| Base URL | https://www.iai.nkust.edu.tw/aihub |
| Chat | POST /v1/chat/completions |
| Models | /v1/models；文字寫 POST，curl 範例寫 GET，待帳號實測 |
| 認證 | Authorization: Bearer API Key |
| JSON 請求 | Content-Type: application/json；model、messages 必填，訊息含 role、content |
| GPT ID | FAQ 的 azure_gpt4o 僅為線索，帳號權限及目前供應未確認 |
| JSON Mode／JSON Schema | 未找到足以確認的契約，不發送猜測的 response_format |
| 回應 choices／usage | 程式目前採 Chat Completions 形狀解析，需真實回應驗證，格式不符會報錯 |

先前公開頁面讀到的 LLM 包含 Furen-coder、Furen-std、Furen-omni、Nkust、Furen-max、Furen-large；這不是本帳號的授權模型清單，也不能推論為 GPT。本次帳號模型清單尚未取得，無 GPT 選型結論。

## Phase 1 HTTP Client 決策

採 httpx 直接使用教材 URL 與 Bearer Header，避免預設 OpenAI SDK 相容性。httpx 官方提供 AsyncClient、Timeout、MockTransport，適合此階段隔離離線 HTTP 測試；未安裝 openai SDK，也未宣稱完整 OpenAI 協定相容。

程式只允許已確認的官方 Base URL，停用 redirect 與自動重試；總逾時預設 45 秒、可設 1–120 秒，回應上限 1 MiB。這些是專案保護界限，不是校方 SLA。若學校網路需要 Proxy，現階段 trust_env=False 不會讀系統 Proxy；應先確認官方連線條件，不能擅自放寬。

模型 GET 成功才記錄結果；只有 405 時可改 POST 一次。認證、權限、429、5xx、網路錯誤直接停止。若沒有 GPT 候選，停止選型並回報模型 ID，不以 Furen 代替。若有多個候選，先依官方模型身分與額度選擇，不以名稱推測品質或大量呼叫作比較。

真實測試工具：scripts/probe_iai.py。models 階段僅保存經欄位白名單處理的 id/name 與 HTTP 觀測；不是完整原始回應。chat/json 保存固定 Prompt、脫敏文字、實際 HTTP 狀態、耗時、模型回傳 ID 與整數 Usage。記錄存 outputs/phase1，Git 忽略；請使用者保留實際操作截圖並確認無個資，不能補造。

## 目前結果

真實模型查詢、GPT 一句話對話與 JSON 測試均未執行。Codex 的正式 .venv pytest 啟動受 Sandbox 阻擋，退出碼 101；不使用其他 Python 或工作區外環境繞過。依人工協作規範交由一般 PowerShell 執行。待使用者回傳模型清單後再確認 GPT ID。Phase 1 未通過驗收。
