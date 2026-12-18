# 測試摘要

2026-12-18 上一版由使用者在 Windows 執行 80 passed，1 warning（Starlette / AnyIO）。瀏覽器驗證 32 款酒譜、兩款無酒精飲品、歷史原圖及版本比較。

本輪 Node 語法與 Playwright 操作截圖檢查通過。截圖模擬無金鑰狀態，檢查內格羅尼兩杯共 180 ml。新版由使用者在 Windows 執行 pytest，82 passed、1 warning，1.75 秒。瀏覽器實測本機推薦內格羅尼、乾馬丁尼和白色佳人，並單筆移除測試紀錄。同一台 Windows 電腦另以乾淨目錄執行 Setup.bat，Python 3.11.9，未設定金鑰。TestClient 驗證首頁、32 款酒單及內格羅尼比對 100%。未跨機測試。

2026-12-18　期末驗收新增 4 次真實文字請求，前 3 次因理由筆數不符或超過三杯遭拒。第 4 次使用琴酒、橙皮酒、檸檬汁、蘇打水，兩杯各有一條理由，材料均齊全。各次皆為 HTTP 200 上游回應，前三次應用端回覆 502。未重跑既有 82 項測試。

2026-12-18　使用者在現版 Windows 環境執行完整離線回歸，82 passed、0 failed、0 skipped、1 warning（Starlette / AnyIO），0.95 秒。 見 [期末驗收](FINAL_ACCEPTANCE_REPORT.md)。

2026-12-19　使用者以 GitHub 下載版人工驗證安裝、首次啟動、無金鑰本機推薦及再次啟動，均正常。本次文件更新未重跑測試或呼叫 iAI。
