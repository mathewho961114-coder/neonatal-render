# 新生兒生存數據｜SDG 3.2.2

獨立的繁體中文公開資料儀表板，以 Python 標準函式庫服務 HTML、CSS、JavaScript；不需安裝套件。資料來源為 WHO GHO 新生兒死亡率（WHOSIS_000003），包含 15 國及 WHO 提供的估計區間。

## 啟動網站

在本資料夾執行：

```powershell
python server.py
```

開啟 http://127.0.0.1:8000 。可在啟動前設定 `PORT` 變更埠號。

## 更新 WHO 資料

```powershell
python who_fetch.py
```

程式使用 WHO 官方 OData API、追蹤分頁，篩選 15 國與兩性合計、驗證資料，成功後以原子方式替換 `data/who_neonatal.json`。如網路或驗證失敗，原快照會保留。WHO 可能變更或停用 API，資料更新仍需定期確認來源及方法。網站本身讀取本機快照，不會自行定期更新。

```powershell
python -m unittest discover -s tests -v
```

WHO 數據為估計值，不等同所有國家的官方統計；資料與目標的解讀限制見網站頁尾。資料擷取日期不等同觀測年份。這是公開統計版，沒有帳號、個案病歷、資料後台或行動計畫管理功能。

## 部署到 Render

1. 將本資料夾的內容（包括 `render.yaml` 和 `data/who_neonatal.json`）上傳至 GitHub 儲存庫的根目錄。
2. 在 [Render Dashboard](https://dashboard.render.com/) 選擇 **New → Blueprint**，連接該 GitHub 儲存庫並選擇分支。
3. 核對 Blueprint 中的免費 Web Service 設定後建立；Render 部署完成會顯示 `onrender.com` 網址。
4. 檢查首頁與 `/api/data` 是否載入成功。`HOST=0.0.0.0` 由 Blueprint 設定，`PORT` 由 Render 提供；本機預設仍只監聽 127.0.0.1。

資料快照隨程式部署；網站不會自動更新 WHO 資料。要更新時，於本機執行 `python who_fetch.py`，將更新後的快照提交並推送至 GitHub，Render 才會重新部署。免費方案的供應與限制以 Render 當時顯示為準。
