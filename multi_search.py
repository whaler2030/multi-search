#!/usr/bin/env python3
"""
多搜索引擎工具 - 一键打开多个搜索引擎搜索同一关键词
"""

import webbrowser
import json
import os
import urllib.parse

# 配置文件路径
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "search_engines.json")

# 默认搜索引擎
DEFAULT_ENGINES = {
    "百度": "https://www.baidu.com/s?wd={keyword}",
    "360": "https://www.so.com/s?q={keyword}",
    "今日头条": "https://so.toutiao.com/search?keyword={keyword}",
    "Bing": "https://www.bing.com/search?q={keyword}",
    "Google": "https://www.google.com/search?q={keyword}",
    "搜狗": "https://www.sogou.com/web?query={keyword}",
    "知乎": "https://www.zhihu.com/search?type=content&q={keyword}",
}


def load_engines():
    """加载搜索引擎配置"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_ENGINES.copy()


def save_engines(engines):
    """保存搜索引擎配置"""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(engines, f, ensure_ascii=False, indent=2)


def search(keyword, engine_names=None):
    """执行搜索"""
    engines = load_engines()
    keyword_encoded = urllib.parse.quote(keyword)

    if engine_names:
        selected = {k: v for k, v in engines.items() if k in engine_names}
    else:
        selected = engines

    print(f"\n正在搜索: {keyword}")
    for name, url_template in selected.items():
        url = url_template.replace("{keyword}", keyword_encoded)
        print(f"  打开 {name}...")
        webbrowser.open(url)


def add_engine(name, url_template):
    """添加搜索引擎"""
    if "{keyword}" not in url_template:
        print("错误: URL模板必须包含 {keyword} 占位符")
        return False
    engines = load_engines()
    engines[name] = url_template
    save_engines(engines)
    print(f"已添加搜索引擎: {name}")
    return True


def remove_engine(name):
    """删除搜索引擎"""
    engines = load_engines()
    if name in engines:
        del engines[name]
        save_engines(engines)
        print(f"已删除搜索引擎: {name}")
        return True
    print(f"未找到搜索引擎: {name}")
    return False


def list_engines():
    """列出所有搜索引擎"""
    engines = load_engines()
    print("\n当前搜索引擎列表:")
    for i, (name, url) in enumerate(engines.items(), 1):
        print(f"  {i}. {name}: {url}")


def interactive_mode():
    """交互模式"""
    print("=" * 50)
    print("  多搜索引擎工具")
    print("=" * 50)

    while True:
        print("\n命令:")
        print("  1. 搜索关键词")
        print("  2. 添加搜索引擎")
        print("  3. 删除搜索引擎")
        print("  4. 查看搜索引擎列表")
        print("  5. 退出")

        choice = input("\n请选择 (1-5): ").strip()

        if choice == "1":
            keyword = input("请输入搜索关键词: ").strip()
            if keyword:
                list_engines()
                engines = load_engines()
                select = input("\n输入要使用的引擎编号(用逗号分隔,留空使用全部): ").strip()
                if select:
                    try:
                        indices = [int(x.strip()) for x in select.split(",")]
                        names = list(engines.keys())
                        selected = [names[i-1] for i in indices if 0 < i <= len(names)]
                        search(keyword, selected)
                    except (ValueError, IndexError):
                        print("输入无效,使用全部引擎")
                        search(keyword)
                else:
                    search(keyword)

        elif choice == "2":
            name = input("搜索引擎名称: ").strip()
            url = input("URL模板(用{keyword}表示关键词位置): ").strip()
            if name and url:
                add_engine(name, url)

        elif choice == "3":
            list_engines()
            name = input("要删除的搜索引擎名称: ").strip()
            if name:
                remove_engine(name)

        elif choice == "4":
            list_engines()

        elif choice == "5":
            print("再见!")
            break


def main():
    import sys

    if len(sys.argv) > 1:
        # 命令行模式: python multi_search.py "关键词"
        keyword = " ".join(sys.argv[1:])
        search(keyword)
    else:
        # 交互模式
        interactive_mode()


if __name__ == "__main__":
    main()
