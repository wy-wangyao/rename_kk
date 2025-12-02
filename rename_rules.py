import os
import re

class RenameRule:
    def __init__(self):
        self.rule_type = "find_replace"  # 规则类型
        self.params = {}  # 规则参数
        self.filename_only = True  # 仅处理文件名
        self.extension_only = False  # 仅处理扩展名
        self.sequence_counter = 0  # 序号计数器
        
    def apply(self, file_path):
        """应用重命名规则到文件路径
        
        Args:
            file_path: 原始文件路径
            
        Returns:
            str: 应用规则后的新文件路径
        """
        directory = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        name, ext = os.path.splitext(filename)
        
        new_name = name
        new_ext = ext[1:]  # 去掉点号
        
        # 根据处理选项选择要修改的部分
        if self.filename_only:
            # 处理文件名
            new_name = self._apply_rule_to_part(name)
        if self.extension_only:
            # 处理扩展名
            new_ext = self._apply_rule_to_part(ext[1:])
        
        # 重新组合文件名
        new_filename = f"{new_name}.{new_ext}"
        
        return os.path.join(directory, new_filename)
        
    def _apply_rule_to_part(self, name_part):
        """将重命名规则应用到文件名的一部分
        
        Args:
            name_part: 文件名的一部分（文件名或扩展名）
            
        Returns:
            str: 应用规则后的新部分
        """
        result = name_part
        
        if self.rule_type == "find_replace":
            result = self._find_replace(result, **self.params)
        elif self.rule_type == "prefix_suffix":
            result = self._add_prefix_suffix(result, **self.params)
        elif self.rule_type == "insert_content":
            result = self._insert_content(result, **self.params)
        elif self.rule_type == "delete_content":
            result = self._delete_content(result, **self.params)
        elif self.rule_type == "sequence":
            self.sequence_counter += 1
            result = self._add_sequence(result, counter=self.sequence_counter, **self.params)
        elif self.rule_type == "case_change":
            result = self._change_case(result, **self.params)
        elif self.rule_type == "add_content":
            # 处理增加内容规则，根据action参数决定具体操作
            action = self.params.get("action", "prefix_suffix")
            if action == "prefix_suffix":
                # 只传递需要的参数
                result = self._add_prefix_suffix(result, 
                                             prefix=self.params.get("prefix", ""),
                                             suffix=self.params.get("suffix", ""))
            elif action == "insert_content":
                # 只传递需要的参数
                result = self._insert_content(result, 
                                            insert_str=self.params.get("insert_str", ""),
                                            position=self.params.get("position", 0))
        
        return result
        
    def _insert_content(self, text, insert_str, position=0):
        """在指定位置插入内容
        
        Args:
            text: 要处理的文本
            insert_str: 要插入的内容
            position: 插入位置，0表示开头，-1表示结尾
            
        Returns:
            str: 处理后的文本
        """
        if not insert_str:
            return text
            
        # 处理负位置
        if position < 0:
            position = max(0, len(text) + position + 1)
        else:
            position = min(len(text), position)
            
        return text[:position] + insert_str + text[position:]
        
    def _find_replace(self, text, find_str, replace_str, use_regex=False):
        """查找替换规则
        
        Args:
            text: 要处理的文本
            find_str: 要查找的字符串
            replace_str: 替换为的字符串
            use_regex: 是否使用正则表达式
            
        Returns:
            str: 处理后的文本
        """
        if not find_str:
            return text
        
        if use_regex:
            try:
                return re.sub(find_str, replace_str, text)
            except re.error:
                # 正则表达式错误，回退到普通字符串替换
                return text.replace(find_str, replace_str)
        else:
            return text.replace(find_str, replace_str)
        
    def _add_prefix_suffix(self, text, prefix="", suffix=""):
        """前缀后缀规则
        
        Args:
            text: 要处理的文本
            prefix: 要添加的前缀
            suffix: 要添加的后缀
            
        Returns:
            str: 处理后的文本
        """
        return f"{prefix}{text}{suffix}"
        
    def _delete_content(self, text, delete_str="", use_regex=False, position="all", chars=""):
        """删除内容规则
        
        Args:
            text: 要处理的文本
            delete_str: 要删除的字符串
            use_regex: 是否使用正则表达式
            position: 删除位置，可选值：all, start, end
            chars: 要删除的字符数（仅当 position 为 start 或 end 时有效）
            
        Returns:
            str: 处理后的文本
        """
        if position == "前N个字符":
            try:
                n = int(chars)
                return text[n:]
            except ValueError:
                return text
        elif position == "后N个字符":
            try:
                n = int(chars)
                return text[:-n] if n <= len(text) else ""
            except ValueError:
                return text
        else:  # all
            if not delete_str:
                return text
            
            if use_regex:
                try:
                    return re.sub(delete_str, "", text)
                except re.error:
                    # 正则表达式错误，回退到普通字符串替换
                    return text.replace(delete_str, "")
            else:
                return text.replace(delete_str, "")
        
    def _add_sequence(self, text, counter=1, start=1, digits=3, insert_pos="start", custom_pos=0):
        """序号重命名规则
        
        Args:
            text: 要处理的文本
            counter: 当前序号
            start: 起始数字
            digits: 序号位数
            insert_pos: 插入位置，可选值：start, end, custom
            custom_pos: 自定义插入位置（仅当 insert_pos 为 custom 时有效）
            
        Returns:
            str: 处理后的文本
        """
        # 生成序号字符串
        sequence_str = f"{counter:0{digits}d}"
        
        if insert_pos == "开头":
            return f"{sequence_str}{text}"
        elif insert_pos == "结尾":
            return f"{text}{sequence_str}"
        elif insert_pos == "自定义位置":
            try:
                pos = int(custom_pos)
                if pos < 0:
                    pos = max(0, len(text) + pos)
                elif pos > len(text):
                    pos = len(text)
                return f"{text[:pos]}{sequence_str}{text[pos:]}"
            except ValueError:
                return f"{text}{sequence_str}"
        else:
            return f"{sequence_str}{text}"
        
    def _change_case(self, text, case_type="lower"):
        """大小写转换规则
        
        Args:
            text: 要处理的文本
            case_type: 转换类型，可选值：lower, upper, capitalize, title
            
        Returns:
            str: 处理后的文本
        """
        if case_type == "lower":
            return text.lower()
        elif case_type == "upper":
            return text.upper()
        elif case_type == "capitalize":
            return text.capitalize()
        elif case_type == "title":
            return text.title()
        else:
            return text