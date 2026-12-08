# 台灣賓果賓果｜GitHub Pages 專案版

此版本是純前端靜態網站，不需要 Render、Flask、Gunicorn 或自備伺服器。GitHub Pages 負責呈現網頁，GitHub Actions 定期嘗試取得開獎資料並更新 `data/draws.json`。

## 功能

- 近 10 期以「每期一張卡片」呈現，80 個號碼固定 10 欄 × 8 列。
- 開出號碼紅色圓形、未開出號碼灰色圓形。
- 桌面版每列 3 張卡片，手機版自動調整。
- 近 10 期出現次數統計、熱門及較少出現號碼。
- 可匯入 JSON / CSV 或直接貼上資料；本機匯入保存在目前瀏覽器的 localStorage。
- GitHub Actions 排程更新公開資料檔。

## 一、建立 GitHub Repository

1. 登入 GitHub。
2. 點右上角 `+` → `New repository`。
3. Repository name 可輸入 `bingo-bingo-pages`。
4. 選擇 `Public`（GitHub Free 公開儲存庫可直接使用 Pages）。
5. 勾選 `Add a README file`，按 `Create repository`。

## 二、上傳專案檔案

1. 解壓縮本 ZIP。
2. 進入剛建立的 Repository。
3. 點 `Add file` → `Upload files`。
4. 將解壓縮後資料夾內的**所有檔案與資料夾內容**拖曳上傳。
   - 必須包含 `index.html`
   - 必須包含 `data/draws.json`
   - 必須包含 `scripts/update_draws.py`
   - 必須包含 `.github/workflows/update-draws.yml`
5. 確認 `index.html` 位於 Repository 根目錄，而不是多包一層專案資料夾。
6. 在頁面下方填寫 Commit message，例如 `Upload Bingo Bingo Pages project`，按 `Commit changes`。

> 注意：`.github` 是隱藏樣式的資料夾，若網頁上傳時沒有一起上傳，可在 Repository 中用 `Add file` → `Create new file`，建立 `.github/workflows/update-draws.yml`，再貼入 ZIP 內同名檔案內容。

## 三、啟用 GitHub Pages

1. 進入 Repository → `Settings`。
2. 左側選單找到 `Pages`。
3. 在 `Build and deployment` 的 `Source` 選 `Deploy from a branch`。
4. `Branch` 選 `main`，資料夾選 `/(root)`。
5. 按 `Save`。
6. 等待約 1～5 分鐘，重新整理 Pages 設定頁，會出現網站網址。

網址通常是：

`https://你的GitHub帳號.github.io/bingo-bingo-pages/`

點開即可使用。若 Repository 名稱不同，網址最後一段也要換成實際名稱。

## 四、啟用自動更新開獎資料

1. 進入 Repository → `Actions`。
2. 若第一次使用 Actions，依頁面提示啟用。
3. 點左側 `Update Bingo Bingo data`。
4. 點 `Run workflow` → `Run workflow`，先手動執行一次。
5. 等待工作完成，確認執行結果為綠色勾勾。
6. 回到 Repository 的 `data/draws.json`，確認是否已有資料。
7. 之後排程約每 30 分鐘執行一次（GitHub 排程使用 UTC；實際啟動可能延遲）。

若 Actions 無法推送更新：
- Repository → `Settings` → `Actions` → `General`。
- 找到 `Workflow permissions`。
- 選 `Read and write permissions`，按 Save。
- 回到 Actions 重新執行。

## 五、資料來源與重要限制

自動更新程式依序嘗試台灣彩券公開 API 與備援公開結果頁。先前環境曾遇到官方 API HTTP 403，因此**不能保證 GitHub Actions 每次都能成功取得最新資料**；上游網站可能限制存取、調整 API 或變更網頁格式。若 Actions 執行成功但解析不到資料，請查看該次 workflow log。

程式會檢查每期是否有 20 個不重複且介於 1～80 的號碼；抓取失敗時不會用空資料覆蓋既有快取。若資料來源格式變更，需要更新 `scripts/update_draws.py` 的解析邏輯。

## 六、手動匯入格式

JSON 範例：

```json
[
  {
    "issue": "115062777",
    "date": "2026-11-06",
    "numbers": [1, 12, 18, 20, 21, 28, 39, 42, 48, 50, 51, 54, 55, 56, 59, 61, 64, 66, 70, 80]
  }
]
```

CSV 格式：第一列標題，欄位依序為 `issue,date,numbers`；numbers 欄位可放 20 個號碼，以空格或分號分隔。若使用 CSV，建議一列一期間，並避免號碼欄位內含逗號以外的欄位分隔混淆。

手動匯入目前只存在於該瀏覽器，不會自動寫回 GitHub 公開資料。若要更新所有訪客看到的資料，請將整理好的資料更新到 `data/draws.json` 並 Commit。

## 七、關於統計與預測

熱門／冷門只代表所選歷史期數的出現頻率，不是下一期的預測保證，也不會改變每個號碼的理論隨機機率。請勿將統計結果視為穩定獲利或中獎保證。
