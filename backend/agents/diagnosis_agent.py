import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class ErrorType(Enum):
    CONCEPTUAL = "概念理解错误"
    PROCEDURAL = "程序性错误"
    CARELESS = "粗心错误"
    PREREQUISITE = "前置知识缺失"


@dataclass
class DiagnosisResult:
    question_id: str
    question_content: str
    student_answer: str
    correct_answer: str
    is_correct: bool
    error_type: Optional[ErrorType] = None
    weak_knowledge_points: List[str] = field(default_factory=list)
    root_cause: str = ""
    confidence: float = 0.0
    reasoning_chain: List[str] = field(default_factory=list)


class DiagnosisAgent:
    """
    诊断Agent：分析学生错题，定位知识薄弱点
    核心能力：长链推理，追溯错误根源
    """
    
    def __init__(self, knowledge_graph=None, llm_client=None):
        self.knowledge_graph = knowledge_graph
        self.llm_client = llm_client
        self.diagnosis_history: List[DiagnosisResult] = []
    
    def diagnose(self, 
                 question_content: str, 
                 student_answer: str, 
                 correct_answer: str,
                 question_id: str = None,
                 related_kp: str = None) -> DiagnosisResult:
        """
        诊断学生错题
        
        Args:
            question_content: 题目内容
            student_answer: 学生答案
            correct_answer: 正确答案
            question_id: 题目ID（可选）
            related_kp: 相关知识点ID（可选）
        
        Returns:
            DiagnosisResult: 诊断结果
        """
        is_correct = self._check_answer(student_answer, correct_answer)
        
        if is_correct:
            result = DiagnosisResult(
                question_id=question_id or "Q001",
                question_content=question_content,
                student_answer=student_answer,
                correct_answer=correct_answer,
                is_correct=True,
                confidence=1.0,
                reasoning_chain=["答案正确，无需诊断"]
            )
        else:
            result = self._deep_diagnose(
                question_content, 
                student_answer, 
                correct_answer,
                question_id,
                related_kp
            )
        
        self.diagnosis_history.append(result)
        return result
    
    def _check_answer(self, student_answer: str, correct_answer: str) -> bool:
        """检查答案是否正确（简化版）"""
        return student_answer.strip().replace(" ", "") == correct_answer.strip().replace(" ", "")
    
    def _deep_diagnose(self, 
                       question_content: str, 
                       student_answer: str, 
                       correct_answer: str,
                       question_id: str,
                       related_kp: str) -> DiagnosisResult:
        """
        深度诊断：长链推理分析错误根源
        """
        reasoning_chain = []
        weak_kp_list = []
        
        # 步骤1：分析错误类型
        error_type = self._analyze_error_type(
            question_content, student_answer, correct_answer
        )
        reasoning_chain.append(f"步骤1：识别错误类型为 {error_type.value}")
        
        # 步骤2：定位相关知识点
        if related_kp and self.knowledge_graph:
            kp = self.knowledge_graph.get_knowledge_point(related_kp)
            if kp:
                reasoning_chain.append(f"步骤2：题目涉及知识点 [{kp.name}]")
                weak_kp_list.append(related_kp)
        else:
            # 从题目内容推断知识点
            inferred_kp = self._infer_knowledge_point(question_content)
            reasoning_chain.append(f"步骤2：从题目推断涉及知识点 {inferred_kp}")
            weak_kp_list.extend(inferred_kp)
        
        # 步骤3：追溯前置知识（长链推理核心）
        if self.knowledge_graph and weak_kp_list:
            root_cause_kp = self._trace_root_cause(weak_kp_list[0])
            if root_cause_kp:
                reasoning_chain.append(f"步骤3：追溯前置知识链")
                reasoning_chain.append(f"  → 最基础薄弱点：[{root_cause_kp.name}]")
                weak_kp_list.insert(0, root_cause_kp.id)
        
        # 步骤4：分析具体错误原因
        root_cause = self._analyze_root_cause(
            error_type, question_content, student_answer, weak_kp_list
        )
        reasoning_chain.append(f"步骤4：根因分析 - {root_cause}")
        
        return DiagnosisResult(
            question_id=question_id or "Q001",
            question_content=question_content,
            student_answer=student_answer,
            correct_answer=correct_answer,
            is_correct=False,
            error_type=error_type,
            weak_knowledge_points=weak_kp_list,
            root_cause=root_cause,
            confidence=0.85,
            reasoning_chain=reasoning_chain
        )
    
    def _analyze_error_type(self, 
                           question_content: str, 
                           student_answer: str, 
                           correct_answer: str) -> ErrorType:
        """分析错误类型"""
        # 简化版规则判断
        if not student_answer or student_answer.strip() == "":
            return ErrorType.CARELESS
        
        # 检查是否是计算错误（答案接近但不等）
        try:
            student_num = float(student_answer)
            correct_num = float(correct_answer)
            if abs(student_num - correct_num) < abs(correct_num) * 0.1:
                return ErrorType.CARELESS
        except:
            pass
        
        # 检查是否涉及复杂概念
        if any(keyword in question_content for keyword in ["函数", "方程", "因式分解", "根式"]):
            return ErrorType.CONCEPTUAL
        
        return ErrorType.PROCEDURAL
    
    def _infer_knowledge_point(self, question_content: str) -> List[str]:
        """从题目内容推断知识点"""
        keywords_map = {
            "一元二次方程": ["KP007"],
            "因式分解": ["KP004"],
            "二次函数": ["KP011"],
            "二次根式": ["KP008"],
            "分式": ["KP005"],
            "整式": ["KP002"],
            "方程": ["KP003", "KP006"],
            "不等式": ["KP010"],
        }
        
        result = []
        for keyword, kp_ids in keywords_map.items():
            if keyword in question_content:
                result.extend(kp_ids)
        
        return result if result else ["KP001"]
    
    def _trace_root_cause(self, kp_id: str) -> Optional[Any]:
        """追溯错误根源（找到最基础的前置薄弱点）"""
        if not self.knowledge_graph:
            return None
        
        # 获取前置知识链
        prereq_chain = self.knowledge_graph.get_prerequisites_chain(kp_id)
        
        if not prereq_chain:
            return self.knowledge_graph.get_knowledge_point(kp_id)
        
        # 返回最基础的前置知识点（链的第一个）
        return prereq_chain[-1] if prereq_chain else None
    
    def _analyze_root_cause(self, 
                           error_type: ErrorType, 
                           question_content: str,
                           student_answer: str,
                           weak_kp_list: List[str]) -> str:
        """分析具体错误原因"""
        causes = {
            ErrorType.CONCEPTUAL: "对核心概念理解不透彻，建议重新学习基础定义和性质",
            ErrorType.PROCEDURAL: "解题步骤或方法掌握不熟练，需要加强练习",
            ErrorType.CARELESS: "计算或审题不够仔细，建议养成检查习惯",
            ErrorType.PREREQUISITE: "前置知识存在缺口，需要先巩固基础内容"
        }
        
        base_cause = causes.get(error_type, "未知错误类型")
        
        if weak_kp_list and self.knowledge_graph:
            kp_names = []
            for kp_id in weak_kp_list[:2]:  # 取前两个
                kp = self.knowledge_graph.get_knowledge_point(kp_id)
                if kp:
                    kp_names.append(kp.name)
            if kp_names:
                return f"{base_cause}。主要涉及知识点：{', '.join(kp_names)}"
        
        return base_cause
    
    def get_diagnosis_report(self, student_id: str = None) -> Dict:
        """生成诊断报告"""
        if not self.diagnosis_history:
            return {"message": "暂无诊断记录"}
        
        total = len(self.diagnosis_history)
        correct = sum(1 for d in self.diagnosis_history if d.is_correct)
        incorrect = total - correct
        
        # 统计薄弱知识点
        weak_kp_count = {}
        for diag in self.diagnosis_history:
            if not diag.is_correct:
                for kp_id in diag.weak_knowledge_points:
                    weak_kp_count[kp_id] = weak_kp_count.get(kp_id, 0) + 1
        
        # 排序找出最薄弱的知识点
        sorted_weak_kp = sorted(weak_kp_count.items(), key=lambda x: x[1], reverse=True)
        
        report = {
            "student_id": student_id or "anonymous",
            "total_questions": total,
            "correct_count": correct,
            "incorrect_count": incorrect,
            "accuracy_rate": round(correct / total * 100, 2) if total > 0 else 0,
            "weak_knowledge_points": [
                {
                    "kp_id": kp_id,
                    "name": self.knowledge_graph.get_knowledge_point(kp_id).name if self.knowledge_graph else kp_id,
                    "error_count": count
                }
                for kp_id, count in sorted_weak_kp[:5]
            ],
            "error_type_distribution": self._get_error_type_distribution()
        }
        
        return report
    
    def _get_error_type_distribution(self) -> Dict[str, int]:
        """统计错误类型分布"""
        distribution = {}
        for diag in self.diagnosis_history:
            if not diag.is_correct and diag.error_type:
                et = diag.error_type.value
                distribution[et] = distribution.get(et, 0) + 1
        return distribution


