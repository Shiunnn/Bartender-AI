# Bartender AI

基於生成式 AI 的智慧調酒推薦與視覺化系統

Bartender AI — A Generative AI-Based Cocktail Recommendation and Visualization System

研究所生成式 AI 課程期末專案。協助居家調酒者依現有材料與偏好取得最多三款酒譜，並主動生成成品示意圖。

Phase 1 已驗收。Phase 2 提供本機 POST /api/recommend，使用 Furen-std。尚未開發圖像和前端。

在專案根目錄執行 `& ./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1`，開啟 http://127.0.0.1:8000/docs。真實推薦會使用 .env 的 iAI 金鑰。範例請求如下。

```json
{"ingredients":["Gin","Triple Sec","檸檬汁","蘇打水"],"flavor":"清爽酸甜","occasion":"朋友聚會","strength":"any","non_alcoholic":false,"allow_extra":false}
```

回傳 0 至 3 款，最多一款創意特調。查無可用材料回空陣列。輸入錯誤回 422，模型違反配方規則回 502，不重試。偏好文字會送到 iAI，請勿填入個資。離線測試用 `& ./.venv/Scripts/python.exe -m pytest -q`。另執行 `& ./.venv/Scripts/python.exe scripts/check_phase2.py` 會發出一次真實請求並在 outputs/phase2 保存證據。

## 文件入口

- [專案規格](docs/PROJECT_SPEC.md)
- [架構](docs/ARCHITECTURE.md)
- [設計規範](docs/DESIGN_GUIDELINES.md)
- [進度與下一階段條件](docs/PROGRESS.md)
- [環境](docs/ENVIRONMENT.md)及 [Skills 檢查](docs/SKILLS_AUDIT.md)
- [測試報告](docs/TEST_REPORT.md)、[開發紀錄](docs/DEVELOPMENT_LOG.md)、[AI 使用紀錄](docs/AI_USAGE_LOG.md)
- [證據管理](docs/EVIDENCE_GUIDE.md)

## 固定技術

Windows／Python／FastAPI／Pydantic；HTML5、CSS3、Vanilla JavaScript；JSON 經典酒譜；學校 iAI API 的通用大型語言模型（LLM）；ComfyUI 與 SDXL；Git、GitHub、Playwright。GPU 目標 RTX 4060。

## 本階段操作

Phase 0 的 73/73 為當時初始化快照；原工具保留不改，Phase 1 建立 main.py 後不能再把「無後續應用實作」當作通過條件。Phase 1 改用 pytest 與真實 API 證據驗收。未上傳 GitHub。

正式後端固定使用 Python 3.11.9 與現存 .venv。使用者已成功安裝 requirements.txt，pip check 無相依問題；沒有收到實際 pip list，不額外捏造已安裝版本清單。.env.example 不放真實設定值；讀取既有 IAI_API_BASE_URL／IAI_API_KEY／IAI_MODEL_ID，同時支援 LLM_BASE_URL／LLM_API_KEY／LLM_MODEL。環境變數優先於 .env，同一來源 LLM_* 優先。LLM_PROVIDER 使用 iai，Base URL 需精確填 https://www.iai.nkust.edu.tw/aihub。不要把 /v1 再加到 Base URL。

本次不重新安裝套件或查詢模型清單。一般 Windows PowerShell 在正式專案目錄執行修改後的測試，通過後才比較模型：

```powershell
cd 'C:\Users\User\Desktop\Bartender AI'
& .\.venv\Scripts\python.exe -m pytest -ra
if ($LASTEXITCODE -ne 0) { throw '測試未通過，先停止並回傳結果。' }
& .\.venv\Scripts\python.exe scripts\compare_iai_models.py
```

比較工具沿用 outputs/phase1/models_latest.json 的真實清單，各對 Furen-max、Furen-large、Furen-std 發送一次 POST /v1/chat/completions，不重試、不自動重查 models。System、User Prompt、庫存、風味與請求欄位完全相同；未送出尚未確認支援的 temperature／seed／response_format 等額外生成參數，各模型伺服器內部預設仍未知。若需要較長等待時間，可先設定本終端的 `$env:LLM_TIMEOUT_SECONDS = '120'`，三者共用同一值；不要在錯誤後反覆重送。

每個模型的脫敏原文、Prompt、HTTP 狀態、耗時、Usage、JSON／Schema／結構化材料限制結果會保存於新的 outputs/phase1/*_model_comparison 資料夾。比較表為 comparison.md，完整結果為 comparison.json；逐筆先保存，HTTP／網路／認證等錯誤即停止後續模型，不自動重試。JSON 驗證不合格仍保留原文並測試下一個候選。資料夾受 Git 忽略。

請回傳修改後 pytest 摘要及 warning 完整內容、comparison.md、comparison.json；若工具顯示 not_started／error，回傳安全錯誤即可，不重送。不要傳 .env、金鑰或認證 Header。繁體中文自然度、步驟是否偷加材料、風味與比例是否合理需人工閱讀 raw_text.txt；單次樣本無統計代表性，工具不自動決定最終模型或改寫 .env。

另有原先的單模型驗證工具，不再限 GPT；在實際可用清單中選文字模型，chat 成功後才執行 json。不要和比較工具一起大量重複呼叫：

```powershell
& .\.venv\Scripts\python.exe scripts\probe_iai.py --step chat --model 'Furen-std'
& .\.venv\Scripts\python.exe scripts\probe_iai.py --step json --model 'Furen-std'
```

上例只說明工具用法，未表示已選用 Furen-std；先完成三模型比較，確有驗收需要才執行額外測試。
JSON 測試只有 Prompt 約束與 Pydantic 驗證，不宣稱原生 JSON Mode 或 Structured Outputs。輸出錯誤會保留脫敏的實際文字，不能手改成模型成功證據。

離線測試通過後，可在另一個終端啟動本機服務：

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

使用另一個 PowerShell 執行 `.\.venv\Scripts\python.exe scripts\check_phase1_health.py`，預期 status=passed、http_status=200，結果保存 outputs/phase1/health_check.json，不呼叫學校模型。`GET /api/models` 會真實查詢學校服務，僅供本機使用；不要公開綁定或部署這個驗證服務。沒有公開 chat 轉送 API。

也可使用 `scripts/run_phase1.ps1 -Step setup|tests|models|chat|json|serve`（每次選一個 Step，不要輸入直線符號），其版本檢查固定為 3.11.9，tests 保存 JUnit，setup 保存套件清單。若系統不允許執行 .ps1，直接使用上面的 Python 命令，不修改執行政策。

## 目錄用途

app/ 為後端預留；frontend/ 為前端預留；data/ 存 JSON 與來源；prompts/ 保留 Prompt；workflows/ 存 ComfyUI API 工作流；scripts/ 為維護工具；tests/ 為後續測試；outputs/ 為本機生成原檔；docs/ 為規格、紀錄與經審查證據。空目錄以 .gitkeep 保留。
