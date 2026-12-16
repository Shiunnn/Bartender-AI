# 真實證據與實驗管理

Phase 1 模型證據見 phase1_verification.json。Phase 2 實測保存在 outputs/phase2/時間戳/real.json。空目錄與範本不算成果。

## 存放規則

prompts/ 保存版本化 Prompt；workflows/ 保存實際 ComfyUI API 工作流；outputs/ 保存實際模型原始回應與生成原圖。outputs 預設不提交，原始資料保留在本機。docs/prompt_experiments/ 保存經脫敏實驗記錄；docs/screenshots/ 僅放真實操作且經隱私檢查的截圖；docs/evidence_private/ 放私密提示或未脫敏材料，Git 忽略。

實驗識別建議 YYYYMMDD-HHMMSS-用途，標明時區。相同實驗的輸入、Prompt、文字結果、原圖、操作截圖與說明使用相同識別。原圖保留，不以後製圖片替代原圖。提交 Git 的證據須人工檢查金鑰、個資與授權；未提交原檔須於清單記錄保存位置及 SHA-256，保管備份由後續交付流程確認。

## 每次真實執行必填

| 欄位 | 內容 |
| --- | --- |
| 識別、時間、操作者 | 真實值與時區 |
| 目的與假設 | 本次調整希望解決的具體問題 |
| 輸入與 Prompt 版本 | 原始輸入、模板及最終送出內容，敏感資料另存 |
| 模型與設定 | 服務商、實際 model ID、參數；未知寫未知 |
| 圖像設定 | checkpoint、工作流版本、seed、尺寸、steps、sampler 等實際值 |
| 結果 | 原始文字／原圖路徑與雜湊，成功、失敗或取消 |
| 操作證據 | Web、模型文字介面或 ComfyUI 真實截圖，含關聯識別 |
| 評估 | 材料限制、酒譜正確性、圖文對齊及觀察到的問題 |
| 比較與解釋 | 調整前後差異；使用者理解後的說明，不代寫虛構理解 |
| 限制 | 失敗原因、重試、不可重現因素、成本與時間（有量測才填） |

docs/AI_USAGE_LOG.md 另記 AI 輔助開發工具、任務 Prompt、產出、採用修改與人工理解確認。期末 PDF 依 PROJECT_SPEC.md 清單整理證據，YouTube Demo 及 GitHub URL 尚未建立。
