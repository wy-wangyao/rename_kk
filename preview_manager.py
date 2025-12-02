class PreviewManager:
    def __init__(self, file_manager, rename_rule):
        """初始化预览管理器
        
        Args:
            file_manager: FileManager 对象，管理文件列表
            rename_rule: RenameRule 对象，包含重命名规则
        """
        self.file_manager = file_manager
        self.rename_rule = rename_rule
        
    def generate_preview(self):
        """生成重命名预览列表
        
        Returns:
            list: 包含元组的列表，每个元组是 (原文件路径, 新文件路径)
        """
        preview = []
        
        for file_path in self.file_manager.files:
            # 应用重命名规则获取新文件名
            new_file_path = self.rename_rule.apply(file_path)
            preview.append((file_path, new_file_path))
        
        return preview
        
    def get_conflicts(self, preview):
        """检查预览结果中的文件冲突
        
        Args:
            preview: 预览列表，包含 (原文件路径, 新文件路径) 元组
            
        Returns:
            list: 冲突的文件路径列表
        """
        new_file_paths = [new_path for _, new_path in preview]
        conflicts = []
        
        # 检查重复的新文件名
        seen = set()
        for new_path in new_file_paths:
            if new_path in seen:
                conflicts.append(new_path)
            seen.add(new_path)
        
        return conflicts
        
    def get_preview_summary(self, preview):
        """获取预览结果摘要
        
        Args:
            preview: 预览列表，包含 (原文件路径, 新文件路径) 元组
            
        Returns:
            dict: 预览摘要，包含文件总数、需要重命名的文件数、冲突数
        """
        total_files = len(preview)
        renamed_files = sum(1 for old, new in preview if old != new)
        conflicts = len(self.get_conflicts(preview))
        
        return {
            "total_files": total_files,
            "renamed_files": renamed_files,
            "conflicts": conflicts
        }