import json
import re
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class DialogueType(Enum):
    QUESTION = "提问"
    HINT = "提示"
    EXPLANATION = "讲解"
    CONFIRMATION = "确认理解"
    ENCOURAGEMENT = "鼓励"


@dataclass
class DialogueTurn:
    turn_id: int
    timestamp: datetime
    role: str  # "student" 或 "tutor"
    content: str
    dialogue_type: Optional[DialogueType] = None
    related_kp: Optional[str] = None


@dataclass
class TutoringSession:
    session_id: str
    student_id: str
    knowledge_point_id: str
    start_time: datetime
    dialogue_history: List[DialogueTurn] = field(default_factory=list)
    is_resolved: bool = False


class TutorAgent:
    """
    答疑Agent：智能辅导对话
    核心能力：苏格拉底式提问、引导思考、不直接给答案
    """
    
    def __init__(self, knowledge_graph=None, llm_client=None):
        self.knowledge_graph = knowledge_graph
        self.llm_client = llm_client
        self.sessions: Dict[str, TutoringSession] = {}
        
        # 苏格拉底式提问模板
        self.socratic_prompts = [
            "你能告诉我你是怎么思考这个问题的吗？",
            "你觉得这个问题的关键是什么？",
            "如果换个角度思考，会是什么样子？",
            "你能举一个类似的例子吗？",
            "这个步骤的依据是什么？",
            "你觉得下一步应该怎么做？",
            "如果答案是X，那意味着什么？",
        ]
        
        # 引导提示模板
        self.hint_templates = {
            "concept": [
                "让我们回顾一下{concept}的定义...",
                "你还记得{concept}的基本性质吗？",
                "{concept}和{related_concept}有什么联系？",
            ],
            "procedure": [
                "解决这类问题通常有几个步骤...",
                "你可以试着先{step}，看看会发生什么？",
                "如果先{action}，结果会怎样？",
            ],
            "example": [
                "让我们看一个简单的例子...",
                "假设我们有一个类似的题目...",
                "你能从特例中发现规律吗？",
            ]
        }
    
    def start_session(self, 
                     student_id: str, 
                     knowledge_point_id: str,
                     initial_question: str) -> TutoringSession:
        """
        开始一个新的辅导会话
        
        Args:
            student_id: 学生ID
            knowledge_point_id: 知识点ID
            initial_question: 学生的初始问题
        
        Returns:
            TutoringSession: 辅导会话
        """
        session_id = f"SESSION_{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        session = TutoringSession(
            session_id=session_id,
            student_id=student_id,
            knowledge_point_id=knowledge_point_id,
            start_time=datetime.now()
        )
        
        # 记录学生的问题
        turn = DialogueTurn(
            turn_id=1,
            timestamp=datetime.now(),
            role="student",
            content=initial_question,
            related_kp=knowledge_point_id
        )
        session.dialogue_history.append(turn)
        
        self.sessions[session_id] = session
        return session
    
    def respond(self, 
               session_id: str, 
               student_message: str,
               force_explanation: bool = False) -> str:
        """
        回应学生的问题
        
        Args:
            session_id: 会话ID
            student_message: 学生消息
            force_explanation: 是否强制直接讲解（学生多次尝试失败后）
        
        Returns:
            str: Agent的回应
        """
        session = self.sessions.get(session_id)
        if not session:
            return "会话不存在，请先开始新会话。"
        
        # 记录学生消息
        turn_id = len(session.dialogue_history) + 1
        student_turn = DialogueTurn(
            turn_id=turn_id,
            timestamp=datetime.now(),
            role="student",
            content=student_message,
            related_kp=session.knowledge_point_id
        )
        session.dialogue_history.append(student_turn)
        
        # 分析学生当前状态
        attempt_count = self._count_attempts(session)
        understanding_level = self._assess_understanding(session)
        
        # 生成回应
        if force_explanation or attempt_count >= 3:
            # 学生多次尝试失败，直接讲解
            response = self._provide_explanation(session, student_message)
            dialogue_type = DialogueType.EXPLANATION
        elif understanding_level == "confused":
            # 学生困惑，给出提示
            response = self._provide_hint(session, student_message)
            dialogue_type = DialogueType.HINT
        elif understanding_level == "partial":
            # 部分理解，继续引导
            response = self._socratic_question(session, student_message)
            dialogue_type = DialogueType.QUESTION
        else:
            # 确认理解
            response = self._confirm_understanding(session)
            dialogue_type = DialogueType.CONFIRMATION
            session.is_resolved = True
        
        # 记录Agent回应
        agent_turn = DialogueTurn(
            turn_id=turn_id + 1,
            timestamp=datetime.now(),
            role="tutor",
            content=response,
            dialogue_type=dialogue_type,
            related_kp=session.knowledge_point_id
        )
        session.dialogue_history.append(agent_turn)
        
        return response
    
    def _count_attempts(self, session: TutoringSession) -> int:
        """统计学生尝试次数"""
        return sum(1 for turn in session.dialogue_history if turn.role == "student")
    
    def _assess_understanding(self, session: TutoringSession) -> str:
        """
        评估学生理解程度
        返回: "confused" | "partial" | "good"
        """
        recent_turns = session.dialogue_history[-4:]  # 最近几轮
        student_messages = [t.content for t in recent_turns if t.role == "student"]
        
        if not student_messages:
            return "confused"
        
        last_message = student_messages[-1].lower()
        
        # 困惑信号
        confused_signals = ["不懂", "不会", "不明白", "不知道", "难", "困惑", "?", "？"]
        if any(signal in last_message for signal in confused_signals):
            return "confused"
        
        # 正确信号
        correct_signals = ["懂了", "明白", "会了", "对的", "正确", "是的"]
        if any(signal in last_message for signal in correct_signals):
            return "good"
        
        # 部分理解信号
        partial_signals = ["是不是", "可能", "大概", "应该是"]
        if any(signal in last_message for signal in partial_signals):
            return "partial"
        
        return "partial"
    
    def _socratic_question(self, 
                          session: TutoringSession, 
                          student_message: str) -> str:
        """使用苏格拉底式提问引导学生"""
        import random
        
        # 根据知识点获取相关问题
        kp_id = session.knowledge_point_id
        if self.knowledge_graph:
            kp = self.knowledge_graph.get_knowledge_point(kp_id)
            if kp:
                # 根据知识点生成特定问题
                if "方程" in kp.name:
                    questions = [
                        f"解{kp.name}的一般步骤是什么？",
                        "你能说出求根公式吗？",
                        "判别式在这个问题中起什么作用？",
                    ]
                elif "因式" in kp.name:
                    questions = [
                        "你能找出公因式吗？",
                        "有哪些常用的因式分解公式？",
                        "这个式子符合哪个公式的形式？",
                    ]
                elif "函数" in kp.name:
                    questions = [
                        "函数的图像有什么特点？",
                        "定义域和值域分别是什么？",
                        "这个函数的顶点在哪里？",
                    ]
                else:
                    questions = self.socratic_prompts
                
                return random.choice(questions)
        
        return random.choice(self.socratic_prompts)
    
    def _provide_hint(self, 
                     session: TutoringSession, 
                     student_message: str) -> str:
        """提供提示"""
        kp_id = session.knowledge_point_id
        
        if self.knowledge_graph:
            kp = self.knowledge_graph.get_knowledge_point(kp_id)
            if kp:
                # 根据知识点提供具体提示
                if "方程" in kp.name:
                    return f"提示：解{kp.name}时，首先要把方程化为标准形式 ax² + bx + c = 0，然后可以考虑使用求根公式或因式分解法。"
                elif "因式" in kp.name:
                    return "提示：因式分解时，先看看有没有公因式可以提取，然后再考虑使用公式法。"
                elif "函数" in kp.name:
                    return "提示：研究二次函数时，可以从开口方向、对称轴、顶点坐标这几个方面入手。"
        
        return "提示：试着把问题分解成几个小步骤，一步一步来解决。"
    
    def _provide_explanation(self, 
                            session: TutoringSession, 
                            student_message: str) -> str:
        """直接讲解（学生多次尝试失败后）"""
        kp_id = session.knowledge_point_id
        
        explanations = {
            "KP007": """
好的，让我详细讲解一元二次方程的解法：

一元二次方程的标准形式是：ax² + bx + c = 0 (a≠0)

解法一：求根公式
x = (-b ± √(b²-4ac)) / 2a

解法二：因式分解法
如果能将左边分解为两个一次因式的乘积，就可以求解。

解法三：配方法
通过配方将方程转化为 (x+m)² = n 的形式。

解题步骤：
1. 化为标准形式
2. 选择合适的方法
3. 求解并检验

现在你可以试着用这些方法解决刚才的题目。
            """,
            "KP004": """
因式分解的方法：

1. 提取公因式法
   找出各项的公因式，提取出来。
   例如：2x² + 4x = 2x(x + 2)

2. 公式法
   - 平方差公式：a² - b² = (a+b)(a-b)
   - 完全平方公式：a² ± 2ab + b² = (a±b)²

3. 十字相乘法（适用于二次三项式）

步骤：先看能否提取公因式，再看能否用公式。
            """,
            "KP011": """
二次函数 y = ax² + bx + c 的性质：

1. 开口方向
   a > 0 时开口向上，a < 0 时开口向下

2. 对称轴
   x = -b / 2a

3. 顶点坐标
   (-b/2a, (4ac-b²)/4a)

4. 与x轴交点
   由判别式 Δ = b²-4ac 决定

记住这些性质，解题时就能快速定位关键信息。
            """
        }
        
        if kp_id in explanations:
            return explanations[kp_id].strip()
        
        return """
让我详细讲解一下这个知识点：

1. 首先理解基本概念和定义
2. 掌握基本性质和公式
3. 学习典型例题的解法
4. 多做练习巩固

如果还有疑问，可以继续问我。
        """.strip()
    
    def _confirm_understanding(self, session: TutoringSession) -> str:
        """确认学生理解"""
        confirmations = [
            "很好！看来你已经理解了。要不要再做一道类似的题目巩固一下？",
            "不错！理解得很到位。记住这个思路，以后遇到类似问题就能解决了。",
            "非常好！你已经掌握了这个知识点。继续保持！",
        ]
        import random
        return random.choice(confirmations)
    
    def get_session_summary(self, session_id: str) -> Dict:
        """获取会话总结"""
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "会话不存在"}
        
        dialogue_count = len([t for t in session.dialogue_history if t.role == "student"])
        duration = datetime.now() - session.start_time
        
        # 统计对话类型分布
        type_distribution = {}
        for turn in session.dialogue_history:
            if turn.dialogue_type:
                t = turn.dialogue_type.value
                type_distribution[t] = type_distribution.get(t, 0) + 1
        
        return {
            "session_id": session.session_id,
            "student_id": session.student_id,
            "knowledge_point_id": session.knowledge_point_id,
            "knowledge_point_name": self.knowledge_graph.get_knowledge_point(session.knowledge_point_id).name if self.knowledge_graph else session.knowledge_point_id,
            "start_time": session.start_time.isoformat(),
            "duration_minutes": duration.total_seconds() / 60,
            "dialogue_turns": dialogue_count,
            "is_resolved": session.is_resolved,
            "dialogue_type_distribution": type_distribution,
            "dialogue_history": [
                {
                    "role": turn.role,
                    "content": turn.content,
                    "type": turn.dialogue_type.value if turn.dialogue_type else None
                }
                for turn in session.dialogue_history
            ]
        }
    
    def get_all_sessions(self, student_id: str = None) -> List[Dict]:
        """获取所有会话"""
        sessions = []
        for session in self.sessions.values():
            if student_id is None or session.student_id == student_id:
                sessions.append({
                    "session_id": session.session_id,
                    "student_id": session.student_id,
                    "knowledge_point": session.knowledge_point_id,
                    "start_time": session.start_time.isoformat(),
                    "is_resolved": session.is_resolved,
                    "turns": len(session.dialogue_history) // 2
                })
        return sessions


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from knowledge_graph.knowledge_graph import KnowledgeGraph
    
    print("=== 答疑Agent测试 ===\n")
    
    # 初始化
    kg = KnowledgeGraph()
    agent = TutorAgent(knowledge_graph=kg)
    
    # 开始会话
    print("开始辅导会话...")
    session = agent.start_session(
        student_id="student_001",
        knowledge_point_id="KP007",  # 一元二次方程
        initial_question="老师，这道一元二次方程的题目我不会做"
    )
    print(f"会话ID: {session.session_id}")
    print(f"学生问题: {session.dialogue_history[0].content}")
    
    # 模拟对话
    print("\n=== 模拟对话 ===\n")
    
    # 第一轮：学生提问，Agent引导
    response1 = agent.respond(session.session_id, "老师，这道一元二次方程的题目我不会做")
    print(f"Agent: {response1}\n")
    
    # 第二轮：学生表示困惑
    response2 = agent.respond(session.session_id, "我不知道怎么开始")
    print(f"学生: 我不知道怎么开始")
    print(f"Agent: {response2}\n")
    
    # 第三轮：学生还是不懂
    response3 = agent.respond(session.session_id, "还是不太明白")
    print(f"学生: 还是不太明白")
    print(f"Agent: {response3}\n")
    
    # 第四轮：学生表示懂了
    response4 = agent.respond(session.session_id, "哦，我懂了！")
    print(f"学生: 哦，我懂了！")
    print(f"Agent: {response4}\n")
    
    # 获取会话总结
    print("=== 会话总结 ===")
    summary = agent.get_session_summary(session.session_id)
    print(f"知识点: {summary['knowledge_point_name']}")
    print(f"对话轮数: {summary['dialogue_turns']}")
    print(f"是否解决: {summary['is_resolved']}")
    print(f"对话类型分布: {summary['dialogue_type_distribution']}")
