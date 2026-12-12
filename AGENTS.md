# Bartender AI 開發規範

本專案為「基於生成式 AI 的智慧調酒推薦與視覺化系統」。目前只授權 Phase 0；完成初始化後停止，後續階段須由使用者明確啟動。

1. 開發前讀取 docs/PROJECT_SPEC.md、docs/PROGRESS.md、docs/SKILLS_AUDIT.md 及適用 SKILL.md；重新確認實際可用狀態。
2. 固定使用 Windows、Python、FastAPI、HTML5、CSS3、Vanilla JavaScript、Pydantic、JSON、Git、GitHub、Playwright。文字為學校 iAI API 提供的 GPT；圖像為 ComfyUI 的 SDXL。不得擅自換技術。
3. API Key 與敏感設定只由環境變數提供，不得寫死。
4. 不提交金鑰、私密回應、個資、.env、模型權重或未脫敏紀錄；提交前檢查 Git 差異。.gitignore 不能取代人工檢查。
5. 不以假 API 回應冒充真實模型輸出。
6. 不以預先準備圖片冒充即時生成結果。
7. Mock 僅限明確標示的測試環境，與真實執行證據分開。
8. 所有功能須具備輸入驗證、界限檢查與錯誤處理。
9. 修改後執行相關測試，檢查既有功能。
10. 未實際驗證的功能不得標記完成；未執行、失敗與通過須分開記錄。
11. 不捏造測試數據、模型輸出、時間、截圖或開發紀錄。
12. 保留重要 Prompt 版本與真實生成結果，依 docs/EVIDENCE_GUIDE.md 管理。
13. 記錄問題、解法、設計取捨與限制。
14. 優先簡潔、可維護的程式碼，避免不必要抽象。
15. 不新增與核心需求無關的功能。
16. 無法自行解決時，列出阻礙、原因及所需資訊。
17. 介面與文件使用自然、精確的台灣繁體中文；依 Natural Content、Humanizer 的實際規範編修，保留專名、事實、命令及必要引用。
18. 去 AI 味不得隱瞞 AI 輔助開發。不得為模仿人類而虛構經歷或故意加錯字。
19. 不未經授權修改專案外檔案、全域環境或 Windows 安全設定；不擅自安裝 Skill。
20. 每階段完成後更新 PROGRESS、DEVELOPMENT_LOG、AI_USAGE_LOG、TEST_REPORT。
21. 學校 API 的 Base URL、路徑、格式、Model ID 及相容性未確認，不猜測、不呼叫。GPT 版本待確認。
22. 材料別名正規化、缺料及符合度由 Python 計算；無酒精與額外材料限制由後端強制檢查。創意特調不得標為經典。
23. 圖像由使用者主動觸發；失敗保留酒譜；呈現實際 Image Prompt 與「AI 生成成品示意圖」。
24. 未另獲確認，不使用 Gradio、React、Vue、Tailwind CSS、MySQL、向量資料庫或多代理架構。
25. Superpowers 採規格先行、任務紀錄及證據先於完成宣稱；使用者已定案之規格與本次直接執行要求優先，不因通用流程擴增範圍。Phase 0 不寫應用功能、不安裝依賴、不推送 GitHub。
