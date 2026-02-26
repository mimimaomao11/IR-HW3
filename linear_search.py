import os
import json
import time

searchKey = 'cancer'
folder_path = './tests/resources/sample_collection_jsonl' 
list = []
start = time.time()
for filename in os.listdir(folder_path):
    if filename.endswith('.json'):
        file_path = os.path.join(folder_path, filename)
        with open(file_path, 'r') as f:
            json_data = json.load(f)
            #json_data['contents']
            if searchKey in json_data['contents']:
                list.append(json_data) 
end = time.time()
print("執行時間：%f 秒" % (end - start))