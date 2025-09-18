# 信贷多智能体助手系统

基于LangGraph的信贷业务多智能体助手，采用Vue.js前端框架。

## 项目结构

```
CreditAssistant-Agent/
├── backend/                 # 后端服务（Python + LangGraph）
│   ├── agents/             # 智能体实现
│   │   ├── __init__.py
│   │   ├── risk_agent.py   # 风险评估智能体
│   │   ├── approval_agent.py # 审批流程智能体
│   │   └── service_agent.py  # 客户服务智能体
│   ├── api/                # FastAPI接口
│   │   ├── __init__.py
│   │   ├── main.py         # 主应用入口
│   │   └── routes/         # 路由定义
│   ├── models/             # 数据模型
│   │   ├── __init__.py
│   │   └── schemas.py      # Pydantic模型
│   ├── utils/              # 工具函数
│   │   ├── __init__.py
│   │   └── helpers.py
│   ├── tests/              # 测试文件
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端应用（Vue.js）
├── docker-compose.yml      # Docker容器编排
└── README.md
```

## 功能特性

### 后端功能
- 基于LangGraph的多智能体协作框架
- 风险评估智能体：自动评估申请人信用风险
- 审批流程智能体：处理贷款审批决策
- 客户服务智能体：提供智能客服支持
- RESTful API接口

### 前端功能
- 响应式Vue.js用户界面
- 信贷申请表单
- 实时审批状态跟踪
- 智能客服聊天界面
- 数据可视化仪表板

## 快速开始

### 后端启动
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

## 技术栈

- **后端**: Python, LangGraph, FastAPI, Pydantic
- **前端**: Vue.js 3, Vue Router, Axios, Element Plus
- **部署**: Docker, Docker Compose