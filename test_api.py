"""
测试脚本 - 验证 Edu AI Tutor 核心功能
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from knowledge_graph.knowledge_graph import KnowledgeGraph
from agents.diagnosis_agent import DiagnosisAgent
from agents.planning_agent import PlanningAgent
from agents.tutor_agent import TutorAgent


def test_knowledge_graph():
    """测试知识图谱"""
    print("=" * 50)
    print("测试知识图谱")
    print("=" * 50)
    
    kg = KnowledgeGraph()
    print(f"知识点数量: {len(kg.knowledge_points)}")
    print(f"常见错误数量: {len(kg.common_errors)}")
    
    # 测试学习路径
    path = kg.get_learning_path("KP007")
    print(f"\n一元二次方程的学习路径:")
    for i, kp in enumerate(path, 1):
        print(f"  {i}. {kp.name} (难度: {kp.difficulty})")
    
    print("\n知识图谱测试通过!")
    return kg


def test_diagnosis_agent(kg):
    """测试诊断Agent"""
    print("\n" + "=" * 50)
    print("测试诊断Agent")
    print("=" * 50)
    
    agent = DiagnosisAgent(knowledge_graph=kg)
    
    # 测试案例
    result = agent.diagnose(
        question_content="解方程：x² - 5x + 6 = 0",
        student_answer="x = 2",
        correct_answer="x = 2 或 x = 3",
        question_id="Q001",
        related_kp="KP007"
    )
    
    print(f"\n题目: 解方程 x² - 5x + 6 = 0")
    print(f"学生答案: x = 2")
    print(f"是否正确: {result.is_correct}")
    print(f"错误类型: {result.error_type.value if result.error_type else '无'}")
    print(f"薄弱知识点: {result.weak_knowledge_points}")
    print(f"根因: {result.root_cause}")
    print(f"\n推理链:")
    for step in result.reasoning_chain:
        print(f"  - {step}")
    
    print("\n诊断Agent测试通过!")
    return agent


def test_planning_agent(kg):
    """测试规划Agent"""
    print("\n" + "=" * 50)
    print("测试规划Agent")
    print("=" * 50)
    
    agent = PlanningAgent(knowledge_graph=kg)
    
    plan = agent.create_learning_plan(
        student_id="student_001",
        weak_knowledge_points=["KP007"],
        available_time_per_day=60,
        plan_duration_days=7
    )
    
    print(f"\n计划ID: {plan.plan_id}")
    print(f"总任务数: {plan.total_tasks}")
    print(f"预计总时长: {plan.estimated_total_minutes} 分钟")
    
    print(f"\n前5个任务:")
    for i, task in enumerate(plan.tasks[:5], 1):
        print(f"  {i}. {task.title} ({task.task_type.value}, {task.estimated_minutes}分钟)")
    
    print("\n规划Agent测试通过!")
    return agent, plan


def test_tutor_agent(kg):
    """测试答疑Agent"""
    print("\n" + "=" * 50)
    print("测试答疑Agent")
    print("=" * 50)
    
    agent = TutorAgent(knowledge_graph=kg)
    
    # 开始会话
    session = agent.start_session(
        student_id="student_001",
        knowledge_point_id="KP007",
        initial_question="老师，这道一元二次方程的题目我不会做"
    )
    
    print(f"\n会话ID: {session.session_id}")
    print(f"知识点: {kg.get_knowledge_point('KP007').name}")
    
    # 模拟对话
    responses = []
    
    # 第一轮
    r1 = agent.respond(session.session_id, "老师，这道一元二次方程的题目我不会做")
    responses.append(("学生: 老师，这道一元二次方程的题目我不会做", f"Agent: {r1[:50]}..."))
    
    # 第二轮
    r2 = agent.respond(session.session_id, "我不知道怎么开始")
    responses.append(("学生: 我不知道怎么开始", f"Agent: {r2[:50]}..."))
    
    # 第三轮
    r3 = agent.respond(session.session_id, "还是不太明白")
    responses.append(("学生: 还是不太明白", f"Agent: {r3[:50]}..."))
    
    # 第四轮
    r4 = agent.respond(session.session_id, "哦，我懂了")
    responses.append(("学生: 哦，我懂了", f"Agent: {r4[:50]}..."))
    
    print("\n对话记录:")
    for s, a in responses:
        print(f"  {s}")
        print(f"  {a}")
        print()
    
    # 获取会话总结
    summary = agent.get_session_summary(session.session_id)
    print(f"会话解决状态: {summary['is_resolved']}")
    print(f"对话轮数: {summary['dialogue_turns']}")
    
    print("\n答疑Agent测试通过!")
    return agent


def main():
    print("\n" + "=" * 50)
    print("Edu AI Tutor - 功能测试")
    print("=" * 50 + "\n")
    
    try:
        # 测试知识图谱
        kg = test_knowledge_graph()
        
        # 测试诊断Agent
        diagnosis = test_diagnosis_agent(kg)
        
        # 测试规划Agent
        planning, plan = test_planning_agent(kg)
        
        # 测试答疑Agent
        tutor = test_tutor_agent(kg)
        
        print("\n" + "=" * 50)
        print("所有测试通过!")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
