import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from file_manager import FileManager
from rename_rules import RenameRule
from preview_manager import PreviewManager
from undo_manager import UndoManager
from template_manager import TemplateManager

class BatchRenameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("批量重命名工具:（微信公众号：AI落地创kk）")
        self.root.geometry("1000x700")  # 增大窗口尺寸
        self.root.minsize(800, 600)  # 设置最小尺寸
        
        # 初始化各功能模块
        self.file_manager = FileManager()
        self.rename_rule = RenameRule()
        self.preview_manager = PreviewManager(self.file_manager, self.rename_rule)
        self.undo_manager = UndoManager()
        self.template_manager = TemplateManager()
        
        # 文件筛选相关变量
        self.original_files = []  # 保存原始文件列表
        self.is_filtered = False  # 标记是否处于筛选状态
        self.match_var = tk.StringVar(value="contains")  # 匹配方式
        self.case_sensitive_var = tk.BooleanVar(value=False)  # 区分大小写
        
        # 界面组件初始化
        self.setup_ui()
        
        # 支持拖拽文件（注释掉，避免错误）
        # self.root.bind('<B1-Motion>', self._on_b1_motion)
        
    def setup_ui(self):
        """设置主界面布局"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 1. 文件选择区域
        file_frame = ttk.LabelFrame(main_frame, text="文件选择", padding="5")
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 文件筛选区域
        filter_frame = ttk.LabelFrame(file_frame, text="文件筛选", padding="5")
        filter_frame.pack(fill=tk.X, pady=(0, 5))
        
        # 筛选条件行
        filter_row1 = ttk.Frame(filter_frame)
        filter_row1.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(filter_row1, text="筛选类型：").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_var = tk.StringVar(value="name")
        filter_options = ["文件名", "扩展名", "文件大小", "修改日期"]
        filter_combo = ttk.Combobox(filter_row1, textvariable=self.filter_var, values=filter_options, state="readonly", width=12)
        filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(filter_row1, text="匹配方式：").pack(side=tk.LEFT, padx=(0, 5))
        self.match_var = tk.StringVar(value="contains")
        match_options = ["包含", "开头", "结尾", "等于", "正则表达式"]
        match_combo = ttk.Combobox(filter_row1, textvariable=self.match_var, values=match_options, state="readonly", width=12)
        match_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        self.case_sensitive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(filter_row1, text="区分大小写", variable=self.case_sensitive_var).pack(side=tk.LEFT)
        
        # 筛选值行
        filter_row2 = ttk.Frame(filter_frame)
        filter_row2.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(filter_row2, text="筛选值：").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_entry = ttk.Entry(filter_row2)
        self.filter_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        filter_btn = ttk.Button(filter_row2, text="筛选", command=self.filter_files, width=8)
        filter_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        clear_filter_btn = ttk.Button(filter_row2, text="取消筛选", command=self.clear_filter, width=10)
        clear_filter_btn.pack(side=tk.LEFT)
        
        # 文件列表
        self.file_listbox = tk.Listbox(file_frame, selectmode=tk.MULTIPLE, height=8)
        file_scrollbar = ttk.Scrollbar(file_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        self.file_listbox.configure(yscrollcommand=file_scrollbar.set)
        
        # 文件操作按钮
        file_btn_frame = ttk.Frame(file_frame)
        add_file_btn = ttk.Button(file_btn_frame, text="添加文件", command=self.add_files, 
                                 width=15)
        add_folder_btn = ttk.Button(file_btn_frame, text="添加文件夹", command=self.add_folder, 
                                 width=15)
        remove_file_btn = ttk.Button(file_btn_frame, text="移除选中", command=self.remove_selected_files, 
                                   width=15)
        clear_files_btn = ttk.Button(file_btn_frame, text="清空列表", command=self.clear_files, 
                                   width=15)
        
        add_file_btn.pack(fill=tk.X, pady=(0, 5))
        add_folder_btn.pack(fill=tk.X, pady=(0, 5))
        remove_file_btn.pack(fill=tk.X, pady=(0, 5))
        clear_files_btn.pack(fill=tk.X)
        
        # 布局文件选择区域
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        file_scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        file_btn_frame.pack(side=tk.LEFT, padx=(10, 0), fill=tk.Y)
        
        # 2. 排序选项区域
        sort_frame = ttk.LabelFrame(main_frame, text="排序选项", padding="5")
        sort_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(sort_frame, text="排序方式：").pack(side=tk.LEFT, padx=(0, 10), pady=5)
        self.sort_by_var = tk.StringVar(value="name")
        sort_options = ["文件名", "修改时间", "创建时间", "文件大小"]
        sort_combo = ttk.Combobox(sort_frame, textvariable=self.sort_by_var, values=sort_options, state="readonly", 
                                 width=15)
        sort_combo.pack(side=tk.LEFT, padx=(0, 20), pady=5)
        
        ttk.Label(sort_frame, text="排序顺序：").pack(side=tk.LEFT, padx=(0, 10), pady=5)
        self.sort_reverse_var = tk.BooleanVar(value=False)
        ttk.Radiobutton(sort_frame, text="升序", variable=self.sort_reverse_var, value=False, 
                       command=self.sort_files).pack(side=tk.LEFT, padx=(0, 15), pady=5)
        ttk.Radiobutton(sort_frame, text="降序", variable=self.sort_reverse_var, value=True, 
                       command=self.sort_files).pack(side=tk.LEFT, pady=5)
        
        # 3-4. 重命名规则和预览结果的左右布局
        main_content_frame = ttk.Frame(main_frame)
        main_content_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 3. 重命名规则区域（左侧）
        rule_frame = ttk.LabelFrame(main_content_frame, text="重命名规则", padding="5")
        rule_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # 规则类型选项卡
        self.notebook = ttk.Notebook(rule_frame)
        
        # 查找替换选项卡
        self.find_replace_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.find_replace_frame, text="查找替换")
        
        # 增加内容选项卡（合并前缀/后缀和固定位置插入）
        self.add_content_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.add_content_frame, text="增加内容")
        
        # 删除内容选项卡
        self.delete_content_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.delete_content_frame, text="删除内容")
        
        # 序号重命名选项卡
        self.sequence_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.sequence_frame, text="序号重命名")
        
        # 大小写转换选项卡
        self.case_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.case_frame, text="大小写转换")
        
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 初始化各选项卡内容
        self.init_find_replace_tab()
        self.init_add_content_tab()
        self.init_delete_content_tab()
        self.init_sequence_tab()
        self.init_case_tab()
        
        # 分别处理文件名和扩展名选项
        self.filename_only_var = tk.BooleanVar(value=True)  # 默认处理文件名
        self.extension_only_var = tk.BooleanVar(value=False)  # 默认不处理扩展名
        
        option_frame = ttk.Frame(rule_frame)
        ttk.Checkbutton(option_frame, text="处理文件名", variable=self.filename_only_var).pack(side=tk.LEFT, padx=(0, 20), pady=5)
        ttk.Checkbutton(option_frame, text="处理扩展名", variable=self.extension_only_var).pack(side=tk.LEFT, pady=5)
        option_frame.pack(fill=tk.X, pady=(10, 0))
        
        # 5. 操作按钮区域（放在左侧下方）
        btn_frame = ttk.Frame(main_content_frame)
        btn_frame.pack(side=tk.LEFT, padx=(0, 5), pady=(5, 0), fill=tk.Y)
        
        preview_btn = ttk.Button(btn_frame, text="生成预览", command=self.generate_preview, width=12)
        rename_btn = ttk.Button(btn_frame, text="执行重命名", command=self.execute_rename, width=12)
        undo_btn = ttk.Button(btn_frame, text="撤销操作", command=self.undo_rename, width=12)
        
        preview_btn.pack(fill=tk.X, pady=(0, 10))
        rename_btn.pack(fill=tk.X, pady=(0, 10))
        undo_btn.pack(fill=tk.X)
        
        # 4. 预览区域（右侧）
        preview_frame = ttk.LabelFrame(main_content_frame, text="预览结果", padding="5")
        preview_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 预览列表
        self.preview_listbox = tk.Listbox(preview_frame, height=20)  # 增加预览列表高度
        preview_scrollbar = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.preview_listbox.yview)
        self.preview_listbox.configure(yscrollcommand=preview_scrollbar.set)
        
        self.preview_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        preview_scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        
        # 模板管理按钮
        template_frame = ttk.LabelFrame(main_frame, text="模板管理", padding="5")
        template_frame.pack(fill=tk.X)
        
        template_inner_frame = ttk.Frame(template_frame)
        template_inner_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(template_inner_frame, text="模板：").pack(side=tk.LEFT, padx=(0, 10), pady=5)
        self.template_var = tk.StringVar()
        self.template_combo = ttk.Combobox(template_inner_frame, textvariable=self.template_var, state="readonly", 
                                          width=30)  # 增加模板下拉框宽度
        self.template_combo.pack(side=tk.LEFT, padx=(0, 15), pady=5, fill=tk.X, expand=True)
        
        template_btn_frame = ttk.Frame(template_inner_frame)
        template_btn_frame.pack(side=tk.LEFT)
        
        save_template_btn = ttk.Button(template_btn_frame, text="保存模板", command=self.save_template, 
                                     width=12)
        load_template_btn = ttk.Button(template_btn_frame, text="加载模板", command=self.load_template, 
                                     width=12)
        delete_template_btn = ttk.Button(template_btn_frame, text="删除模板", command=self.delete_template, 
                                       width=12)
        
        save_template_btn.pack(side=tk.LEFT, padx=(0, 10), pady=5)
        load_template_btn.pack(side=tk.LEFT, padx=(0, 10), pady=5)
        delete_template_btn.pack(side=tk.LEFT, pady=5)
        
        # 更新模板列表
        self.update_template_list()
        
    def init_find_replace_tab(self):
        """初始化查找替换选项卡"""
        ttk.Label(self.find_replace_frame, text="查找内容：").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.find_entry = ttk.Entry(self.find_replace_frame)
        self.find_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, pady=(0, 5))
        
        ttk.Label(self.find_replace_frame, text="替换为：").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.replace_entry = ttk.Entry(self.find_replace_frame)
        self.replace_entry.grid(row=1, column=1, columnspan=2, sticky=tk.EW, pady=(0, 5))
        
        self.use_regex_var = tk.BooleanVar(value=False)
        regex_frame = ttk.Frame(self.find_replace_frame)
        ttk.Checkbutton(regex_frame, text="使用正则表达式", variable=self.use_regex_var).pack(side=tk.LEFT)
        regex_help_btn = ttk.Button(regex_frame, text="正则说明", width=8, command=self.show_regex_help)
        regex_help_btn.pack(side=tk.LEFT, padx=(10, 0))
        regex_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W)
        
        self.find_replace_frame.columnconfigure(1, weight=1)
        
    def init_add_content_tab(self):
        """初始化增加内容选项卡（合并前缀/后缀和固定位置插入）"""
        # 创建两个子框架，分别用于前缀/后缀和固定位置插入
        prefix_suffix_subframe = ttk.LabelFrame(self.add_content_frame, text="前缀/后缀", padding="10")
        prefix_suffix_subframe.pack(fill=tk.X, pady=(0, 10))
        
        insert_content_subframe = ttk.LabelFrame(self.add_content_frame, text="固定位置插入", padding="10")
        insert_content_subframe.pack(fill=tk.X)
        
        # 前缀/后缀部分
        ttk.Label(prefix_suffix_subframe, text="前缀：").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.prefix_entry = ttk.Entry(prefix_suffix_subframe)
        self.prefix_entry.grid(row=0, column=1, sticky=tk.EW, pady=(0, 5))
        
        ttk.Label(prefix_suffix_subframe, text="后缀：").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.suffix_entry = ttk.Entry(prefix_suffix_subframe)
        self.suffix_entry.grid(row=1, column=1, sticky=tk.EW, pady=(0, 5))
        
        prefix_suffix_subframe.columnconfigure(1, weight=1)
        
        # 固定位置插入部分
        ttk.Label(insert_content_subframe, text="插入内容：").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.insert_entry = ttk.Entry(insert_content_subframe)
        self.insert_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, pady=(0, 5))
        
        ttk.Label(insert_content_subframe, text="插入位置：").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.insert_pos_entry = ttk.Entry(insert_content_subframe, width=10)
        self.insert_pos_entry.insert(0, "0")
        self.insert_pos_entry.grid(row=1, column=1, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(insert_content_subframe, text="（0表示开头，-1表示结尾）").grid(row=1, column=2, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        insert_content_subframe.columnconfigure(1, weight=1)
    
    def init_delete_content_tab(self):
        """初始化删除内容选项卡"""
        ttk.Label(self.delete_content_frame, text="删除内容：").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.delete_entry = ttk.Entry(self.delete_content_frame)
        self.delete_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, pady=(0, 5))
        
        self.delete_use_regex_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.delete_content_frame, text="使用正则表达式", variable=self.delete_use_regex_var).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(self.delete_content_frame, text="删除位置：").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.delete_position_var = tk.StringVar(value="all")
        delete_pos_options = ["全部匹配", "前N个字符", "后N个字符"]
        delete_pos_combo = ttk.Combobox(self.delete_content_frame, textvariable=self.delete_position_var, values=delete_pos_options, state="readonly")
        delete_pos_combo.grid(row=2, column=1, sticky=tk.EW, pady=(0, 5))
        
        ttk.Label(self.delete_content_frame, text="字符数：").grid(row=2, column=2, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        self.delete_chars_entry = ttk.Entry(self.delete_content_frame, width=5)
        self.delete_chars_entry.grid(row=2, column=3, sticky=tk.W, pady=(0, 5))
        
        self.delete_content_frame.columnconfigure(1, weight=1)
        
    def init_sequence_tab(self):
        """初始化序号重命名选项卡"""
        ttk.Label(self.sequence_frame, text="起始数字：").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.sequence_start_entry = ttk.Entry(self.sequence_frame, width=10)
        self.sequence_start_entry.insert(0, "1")
        self.sequence_start_entry.grid(row=0, column=1, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(self.sequence_frame, text="位数：").grid(row=0, column=2, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        self.sequence_digits_entry = ttk.Entry(self.sequence_frame, width=10)
        self.sequence_digits_entry.insert(0, "3")
        self.sequence_digits_entry.grid(row=0, column=3, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(self.sequence_frame, text="插入位置：").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.sequence_pos_var = tk.StringVar(value="start")
        sequence_pos_options = ["开头", "结尾", "自定义位置"]
        sequence_pos_combo = ttk.Combobox(self.sequence_frame, textvariable=self.sequence_pos_var, values=sequence_pos_options, state="readonly")
        sequence_pos_combo.grid(row=1, column=1, columnspan=2, sticky=tk.EW, pady=(0, 5))
        
        ttk.Label(self.sequence_frame, text="自定义位置：").grid(row=2, column=0, sticky=tk.W)
        self.sequence_custom_pos_entry = ttk.Entry(self.sequence_frame, width=5)
        self.sequence_custom_pos_entry.insert(0, "0")
        self.sequence_custom_pos_entry.grid(row=2, column=1, sticky=tk.W)
        
        self.sequence_frame.columnconfigure(1, weight=1)
        
    def init_case_tab(self):
        """初始化大小写转换选项卡"""
        self.case_var = tk.StringVar(value="lower")
        case_options = ["全小写", "全大写", "首字母大写", "每个单词首字母大写"]
        
        for i, option in enumerate(case_options):
            ttk.Radiobutton(self.case_frame, text=option, variable=self.case_var, value=option.lower().replace(" ", "_").replace("首字母大写", "capitalize").replace("每个单词首字母大写", "title")).pack(anchor=tk.W, pady=(0, 5))
        
    def add_files(self):
        """添加文件"""
        files = filedialog.askopenfilenames(title="选择文件")
        if files:
            self.file_manager.add_files(files)
            self.update_file_list()
            
    def add_folder(self):
        """添加文件夹中的文件"""
        folder_path = filedialog.askdirectory(title="选择文件夹")
        if folder_path:
            # 询问是否递归处理子文件夹
            recursive = messagebox.askyesno("询问", "是否递归处理子文件夹？")
            self.file_manager.add_folder(folder_path, recursive)
            self.update_file_list()
        
    def remove_selected_files(self):
        """移除选中的文件"""
        selected_indices = self.file_listbox.curselection()
        if selected_indices:
            # 从后往前移除，避免索引错乱
            for index in reversed(selected_indices):
                self.file_manager.remove_file(index)
            self.update_file_list()
        
    def clear_files(self):
        """清空文件列表"""
        self.file_manager.clear_files()
        self.update_file_list()
        
    def update_file_list(self):
        """更新文件列表显示"""
        self.file_listbox.delete(0, tk.END)
        for file_path in self.file_manager.files:
            self.file_listbox.insert(tk.END, os.path.basename(file_path))
        
        # 更新原始文件列表（只有在未筛选状态下更新）
        if not self.is_filtered:
            self.original_files = self.file_manager.files.copy()
        
    def filter_files(self):
        """根据条件筛选文件"""
        filter_text = self.filter_entry.get().strip()
        filter_type = self.filter_var.get()
        match_type = self.match_var.get()
        case_sensitive = self.case_sensitive_var.get()
        
        if not filter_text:
            messagebox.showwarning("警告", "请输入筛选条件")
            return
        
        # 保存原始文件列表（如果还没有保存）
        if not self.is_filtered:
            self.original_files = self.file_manager.files.copy()
        
        # 执行筛选
        filtered_files = []
        for file_path in self.original_files:
            filename = os.path.basename(file_path)
            name, ext = os.path.splitext(filename)
            match = False
            
            # 准备比较文本
            compare_text = ""
            if filter_type == "文件名":
                compare_text = filename
            elif filter_type == "扩展名":
                compare_text = ext[1:]  # 去掉点号
            
            # 应用匹配规则
            if filter_type in ["文件名", "扩展名"]:
                # 字符串匹配
                if not case_sensitive:
                    compare_text = compare_text.lower()
                    filter_text_lower = filter_text.lower()
                else:
                    filter_text_lower = filter_text
                
                if match_type == "包含":
                    match = filter_text_lower in compare_text
                elif match_type == "开头":
                    match = compare_text.startswith(filter_text_lower)
                elif match_type == "结尾":
                    match = compare_text.endswith(filter_text_lower)
                elif match_type == "等于":
                    match = compare_text == filter_text_lower
                elif match_type == "正则表达式":
                    try:
                        import re
                        if case_sensitive:
                            match = re.search(filter_text, filename if filter_type == "文件名" else ext) is not None
                        else:
                            match = re.search(filter_text, filename if filter_type == "文件名" else ext, re.IGNORECASE) is not None
                    except re.error:
                        messagebox.showerror("错误", "正则表达式语法错误")
                        return
            elif filter_type == "文件大小":
                # 文件大小匹配
                try:
                    file_size = os.path.getsize(file_path)
                    # 支持比较运算符，如 >1024, <512, =1000
                    if filter_text.startswith('>'):
                        match = file_size > int(filter_text[1:])
                    elif filter_text.startswith('<'):
                        match = file_size < int(filter_text[1:])
                    else:
                        match = file_size == int(filter_text)
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的文件大小")
                    return
            elif filter_type == "修改日期":
                # 修改日期匹配，支持格式：YYYY-MM-DD 或 YYYY-MM-DD HH:MM:SS
                try:
                    mtime = os.path.getmtime(file_path)
                    import datetime
                    # 支持比较运算符
                    if filter_text.startswith('>'):
                        compare_date = datetime.datetime.strptime(filter_text[1:], '%Y-%m-%d').timestamp()
                        match = mtime > compare_date
                    elif filter_text.startswith('<'):
                        compare_date = datetime.datetime.strptime(filter_text[1:], '%Y-%m-%d').timestamp()
                        match = mtime < compare_date
                    else:
                        compare_date = datetime.datetime.strptime(filter_text, '%Y-%m-%d').timestamp()
                        next_day = compare_date + 86400
                        match = compare_date <= mtime < next_day
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的日期格式 (YYYY-MM-DD)")
                    return
            
            if match:
                filtered_files.append(file_path)
        
        # 更新文件列表
        self.file_manager.files = filtered_files
        self.update_file_list()
        self.is_filtered = True
        
    def clear_filter(self):
        """取消筛选，恢复原始文件列表"""
        if self.is_filtered:
            self.file_manager.files = self.original_files.copy()
            self.update_file_list()
            self.is_filtered = False
            self.filter_entry.delete(0, tk.END)
        
    def sort_files(self):
        """排序文件"""
        sort_by_map = {
            "文件名": "name",
            "修改时间": "mtime",
            "创建时间": "ctime",
            "文件大小": "size"
        }
        sort_by = sort_by_map[self.sort_by_var.get()]
        reverse = self.sort_reverse_var.get()
        self.file_manager.sort_files(sort_by, reverse)
        self.update_file_list()
        
    def generate_preview(self):
        """生成预览结果"""
        if not self.file_manager.files:
            messagebox.showwarning("警告", "请先添加文件")
            return
        
        # 获取当前规则类型
        rule_type_map = {
            0: "find_replace",
            1: "add_content",  # 合并后的增加内容选项卡
            2: "delete_content",
            3: "sequence",
            4: "case_change"
        }
        rule_type = rule_type_map[self.notebook.index(self.notebook.select())]
        
        # 获取规则参数
        params = self.get_rule_params(rule_type)
        
        # 设置规则
        self.rename_rule.rule_type = rule_type
        self.rename_rule.params = params
        
        # 设置处理选项
        self.rename_rule.filename_only = self.filename_only_var.get()
        self.rename_rule.extension_only = self.extension_only_var.get()
        
        # 重置序号计数器
        self.rename_rule.sequence_counter = 0
        
        # 生成预览
        preview = self.preview_manager.generate_preview()
        
        # 更新预览列表
        self.preview_listbox.delete(0, tk.END)
        for old_name, new_name in preview:
            self.preview_listbox.insert(tk.END, os.path.basename(new_name))
        
    def get_rule_params(self, rule_type):
        """获取当前规则的参数"""
        params = {}
        
        if rule_type == "find_replace":
            params = {
                "find_str": self.find_entry.get(),
                "replace_str": self.replace_entry.get(),
                "use_regex": self.use_regex_var.get()
            }
        elif rule_type == "add_content":
            # 检查用户输入，确定使用哪种增加内容方式
            prefix = self.prefix_entry.get()
            suffix = self.suffix_entry.get()
            insert_str = self.insert_entry.get()
            
            if prefix or suffix:
                # 使用前缀/后缀
                params = {
                    "action": "prefix_suffix",
                    "prefix": prefix,
                    "suffix": suffix
                }
            elif insert_str:
                # 使用固定位置插入
                try:
                    position = int(self.insert_pos_entry.get())
                except ValueError:
                    position = 0
                params = {
                    "action": "insert_content",
                    "insert_str": insert_str,
                    "position": position
                }
            else:
                # 默认使用前缀/后缀，空值
                params = {
                    "action": "prefix_suffix",
                    "prefix": "",
                    "suffix": ""
                }
        elif rule_type == "delete_content":
            params = {
                "delete_str": self.delete_entry.get(),
                "use_regex": self.delete_use_regex_var.get(),
                "position": self.delete_position_var.get(),
                "chars": self.delete_chars_entry.get()
            }
        elif rule_type == "sequence":
            params = {
                "start": int(self.sequence_start_entry.get()) if self.sequence_start_entry.get().isdigit() else 1,
                "digits": int(self.sequence_digits_entry.get()) if self.sequence_digits_entry.get().isdigit() else 3,
                "insert_pos": self.sequence_pos_var.get(),
                "custom_pos": int(self.sequence_custom_pos_entry.get()) if self.sequence_custom_pos_entry.get().isdigit() else 0
            }
        elif rule_type == "case_change":
            params = {
                "case_type": self.case_var.get()
            }
        
        return params
        
    def execute_rename(self):
        """执行重命名操作"""
        if not self.file_manager.files:
            messagebox.showwarning("警告", "请先添加文件")
            return
        
        # 生成预览（确保使用最新规则）
        self.generate_preview()
        
        # 确认重命名
        if messagebox.askyesno("确认", "确定要执行重命名吗？"):
            # 重置序号计数器，确保执行重命名时序号从1开始
            self.rename_rule.sequence_counter = 0
            
            # 执行重命名
            old_names, new_names = self.file_manager.rename_files(self.rename_rule)
            
            # 记录操作以便撤销
            if old_names and new_names:
                self.undo_manager.record_rename(old_names, new_names)
                messagebox.showinfo("成功", f"已成功重命名 {len(old_names)} 个文件")
                
                # 更新文件列表
                self.file_manager.refresh_files()
                self.update_file_list()
                
                # 恢复重命名规则部分的初始状态
                self.reset_rule_form()
                
                # 生成预览
                self.generate_preview()
                
    def reset_rule_form(self):
        """恢复重命名规则部分的初始状态"""
        # 重置各选项卡的输入框
        # 查找替换
        self.find_entry.delete(0, tk.END)
        self.replace_entry.delete(0, tk.END)
        self.use_regex_var.set(False)
        
        # 前缀后缀
        self.prefix_entry.delete(0, tk.END)
        self.suffix_entry.delete(0, tk.END)
        
        # 固定位置插入
        self.insert_entry.delete(0, tk.END)
        self.insert_pos_entry.delete(0, tk.END)
        self.insert_pos_entry.insert(0, "0")
        
        # 删除内容
        self.delete_entry.delete(0, tk.END)
        self.delete_use_regex_var.set(False)
        self.delete_position_var.set("all")
        self.delete_chars_entry.delete(0, tk.END)
        
        # 序号重命名
        self.sequence_start_entry.delete(0, tk.END)
        self.sequence_start_entry.insert(0, "1")
        self.sequence_digits_entry.delete(0, tk.END)
        self.sequence_digits_entry.insert(0, "3")
        self.sequence_pos_var.set("开头")
        self.sequence_custom_pos_entry.delete(0, tk.END)
        self.sequence_custom_pos_entry.insert(0, "0")
        
        # 大小写转换
        self.case_var.set("lower")
        
        # 处理选项
        self.filename_only_var.set(True)
        self.extension_only_var.set(False)
        
        # 切换到第一个选项卡
        self.notebook.select(0)
        
    def undo_rename(self):
        """撤销上一次重命名操作"""
        if self.undo_manager.undo():
            messagebox.showinfo("成功", "已撤销上一次重命名操作")
            # 更新文件列表
            self.file_manager.refresh_files()
            self.update_file_list()
            self.generate_preview()
        else:
            messagebox.showinfo("提示", "没有可撤销的操作")
        
    def save_template(self):
        """保存当前规则为模板"""
        template_name = filedialog.asksaveasfilename(title="保存模板", defaultextension=".json", filetypes=[("JSON 文件", "*.json")])
        if template_name:
            # 获取当前规则参数
            rule_type_map = {
                0: "find_replace",
                1: "add_content",  # 合并后的增加内容选项卡
                2: "delete_content",
                3: "sequence",
                4: "case_change"
            }
            rule_type = rule_type_map[self.notebook.index(self.notebook.select())]
            params = self.get_rule_params(rule_type)
            
            template = {
                "rule_type": rule_type,
                "params": params,
                "filename_only": self.filename_only_var.get(),
                "extension_only": self.extension_only_var.get()
            }
            
            self.template_manager.save_template(template_name, template)
            self.update_template_list()
            messagebox.showinfo("成功", "模板已保存")
        
    def load_template(self):
        """加载重命名规则模板"""
        template_name = filedialog.askopenfilename(title="加载模板", filetypes=[("JSON 文件", "*.json")])
        if template_name:
            template = self.template_manager.load_template(template_name)
            if template:
                # 应用模板
                self.apply_template(template)
                messagebox.showinfo("成功", "模板已加载")
        
    def delete_template(self):
        """删除模板"""
        template_name = self.template_var.get()
        if template_name:
            if self.template_manager.delete_template(template_name):
                self.update_template_list()
                messagebox.showinfo("成功", "模板已删除")
        
    def update_template_list(self):
        """更新模板列表"""
        templates = self.template_manager.get_templates()
        self.template_combo['values'] = templates
        
    def apply_template(self, template):
        """应用模板到当前规则"""
        # 设置规则类型
        rule_type_map = {
            "find_replace": 0,
            "add_content": 1,
            "delete_content": 2,
            "sequence": 3,
            "case_change": 4
        }
        self.notebook.select(rule_type_map[template["rule_type"]])
        
        # 设置处理选项
        self.filename_only_var.set(template["filename_only"])
        self.extension_only_var.set(template["extension_only"])
        
        # 设置规则参数
        params = template["params"]
        if template["rule_type"] == "find_replace":
            self.find_entry.delete(0, tk.END)
            self.find_entry.insert(0, params.get("find_str", ""))
            self.replace_entry.delete(0, tk.END)
            self.replace_entry.insert(0, params.get("replace_str", ""))
            self.use_regex_var.set(params.get("use_regex", False))
        elif template["rule_type"] == "add_content":
            # 处理增加内容规则
            action = params.get("action", "prefix_suffix")
            if action == "prefix_suffix":
                # 前缀/后缀
                self.prefix_entry.delete(0, tk.END)
                self.prefix_entry.insert(0, params.get("prefix", ""))
                self.suffix_entry.delete(0, tk.END)
                self.suffix_entry.insert(0, params.get("suffix", ""))
                # 清空固定位置插入的输入
                self.insert_entry.delete(0, tk.END)
                self.insert_pos_entry.delete(0, tk.END)
                self.insert_pos_entry.insert(0, "0")
            elif action == "insert_content":
                # 固定位置插入
                self.insert_entry.delete(0, tk.END)
                self.insert_entry.insert(0, params.get("insert_str", ""))
                self.insert_pos_entry.delete(0, tk.END)
                self.insert_pos_entry.insert(0, str(params.get("position", 0)))
                # 清空前缀/后缀的输入
                self.prefix_entry.delete(0, tk.END)
                self.suffix_entry.delete(0, tk.END)
        elif template["rule_type"] == "delete_content":
            self.delete_entry.delete(0, tk.END)
            self.delete_entry.insert(0, params.get("delete_str", ""))
            self.delete_use_regex_var.set(params.get("use_regex", False))
            self.delete_position_var.set(params.get("position", "all"))
            self.delete_chars_entry.delete(0, tk.END)
            self.delete_chars_entry.insert(0, str(params.get("chars", "")))
        elif template["rule_type"] == "sequence":
            self.sequence_start_entry.delete(0, tk.END)
            self.sequence_start_entry.insert(0, str(params.get("start", 1)))
            self.sequence_digits_entry.delete(0, tk.END)
            self.sequence_digits_entry.insert(0, str(params.get("digits", 3)))
            self.sequence_pos_var.set(params.get("insert_pos", "start"))
            self.sequence_custom_pos_entry.delete(0, tk.END)
            self.sequence_custom_pos_entry.insert(0, str(params.get("custom_pos", 0)))
        elif template["rule_type"] == "case_change":
            self.case_var.set(params.get("case_type", "lower"))
        
    def show_regex_help(self):
        """显示正则表达式帮助信息"""
        help_text = r"""正则表达式常用语法说明：

