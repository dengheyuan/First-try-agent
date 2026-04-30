"""
Edu AI Tutor - FastAPI 接口
提供智能学习辅导系统的 RESTful API
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime
import uvicorn
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from knowledge_graph.knowledge_graph import KnowledgeGraph
from agents.diagnosis_agent import DiagnosisAgent, DiagnosisResult, ErrorType
from agents.planning_agent import PlanningAgent, LearningPlan
from agents.tutor_agent import TutorAgent

app = FastAPI(
    title="Edu AI Tutor API",
    description="智能个性化学习辅导系统 API",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化组件
knowledge_graph = KnowledgeGraph()
diagnosis_agent = DiagnosisAgent(knowledge_graph=knowledge_graph)
planning_agent = PlanningAgent(knowledge_graph=knowledge_graph)
tutor_agent = TutorAgent(knowledge_graph=knowledge_graph)


# ============ 数据模型 ============

class DiagnosisRequest(BaseModel):
    student_id: str
    question_content: str
    student_answer: str
    correct_answer: str
    question_id: Optional[str] = None
    related_kp: Optional[str] = None


class DiagnosisResponse(BaseModel):
    question_id: str
    is_correct: bool
    error_type: Optional[str]
    weak_knowledge_points: List[str]
    root_cause: str
    confidence: float
    reasoning_chain: List[str]


class PlanRequest(BaseModel):
    student_id: str
    weak_knowledge_points: List[str]
    available_time_per_day: int = 60
    plan_duration_days: int = 7


class TaskResponse(BaseModel):
    task_id: str
    title: str
    description: str
    task_type: str
    knowledge_point_id: str
    knowledge_point_name: str
    estimated_minutes: int
    difficulty: str
    resources: List[str]
    completed: bool


class PlanResponse(BaseModel):
    plan_id: str
    student_id: str
    title: str
    description: str
    created_at: datetime
    total_tasks: int
    estimated_total_minutes: int
    tasks: List[TaskResponse]
    target_knowledge_points: List[str]


class TutorStartRequest(BaseModel):
    student_id: str
    knowledge_point_id: str
    initial_question: str


class TutorStartResponse(BaseModel):
    session_id: str
    student_id: str
    knowledge_point_id: str
    knowledge_point_name: str
    start_time: datetime


class TutorChatRequest(BaseModel):
    session_id: str
    message: str


class TutorChatResponse(BaseModel):
    session_id: str
    response: str
    dialogue_type: str
    is_resolved: bool


class KnowledgePointResponse(BaseModel):
    id: str
    name: str
    level: int
    description: str
    prerequisites: List[str]
    next_points: List[str]
    difficulty: int
    tags: List[str]


# ============ API 路由 ============

@app.get("/")
def root():
    return {
        "message": "Edu AI Tutor API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# ---- 知识图谱相关接口 ----

@app.get("/api/knowledge-points", response_model=List[KnowledgePointResponse])
def get_all_knowledge_points():
    """获取所有知识点"""
    kps = knowledge_graph.get_all_knowledge_points()
    return [
        KnowledgePointResponse(
            id=kp.id,
            name=kp.name,
            level=kp.level,
            description=kp.description,
            prerequisites=kp.prerequisites,
            next_points=kp.next_points,
            difficulty=kp.difficulty,
            tags=kp.tags
        )
        for kp in kps
    ]


@app.get("/api/knowledge-points/{kp_id}", response_model=KnowledgePointResponse)
def get_knowledge_point(kp_id: str):
    """获取特定知识点详情"""
    kp = knowledge_graph.get_knowledge_point(kp_id)
    if not kp:
        raise HTTPException(status_code=404, detail="知识点不存在")
    return KnowledgePointResponse(
        id=kp.id,
        name=kp.name,
        level=kp.level,
        description=kp.description,
        prerequisites=kp.prerequisites,
        next_points=kp.next_points,
        difficulty=kp.difficulty,
        tags=kp.tags
    )


@app.get("/api/knowledge-points/{kp_id}/learning-path")
def get_learning_path(kp_id: str):
    """获取知识点的学习路径"""
    path = knowledge_graph.get_learning_path(kp_id)
    return {
        "target_kp_id": kp_id,
        "path_length": len(path),
        "path": [
            {
                "id": kp.id,
                "name": kp.name,
                "level": kp.level,
                "difficulty": kp.difficulty
            }
            for kp in path
        ]
    }


# ---- 诊断Agent接口 ----

@app.post("/api/diagnosis", response_model=DiagnosisResponse)
def diagnose(request: DiagnosisRequest):
    """诊断学生错题"""
    result = diagnosis_agent.diagnose(
        question_content=request.question_content,
        student_answer=request.student_answer,
        correct_answer=request.correct_answer,
        question_id=request.question_id,
        related_kp=request.related_kp
    )
    
    return DiagnosisResponse(
        question_id=result.question_id,
        is_correct=result.is_correct,
        error_type=result.error_type.value if result.error_type else None,
        weak_knowledge_points=result.weak_knowledge_points,
        root_cause=result.root_cause,
        confidence=result.confidence,
        reasoning_chain=result.reasoning_chain
    )


@app.get("/api/diagnosis/report/{student_id}")
def get_diagnosis_report(student_id: str):
    """获取学生的诊断报告"""
    report = diagnosis_agent.get_diagnosis_report(student_id)
    return report


# ---- 规划Agent接口 ----

@app.post("/api/plans", response_model=PlanResponse)
def create_learning_plan(request: PlanRequest):
    """创建学习计划"""
    plan = planning_agent.create_learning_plan(
        student_id=request.student_id,
        weak_knowledge_points=request.weak_knowledge_points,
        available_time_per_day=request.available_time_per_day,
        plan_duration_days=request.plan_duration_days
    )
    
    return _convert_plan_to_response(plan)


@app.get("/api/plans/{plan_id}")
def get_plan(plan_id: str):
    """获取学习计划详情"""
    for plan in planning_agent.plan_history:
        if plan.plan_id == plan_id:
            return _convert_plan_to_response(plan)
    raise HTTPException(status_code=404, detail="计划不存在")


@app.get("/api/plans/{plan_id}/progress")
def get_plan_progress(plan_id: str):
    """获取计划进度"""
    for plan in planning_agent.plan_history:
        if plan.plan_id == plan_id:
            return planning_agent.get_plan_progress(plan)
    raise HTTPException(status_code=404, detail="计划不存在")


@app.post("/api/plans/{plan_id}/tasks/{task_id}/complete")
def complete_task(plan_id: str, task_id: str, performance_score: float = 0.8):
    """标记任务完成并调整计划"""
    try:
        updated_plan = planning_agent.adjust_plan(plan_id, task_id, performance_score)
        return _convert_plan_to_response(updated_plan)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/plans/{plan_id}/daily-schedule")
def get_daily_schedule(plan_id: str, day: int = 1):
    """获取某天的学习任务"""
    for plan in planning_agent.plan_history:
        if plan.plan_id == plan_id:
            tasks = planning_agent.get_daily_schedule(plan, day)
            return {
                "plan_id": plan_id,
                "day": day,
                "tasks": [
                    TaskResponse(
                        task_id=task.task_id,
                        title=task.title,
                        description=task.description,
                        task_type=task.task_type.value,
                        knowledge_point_id=task.knowledge_point_id,
                        knowledge_point_name=task.knowledge_point_name,
                        estimated_minutes=task.estimated_minutes,
                        difficulty=task.difficulty.name,
                        resources=task.resources,
                        completed=task.completed
                    )
                    for task in tasks
                ]
            }
    raise HTTPException(status_code=404, detail="计划不存在")


def _convert_plan_to_response(plan: LearningPlan) -> PlanResponse:
    """转换计划对象为响应模型"""
    return PlanResponse(
        plan_id=plan.plan_id,
        student_id=plan.student_id,
        title=plan.title,
        description=plan.description,
        created_at=plan.created_at,
        total_tasks=plan.total_tasks,
        estimated_total_minutes=plan.estimated_total_minutes,
        tasks=[
            TaskResponse(
                task_id=task.task_id,
                title=task.title,
                description=task.description,
                task_type=task.task_type.value,
                knowledge_point_id=task.knowledge_point_id,
                knowledge_point_name=task.knowledge_point_name,
                estimated_minutes=task.estimated_minutes,
                difficulty=task.difficulty.name,
                resources=task.resources,
                completed=task.completed
            )
            for task in plan.tasks
        ],
        target_knowledge_points=plan.target_knowledge_points
    )


# ---- 答疑Agent接口 ----

@app.post("/api/tutor/start", response_model=TutorStartResponse)
def start_tutoring_session(request: TutorStartRequest):
    """开始辅导会话"""
    session = tutor_agent.start_session(
        student_id=request.student_id,
        knowledge_point_id=request.knowledge_point_id,
        initial_question=request.initial_question
    )
    
    kp_name = knowledge_graph.get_knowledge_point(request.knowledge_point_id)
    kp_name = kp_name.name if kp_name else request.knowledge_point_id
    
    return TutorStartResponse(
        session_id=session.session_id,
        student_id=session.student_id,
        knowledge_point_id=session.knowledge_point_id,
        knowledge_point_name=kp_name,
        start_time=session.start_time
    )


@app.post("/api/tutor/chat", response_model=TutorChatResponse)
def tutor_chat(request: TutorChatRequest):
    """辅导对话"""
    response = tutor_agent.respond(
        session_id=request.session_id,
        student_message=request.message
    )
    
    session = tutor_agent.sessions.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 获取最后一条Agent回复的类型
    last_turn = None
    for turn in reversed(session.dialogue_history):
        if turn.role == "tutor":
            last_turn = turn
            break
    
    return TutorChatResponse(
        session_id=request.session_id,
        response=response,
        dialogue_type=last_turn.dialogue_type.value if last_turn and last_turn.dialogue_type else "unknown",
        is_resolved=session.is_resolved
    )


@app.get("/api/tutor/sessions/{session_id}/summary")
def get_tutor_session_summary(session_id: str):
    """获取辅导会话总结"""
    summary = tutor_agent.get_session_summary(session_id)
    if "error" in summary:
        raise HTTPException(status_code=404, detail=summary["error"])
    return summary


@app.get("/api/tutor/sessions")
def get_all_tutor_sessions(student_id: Optional[str] = None):
    """获取所有辅导会话"""
    sessions = tutor_agent.get_all_sessions(student_id)
    return {"sessions": sessions}


# ---- 综合接口 ----

@app.post("/api/complete-workflow")
def complete_workflow(
    student_id: str,
    question_content: str,
    student_answer: str,
    correct_answer: str
):
    """
    完整工作流程：诊断 -> 生成学习计划 -> 开始辅导
    """
    # 1. 诊断
    diagnosis = diagnosis_agent.diagnose(
        question_content=question_content,
        student_answer=student_answer,
        correct_answer=correct_answer
    )
    
    plan = None
    session = None
    
    # 2. 如果有薄弱点，生成学习计划
    if not diagnosis.is_correct and diagnosis.weak_knowledge_points:
        plan = planning_agent.create_learning_plan(
            student_id=student_id,
            weak_knowledge_points=diagnosis.weak_knowledge_points,
            available_time_per_day=60,
            plan_duration_days=7
        )
        
        # 3. 开始辅导会话
        if diagnosis.weak_knowledge_points:
            session = tutor_agent.start_session(
                student_id=student_id,
                knowledge_point_id=diagnosis.weak_knowledge_points[0],
                initial_question=f"我在做这道题时遇到了困难：{question_content}"
            )
    
    return {
        "diagnosis": {
            "is_correct": diagnosis.is_correct,
            "error_type": diagnosis.error_type.value if diagnosis.error_type else None,
            "weak_knowledge_points": diagnosis.weak_knowledge_points,
            "root_cause": diagnosis.root_cause,
            "reasoning_chain": diagnosis.reasoning_chain
        },
        "plan": _convert_plan_to_response(plan) if plan else None,
        "tutor_session": {
            "session_id": session.session_id,
            "knowledge_point_id": session.knowledge_point_id
        } if session else None
    }


# ============ 启动服务 ============

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
