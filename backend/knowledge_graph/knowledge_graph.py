import json
import os
from typing import Dict, List, Set, Optional
from dataclasses import dataclass, field


@dataclass
class KnowledgePoint:
    id: str
    name: str
    level: int
    description: str
    prerequisites: List[str] = field(default_factory=list)
    next_points: List[str] = field(default_factory=list)
    difficulty: int = 1
    tags: List[str] = field(default_factory=list)


@dataclass
class CommonError:
    id: str
    name: str
    description: str
    related_kp: List[str] = field(default_factory=list)
    symptoms: List[str] = field(default_factory=list)


class KnowledgeGraph:
    def __init__(self, knowledge_file: str = None):
        if knowledge_file is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            knowledge_file = os.path.join(current_dir, "math_knowledge.json")
        
        self.knowledge_points: Dict[str, KnowledgePoint] = {}
        self.common_errors: Dict[str, CommonError] = {}
        self._load_knowledge(knowledge_file)
    
    def _load_knowledge(self, file_path: str):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for kp_id, kp_data in data.get("knowledge_points", {}).items():
            self.knowledge_points[kp_id] = KnowledgePoint(
                id=kp_data["id"],
                name=kp_data["name"],
                level=kp_data["level"],
                description=kp_data["description"],
                prerequisites=kp_data.get("prerequisites", []),
                next_points=kp_data.get("next_points", []),
                difficulty=kp_data.get("difficulty", 1),
                tags=kp_data.get("tags", [])
            )
        
        for err_id, err_data in data.get("common_errors", {}).items():
            self.common_errors[err_id] = CommonError(
                id=err_data["id"],
                name=err_data["name"],
                description=err_data["description"],
                related_kp=err_data.get("related_kp", []),
                symptoms=err_data.get("symptoms", [])
            )
    
    def get_knowledge_point(self, kp_id: str) -> Optional[KnowledgePoint]:
        return self.knowledge_points.get(kp_id)
    
    def get_prerequisites_chain(self, kp_id: str, depth: int = 0, max_depth: int = 10) -> List[KnowledgePoint]:
        """获取知识点的所有前置知识点链（递归）"""
        if depth >= max_depth:
            return []
        
        kp = self.knowledge_points.get(kp_id)
        if not kp:
            return []
        
        chain = []
        for prereq_id in kp.prerequisites:
            prereq = self.knowledge_points.get(prereq_id)
            if prereq:
                chain.append(prereq)
                chain.extend(self.get_prerequisites_chain(prereq_id, depth + 1, max_depth))
        
        return chain
    
    def get_learning_path(self, kp_id: str) -> List[KnowledgePoint]:
        """获取学习路径：从基础到目标知识点"""
        prerequisites = self.get_prerequisites_chain(kp_id)
        prerequisites.reverse()
        
        target = self.knowledge_points.get(kp_id)
        if target:
            prerequisites.append(target)
        
        return prerequisites
    
    def find_weakest_prerequisite(self, kp_id: str, weak_kp_ids: List[str]) -> Optional[KnowledgePoint]:
        """找到最基础的前置薄弱知识点"""
        chain = self.get_prerequisites_chain(kp_id)
        
        for kp in reversed(chain):
            if kp.id in weak_kp_ids:
                return kp
        
        return None
    
    def get_related_errors(self, kp_id: str) -> List[CommonError]:
        """获取与知识点相关的常见错误"""
        related = []
        for error in self.common_errors.values():
            if kp_id in error.related_kp:
                related.append(error)
        return related
    
    def get_all_knowledge_points(self) -> List[KnowledgePoint]:
        return list(self.knowledge_points.values())
    
    def search_by_name(self, keyword: str) -> List[KnowledgePoint]:
        """根据名称搜索知识点"""
        results = []
        for kp in self.knowledge_points.values():
            if keyword.lower() in kp.name.lower():
                results.append(kp)
        return results


if __name__ == "__main__":
    kg = KnowledgeGraph()
    
    print("=== 知识图谱测试 ===")
    print(f"知识点数量: {len(kg.knowledge_points)}")
    print(f"常见错误数量: {len(kg.common_errors)}")
    
    print("\n=== 一元二次方程的学习路径 ===")
    path = kg.get_learning_path("KP007")
    for i, kp in enumerate(path, 1):
        print(f"{i}. {kp.name} (难度: {kp.difficulty})")
    
    print("\n=== 与因式分解相关的常见错误 ===")
    errors = kg.get_related_errors("KP004")
    for error in errors:
        print(f"- {error.name}: {error.description}")
