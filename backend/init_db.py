"""Initialize database with seed data"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session, init_db
from app.models.models import Skill


async def seed_skills():
    """Add sample skills"""
    skills = [
        Skill(
            name="深度研究 Pro",
            description="全面研究分析，生成详细报告",
            icon="🔍",
            category="learn",
            author="YouMind Team",
            users_count=12500,
            rating=4.8,
            tags=["研究", "分析", "报告"],
            is_installed=True,
            is_recommended=True
        ),
        Skill(
            name="思维导图",
            description="将复杂内容转化为清晰的思维导图",
            icon="🗺️",
            category="learn",
            author="YouMind Team",
            users_count=8900,
            rating=4.6,
            tags=["思维导图", "结构化"],
            is_installed=True,
            is_recommended=True
        ),
        Skill(
            name="小红书爆款",
            description="洞察小红书爆款，生成数据分析报告",
            icon="📱",
            category="write",
            author="内容创作者",
            users_count=5600,
            rating=4.5,
            tags=["小红书", "分析", "内容"],
            is_installed=False,
            is_recommended=True
        ),
        Skill(
            name="代码优化专家",
            description="智能优化代码性能和可读性",
            icon="💻",
            category="learn",
            author="开发者",
            users_count=4200,
            rating=4.7,
            tags=["代码", "优化"],
            is_installed=False,
            is_recommended=True
        ),
        Skill(
            name="论文解析",
            description="快速解析学术论文，提取关键信息",
            icon="📄",
            category="learn",
            author="YouMind Team",
            users_count=3100,
            rating=4.4,
            tags=["论文", "学术"],
            is_installed=False,
            is_recommended=False
        ),
        Skill(
            name="写作助手",
            description="文章创作与优化",
            icon="✍️",
            category="write",
            author="YouMind Team",
            users_count=7800,
            rating=4.6,
            tags=["写作", "创作"],
            is_installed=False,
            is_recommended=False
        ),
    ]
    
    async with async_session() as session:
        for skill in skills:
            session.add(skill)
        await session.commit()
        print(f"✅ Added {len(skills)} skills")


async def main():
    """Initialize database and seed data"""
    print("🔧 Initializing database...")
    await init_db()
    print("✅ Database initialized")
    
    print("🌱 Seeding data...")
    await seed_skills()
    
    print("✨ Done!")


if __name__ == "__main__":
    asyncio.run(main())