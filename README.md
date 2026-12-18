# Bartender AI

選手邊的材料，查出能調的飲品、還缺什麼，以及每杯要用多少。收錄 30 款 IBA 調酒和 2 款無酒精飲品，支援 53 種材料及中英文別名。

## Windows 快速啟動

1. 安裝 Python 3.11，包含 Windows 的 py 啟動器。下載並解壓縮專案。
2. 雙擊 **Bartender.bat**。第一次會透過 Setup.bat 建立獨立的 .venv 並連網安裝套件。若已有環境且需補裝套件，可單獨執行 Setup.bat。
3. 保持啟動視窗開啟。瀏覽器會開啟本機網址，通常是 http://127.0.0.1:8765 。按 Ctrl+C 停止服務。

**不用金鑰就能試。** 選「本機酒譜比對」，按「加入範例材料」再按「比對現有酒譜」。可以比較內格羅尼、乾馬丁尼及白色佳人。若想試無酒精飲品，先清空材料，再切換無酒精並加入範例。

![調酒台的本機比對模式](docs/screenshots/bar.png)

## 選用學校 iAI

用文字編輯器開啟專案根目錄的 .env，在 LLM_API_KEY= 後面填入自己的金鑰，存檔後關閉啟動視窗並重啟。若沒有 .env，複製 .env.example 並改名即可。請勿提交金鑰。可用模型及額度以個人帳號權限為準。

| 功能 | 本機比對 | iAI 推薦 |
| --- | --- | --- |
| 材料、缺料上限、風味排序、酒感篩選 | 支援 | 支援 |
| 每次最多三款、杯數及濃度換算、本機紀錄 | 支援 | 支援 |
| 飲用情境、個人化理由及創意特調 | 無 | Furen-std |

生圖另需 Pic-small 或 Pic-large 權限，選定酒譜後才送出請求。比對模式不呼叫文字模型。AI 推薦會傳送材料和偏好，生圖會傳送成品的英文描述。範例圖片可離線查看。

![兩杯內格羅尼的材料換算](docs/screenshots/recipe.png)

ABV 為各酒類的瓶身濃度乘以分量後加總，再除以總分量。預填濃度只是示例，可依實際瓶身調整，未計融冰。酒感分級另依酒類分量占比粗估。

## 系統架構

~~~mermaid
flowchart LR
  UI[瀏覽器] --> API[本機 FastAPI]
  API --> DB[JSON 酒譜與材料]
  API -->|選用| AI[Furen-std]
  DB --> V[Python 配方驗證與比對]
  AI --> V
  V --> UI
  V -->|手動生成| P[Pic-small 或 Pic-large]
  P --> F[本機原圖與紀錄]
  V --> F
~~~

## 過去生成的範例

同一份伏特加通寧水提示詞的兩次實際輸出。兩張皆為 1024 × 1024，並非使用者本次操作的結果。

| Pic-small | Pic-large |
| --- | --- |
| ![Pic-small 成品](frontend/examples/Pic-small.png) | ![Pic-large 成品](frontend/examples/Pic-large.png) |

## 紀錄、測試與課程資料

- 「紀錄」顯示最近 80 筆。單筆移除及清空全部會搬到 outputs/removed，包含清單以外的舊紀錄也會在清空時移走。封存不會釋放硬碟空間。獨立的推薦 API 佐證保存在 outputs/recommendations。
- 不要公開 .env、.venv 或 outputs。這個專案供個人電腦使用，GitHub 不會代為執行後端。
- 在專案根目錄以 PowerShell 執行 `& '.\.venv\Scripts\python.exe' -m pytest tests -q`。缺少私人回應時，離線重播測試會跳過。
- [測試紀錄](docs/TEST_REPORT.md) · [課程佐證](docs/EVIDENCE_GUIDE.md) · [AI 輔助開發](docs/AI_USAGE_LOG.md)。舊版 ComfyUI、SDXL 腳本與工作流存於 archive/comfyui，正常使用不需安裝。

飲酒過量有害健康。未滿十八歲禁止飲酒。
