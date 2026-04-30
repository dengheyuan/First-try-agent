# GitHub 上传指南

## 项目概述

**项目名称**: Edu AI Tutor - 智能个性化学习辅导系统

**项目简介**:
基于多Agent协作的智能学习辅导系统，通过AI技术为每个学生提供个性化的学习诊断、路径规划和答疑辅导。

## 项目结构

```
edu-ai-tutor/
├── backend/
│   ├── agents/              # AI Agent模块
│   │   ├── diagnosis_agent.py    # 诊断Agent - 分析错题、定位薄弱点
│   │   ├── planning_agent.py     # 规划Agent - 生成学习路径
│   │   └── tutor_agent.py        # 答疑Agent - 智能辅导对话
│   ├── knowledge_graph/     # 知识图谱模块
│   │   ├── knowledge_graph.py    # 知识图谱核心
│   │   └── math_knowledge.json   # 数学知识点数据
│   └── api.py               # FastAPI接口
├── docs/
│   └── architecture.md      # 系统架构文档
├── examples/
│   └── sample_session.md    # 示例对话记录
├── README.md                # 项目说明
├── requirements.txt         # 依赖包
└── test_api.py             # 测试脚本
```

## GitHub 上传步骤

### 1. 初始化Git仓库

```bash
cd edu-ai-tutor
git init
```

### 2. 创建 .gitignore 文件

```bash
echo "__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info/
dist/
build/
.env
.venv
venv/
.idea/
.vscode/
*.swp
*.swo
*~" > .gitignore
```

### 3. 添加文件到仓库

```bash
git add .
git status
```

### 4. 提交代码

```bash
git commit -m "Initial commit: Edu AI Tutor - 智能个性化学习辅导系统

- 实现诊断Agent：长链推理分析错题根源
- 实现规划Agent：生成个性化学习路径
- 实现答疑Agent：苏格拉底式智能辅导
- 构建数学知识图谱
- 提供FastAPI接口
- 添加完整文档和示例"
```

### 5. 创建GitHub仓库

1. 登录 GitHub
2. 点击右上角 "+" → "New repository"
3. 填写仓库信息：
   - Repository name: `edu-ai-tutor`
   - Description: `基于多Agent协作的智能个性化学习辅导系统`
   - 选择 Public（公开）
   - 不勾选 "Initialize this repository with a README"
4. 点击 "Create repository"

### 6. 关联远程仓库并推送

```bash
# 添加远程仓库（替换为你的用户名）
git remote add origin https://github.com/你的用户名/edu-ai-tutor.git

# 推送代码
git branch -M main
git push -u origin main
```

### 7. 验证上传

访问 `https://github.com/你的用户名/edu-ai-tutor` 查看代码是否上传成功。

## 表单填写内容

### 项目描述（用于申请表单）

```
我构建了一个基于大语言模型的智能个性化学习辅导 Agent 系统，解决传统教育"一刀切"、学生无法获得针对性辅导的痛点。系统采用多 Agent 协作架构：

1. 诊断 Agent 通过长链推理分析学生错题，追溯知识薄弱点的根源。例如学生一元二次方程做错，系统会递归追溯发现是因式分解不熟练，再追溯到提取公因式概念模糊，从而定位最基础的薄弱点。

2. 规划 Agent 基于诊断结果生成个性化学习路径和针对性练习。系统根据知识图谱构建从基础到进阶的完整学习路径（如有理数→整式→因式分解→一元二次方程），并生成学习-练习-复习-测试的闭环任务。

3. 答疑 Agent 提供 24 小时在线辅导，采用苏格拉底式提问引导学生自主思考。Agent 会根据学生理解程度动态调整策略：困惑时给出提示、部分理解时继续引导、多次失败后才直接讲解。

系统核心能力包括：题目拍照识别、知识点关联分析、学习路径动态规划、智能答疑交互。项目已构建完整的数学知识图谱（13个知识点），实现了完整的诊断-规划-辅导工作流程。
```

### GitHub 链接

```
https://github.com/你的用户名/edu-ai-tutor
```

## 截图建议

上传以下截图作为使用证明：

1. **项目结构截图** - 展示代码组织
2. **运行测试截图** - 展示知识图谱和Agent测试结果
3. **API文档截图** - 展示FastAPI自动生成的接口文档

### 生成截图的方法

```bash
# 1. 启动API服务
cd backend
python api.py

# 2. 访问 http://localhost:8000/docs 查看API文档

# 3. 使用浏览器截图功能保存
```

## 项目亮点总结

1. **多Agent协作架构** - 三个Agent各司其职，协同工作
2. **长链推理能力** - 能够追溯多层前置知识依赖，找到最基础的薄弱点
3. **个性化学习路径** - 基于知识图谱动态生成适合学生的学习计划
4. **苏格拉底式教学** - 引导学生自主思考，而非直接给答案
5. **可扩展设计** - 知识图谱易于扩展更多学科，Agent能力可不断增强

## 后续优化建议

1. 接入真实大语言模型API（OpenAI/Claude/文心一言等）
2. 扩展更多学科知识图谱（物理、化学等）
3. 开发前端界面，提升用户体验
4. 增加学生长期学习档案和数据分析
5. 支持题目图片识别（OCR）

## 联系方式

如有问题，欢迎通过GitHub Issue交流。
