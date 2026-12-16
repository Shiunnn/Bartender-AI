# 系統架構

## Phase 2 推薦流程

POST /api/recommend 限本機。先以 NFKC、大小寫與空白正規化查 44 種材料，忽略未識別輸入，生成配方遇到未知材料則拒絕。經典候選先依庫存與酒精條件篩選，Furen-std 一次選 ID 並可設計一款新配方。Pydantic 禁止多餘欄位。步驟、裝飾與缺料清單由後端建立。創意飲品限定直調，氣泡材料最後加。

data/classics.json 的 20 款配方均來自 IBA。source 保留原始分量、網址、日期。用量皆為 ml，果汁依來源使用鮮榨品。中文名稱、風味、色澤與簡化步驟為本專案整理。冰視為基本用品，裝飾選用，禁止額外材料時省略。符合度為已有必要材料種類除以必要種類，四捨五入至小數一位，未核對庫存容量。

strength 以含酒精材料占總液量分類。none 為零，light 不超過 25%，medium 到 60%，strong 超過 60%，any 不篩選。這個分類未考慮各酒款實際濃度或融冰，不能當作 ABV。無酒精僅採用材料表中標記無酒精的品項。配方限 45–350 ml，每項至少 1 ml、至多 95%，含酒精材料合計上限 120 ml，糖漿上限 30 ml 且不超過四分之一。這些是配方篩選規則，未經試飲。


Phase 1 已寫入後端基礎，尚未通過執行驗收；其餘為後續架構規劃。技術與範圍以 PROJECT_SPEC.md 為準。

## 資料流程

1. HTML5／CSS3／Vanilla JavaScript 收集現有材料與偏好，傳給 FastAPI。
2. Pydantic 驗證資料；Python 正規化中英文與別名，讀取 JSON 經典酒譜並比對材料。
3. 後端把候選酒譜、來源識別與限制交給學校 iAI API 的 LLM，取得個人化建議。
4. Pydantic 驗證模型 JSON；Python 重新核對經典來源、缺料、符合度及條件，最多回傳三款。
5. 使用者選擇酒譜並要求圖片；LLM 產出結構化視覺特徵與英文 Image Prompt，驗證後由 Python 套入 ComfyUI API 工作流。
6. ComfyUI 執行 SDXL；後端追蹤任務與輸出，前端顯示 AI 生成成品示意圖及實際 Prompt。圖像錯誤獨立處理，保留成功酒譜。

## 模組責任

| 位置 | 後續責任 |
| --- | --- |
| app/main.py | Phase 1 建立 FastAPI 入口及前端靜態資源掛載 |
| app/config.py | Phase 1 建立環境設定驗證；未設定服務不得默認呼叫 |
| app/api/ | 路由與 HTTP 錯誤映射，實際路徑待各階段定案 |
| app/services/ | 材料比對、推薦、學校 API、ComfyUI 服務 |
| app/schemas/ | Pydantic 請求、回應及外部輸出 schema |
| app/utils/ | 必要共用工具，避免過度抽象 |
| frontend/ | 表單、結果、圖像與狀態呈現 |
| data/ | 經典酒譜 JSON、材料別名及來源紀錄 |
| prompts/ | 文字及視覺 Prompt 版本 |
| workflows/ | 匯出的 ComfyUI API 工作流與版本說明 |
| outputs/ | 本機真實輸出，不直接提交 Git |
| tests/ | 後續單元、服務整合與 Playwright 驗收 |

Phase 0 只建立目錄的歷史界線已完成。Phase 1 建立 main.py／config.py 與最小 iAI Service，僅提供 /health、僅限本機的 /api/models 及 CLI 真實測試；不建立前端頁面或完整推薦。

## 信任邊界與錯誤

瀏覽器不接觸金鑰。所有外部輸出皆視為不可信資料；限制長度、數量、型別與允許值，前端文字安全呈現。模型不能自建來源或覆蓋經典比例。必要材料與選用裝飾分開；禁止額外材料時不可輸出缺必要材料的可製作建議。無酒精檢查依材料資料而非名稱猜測，未知成分須明確處理。

Phase 1 依官方教材使用 httpx 與 Bearer Header，URL 與限制見 API_RESEARCH.md；尚未完成真實 API 驗證，不宣稱 OpenAI SDK 相容。ComfyUI 端點、工作流節點、checkpoint、顯存及失敗恢復方式待 Phase 3 實機確認。RTX 4060 可被系統辨識，不代表 SDXL 已驗證可運行。

後續須測試逾時、無效 JSON、欄位缺漏、上游拒絕、空候選、圖像排隊與失敗。圖像任務和推薦結果分開管理。外部例外不向介面洩露金鑰或原始敏感回應；保留脫敏錯誤識別。

## 取捨

JSON 適合本課程規模與可追溯資料；暫不建資料庫或向量檢索。前後端由同一服務提供是後續優先方案，降低部署複雜度；實際部署尚未確認。圖像主動觸發以控制等待時間與資源使用。沒有新增使用者帳號、付款或多代理系統。
