# test_connection.py
import urllib.request
import json

url = "http://10.3.250.6:44000/v1/chat/completions"
data = json.dumps({
    "model": "Minimax-M2.5-ctyun",
    "messages": [{"role": "user", "content": "你好"}],
    "max_tokens": 50
}).encode("utf-8")

req = urllib.request.Request(url, data=data, headers={
    "Authorization": "Bearer sk-6c9iHOjT19wHsz_oaxhq1g",
    "Content-Type": "application/json"
})

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        print("成功:", resp.read().decode())
except Exception as e:
    print("失败:", type(e).__name__, e)