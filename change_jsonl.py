import json

input_file = "Pubmed 220 Train 2022-01-21.txt"     # 原始的txt檔
output_file = "Pubmed 220 Train 2022-01-21.jsonl"  # 輸出的jsonl

with open(input_file, "r", encoding="utf-8") as f, \
     open(output_file, "w", encoding="utf-8") as out:

    doc_id = None
    contents = []

    for line in f:
        line = line.strip()
        if not line:
            continue

        # 檢查是不是新的一篇文章的開始
        if line.startswith("###"):
            # 如果前一篇有內容先寫出去
            if doc_id and contents:
                json_line = {"id": doc_id, "contents": " ".join(contents)}
                out.write(json.dumps(json_line) + "\n")

            # 開始新的文章
            doc_id = line.replace("#", "")
            contents = []
        else:
            # 這裡是 "SECTION\tTEXT"
            parts = line.split("\t", 1)
            if len(parts) == 2:
                _, text = parts
            else:
                text = parts[0]
            contents.append(text)

    # 最後一篇要記得寫出去
    if doc_id and contents:
        json_line = {"id": doc_id, "contents": " ".join(contents)}
        out.write(json.dumps(json_line) + "\n")


