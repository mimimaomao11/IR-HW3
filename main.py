import os
import json
import time
from pyserini.search.lucene import LuceneSearcher

# 使用者輸入查詢詞
query = input("請輸入查詢詞: ")


# 1. 反向索引 (Pyserini)
print("\n=== 使用反向索引搜尋 ===")
searcher = LuceneSearcher('indexes/sample_collection_jsonl')

start = time.time()
hits = searcher.search(query, k=10)  # 取前10筆結果
end = time.time()

for i, hit in enumerate(hits, start=1):
    doc = searcher.doc(hit.docid)
    print(f"{i} {hit.docid} {hit.score:.5f}")
    print(json.dumps({"id": hit.docid, "contents": doc.raw()}, indent=2))

print("反向索引執行時間：%.6f 秒" % (end - start))


# 2. 暴力搜尋 (Linear Scan for .jsonl)
print("\n=== 使用暴力搜尋 ===")
folder_path = './tests/resources/sample_collection_jsonl'
results = []

start = time.time()
for filename in os.listdir(folder_path):
    if filename.endswith('.jsonl'):
        file_path = os.path.join(folder_path, filename)
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                json_data = json.loads(line)
                text = json_data['contents']
                count = text.lower().count(query.lower())  # 關鍵字出現次數
                if count > 0:
                    results.append((json_data['id'], text, float(count)))
end = time.time()

# 按出現次數排序
results.sort(key=lambda x: x[2], reverse=True)

if results:
    for i, (docid, contents, score) in enumerate(results[:10], start=1):  # 取前10筆
        print(f"{i} {docid} {score:.5f}")
        print(json.dumps({"id": docid, "contents": contents}, indent=2))
else:
    print("⚠️ 沒有找到符合的文件")

print("暴力搜尋執行時間：%.6f 秒" % (end - start))
