#!/bin/bash
# 项目健康检查脚本
# 用法：bash scripts/check_project_health.sh

echo "============================================================"
echo "🏥 YouMind 项目健康检查"
echo "时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "============================================================"

cd /root/.openclaw/workspace/youmind-project

# 1. 检查 Python 缓存
echo -e "\n📦 1. Python 缓存检查"
PYCACHE_COUNT=$(find . -type d -name "__pycache__" | wc -l)
if [ $PYCACHE_COUNT -gt 0 ]; then
    echo "   ⚠️  发现 $PYCACHE_COUNT 个 __pycache__ 目录"
    echo "   建议运行：find . -type d -name '__pycache__' -exec rm -rf {} +"
else
    echo "   ✅ 无 Python 缓存"
fi

# 2. 检查日志文件大小
echo -e "\n📝 2. 日志文件检查"
for log in logs/*.log; do
    if [ -f "$log" ]; then
        SIZE=$(du -h "$log" | cut -f1)
        echo "   📄 $(basename $log): $SIZE"
    fi
done

# 3. 检查备份目录
echo -e "\n🗄️  3. 备份文件检查"
if [ -d "backend/app/api/_backup_old_files" ]; then
    BACKUP_COUNT=$(ls -1 backend/app/api/_backup_old_files/ 2>/dev/null | wc -l)
    echo "   📦 发现备份目录，包含 $BACKUP_COUNT 个文件"
    echo "   提示：确认新代码稳定后可删除备份"
else
    echo "   ✅ 无旧文件备份"
fi

# 4. 检查服务状态
echo -e "\n🚀 4. 服务状态检查"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "   ✅ 后端服务 (8000): 运行中"
else
    echo "   ❌ 后端服务 (8000): 未运行"
fi

if curl -s http://localhost:40002 > /dev/null 2>&1; then
    echo "   ✅ 前端服务 (40002): 运行中"
else
    echo "   ❌ 前端服务 (40002): 未运行"
fi

# 5. 检查磁盘使用
echo -e "\n💾 5. 磁盘使用检查"
TOTAL_SIZE=$(du -sh . | cut -f1)
echo "   📊 项目总大小：$TOTAL_SIZE"

NODE_MODULES_SIZE=$(du -sh frontend/node_modules 2>/dev/null | cut -f1)
if [ ! -z "$NODE_MODULES_SIZE" ]; then
    echo "   📦 node_modules: $NODE_MODULES_SIZE"
fi

VENV_SIZE=$(du -sh backend/venv 2>/dev/null | cut -f1)
if [ ! -z "$VENV_SIZE" ]; then
    echo "   🐍 venv: $VENV_SIZE"
fi

# 6. 检查测试文件
echo -e "\n🧪 6. 测试文件检查"
TEST_FILES=$(find tests -name "*.py" -type f | wc -l)
echo "   📄 测试脚本：$TEST_FILES 个"

SCREENSHOTS=$(find tests/e2e/screenshots -name "*.png" -type f 2>/dev/null | wc -l)
if [ $SCREENSHOTS -gt 0 ]; then
    echo "   📸 E2E 截图：$SCREENSHOTS 张"
fi

# 7. 检查文档完整性
echo -e "\n📚 7. 文档检查"
DOCS=(
    "README.md"
    "DEPLOYMENT_GUIDE.md"
    "TEST_RESULTS_SUMMARY.md"
    "FINAL_E2E_TEST_REPORT.md"
    "CLEANUP_REPORT.md"
)

for doc in "${DOCS[@]}"; do
    if [ -f "$doc" ]; then
        echo "   ✅ $doc"
    else
        echo "   ⚠️  $doc (缺失)"
    fi
done

echo -e "\n============================================================"
echo "✅ 健康检查完成"
echo "============================================================"
