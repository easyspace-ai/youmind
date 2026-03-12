import asyncio
from sqlalchemy import select
from app.core.database import async_session
from app.core.security import get_password_hash
from app.models.models import User, Project, Message, Skill, Resource
import datetime

async def init_data():
    async with async_session() as db:
        # 1) root 用户
        result = await db.execute(select(User).where(User.username == "root"))
        root_user = result.scalar_one_or_none()
        if not root_user:
            root_user = User(
                username="root",
                email="root@youmind.local",
                hashed_password=get_password_hash("1234"),
                created_at=datetime.datetime.utcnow()
            )
            db.add(root_user)
            await db.commit()
            await db.refresh(root_user)
            print("Root user created.")
        else:
            print("Root user already exists.")

        # 2) Skills (清空旧的再灌入流行的角色)
        await db.execute(Skill.__table__.delete())
        await db.commit()

        skills = [
            Skill(name="提示词工程师", description="专门优化和精炼各类 AI 提示词", icon="✨", category="learn", author="YouMind", users_count=18000, rating=4.9, tags=["效率", "提示词"], is_installed=True, is_recommended=True),
            Skill(name="SEO 爆款文案", description="撰写小红书、公众号高转化率爆款", icon="📝", category="write", author="YouMind", users_count=22000, rating=4.8, tags=["创作", "SEO", "小红书"], is_installed=True, is_recommended=True),
            Skill(name="代码审查专家", description="分析代码性能瓶颈，给出优化重构建议", icon="💻", category="learn", author="YouMind", users_count=8500, rating=4.9, tags=["编程", "代码"], is_installed=True, is_recommended=True),
            Skill(name="个人成长教练", description="目标设定、习惯养成与时间管理", icon="🌱", category="other", author="YouMind", users_count=32000, rating=4.8, tags=["生活", "效率"], is_installed=False, is_recommended=True),
            Skill(name="学术论文润色", description="提供专业的英语学术论文修改、降重润色", icon="🎓", category="write", author="YouMind", users_count=15000, rating=4.7, tags=["论文", "学术"], is_installed=False, is_recommended=True),
            Skill(name="语言口语陪练", description="多语种母语级别的语音与文本交流陪练", icon="🌍", category="learn", author="YouMind", users_count=19000, rating=4.6, tags=["语言", "外语"], is_installed=False, is_recommended=False),
            Skill(name="产品经理助手", description="自动生成 PRD 文档、用户故事与竞品分析", icon="📋", category="write", author="YouMind", users_count=9800, rating=4.7, tags=["PRD", "产品"], is_installed=False, is_recommended=False),
            Skill(name="交互设计评审", description="以心理学原则对 UI/UX 进行审美和动效评审", icon="🎨", category="other", author="YouMind", users_count=6500, rating=4.8, tags=["设计", "UX"], is_installed=False, is_recommended=False),
            Skill(name="数据分析师", description="提取商业洞察，对复杂数据进行可视化阐述", icon="📊", category="learn", author="YouMind", users_count=11000, rating=4.7, tags=["数据", "分析"], is_installed=False, is_recommended=False),
            Skill(name="面试模拟官", description="还原大厂技术或行为面试场景", icon="👔", category="other", author="YouMind", users_count=7200, rating=4.8, tags=["职场", "面试"], is_installed=False, is_recommended=False),
        ]
        db.add_all(skills)
        await db.commit()
        print("Default popular skills injected.")

        # 3) Projects + Messages + Resources (清空历史项目)
        await db.execute(Resource.__table__.delete())
        await db.execute(Message.__table__.delete())
        await db.execute(Project.__table__.delete())
        await db.commit()

        projects = [
            Project(name="欢迎使用 YouMind", description="默认引导与产品体验指南", status="active"),
            Project(name="小红书流量密码 - 赛道分析", description="拆解各大爆款博主的核心选题", status="active"),
            Project(name="Python/Go - 并发架构演进", description="高并发核心知识整理", status="active"),
            Project(name="Q1 OKR 与个人习惯养成", description="本季度自我提升与OKR跟踪", status="active"),
            Project(name="英语口语训练集", description="每日雅思托福打卡对话", status="archived"),
        ]
        db.add_all(projects)
        await db.commit()
        for p in projects:
            await db.refresh(p)

        messages = [
            Message(project_id=projects[0].id, role="user", content="你好，YouMind 最核心的功能是什么？"),
            Message(project_id=projects[0].id, role="assistant", content="YouMind 是一款全能 AI Agent 工作台，支持配置多种 Prompt 技能，帮您在左侧挂载文档资料进行沉浸式的交互与创作思考。"),
            Message(project_id=projects[1].id, role="user", content="帮我罗列一下现在美妆博主最喜欢的 3 种视频类型，以及为什么？"),
            Message(project_id=projects[1].id, role="assistant", content="主流的形式有：1. 沉浸式护肤（ASMR感）；2. 开箱/翻包（满足猎奇和好物推荐）；3. 红黑榜测评（强对比和真实感）。输出结果已整理到资料文稿中。"),
        ]
        db.add_all(messages)

        resources = [
            Resource(project_id=projects[0].id, type="document", name="YouMind 快速上手指南.md", content="# 欢迎\n这里是 YouMind, 您个人的全能生产力工作台。\n尝试在左侧加载文档，右侧让 AI 执行深度分析。"),
            Resource(project_id=projects[1].id, type="link", name="美妆赛道竞品飞书表格", url="https://example.com/feishu", content="内含所有头部博主核心分析"),
            Resource(project_id=projects[1].id, type="output", name="美妆博主爆款脚本公式", content="1. 黄金 3 秒痛点共鸣；2. “手把手”实操演示；3. 对比图强烈反差。"),
            Resource(project_id=projects[2].id, type="note", name="Go 协程笔记", content="Goroutine 核心是 GMP 模型..."),
            Resource(project_id=projects[3].id, type="document", name="Q1 行动指南.docx", content="早起、读书、算法刷题。"),
        ]
        db.add_all(resources)

        await db.commit()
        print("Default popular projects, messages, resources recreated.")

if __name__ == "__main__":
    asyncio.run(init_data())
