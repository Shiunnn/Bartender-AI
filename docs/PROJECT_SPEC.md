# 專案規格

## 2026-12-16 狀態（優先於下方歷史規劃）

Phase 1 通過。Phase 2 採 Furen-std，經典配方由後端依 ID 查表。必要材料依正規化後種類計算符合百分比，冰與裝飾另列。


階段進度見 PROGRESS.md。

## 基本資訊與目的

專案名稱：Bartender AI。中文名稱：基於生成式 AI 的智慧調酒推薦與視覺化系統。英文名稱：Bartender AI — A Generative AI-Based Cocktail Recommendation and Visualization System。

居家調酒愛好者及初學者常不知道現有材料能製作哪些飲品，也難以從酒譜理解成品外觀與風味。系統結合大型語言模型、經典酒譜、材料比對及圖像生成，提供可實際使用的個人化酒譜與成品示意圖。

## 技術約束

Windows、Python、FastAPI、HTML5、CSS3、Vanilla JavaScript、Pydantic、JSON、Git、GitHub、Playwright；LLM 經國立高雄科技大學 iAI API 提供；SDXL 經 ComfyUI 生成。預計 GPU 為 NVIDIA RTX 4060。官方 Base URL、Chat 路徑與 Bearer 格式已確認（見 API_RESEARCH.md）；帳號模型清單已由外部 GET 實測；Furen-std 已實測，SDK 相容性未確認。

不使用 Gradio、React、Vue、Tailwind CSS、MySQL、向量資料庫、多代理 Agent 架構，除非後續需求經使用者確認。

## 功能與驗收條件

| 編號 | 需求 | 後續驗收依據 |
| --- | --- | --- |
| F01 | 預設材料及自由輸入，涵蓋基酒、利口酒、果汁、糖漿、水果、香草與其他材料 | 中英文及別名正規化；未知名稱不默認等同已知材料 |
| F02 | 風味、情境、酒精濃度、是否允許額外材料、無酒精需求 | 輸入有界限，後端強制限制；無酒精不能僅依 LLM 保證 |
| F03 | 結合 JSON 經典酒譜檢索與 LLM，最多推薦三款 | 不足三款可少給；沒有適合項目可回空結果 |
| F04 | 區分可直接製作、缺少必要材料、AI 創意特調 | 酒譜來源類型與製作可行性分開保存；創意可同時有缺料狀態 |
| F05 | 完整酒譜資訊 | 欄位完整且經 Pydantic 驗證，錯誤模型輸出不直接顯示 |
| F06 | Python 計算現有材料、缺料與符合度 | 不採信 LLM 的符合度；必要與選用材料分開，演算法與測試在 Phase 2 定案 |
| F07 | 經典酒譜保留可靠來源 | 每筆有來源名稱、URL、查閱日期、原始比例與改編註記；未查證資料不能標為可信經典 |
| F08 | 使用者選酒譜後主動生成圖像 | LLM 提供結構化視覺特徵及英文 Image Prompt；Python 呼叫 ComfyUI／SDXL |
| F09 | 圖文對齊 | 杯型、酒色、冰塊、裝飾物等有記錄與人工檢查，不能保證模型完全遵循 |
| F10 | 圖文整合與狀態 | Loading、Empty、Error、Success；圖像失敗保留酒譜，可查看實際 Image Prompt；標示 AI 生成成品示意圖 |

F05 欄位：中文名稱、英文名稱、酒譜類型、推薦理由、材料及比例、現有材料、缺少材料、材料符合度、調製手法、製作步驟、建議杯型、冰塊類型、裝飾物、風味特色、酒精濃度估計或描述、圖像視覺特徵。酒精估計須說明依據及稀釋等限制；無依據不輸出精確數字。

## 非功能需求

繁體中文介面；響應式、可讀、鍵盤可操作；驗證輸入、逾時與服務錯誤；敏感資訊僅在後端；保留可重現 Prompt 及實際證據。重試策略須避免重複計費與重複圖像任務。效能門檻待真實硬體與服務量測，不虛設達成數據。

## 階段

| 階段 | 範圍 | 狀態 |
| --- | --- | --- |
| Phase 0 | 初始化、環境、Skills、規範 | Passed / Completed（驗收來源見 TEST_REPORT.md） |
| Phase 1 | FastAPI 基礎與學校 LLM API | 已通過 |
| Phase 2 | 酒譜 JSON、LLM 推薦、驗證、材料比對 | 詳見 TEST_REPORT.md |
| Phase 3 | ComfyUI、SDXL、Image Prompt 與 API | 未開始 |
| Phase 4 | 前端 UI/UX | 未開始 |
| Phase 5 | 前後端與模型整合 | 未開始 |
| Phase 6 | 系統測試、Prompt 比較、Playwright 驗收 | 未開始 |
| Phase 7 | GitHub、文件、簡報、Demo | 未開始 |

## 課程交付

最終為簡報 PDF，首頁有三分鐘內 YouTube Demo 連結，另附可存取實作或程式碼連結。內容包含模型介紹、目的動機、架構、文字與圖像生成過程、Prompt 引導調整、操作截圖、最終成果、測試、開發問題與解法、取捨、限制與未來改善、AI 輔助開發說明。圖像成果保留生成原圖及 ComfyUI 操作介面截圖；文字成果保留實際文字及操作截圖。AI 輔助開發保留 Prompt、結果、操作截圖與使用者理解後說明。管理方式見 EVIDENCE_GUIDE.md。

## Phase 0 邊界

僅檢查環境、建立目錄文件、安全範本與本機 Git，驗證初始化。禁止呼叫未確認 API、下載大型模型、安裝 ComfyUI、改全域 Python 或 Windows 安全設定、上傳 GitHub、開發後續功能或捏造成果。
