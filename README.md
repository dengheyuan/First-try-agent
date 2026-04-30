# Edu AI Tutor - 智能个性化学习辅导系统

基于多Agent协作的智能学习辅导系统，通过AI技术为每个学生提供个性化的学习诊断、路径规划和答疑辅导。

## 项目简介

本项目是一个基于大语言模型的智能教育辅助系统，采用多Agent协作架构：

- **诊断Agent**：通过长链推理分析学生错题，追溯知识薄弱点的根源
- **规划Agent**：基于诊断结果生成个性化学习路径和针对性练习
- **答疑Agent**：提供24小时在线辅导，采用苏格拉底式提问引导学生自主思考

## 核心特性

### 1. 智能诊断
- 自动分析学生错题类型（概念性、程序性、粗心、前置知识缺失）
- 长链推理追溯错误根源，定位最基础的前置薄弱知识点
- 生成详细的诊断报告和改进建议

### 2. 个性化学习规划
- 基于知识图谱构建完整学习路径（从基础到进阶）
- 自适应任务生成（学习→练习→复习→测试）
- 动态调整计划（根据学习表现增加或跳过任务）

### 3. 智能答疑辅导
- 苏格拉底式提问法，引导学生自主思考
- 多轮对话评估学生理解程度
- 智能判断何时直接讲解、何时继续引导

### 4. 知识图谱
- 结构化的数学知识点体系
- 知识点前置依赖关系
- 常见错误类型与知识点关联

## 技术架构

```
edu-ai-tutor/
├── backend/
│   ├── agents/              # AI Agent模块
│   │   ├── diagnosis_agent.py    # 诊断Agent
│   │   ├── planning_agent.py     # 规划Agent
│   │   └── tutor_agent.py        # 答疑Agent
│   ├── knowledge_graph/     # 知识图谱模块
│   │   ├── knowledge_graph.py    # 知识图谱核心
│   │   └── math_knowledge.json   # 数学知识点数据
│   └── api.py               # FastAPI接口
├── docs/                    # 文档
├── examples/                # 示例
├── screenshots/             # 截图
└── requirements.txt         # 依赖包
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动服务

```bash
cd backend
python api.py
```

服务将在 `http://localhost:8000` 启动，API文档访问 `http://localhost:8000/docs`

### 运行测试

```bash
# 测试知识图谱
python backend/knowledge_graph/knowledge_graph.py

# 测试诊断Agent
python backend/agents/diagnosis_agent.py

# 测试规划Agent
python backend/agents/planning_agent.py

# 测试答疑Agent
python backend/agents/tutor_agent.py
```

## API 接口

### 知识图谱接口

- `GET /api/knowledge-points` - 获取所有知识点
- `GET /api/knowledge-points/{kp_id}` - 获取特定知识点
- `GET /api/knowledge-points/{kp_id}/learning-path` - 获取学习路径

### 诊断接口

- `POST /api/diagnosis` - 诊断学生错题
- `GET /api/diagnosis/report/{student_id}` - 获取诊断报告

### 学习计划接口

- `POST /api/plans` - 创建学习计划
- `GET /api/plans/{plan_id}` - 获取计划详情
- `GET /api/plans/{plan_id}/progress` - 获取学习进度
- `POST /api/plans/{plan_id}/tasks/{task_id}/complete` - 完成任务

### 答疑接口

- `POST /api/tutor/start` - 开始辅导会话
- `POST /api/tutor/chat` - 辅导对话
- `GET /api/tutor/sessions/{session_id}/summary` - 获取会话总结

### 综合接口

- `POST /api/complete-workflow` - 完整工作流程（诊断→规划→辅导）

## 使用示例

### 1. 诊断错题

```python
import requests

response = requests.post("http://localhost:8000/api/diagnosis", json={
    "student_id": "student_001",
    "question_content": "解方程：x² - 5x + 6 = 0",
    "student_answer": "x = 2",
    "correct_answer": "x = 2 或 x = 3",
    "related_kp": "KP007"
})

result = response.json()
print(f"错误类型: {result['error_type']}")
print(f"薄弱知识点: {result['weak_knowledge_points']}")
print(f"根因分析: {result['root_cause']}")
```

### 2. 创建学习计划

```python
response = requests.post("http://localhost:8000/api/plans", json={
    "student_id": "student_001",
    "weak_knowledge_points": ["KP007"],
    "available_time_per_day": 60,
    "plan_duration_days": 7
})

plan = response.json()
print(f"计划ID: {plan['plan_id']}")
print(f"总任务数: {plan['total_tasks']}")
```

### 3. 开始辅导会话

```python
# 开始会话
response = requests.post("http://localhost:8000/api/tutor/start", json={
    "student_id": "student_001",
    "knowledge_point_id": "KP007",
    "initial_question": "老师，这道一元二次方程我不会做"
})

session = response.json()
session_id = session['session_id']

# 对话
response = requests.post("http://localhost:8000/api/tutor/chat", json={
    "session_id": session_id,
    "message": "我不知道怎么开始"
})

print(response.json()['response'])
```

## 核心算法说明

### 长链推理诊断

诊断Agent通过递归追溯前置知识链，找到最基础的薄弱点：

```
一元二次方程错误
    ↓
诊断：因式分解不熟练
    ↓
追溯：提取公因式概念模糊
    ↓
结论：需要先巩固整式运算基础
```

### 自适应学习路径

规划Agent根据知识点依赖关系构建学习路径：

```
目标：一元二次方程
路径：有理数 → 整式 → 因式分解 → 一元二次方程
```

### 苏格拉底式辅导

答疑Agent根据学生理解程度选择回应策略：

- 困惑时 → 给出提示
- 部分理解 → 继续提问引导
- 多次失败 → 直接讲解
- 理解良好 → 确认并鼓励

## 项目亮点

1. **多Agent协作**：三个Agent各司其职，协同工作
2. **长链推理**：能够追溯多层前置知识依赖
3. **个性化**：根据学生具体情况动态调整
4. **教育友好**：采用苏格拉底式教学法，培养自主思考能力
5. **可扩展**：知识图谱易于扩展更多学科

## 未来规划

- [ ] 接入真实大语言模型API（OpenAI/Claude/文心一言等）
- [ ] 扩展更多学科知识图谱（物理、化学等）
- [ ] 增加学生长期学习档案和数据分析
- [ ] 开发前端界面
- [ ] 支持题目图片识别（OCR）

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue 或 PR。
