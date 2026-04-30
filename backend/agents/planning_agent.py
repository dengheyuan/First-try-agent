import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum


class TaskType(Enum):
    LEARN = "学习"
    PRACTICE = "练习"
    REVIEW = "复习"
    TEST = "测试"


class DifficultyLevel(Enum):
    EASY = 1
    MEDIUM = 2
    HARD = 3


@dataclass
class LearningTask:
    task_id: str
    title: str
    description: str
    task_type: TaskType
    knowledge_point_id: str
    knowledge_point_name: str
    estimated_minutes: int
    difficulty: DifficultyLevel
    resources: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    completed: bool = False


@dataclass
class LearningPlan:
    plan_id: str
    student_id: str
    title: str
    description: str
    created_at: datetime
    total_tasks: int
    estimated_total_minutes: int
    tasks: List[LearningTask] = field(default_factory=list)
    target_knowledge_points: List[str] = field(default_factory=list)


class PlanningAgent:
    """
    规划Agent：基于诊断结果生成个性化学习路径
    核心能力：自适应学习路径规划、难度分级、资源推荐
    """
    
    def __init__(self, knowledge_graph=None, llm_client=None):
        self.knowledge_graph = knowledge_graph
        self.llm_client = llm_client
        self.plan_history: List[LearningPlan] = []
    
    def create_learning_plan(self,
                            student_id: str,
                            weak_knowledge_points: List[str],
                            available_time_per_day: int = 60,
                            plan_duration_days: int = 7) -> LearningPlan:
        """
        创建个性化学习计划
        
        Args:
            student_id: 学生ID
            weak_knowledge_points: 薄弱知识点ID列表
            available_time_per_day: 每日可用学习时间（分钟）
            plan_duration_days: 计划天数
        
        Returns:
            LearningPlan: 学习计划
        """
        # 构建完整学习路径
        full_path = self._build_learning_path(weak_knowledge_points)
        
        # 根据时间和天数生成任务
        tasks = self._generate_tasks(
            full_path, 
            available_time_per_day, 
            plan_duration_days
        )
        
        # 计算总时间
        total_minutes = sum(task.estimated_minutes for task in tasks)
        
        plan = LearningPlan(
            plan_id=f"PLAN_{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            student_id=student_id,
            title=f"个性化学习计划 - {datetime.now().strftime('%Y年%m月%d日')}",
            description=self._generate_plan_description(weak_knowledge_points, full_path),
            created_at=datetime.now(),
            total_tasks=len(tasks),
            estimated_total_minutes=total_minutes,
            tasks=tasks,
            target_knowledge_points=weak_knowledge_points
        )
        
        self.plan_history.append(plan)
        return plan
    
    def _build_learning_path(self, weak_knowledge_points: List[str]) -> List[Dict]:
        """构建完整学习路径（包含前置知识）"""
        path = []
        added_kp_ids = set()
        
        for kp_id in weak_knowledge_points:
            if self.knowledge_graph:
                # 获取学习路径（从基础到目标）
                kp_path = self.knowledge_graph.get_learning_path(kp_id)
                
                for kp in kp_path:
                    if kp.id not in added_kp_ids:
                        path.append({
                            "kp_id": kp.id,
                            "name": kp.name,
                            "level": kp.level,
                            "difficulty": kp.difficulty,
                            "description": kp.description
                        })
                        added_kp_ids.add(kp.id)
            else:
                path.append({
                    "kp_id": kp_id,
                    "name": kp_id,
                    "level": 1,
                    "difficulty": 2,
                    "description": ""
                })
        
        return path
    
    def _generate_tasks(self, 
                       learning_path: List[Dict], 
                       available_time_per_day: int,
                       plan_duration_days: int) -> List[LearningTask]:
        """生成学习任务"""
        tasks = []
        task_counter = 1
        
        for i, kp in enumerate(learning_path):
            # 根据知识点难度确定任务数量
            difficulty = kp.get("difficulty", 2)
            
            # 每个知识点：学习 + 练习 + 复习
            # 学习任务
            learn_task = LearningTask(
                task_id=f"T{task_counter:03d}",
                title=f"学习：{kp['name']}",
                description=f"学习知识点：{kp['description']}",
                task_type=TaskType.LEARN,
                knowledge_point_id=kp['kp_id'],
                knowledge_point_name=kp['name'],
                estimated_minutes=15 + difficulty * 5,
                difficulty=DifficultyLevel(difficulty) if difficulty <= 3 else DifficultyLevel.MEDIUM,
                resources=self._get_learning_resources(kp['kp_id'], kp['name'])
            )
            tasks.append(learn_task)
            task_counter += 1
            
            # 练习任务
            practice_task = LearningTask(
                task_id=f"T{task_counter:03d}",
                title=f"练习：{kp['name']}",
                description=f"完成5道{kp['name']}相关练习题",
                task_type=TaskType.PRACTICE,
                knowledge_point_id=kp['kp_id'],
                knowledge_point_name=kp['name'],
                estimated_minutes=10 + difficulty * 5,
                difficulty=DifficultyLevel(difficulty) if difficulty <= 3 else DifficultyLevel.MEDIUM,
                resources=[f"练习题集：{kp['name']}"]
            )
            tasks.append(practice_task)
            task_counter += 1
            
            # 每隔3个知识点添加一个复习任务
            if (i + 1) % 3 == 0:
                review_kps = learning_path[max(0, i-2):i+1]
                review_task = LearningTask(
                    task_id=f"T{task_counter:03d}",
                    title=f"复习：{', '.join(k['name'] for k in review_kps)}",
                    description="综合复习前3个知识点",
                    task_type=TaskType.REVIEW,
                    knowledge_point_id=review_kps[-1]['kp_id'],
                    knowledge_point_name="综合复习",
                    estimated_minutes=20,
                    difficulty=DifficultyLevel.MEDIUM
                )
                tasks.append(review_task)
                task_counter += 1
        
        # 添加最终测试任务
        if learning_path:
            final_task = LearningTask(
                task_id=f"T{task_counter:03d}",
                title="综合测试",
                description="测试所有薄弱知识点的掌握情况",
                task_type=TaskType.TEST,
                knowledge_point_id=learning_path[-1]['kp_id'],
                knowledge_point_name="综合测试",
                estimated_minutes=30,
                difficulty=DifficultyLevel.MEDIUM
            )
            tasks.append(final_task)
        
        return tasks
    
    def _get_learning_resources(self, kp_id: str, kp_name: str) -> List[str]:
        """获取学习资源"""
        resources = [
            f"教材章节：{kp_name}",
            f"视频讲解：{kp_name}基础概念",
            f"例题精讲：{kp_name}典型题目"
        ]
        return resources
    
    def _generate_plan_description(self, 
                                   weak_kp_ids: List[str], 
                                   learning_path: List[Dict]) -> str:
        """生成计划描述"""
        kp_names = [kp['name'] for kp in learning_path]
        
        description = f"""
        本学习计划针对以下薄弱知识点进行强化：
        {', '.join(kp_names)}
        
        学习路径按照从基础到进阶的顺序安排，
        每个知识点包含学习、练习、复习三个环节，
        帮助系统性地补齐知识短板。
        """
        return description.strip()
    
    def adjust_plan(self, 
                   plan_id: str, 
                   completed_task_id: str,
                   performance_score: float) -> LearningPlan:
        """
        根据学习表现动态调整计划
        
        Args:
            plan_id: 计划ID
            completed_task_id: 完成的任务ID
            performance_score: 表现分数（0-1）
        
        Returns:
            调整后的学习计划
        """
        # 查找原计划
        plan = None
        for p in self.plan_history:
            if p.plan_id == plan_id:
                plan = p
                break
        
        if not plan:
            raise ValueError(f"未找到计划 {plan_id}")
        
        # 标记任务完成
        for task in plan.tasks:
            if task.task_id == completed_task_id:
                task.completed = True
                break
        
        # 根据表现调整后续任务难度
        if performance_score < 0.6:
            # 表现不佳，增加基础练习
            self._add_reinforcement_tasks(plan, completed_task_id)
        elif performance_score > 0.9:
            # 表现优秀，可以跳过部分练习
            self._skip_easy_tasks(plan, completed_task_id)
        
        return plan
    
    def _add_reinforcement_tasks(self, plan: LearningPlan, after_task_id: str):
        """增加强化练习任务"""
        # 找到对应任务
        for i, task in enumerate(plan.tasks):
            if task.task_id == after_task_id:
                # 在该任务后插入强化练习
                reinforce_task = LearningTask(
                    task_id=f"{task.task_id}R",
                    title=f"强化练习：{task.knowledge_point_name}",
                    description=f"额外练习以巩固{task.knowledge_point_name}",
                    task_type=TaskType.PRACTICE,
                    knowledge_point_id=task.knowledge_point_id,
                    knowledge_point_name=task.knowledge_point_name,
                    estimated_minutes=15,
                    difficulty=DifficultyLevel.EASY
                )
                plan.tasks.insert(i + 1, reinforce_task)
                plan.total_tasks += 1
                plan.estimated_total_minutes += 15
                break
    
    def _skip_easy_tasks(self, plan: LearningPlan, after_task_id: str):
        """跳过部分简单任务"""
        # 实现跳过逻辑
        pass
    
    def get_daily_schedule(self, plan: LearningPlan, day: int) -> List[LearningTask]:
        """获取某天的学习任务"""
        # 简单按天分配任务
        tasks_per_day = plan.total_tasks // 7 + 1
        start_idx = (day - 1) * tasks_per_day
        end_idx = min(day * tasks_per_day, len(plan.tasks))
        
        return plan.tasks[start_idx:end_idx]
    
    def get_plan_progress(self, plan: LearningPlan) -> Dict:
        """获取计划进度"""
        completed = sum(1 for task in plan.tasks if task.completed)
        total = len(plan.tasks)
        
        # 按知识点统计
        kp_progress = {}
        for task in plan.tasks:
            kp_id = task.knowledge_point_id
            if kp_id not in kp_progress:
                kp_progress[kp_id] = {"total": 0, "completed": 0, "name": task.knowledge_point_name}
            kp_progress[kp_id]["total"] += 1
            if task.completed:
                kp_progress[kp_id]["completed"] += 1
        
        return {
            "plan_id": plan.plan_id,
            "total_tasks": total,
            "completed_tasks": completed,
            "progress_percentage": round(completed / total * 100, 2) if total > 0 else 0,
            "estimated_remaining_minutes": sum(
                task.estimated_minutes for task in plan.tasks if not task.completed
            ),
            "knowledge_point_progress": [
                {
                    "kp_id": kp_id,
                    "name": info["name"],
                    "completed": info["completed"],
                    "total": info["total"],
                    "percentage": round(info["completed"] / info["total"] * 100, 2)
                }
                for kp_id, info in kp_progress.items()
            ]
        }


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from knowledge_graph.knowledge_graph import KnowledgeGraph
    
    print("=== 规划Agent测试 ===\n")
    
    # 初始化
    kg = KnowledgeGraph()
    agent = PlanningAgent(knowledge_graph=kg)
    
    # 创建学习计划
    print("创建学习计划...")
    plan = agent.create_learning_plan(
        student_id="student_001",
        weak_knowledge_points=["KP007"],  # 一元二次方程
        available_time_per_day=60,
        plan_duration_days=7
    )
    
    print(f"\n计划ID: {plan.plan_id}")
    print(f"计划标题: {plan.title}")
    print(f"总任务数: {plan.total_tasks}")
    print(f"预计总时长: {plan.estimated_total_minutes} 分钟")
    print(f"\n计划描述:\n{plan.description}")
    
    print("\n=== 学习任务列表 ===")
    for i, task in enumerate(plan.tasks, 1):
        print(f"\n任务{i}: {task.title}")
        print(f"  类型: {task.task_type.value}")
        print(f"  描述: {task.description}")
        print(f"  预计时长: {task.estimated_minutes} 分钟")
        print(f"  难度: {task.difficulty.name}")
        if task.resources:
            print(f"  资源: {', '.join(task.resources)}")
    
    print("\n=== 第一天任务 ===")
    day1_tasks = agent.get_daily_schedule(plan, 1)
    for task in day1_tasks:
        print(f"- {task.title} ({task.estimated_minutes}分钟)")
    
    print("\n=== 学习进度 ===")
    # 模拟完成一些任务
    plan.tasks[0].completed = True
    plan.tasks[1].completed = True
    
    progress = agent.get_plan_progress(plan)
    print(f"总进度: {progress['progress_percentage']}%")
    print(f"已完成: {progress['completed_tasks']}/{progress['total_tasks']}")
    print(f"剩余时间: {progress['estimated_remaining_minutes']} 分钟")