1. 基本匹配：
   - 普通字符：直接匹配该字符
   - . ：匹配任意单个字符（除换行符）
   - \d：匹配任意数字
   - \w：匹配任意字母、数字、下划线
   - \s：匹配任意空白字符

2. 重复匹配：
   - * ：匹配前面的字符0次或多次
   - + ：匹配前面的字符1次或多次
   - ? ：匹配前面的字符0次或1次
   - {n}：匹配前面的字符n次
   - {n,}：匹配前面的字符至少n次
   - {n,m}：匹配前面的字符n到m次

3. 位置匹配：
   - ^ ：匹配字符串开头
   - $ ：匹配字符串结尾
   - \b：匹配单词边界

4. 分组与捕获：
   - (abc)：捕获组，匹配abc并保存匹配结果
   - (?:abc)：非捕获组，匹配abc但不保存匹配结果
   - \1, \2：反向引用，引用前面的捕获组

5. 字符类：
   - [abc]：匹配a、b或c中的任意一个
   - [^abc]：匹配除a、b、c外的任意字符
   - [a-z]：匹配小写字母
   - [A-Z]：匹配大写字母
   - [0-9]：匹配数字

6. 特殊字符：
   - \：转义字符，匹配特殊字符本身
   - | ：或运算符，匹配|前后的任意一个表达式

示例：
- 查找所有.jpg文件：\.jpg$ 或 .*\.jpg$
- 匹配数字开头的文件名：^\d+.*
- 提取文件名中的数字：(\d+)
- 替换日期格式：(\d{4})-(\d{2})-(\d{2}) → \2/\3/\1

注意：
- 在替换字符串中使用\1、\2等来引用捕获组
- 正则表达式区分大小写
- 特殊字符需要使用\转义
"""
        help_window = tk.Toplevel(self.root)
        help_window.title("正则表达式帮助")
        help_window.geometry("600x500")
        
        text_widget = tk.Text(help_window, wrap=tk.WORD, padx=10, pady=10, font=('Consolas', 10))
        text_widget.insert(tk.END, help_text)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(text_widget, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # 添加关闭按钮
        close_btn = ttk.Button(help_window, text="关闭", command=help_window.destroy)
        close_btn.pack(pady=10)
        
    def _on_b1_motion(self, event):
        """鼠标左键拖动事件处理"""
        pass

if __name__ == "__main__":
    root = tk.Tk()
    app = BatchRenameApp(root)
    root.mainloop()