# 系统架构文档

## 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        API 层 (FastAPI)                      │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │  诊断接口     │ │  规划接口     │ │  答疑接口     │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Agent 协作层                            │
│  ┌─────────────────┐ ┌─────────────────┐ ┌────────────────┐ │
│  │   诊断Agent      │ │   规划Agent      │ │   答疑Agent     │ │
│  │  • 错题分析      │ │  • 路径规划      │ │  • 智能对话      │ │
│  │  • 根因追溯      │ │  • 任务生成      │ │  • 苏格拉底提问  │ │
│  │  • 薄弱点定位    │ │  • 动态调整      │ │  • 引导思考      │ │
│  └─────────────────┘ └─────────────────┘ └────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      知识图谱层                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              KnowledgeGraph                            │ │
│  │  • 知识点定义 (KP001-KP013)                            │ │
│  │  • 前置依赖关系 (prerequisites)                        │ │
│  │  • 常见错误类型 (common_errors)                        │ │
│  │  • 学习路径生成 (get_learning_path)                    │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Agent 协作流程

```
学生提交错题
    │
    ▼
┌──────────────┐
│  诊断Agent    │
│  • 分析错误   │
│  • 追溯根因   │
│  • 定位薄弱点 │
└──────┬───────┘
       │ weak_knowledge_points
       ▼
┌──────────────┐
│  规划Agent    │
│  • 构建路径   │
│  • 生成任务   │
│  • 制定计划   │
└──────┬───────┘
       │ learning_plan
       ▼
┌──────────────┐
│  答疑Agent    │
│  • 智能辅导   │
│  • 答疑解惑   │
│  • 引导思考   │
└──────────────┘
```

## 核心算法详解

### 1. 长链推理诊断算法

```python
def diagnose(question, answer, correct_answer):
    # 步骤1：判断答案正确性
    is_correct = check_answer(answer, correct_answer)
    
    if is_correct:
        return success_result
    
    # 步骤2：分析错误类型
    error_type = analyze_error_type(question, answer)
    
    # 步骤3：定位相关知识点
    related_kp = infer_knowledge_point(question)
    
    # 步骤4：长链追溯（核心）
    # 递归查找前置知识链，直到找到最基础的薄弱点
    root_cause_kp = trace_prerequisites(related_kp)
    
    return DiagnosisResult(
        error_type=error_type,
        weak_points=[root_cause_kp, related_kp],
        root_cause=analyze_root_cause(error_type, root_cause_kp)
    )
```

**示例**：
```
一元二次方程求解错误 (KP007)
    ↓ 追溯前置知识
因式分解不熟练 (KP004)
    ↓ 继续追溯
提取公因式概念模糊 (KP002)
    ↓ 最基础薄弱点
整式运算基础不牢 (KP002)
```

### 2. 自适应学习路径规划

```python
def create_learning_plan(weak_points):
    # 步骤1：构建完整知识路径
    full_path = []
    for kp in weak_points:
        # 获取从基础到目标的学习路径
        path = knowledge_graph.get_learning_path(kp)
        full_path.extend(path)
    
    # 步骤2：去重并排序
    full_path = deduplicate_and_sort(full_path)
    
    # 步骤3：生成学习任务
    tasks = []
    for kp in full_path:
        # 每个知识点：学习 + 练习
        tasks.append(create_learn_task(kp))
        tasks.append(create_practice_task(kp))
        
        # 每3个知识点添加复习任务
        if should_add_review(tasks):
            tasks.append(create_review_task(last_3_kps))
    
    # 步骤4：添加最终测试
    tasks.append(create_test_task())
    
    return LearningPlan(tasks=tasks)
```

### 3. 苏格拉底式辅导策略

```python
def respond(session, student_message):
    # 评估学生理解程度
    understanding = assess_understanding(session)
    attempt_count = count_attempts(session)
    
    # 策略选择
    if attempt_count >= 3:
        # 多次失败，直接讲解
        return provide_explanation(session)
    
    elif understanding == "confused":
        # 学生困惑，给出提示
        return provide_hint(session)
    
    elif understanding == "partial":
        # 部分理解，继续引导
        return socratic_question(session)
    
    else:  # understanding == "good"
        # 确认理解，给予鼓励
        return confirm_understanding(session)
```

## 数据流

### 诊断流程数据流

```
Input: 错题数据
    │
    ├──→ 题目内容
    ├──→ 学生答案
    ├──→ 正确答案
    └──→ 相关知识点ID（可选）
    │
    ▼
Processing:
    ├──→ 答案比对
    ├──→ 错误类型分类
    ├──→ 知识点定位
    ├──→ 前置知识追溯（递归）
    └──→ 根因分析
    │
Output: 诊断报告
    ├──→ 是否正确
    ├──→ 错误类型
    ├──→ 薄弱知识点列表
    ├──→ 根因分析
    ├──→ 推理链
    └──→ 置信度
```

### 规划流程数据流

```
Input: 薄弱知识点列表
    │
    ▼
Processing:
    ├──→ 查询知识图谱
    ├──→ 构建学习路径
    ├──→ 生成学习任务
    ├──→ 分配学习时间
    └──→ 资源推荐
    │
Output: 学习计划
    ├──→ 计划ID
    ├──→ 任务列表
    ├──→ 时间规划
    ├──→ 资源列表
    └──→ 进度追踪
```

### 辅导流程数据流

```
Input: 学生问题
    │
    ▼
Processing:
    ├──→ 理解学生问题
    ├──→ 评估理解程度
    ├──→ 选择回应策略
    │       ├──→ 苏格拉底提问
    │       ├──→ 给出提示
    │       ├──→ 直接讲解
    │       └──→ 确认理解
    └──→ 生成回应
    │
Output: 辅导回应
    ├──→ 回应内容
    ├──→ 对话类型
    └──→ 是否解决
```

## 扩展性设计

### 1. 知识图谱扩展

```python
# 支持多学科
knowledge_graphs = {
    "math": MathKnowledgeGraph(),
    "physics": PhysicsKnowledgeGraph(),
    "chemistry": ChemistryKnowledgeGraph(),
}
```

### 2. LLM 接入扩展

```python
class LLMClient:
    """统一的LLM客户端接口"""
    
    def analyze(self, prompt: str) -> str:
        # 可接入不同LLM
        # - OpenAI GPT
        # - Claude
        # - 文心一言
        # - 通义千问
        pass
```

### 3. Agent 能力扩展

```python
# 可添加新的Agent
class ReviewAgent:
    """复习Agent - 智能安排复习计划"""
    pass

class AssessmentAgent:
    """测评Agent - 生成个性化测试"""
    pass
```

## 性能优化

### 1. 知识图谱缓存
- 启动时加载知识图谱到内存
- 避免频繁IO操作

### 2. 对话上下文管理
- 限制历史记录长度
- 关键信息摘要存储

### 3. 异步处理
- 诊断和规划可并行执行
- 使用异步IO提高吞吐量

## 部署架构

```
                    ┌─────────────┐
                    │   负载均衡   │
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  API 实例 1  │ │  API 实例 2  │ │  API 实例 N  │
    └─────────────┘ └─────────────┘ └─────────────┘
           │               │               │
           └───────────────┼───────────────┘
                           │
                    ┌──────┴──────┐
                    │   Redis     │
                    │  (缓存/会话) │
                    └─────────────┘
```
