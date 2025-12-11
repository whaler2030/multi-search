#!/usr/bin/env python3
"""
多搜索引擎工具 - 带图形界面版本
一键打开多个搜索引擎搜索同一关键词
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import webbrowser
import json
import os
import urllib.parse

# 配置文件路径（打包后也能正常工作）
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(__file__)

import sys

CONFIG_FILE = os.path.join(BASE_DIR, "search_engines.json")

# 默认搜索引擎
DEFAULT_ENGINES = {
    "百度": "https://www.baidu.com/s?wd={keyword}",
    "360搜索": "https://www.so.com/s?q={keyword}",
    "今日头条": "https://so.toutiao.com/search?keyword={keyword}",
    "Bing": "https://www.bing.com/search?q={keyword}",
    "Google": "https://www.google.com/search?q={keyword}",
    "搜狗": "https://www.sogou.com/web?query={keyword}",
    "知乎": "https://www.zhihu.com/search?type=content&q={keyword}",
    "微博": "https://s.weibo.com/weibo?q={keyword}",
    "哔哩哔哩": "https://search.bilibili.com/all?keyword={keyword}",
}


class MultiSearchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("多搜索引擎工具")
        self.root.geometry("500x600")
        self.root.resizable(True, True)

        # 设置最小窗口大小
        self.root.minsize(400, 500)

        # 加载搜索引擎配置
        self.engines = self.load_engines()
        self.checkboxes = {}

        self.create_widgets()

    def load_engines(self):
        """加载搜索引擎配置"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return DEFAULT_ENGINES.copy()

    def save_engines(self):
        """保存搜索引擎配置"""
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.engines, f, ensure_ascii=False, indent=2)

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ===== 搜索区域 =====
        search_frame = ttk.LabelFrame(main_frame, text="搜索", padding="10")
        search_frame.pack(fill=tk.X, pady=(0, 10))

        # 关键词输入
        ttk.Label(search_frame, text="输入关键词:").pack(anchor=tk.W)

        self.keyword_entry = ttk.Entry(search_frame, font=("Microsoft YaHei", 14))
        self.keyword_entry.pack(fill=tk.X, pady=5)
        self.keyword_entry.bind("<Return>", lambda e: self.do_search())

        # 搜索按钮
        search_btn = ttk.Button(search_frame, text="🔍 开始搜索", command=self.do_search)
        search_btn.pack(fill=tk.X, pady=5)

        # ===== 搜索引擎选择区域 =====
        engines_frame = ttk.LabelFrame(main_frame, text="选择搜索引擎 (勾选要使用的)", padding="10")
        engines_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 全选/取消全选按钮
        btn_frame = ttk.Frame(engines_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(btn_frame, text="全选", command=self.select_all).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="取消全选", command=self.deselect_all).pack(side=tk.LEFT)

        # 创建可滚动的复选框区域
        canvas_frame = ttk.Frame(engines_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        self.checkbox_frame = ttk.Frame(canvas)

        self.checkbox_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.checkbox_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定鼠标滚轮
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        self.refresh_checkbox_list()

        # ===== 管理区域 =====
        manage_frame = ttk.LabelFrame(main_frame, text="管理搜索引擎", padding="10")
        manage_frame.pack(fill=tk.X)

        btn_row = ttk.Frame(manage_frame)
        btn_row.pack(fill=tk.X)

        ttk.Button(btn_row, text="➕ 添加", command=self.add_engine).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="➖ 删除选中", command=self.remove_engine).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🔄 恢复默认", command=self.reset_engines).pack(side=tk.LEFT)

    def refresh_checkbox_list(self):
        """刷新复选框列表"""
        # 清除旧的复选框
        for widget in self.checkbox_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()

        # 创建新的复选框
        for name in self.engines:
            var = tk.BooleanVar(value=True)
            cb = ttk.Checkbutton(self.checkbox_frame, text=name, variable=var)
            cb.pack(anchor=tk.W, pady=2)
            self.checkboxes[name] = var

    def select_all(self):
        """全选"""
        for var in self.checkboxes.values():
            var.set(True)

    def deselect_all(self):
        """取消全选"""
        for var in self.checkboxes.values():
            var.set(False)

    def do_search(self):
        """执行搜索"""
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            messagebox.showwarning("提示", "请输入搜索关键词！")
            return

        # 获取选中的搜索引擎
        selected = [name for name, var in self.checkboxes.items() if var.get()]

        if not selected:
            messagebox.showwarning("提示", "请至少选择一个搜索引擎！")
            return

        # 打开搜索
        keyword_encoded = urllib.parse.quote(keyword)
        for name in selected:
            url = self.engines[name].replace("{keyword}", keyword_encoded)
            webbrowser.open(url)

        messagebox.showinfo("完成", f"已在 {len(selected)} 个搜索引擎中搜索：{keyword}")

    def add_engine(self):
        """添加搜索引擎"""
        # 创建添加对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加搜索引擎")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="搜索引擎名称:").pack(anchor=tk.W)
        name_entry = ttk.Entry(frame, width=40)
        name_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(frame, text="URL模板 (用 {keyword} 表示关键词位置):").pack(anchor=tk.W)
        url_entry = ttk.Entry(frame, width=40)
        url_entry.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(frame, text="例如: https://www.example.com/search?q={keyword}",
                  foreground="gray").pack(anchor=tk.W)

        def save():
            name = name_entry.get().strip()
            url = url_entry.get().strip()

            if not name or not url:
                messagebox.showwarning("提示", "请填写完整信息！")
                return

            if "{keyword}" not in url:
                messagebox.showwarning("提示", "URL模板必须包含 {keyword} 占位符！")
                return

            self.engines[name] = url
            self.save_engines()
            self.refresh_checkbox_list()
            dialog.destroy()
            messagebox.showinfo("成功", f"已添加搜索引擎: {name}")

        ttk.Button(frame, text="保存", command=save).pack(pady=10)

    def remove_engine(self):
        """删除选中的搜索引擎"""
        selected = [name for name, var in self.checkboxes.items() if var.get()]

        if not selected:
            messagebox.showwarning("提示", "请先勾选要删除的搜索引擎！")
            return

        if messagebox.askyesno("确认", f"确定要删除以下搜索引擎吗？\n{', '.join(selected)}"):
            for name in selected:
                if name in self.engines:
                    del self.engines[name]
            self.save_engines()
            self.refresh_checkbox_list()
            messagebox.showinfo("成功", "已删除选中的搜索引擎")

    def reset_engines(self):
        """恢复默认搜索引擎"""
        if messagebox.askyesno("确认", "确定要恢复默认设置吗？\n这将清除所有自定义的搜索引擎。"):
            self.engines = DEFAULT_ENGINES.copy()
            self.save_engines()
            self.refresh_checkbox_list()
            messagebox.showinfo("成功", "已恢复默认设置")


def main():
    root = tk.Tk()

    # 设置DPI感知（Windows高分屏）
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = MultiSearchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
