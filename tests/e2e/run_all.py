"""
全量 E2E 测试入口 - 依次运行所有模块
"""
import asyncio, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tests.e2e import test_auth, test_projects, test_chat, test_skills, test_upload
from tests.e2e.base import SCREENSHOT_DIR, TIMESTAMP

MODULES = [
    ("认证模块",     test_auth),
    ("项目模块",     test_projects),
    ("AI对话模块",   test_chat),
    ("Skill模块",    test_skills),
    ("文件上传模块", test_upload),
]

async def main():
    print(f"\n{'='*60}")
    print(f"  YouMind E2E 全量测试")
    print(f"  时间: {TIMESTAMP}")
    print(f"  截图: {SCREENSHOT_DIR}")
    print(f"{'='*60}\n")

    total_pass = 0
    total_fail = 0
    summary = []

    for name, module in MODULES:
        print(f"\n▶▶ {name}")
        # 清空该模块的 results
        module.results.clear() if hasattr(module, 'results') else None
        from tests.e2e import base
        base.results.clear()

        t0 = time.time()
        try:
            await module.run()
        except Exception as e:
            print(f"  ⚠️  模块异常: {e}")

        elapsed = time.time() - t0
        passed = sum(1 for r in base.results if r["ok"])
        failed = len(base.results) - passed
        total_pass += passed
        total_fail += failed
        summary.append((name, passed, len(base.results), elapsed))

    print(f"\n{'='*60}")
    print(f"  全量测试汇总")
    print(f"{'='*60}")
    for name, passed, total, elapsed in summary:
        icon = "✅" if passed == total else "⚠️ " if passed > 0 else "❌"
        print(f"  {icon} {name:<12} {passed}/{total} ({elapsed:.1f}s)")
    print(f"{'='*60}")
    print(f"  总计: {total_pass}/{total_pass+total_fail} 通过")
    print(f"  截图目录: {SCREENSHOT_DIR}\n")

if __name__ == "__main__":
    asyncio.run(main())
