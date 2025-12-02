import os
import stat
from rename_rules import RenameRule

class FileManager:
    def __init__(self):
        self.files = []
        
    def add_files(self, file_paths):
        """添加文件到列表"""
        for file_path in file_paths:
            if file_path not in self.files:
                self.files.append(file_path)
                
    def add_folder(self, folder_path, recursive=False):
        """添加文件夹中的文件到列表
        
        Args:
            folder_path: 文件夹路径
            recursive: 是否递归处理子文件夹
        """
        if recursive:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    if file_path not in self.files:
                        self.files.append(file_path)
        else:
            for file in os.listdir(folder_path):
                file_path = os.path.join(folder_path, file)
                if os.path.isfile(file_path) and file_path not in self.files:
                    self.files.append(file_path)
        
    def remove_file(self, index):
        """从列表中移除文件"""
        if 0 <= index < len(self.files):
            del self.files[index]
        
    def clear_files(self):
        """清空文件列表"""
        self.files = []
        
    def sort_files(self, sort_by="name", reverse=False):
        """按指定方式排序文件
        
        Args:
            sort_by: 排序方式，可选值：name, mtime, ctime, size
            reverse: 是否倒序
        """
        def get_sort_key(file_path):
            if sort_by == "name":
                return os.path.basename(file_path)
            elif sort_by == "mtime":
                return os.path.getmtime(file_path)
            elif sort_by == "ctime":
                return os.path.getctime(file_path)
            elif sort_by == "size":
                return os.path.getsize(file_path)
            else:
                return file_path
        
        self.files.sort(key=get_sort_key, reverse=reverse)
        
    def rename_files(self, rename_rule):
        """执行重命名操作
        
        Args:
            rename_rule: RenameRule 对象，包含重命名规则
            
        Returns:
            tuple: (old_names, new_names)，分别是重命名前后的文件路径列表
        """
        old_names = []
        new_names = []
        
        for file_path in self.files:
            # 应用重命名规则
            new_file_path = rename_rule.apply(file_path)
            
            if new_file_path != file_path:
                # 检查文件是否存在，避免覆盖
                if os.path.exists(new_file_path):
                    # 生成不冲突的文件名
                    new_file_path = self._get_unique_filename(new_file_path)
                
                try:
                    # 执行重命名
                    os.rename(file_path, new_file_path)
                    old_names.append(file_path)
                    new_names.append(new_file_path)
                except Exception as e:
                    print(f"重命名文件 {file_path} 失败: {e}")
        
        return old_names, new_names
        
    def _get_unique_filename(self, file_path):
        """生成不冲突的文件名
        
        Args:
            file_path: 原始文件路径
            
        Returns:
            str: 不冲突的文件名
        """
        directory = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        name, ext = os.path.splitext(filename)
        
        counter = 1
        while True:
            new_filename = f"{name}_{counter}{ext}"
            new_file_path = os.path.join(directory, new_filename)
            if not os.path.exists(new_file_path):
                return new_file_path
            counter += 1
        
    def refresh_files(self):
        """刷新文件列表，更新文件路径"""
        # 对于已重命名的文件，需要更新路径
        new_files = []
        for file_path in self.files:
            directory = os.path.dirname(file_path)
            filename = os.path.basename(file_path)
            # 检查文件是否存在
            if os.path.exists(file_path):
                new_files.append(file_path)
            else:
                # 文件已被重命名，需要重新获取文件列表
                # 简化处理：重新扫描目录获取所有文件
                # 注意：这个方法只适用于所有文件都在同一目录的情况
                if directory not in [os.path.dirname(f) for f in new_files]:
                    # 扫描目录获取所有文件
                    for f in os.listdir(directory):
                        full_path = os.path.join(directory, f)
                        if os.path.isfile(full_path):
                            new_files.append(full_path)
                    # 避免重复扫描
                    break
        
        # 如果没有扫描到新文件，保留旧文件列表
        if not new_files:
            new_files = self.files
        
        self.files = new_files
        
    def get_file_info(self, file_path):
        """获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 文件信息，包含名称、大小、修改时间等
        """
        try:
            stat_info = os.stat(file_path)
            return {
                "name": os.path.basename(file_path),
                "size": stat_info.st_size,
                "mtime": stat_info.st_mtime,
                "ctime": stat_info.st_ctime,
                "inode": stat_info.st_ino
            }
        except Exception as e:
            print(f"获取文件信息失败 {file_path}: {e}")
            return None