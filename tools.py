import httpx
from bs4 import BeautifulSoup
from ddgs import DDGS
from pathlib import Path


def search_web(query: str, max_results: int = 5) -> str:
    """用 DuckDuckGo 搜索，返回标题+摘要+链接"""
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append(
                    f"标题: {r['title']}\n摘要: {r['body']}\n链接: {r['href']}"
                )
    except Exception as e:
        return f"搜索失败: {e}"
    return "\n\n".join(results) if results else "没有找到相关结果"


def fetch_page(url: str, max_chars: int = 3000) -> str:
    """抓取指定 URL 的网页正文，截断到 max_chars 字符"""
    try:
        resp = httpx.get(
            url, timeout=10, follow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return text[:max_chars] + ("...[已截断]" if len(text) > max_chars else "")
    except Exception as e:
        return f"抓取失败: {e}"


def read_file(path: str) -> str:
    """读取本地文本文件（txt / md / csv 等）"""
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"文件不存在: {path}"
    except Exception as e:
        return f"读取失败: {e}"


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "搜索互联网，获取某个话题的最新信息，返回搜索结果列表。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                    "max_results": {"type": "integer", "description": "返回结果数量，默认 5"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_page",
            "description": "抓取某个网页的正文内容，适合搜索后获取详细信息。",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "要抓取的网页地址"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地文件内容，支持 txt、md、csv 等文本格式。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件路径，如 ./data.txt"}
                },
                "required": ["path"]
            }
        }
    }
]