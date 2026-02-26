from pyserini.search.lucene import LuceneSearcher
import time
searcher = LuceneSearcher('indexes/sample_collection_jsonl')

start = time.time()
hits = searcher.search('cancer',  k=300000)
end = time.time()


print("執行時間：%f 秒" % (end - start))