# 模拟 LLM 客户端（实际使用时替换为真实的API调用）
class MockLLMClient:
    """模拟大语言模型客户端"""
    
    def analyze(self, prompt: str) -> str:
        """模拟分析调用"""
        return "模拟分析结果"


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from knowledge_graph.knowledge_graph import KnowledgeGraph
    
    print("=== 诊断Agent测试 ===\n")
    
    # 初始化
    kg = KnowledgeGraph()
    agent = DiagnosisAgent(knowledge_graph=kg)
    
    # 测试案例1：一元二次方程错误
    print("测试案例1：一元二次方程求解错误")
    result1 = agent.diagnose(
        question_content="解方程：x² - 5x + 6 = 0",
        student_answer="x = 2",
        correct_answer="x = 2 或 x = 3",
        question_id="Q001",
        related_kp="KP007"
    )
    
    print(f"题目：{result1.question_content}")
    print(f"学生答案：{result1.student_answer}")
    print(f"是否正确：{result1.is_correct}")
    print(f"错误类型：{result1.error_type.value if result1.error_type else '无'}")
    print(f"薄弱知识点：{result1.weak_knowledge_points}")
    print(f"根因：{result1.root_cause}")
    print("\n推理链：")
    for step in result1.reasoning_chain:
        print(f"  {step}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试案例2：因式分解错误
    print("测试案例2：因式分解错误")
    result2 = agent.diagnose(
        question_content="因式分解：x² - 4",
        student_answer="(x-2)²",
        correct_answer="(x+2)(x-2)",
        question_id="Q002",
        related_kp="KP004"
    )
    
    print(f"题目：{result2.question_content}")
    print(f"学生答案：{result2.student_answer}")
    print(f"是否正确：{result2.is_correct}")
    print(f"错误类型：{result2.error_type.value if result2.error_type else '无'}")
    print(f"薄弱知识点：{result2.weak_knowledge_points}")
    print(f"根因：{result2.root_cause}")
    
    print("\n" + "="*50 + "\n")
    
    # 生成诊断报告
    print("=== 诊断报告 ===")
    report = agent.get_diagnosis_report("student_001")
    print(json.dumps(report, ensure_ascii=False, indent=2))
