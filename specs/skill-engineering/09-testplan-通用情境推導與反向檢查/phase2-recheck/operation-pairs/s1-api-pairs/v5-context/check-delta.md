# 查核工具差異
首次凍結後，check.py 於第二段執行前加上以下批次入口。驗證時原始函式與凍結 SHA-256 逐位元比對，再檢查附加文字。受測目錄無此腳本。每份格式查核用第四版原腳本。
```python
if __name__=='__main__':
 for n in load('tworoots.json'):check(n)
```
