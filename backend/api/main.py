"""
FastAPI主应用
"""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import Dict, Any
import uvicorn
import asyncio
from datetime import datetime

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import settings
from models.schemas import (
    CreateApplicationRequest, ApplicationResponse, 
    ChatRequest, ChatResponse, CreditApplication
)
from utils.helpers import generate_application_id, generate_customer_id
from agents.workflow import CreditWorkflow
from agents.risk_agent import RiskAssessmentAgent
from agents.approval_agent import ApprovalAgent
from agents.service_agent import CustomerServiceAgent
from api.admin_routes import router as admin_router


# 全局变量存储工作流和智能体
workflow = None
agents = {}
application_store = {}  # 简单的内存存储，生产环境应使用数据库


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global workflow, agents
    
    # 启动时初始化
    print("初始化智能体系统...")
    
    # 创建工作流
    workflow = CreditWorkflow()
    
    # 创建智能体
    agents = {
        "risk_agent": RiskAssessmentAgent(),
        "approval_agent": ApprovalAgent(),
        "service_agent": CustomerServiceAgent()
    }
    
    print("智能体系统初始化完成")
    
    yield
    
    # 关闭时清理
    print("关闭智能体系统...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="基于LangGraph的信贷多智能体助手系统",
    lifespan=lifespan
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(admin_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用{settings.app_name}",
        "version": settings.app_version,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents_available": len(agents) > 0,
        "workflow_ready": workflow is not None
    }


@app.post("/api/applications", response_model=ApplicationResponse)
async def create_application(
    request: CreateApplicationRequest,
    background_tasks: BackgroundTasks
):
    """创建信贷申请"""
    try:
        # 生成申请ID
        application_id = generate_application_id()
        
        # 创建申请对象
        application = CreditApplication(
            application_id=application_id,
            customer_id=request.customer_id,
            applicant_info=request.applicant_info,
            application_details=request.application_details
        )
        
        # 存储申请（简单内存存储，生产环境应使用数据库）
        application_store[application_id] = application
        
        # 后台处理申请
        background_tasks.add_task(process_application_background, application)
        
        return ApplicationResponse(
            application_id=application_id,
            status=application.status,
            message="申请已提交，正在处理中"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建申请失败: {str(e)}")


@app.get("/api/applications/{application_id}")
async def get_application(application_id: str):
    """获取申请详情"""
    try:
        if application_id not in application_store:
            raise HTTPException(status_code=404, detail="申请不存在")
        
        application = application_store[application_id]
        
        # 获取工作流状态
        status_info = await workflow.get_application_status(application_id)
        
        return {
            "application_id": application_id,
            "status": application.status,
            "applicant_info": application.applicant_info.dict(),
            "application_details": application.application_details.dict(),
            "risk_assessment": application.risk_assessment,
            "approval_result": application.approval_result,
            "service_interactions": [interaction.dict() for interaction in application.service_interactions],
            "created_at": application.created_at,
            "updated_at": application.updated_at,
            "workflow_status": status_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取申请失败: {str(e)}")


@app.get("/api/applications")
async def list_applications(skip: int = 0, limit: int = 10):
    """获取申请列表"""
    try:
        applications = list(application_store.values())[skip:skip + limit]
        
        return {
            "applications": [
                {
                    "application_id": app.application_id,
                    "customer_id": app.customer_id,
                    "status": app.status,
                    "applicant_name": app.applicant_info.name,
                    "loan_amount": app.application_details.loan_amount,
                    "created_at": app.created_at,
                    "updated_at": app.updated_at
                }
                for app in applications
            ],
            "total": len(application_store),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取申请列表失败: {str(e)}")


@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """与智能体聊天"""
    try:
        if request.application_id not in application_store:
            raise HTTPException(status_code=404, detail="申请不存在")
        
        application = application_store[request.application_id]
        service_agent = agents.get("service_agent")
        
        if not service_agent:
            raise HTTPException(status_code=500, detail="客服智能体不可用")
        
        # 构建状态
        state = {
            "application_id": application.application_id,
            "customer_id": application.customer_id,
            "status": application.status,
            "applicant_info": application.applicant_info.dict(),
            "application_details": application.application_details.dict(),
            "risk_assessment": application.risk_assessment,
            "approval_result": application.approval_result,
            "service_interactions": [interaction.dict() for interaction in application.service_interactions]
        }
        
        # 处理聊天消息
        result = await service_agent.handle_chat_message(state, request.message)
        
        if result["success"]:
            # 更新申请记录
            from models.schemas import ServiceInteraction
            interaction = ServiceInteraction(
                interaction_id=result["interaction_id"],
                customer_message=request.message,
                agent_response=result["response"]
            )
            application.service_interactions.append(interaction)
            
            return ChatResponse(
                response=result["response"],
                interaction_id=result["interaction_id"]
            )
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "聊天处理失败"))
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天失败: {str(e)}")


async def process_application_background(application: CreditApplication):
    """后台处理申请"""
    try:
        print(f"开始后台处理申请: {application.application_id}")
        
        # 执行工作流
        result = await workflow.process_application(application)
        
        if result["success"]:
            # 更新申请状态
            final_state = result["result"]
            application.status = final_state["status"]
            application.risk_assessment = final_state.get("risk_assessment")
            application.approval_result = final_state.get("approval_result")
            application.updated_at = datetime.now()
            
            print(f"申请处理完成: {application.application_id}, 状态: {application.status}")
        else:
            print(f"申请处理失败: {application.application_id}, 错误: {result.get('error')}")
            
    except Exception as e:
        print(f"后台处理申请异常: {str(e)}")


# 错误处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )


# 开发环境启动
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )