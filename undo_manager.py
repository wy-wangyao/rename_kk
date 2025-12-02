import os

class UndoManager:
    def __init__(self):
        """初始化撤销管理器"""
        self.undo_stack = []
        
    def record_rename(self, old_names, new_names):
        """记录重命名操作
        
        Args:
            old_names: 重命名前的文件路径列表
            new_names: 重命名后的文件路径列表
        """
        if old_names and new_names and len(old_names) == len(new_names):
            # 记录操作，格式为：(old_names, new_names)
            self.undo_stack.append((old_names, new_names))
            
    def undo(self):
        """撤销上一次重命名操作
        
        Returns:
            bool: 撤销是否成功
        """
        if not self.undo_stack:
            return False
        
        # 获取最后一次操作
        old_names, new_names = self.undo_stack.pop()
        
        # 执行撤销（将文件重命名回原来的名称）
        success = True
        for old_name, new_name in zip(old_names, new_names):
            try:
                if os.path.exists(new_name):
                    os.rename(new_name, old_name)
                else:
                    success = False
            except Exception as e:
                print(f"撤销重命名失败 {new_name} → {old_name}: {e}")
                success = False
        
        return success
        
    def clear_undo_stack(self):
        """清空撤销栈"""
        self.undo_stack = []
        
    def get_undo_count(self):
        """获取可撤销操作的数量
        
        Returns:
            int: 可撤销操作的数量
        """
        return len(self.undo_stack)