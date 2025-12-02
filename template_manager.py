import os
import json

class TemplateManager:
    def __init__(self, templates_dir=None):
        """初始化模板管理器
        
        Args:
            templates_dir: 模板文件保存目录，默认为当前目录下的 templates 文件夹
        """
        self.templates_dir = templates_dir or os.path.join(os.getcwd(), "templates")
        # 确保模板目录存在
        if not os.path.exists(self.templates_dir):
            os.makedirs(self.templates_dir)
        
    def save_template(self, template_name, template_data):
        """保存重命名规则模板
        
        Args:
            template_name: 模板文件名
            template_data: 模板数据，包含规则类型和参数
        """
        try:
            with open(template_name, "w", encoding="utf-8") as f:
                json.dump(template_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存模板失败 {template_name}: {e}")
            return False
        
    def load_template(self, template_name):
        """加载重命名规则模板
        
        Args:
            template_name: 模板文件名
            
        Returns:
            dict: 模板数据，包含规则类型和参数；如果加载失败返回 None
        """
        try:
            with open(template_name, "r", encoding="utf-8") as f:
                template_data = json.load(f)
            return template_data
        except Exception as e:
            print(f"加载模板失败 {template_name}: {e}")
            return None
        
    def get_templates(self):
        """获取所有可用的模板文件列表
        
        Returns:
            list: 模板文件名列表
        """
        try:
            templates = []
            for file in os.listdir(self.templates_dir):
                if file.endswith(".json"):
                    templates.append(file)
            return templates
        except Exception as e:
            print(f"获取模板列表失败: {e}")
            return []
        
    def delete_template(self, template_name):
        """删除模板文件
        
        Args:
            template_name: 模板文件名
            
        Returns:
            bool: 删除是否成功
        """
        template_path = os.path.join(self.templates_dir, template_name)
        if os.path.exists(template_path):
            try:
                os.remove(template_path)
                return True
            except Exception as e:
                print(f"删除模板失败 {template_name}: {e}")
                return False
        return False
        
    def save_template_to_dir(self, template_name, template_data):
        """保存模板到模板目录
        
        Args:
            template_name: 模板名称（不带扩展名）
            template_data: 模板数据
            
        Returns:
            bool: 保存是否成功
        """
        template_path = os.path.join(self.templates_dir, f"{template_name}.json")
        return self.save_template(template_path, template_data)
        
    def load_template_from_dir(self, template_name):
        """从模板目录加载模板
        
        Args:
            template_name: 模板名称（带或不带扩展名）
            
        Returns:
            dict: 模板数据；如果加载失败返回 None
        """
        if not template_name.endswith(".json"):
            template_name += ".json"
        
        template_path = os.path.join(self.templates_dir, template_name)
        return self.load_template(template_path)