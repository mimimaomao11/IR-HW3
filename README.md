# HW3 — PubMed 文件搜尋系統：反向索引 vs. 暴力搜尋比較

> 本作業以 PubMed 大規模醫學文獻語料庫為基礎，實作並比較兩種文件搜尋方法：
> **反向索引搜尋（Pyserini / Lucene）** 與 **暴力線性掃描搜尋**，並量化兩者的執行時間差異。

---

## 目錄

- [專案概述](#專案概述)
- [目錄結構](#目錄結構)
- [資料集說明](#資料集說明)
- [環境需求](#環境需求)
- [安裝步驟](#安裝步驟)
- [使用流程](#使用流程)
- [程式說明](#程式說明)
- [索引檔案說明](#索引檔案說明)
- [搜尋結果格式](#搜尋結果格式)
- [效能比較](#效能比較)

---

## 專案概述

本作業的核心目標是理解「**反向索引（Inverted Index）**」相較於「**線性暴力搜尋（Linear Scan）**」在大規模文件集上的效能優勢。

| 搜尋方法 | 工具 | 原理 |
|---|---|---|
| 反向索引 | Pyserini (Apache Lucene) | 預先建立詞彙→文件對應表，查詢時直接查表 |
| 暴力搜尋 | 純 Python | 逐行讀取 JSONL 檔，逐字串比對關鍵字 |

---

## 目錄結構

```
HW3/
│
├── README.md                              # 本說明文件
├── Pubmed 220 Train 2022-01-21.txt        # 原始 PubMed 語料庫（txt 格式，~341 MB）
│
├── change_jsonl.py                        # 步驟1：將 txt 轉換為 JSONL 格式
├── Pyserini.py                            # 步驟2：僅使用 Pyserini 進行搜尋（時間測試）
├── linear_search.py                       # 步驟2A：僅使用線性搜尋進行測試
├── main.py                                # 步驟3：完整比較主程式（兩種方法交互對比）
│
├── indexes/
│   └── sample_collection_jsonl/          # Pyserini 預先建立的 Lucene 反向索引
│       ├── _0.fdt                         # 文件儲存資料（~192 MB）
│       ├── _0.fdx                         # 文件索引
│       ├── _0.fdm                         # 文件元雜湊
│       ├── _0.fnm                         # 欄位名稱
│       ├── _0.nvd / _0.nvm               # 正規化值
│       ├── _0.si                          # 段落資訊
│       ├── _0.tvd                         # 詞彙向量資料（~137 MB）
│       ├── _0.tvm                         # 詞彙向量元資料
│       ├── _0.tvx                         # 詞彙向量索引
│       ├── _0_Lucene90_0.dvd / .dvm      # DocValues 資料
│       ├── _0_Lucene99_0.doc              # 倒排列表文件頻率
│       ├── _0_Lucene99_0.pos              # 詞彙位置資料
│       ├── _0_Lucene99_0.tim / .tip       # 詞彙字典
│       ├── _0_Lucene99_0.tmd              # 詞彙元資料
│       ├── segments_1                     # Lucene 段落描述檔
│       └── write.lock                     # 寫入鎖定檔
│
└── tests/
    └── resources/
        └── sample_collection_jsonl/
            └── sample_collection.jsonl    # 轉換後的 JSONL 語料庫（~326 MB）
```

---

## 資料集說明

### 原始語料庫

- **檔名**：`Pubmed 220 Train 2022-01-21.txt`
- **大小**：約 341 MB
- **格式**：純文字，每篇文章以 `###` 開頭作為分隔符，後接文章 ID；內容行格式為 `SECTION\tTEXT`（段落名稱與文字以 Tab 分隔）

```
### 12345678
TITLE	Effects of cancer treatment on...
ABSTRACT	This study examines...
### 23456789
...
```

### 轉換後語料庫

- **檔名**：`tests/resources/sample_collection_jsonl/sample_collection.jsonl`
- **大小**：約 326 MB
- **格式**：每行一個 JSON 物件（JSONL），包含 `id` 與 `contents` 兩個欄位

```json
{"id": "12345678", "contents": "Effects of cancer treatment on... This study examines..."}
{"id": "23456789", "contents": "..."}
```

---

## 環境需求

- **Python**：3.8 以上
- **Java**：JDK 11 以上（Pyserini / Lucene 需要）
- **套件**：

```
pyserini
```

> **注意**：Pyserini 依賴 Java 執行環境，請先確認 `JAVA_HOME` 已正確設定。

---

## 安裝步驟

```bash
# 安裝 pyserini
pip install pyserini

# 驗證 Java 版本（需 JDK 11+）
java -version
```

---

## 使用流程

### 步驟 1：轉換資料格式

將原始 `.txt` 語料庫轉換為 Pyserini 可讀取的 JSONL 格式：

```bash
python change_jsonl.py
```

執行後會產生 `Pubmed 220 Train 2022-01-21.jsonl`。

> ⚠️ 若已存在 `tests/resources/sample_collection_jsonl/sample_collection.jsonl` 可跳過此步驟。

---

### 步驟 2：建立反向索引（若索引已存在可略）

使用 Pyserini CLI 建立 Lucene 索引：

```bash
python -m pyserini.index.lucene \
  --collection JsonCollection \
  --input tests/resources/sample_collection_jsonl \
  --index indexes/sample_collection_jsonl \
  --generator DefaultLuceneDocumentGenerator \
  --threads 1 \
  --storeRaw
```

> ⚠️ 本作業 `indexes/sample_collection_jsonl/` 目錄中已有預先建好的 Lucene 索引，**可直接跳過此步驟**。

---

### 步驟 3：執行完整比較

```bash
python main.py
```

程式會提示輸入查詢詞，接著同時執行兩種搜尋方法並輸出結果與時間。

**範例輸入：**
```
請輸入查詢詞: cancer
```

---

### 選用：單獨測試個別方法

**僅測試 Pyserini 反向索引：**
```bash
python Pyserini.py
```

**僅測試線性暴力搜尋：**
```bash
python linear_search.py
```

---

## 程式說明

### `change_jsonl.py`

**功能**：將原始 PubMed `.txt` 語料庫解析並轉換為 JSONL 格式。

| 處理邏輯 | 說明 |
|---|---|
| 以 `###` 判斷文章邊界 | 發現 `###` 開頭的行即代表新文章，擷取 ID |
| 段落合併 | 將同一文章的所有段落文字（去除段落標籤）合併為一個 `contents` 字串 |
| 輸出 | 每篇文章輸出一行 JSON：`{"id": "...", "contents": "..."}` |

```
輸入: Pubmed 220 Train 2022-01-21.txt
輸出: Pubmed 220 Train 2022-01-21.jsonl
```

---

### `Pyserini.py`

**功能**：使用 Pyserini 對已建好的 Lucene 反向索引執行搜尋，並計算執行時間。

- 搜尋關鍵字：`cancer`（硬編碼，供獨立測試用）
- 搜尋上限：`k=300000`（盡可能取得所有相關文件）
- 輸出：執行時間（秒）

---

### `linear_search.py`

**功能**：以逐檔案逐行方式對 JSONL 文件進行暴力字串比對搜尋。

- 搜尋資料夾：`./tests/resources/sample_collection_jsonl`
- 搜尋副檔名：`.json`（注意：目前實際檔案為 `.jsonl`，此版本為早期獨立測試版）
- 搜尋關鍵字：`cancer`（硬編碼）
- 輸出：所有包含關鍵字的文件物件列表，及執行時間（秒）

---

### `main.py`

**功能**：主比較程式，接受使用者輸入查詢詞，同時執行兩種搜尋方法並對比結果。

#### 流程說明

```
使用者輸入查詢詞
        │
        ├──► 反向索引搜尋（Pyserini / Lucene）
        │    ├── 載入 indexes/sample_collection_jsonl
        │    ├── searcher.search(query, k=10)
        │    ├── 輸出前 10 筆結果（docid + BM25 分數 + 原始內容）
        │    └── 輸出執行時間
        │
        └──► 暴力搜尋（Linear Scan）
             ├── 逐行讀取 tests/resources/sample_collection_jsonl/*.jsonl
             ├── 計算 query 關鍵字在 contents 中出現次數（不區分大小寫）
             ├── 按出現次數排序
             ├── 輸出前 10 筆結果（docid + 出現次數 + 原始內容）
             └── 輸出執行時間
```

#### 反向索引評分方式
- 使用 **BM25**（Lucene 預設），考量詞頻（TF）與文件頻率（IDF）

#### 暴力搜尋評分方式
- 以關鍵字在文件中的**出現次數**作為分數（簡易 TF）

---

## 索引檔案說明

`indexes/sample_collection_jsonl/` 下的 Lucene 索引檔案由 Pyserini 自動產生，無需手動編輯：

| 副檔名 | 說明 |
|---|---|
| `.fdt` / `.fdx` / `.fdm` | 原始文件儲存（forward index） |
| `.fnm` | 欄位名稱（field names） |
| `.nvd` / `.nvm` | 文件正規化值（norms） |
| `.si` | 段落（segment）摘要資訊 |
| `.tvd` / `.tvm` / `.tvx` | 詞彙向量（term vectors） |
| `Lucene90_0.dvd / .dvm` | DocValues 正排資料 |
| `Lucene99_0.doc / .pos` | 倒排列表：文件 ID 與詞彙位置 |
| `Lucene99_0.tim / .tip / .tmd` | 詞彙字典（term dictionary） |
| `segments_1` | Lucene 段落描述主檔 |
| `write.lock` | 防止並發寫入的鎖定檔 |

---

## 搜尋結果格式

### 反向索引（Pyserini）輸出範例

```
=== 使用反向索引搜尋 ===
1 12345678 15.34210
{
  "id": "12345678",
  "contents": "..."
}
...
反向索引執行時間：0.023456 秒
```

### 暴力搜尋輸出範例

```
=== 使用暴力搜尋 ===
1 23456789 47.00000
{
  "id": "23456789",
  "contents": "..."
}
...
暴力搜尋執行時間：85.123456 秒
```

---

## 效能比較

| 指標 | 反向索引（Pyserini） | 暴力搜尋（Linear Scan） |
|---|---|---|
| 搜尋方式 | 查詢預建詞彙表 | 逐行掃描全部文件 |
| 時間複雜度 | O(log N) ~ O(k) | O(N × M)（N=文件數，M=文字長度） |
| 預期執行時間 | **毫秒級** | **數十秒至數分鐘** |
| 精確性 | BM25 相關性排序 | 關鍵字出現次數排序 |
| 前置作業 | 需事先建立索引 | 無需前置作業 |

> 此作業的主要學習重點：反向索引透過以空間換取時間，大幅提升大規模語料庫的搜尋效率，是現代搜尋引擎的核心技術基礎。

---

## 注意事項

1. `linear_search.py` 中的搜尋路徑指向 `.json` 副檔名，但實際測試資料為 `.jsonl`，若需使用此獨立腳本請自行調整副檔名過濾條件。
2. 原始語料庫檔案 `Pubmed 220 Train 2022-01-21.txt` 體積龐大（約 341 MB），進行格式轉換時需要足夠的磁碟空間與記憶體。
3. Pyserini 索引已預先建立並存放於 `indexes/` 目錄，不需重新執行索引建立指令即可直接使用 `main.py`。
