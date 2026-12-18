# Bartender AI 期末驗收

2026-12-19｜**v1.0.0 程式交付驗收通過。課程簡報及影片另行確認。** 既有真實生成紀錄可供報告使用。本次沒有送出 iAI 文字或圖片請求，無法據此保證展示當天的帳號權限、額度及服務狀態。

## 版本與公開範圍

受測基準為公開版 [e46c3e3](https://github.com/Shiunnn/Bartender-AI/commit/e46c3e3f4cbc62bb19df1f66210e7f4b6febbec1)。三筆歷史的檔案樹逐版相符。v1.0.0 僅更新文件。

檢查 受測基準的 72 個追蹤檔、歷史中 96 個不同檔案物件、提交訊息及信箱。以本機金鑰比對並搜尋常見憑證格式，未發現實際金鑰。命中項目包括測試假值與舊文件的通用 Windows 路徑。公開版三筆作者及提交者都使用 noreply，原始分支仍含私人信箱，勿直接推送。已核對忽略規則，.env、.venv、final_report、壓縮檔和私人輸出未列入公開版，outputs 只追蹤 .gitkeep。字串掃描無法排除所有未知格式或圖片中的個資。

## 2026-12-18 離線及本機驗證

使用者在專案根目錄以一般 Windows PowerShell 執行下列命令，沙箱無法啟動既有 Python。

~~~powershell
& './.venv/Scripts/python.exe' -m pytest tests -q -ra --tb=short
~~~

| passed | failed | skipped | warnings | 耗時 |
|---:|---:|---:|---:|---:|
| 82 | 0 | 0 | 1 | 0.95 秒 |

Starlette TestClient 引用了 AnyIO 已棄用的 BlockingPortal 別名。未修改測試或驗證規則。公開下載版缺少私人回應時，重播測試可能跳過。

| 項目 | 方法與結果 |
|---|---|
| 本機服務 | 既有 127.0.0.1:8765 回傳 Bartender AI 0.3.0，前端 JS 與磁碟檔案逐位元組一致。酒單 32 款，材料檔 53 種。 |
| 本機推薦 | 透過 /api/recommend/local 輸入琴酒、金巴利、甜與乾苦艾酒、檸檬汁及橙皮酒，內格羅尼、乾馬丁尼、白色佳人均為 100%。 |
| 無酒精 | 蘋果汁與蘇打水開啟 non_alcoholic，得到蘋果氣泡飲 100%。 |
| 杯數與 ABV | Node 執行現有前端 update 函式，以簡化欄位物件測試，未操作瀏覽器按鈕。內格羅尼三種材料各 30 ml，預填 40%、25%、16%，1、2、4 杯各為 90、180、360 ml，均為 27.0%。未計融冰。 |
| 歷史紀錄 | 從 /api/history 重開上述兩筆新增的本機測試紀錄，品項與清單一致。另成功重開既有 iAI 紀錄。未刪除或清空使用者紀錄。 |
| 圖片讀取 | 目前可用的 Pic-small 任務下載 HTTP 200，原圖雜湊一致。其餘兩筆已移至 outputs/removed，原網址回傳 404，封存原圖雜湊均一致。 |

## 安裝與生成佐證

- **首次安裝有既有實測。** 同機乾淨目錄、獨立 Python 3.11.9、無金鑰，Setup.bat 後以 TestClient 驗證首頁、32 款酒單與內格羅尼 100%。本次核對留存目錄的安裝檔、啟動檔、依賴及程式與現版相符。見本機 final_report/08_tests/install.json。未重裝或跨機測試。
- **2026-12-19 GitHub 下載版人工驗收通過。** 使用者確認安裝、首次啟動、無金鑰本機推薦及再次啟動均正常。首次安裝套件需要網路。
- **iAI 與創意特調有既有實測。** final_report/05_text 的 audit.json、full_output.txt、validated.json 和 08_tests/replay.txt 顯示，四次 Furen-std 上游均回傳 200，前三次因理由數量不符或推薦超量遭拒。第四次通過，本次重開核對白色佳人為經典、琴檸氣泡為 AI 創意特調，各 100%。最後一次也改了材料，不能單獨歸因於 Prompt。
- **圖片生成有既有實測。** final_report/06_images 包含 Pic-small 兩筆、Pic-large 一筆。本次核對三份成功任務的 Image Prompt 及 PNG SHA-256，均吻合。歷史畫面只證明過去生成成功。

## 文件與課程交付

README、ARCHITECTURE.md 及 TEST_REPORT.md 與主要執行流程相符。FastAPI 使用 JSON、Pydantic 與 Python 比對，模型為選用，杯數和 ABV 由前端計算。ComfyUI 與 SDXL 僅供查閱。AGENTS.md 已更新模型與發布規範。舊測試時間與當時版本相關。

本機 final_report/SHA256SUMS.txt 的 92 項均吻合。02_models 有三個模型各一次的回應、用量、耗時及選型理由，Furen-std 在該次測試耗時最短、總 token 最少，樣本不足以推論普遍品質。03_prompts 的推薦 v1 至 v4 和 image_v1 與專案一致。04_ui 至 06_images 保留操作畫面及生成結果，07_codex 有指令節錄與程式快照。這些本機佐證沒有隨公開版上傳。

### 正式繳交前待確認

1. 依 final_report/MANUAL_CAPTURE.md 補齊 Codex 對話畫面並遮蔽個資。簡報區分既有生成、離線測試及輔助開發，說明人工檢查方式。
2. 依 PROJECT_SPEC.md 確認最終簡報 PDF、首頁三分鐘內展示影片及程式碼連結，使用未登入視窗檢查權限。本次未驗證 PDF 與影片，無法宣告整份作業已符合所有評分項目。

現有佐證足以描述已完成的生成流程。本次未呼叫 iAI。
