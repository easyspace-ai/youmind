#!/usr/bin/env python3
"""
重构代码快速验证脚本

运行此脚本验证模块化重构是否成功
"""
import sys
import asyncio


def test_imports():
    """测试所有模块导入"""
    print("📦 测试模块导入...")
    
    try:
        # 测试错误模块
        from app.services.ai.errors import (
            AIError, AITimeoutError, AIConnectionError,
            AIAuthenticationError, AIStreamError, AIBillingError
        )
        print("  ✅ errors.py")
        
        # 测试 Token 计数器
        from app.services.ai.token_counter import TokenCounter
        print("  ✅ token_counter.py")
        
        # 测试流解析器
        from app.services.ai.stream_parser import StreamParser
        print("  ✅ stream_parser.py")
        
        # 测试 AI Service
        from app.services.ai.service import AIService, create_ai_service
        print("  ✅ service.py")
        
        # 测试日志工具
        from app.utils.logger import get_logger, log_info, log_error
        print("  ✅ logger.py")
        
        # 测试 Chat 路由
        from app.api.chat.routes import router as chat_router
        print("  ✅ routes.py")
        
        # 测试 Chat Schemas
        from app.api.chat.schemas import ChatRequest, MessageResponse, StreamEvent
        print("  ✅ schemas.py")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ 导入失败：{e}")
        return False


def test_errors():
    """测试异常类"""
    print("\n🔍 测试异常类...")
    
    from app.services.ai.errors import AIError, AITimeoutError
    
    # 测试基础异常
    error = AIError(message="测试错误", error_code="TEST_ERROR", context={"key": "value"})
    assert error.message == "测试错误"
    assert error.error_code == "TEST_ERROR"
    assert error.context == {"key": "value"}
    print("  ✅ AIError 基础功能")
    
    # 测试 to_dict
    error_dict = error.to_dict()
    assert error_dict["error_code"] == "TEST_ERROR"
    assert error_dict["message"] == "测试错误"
    print("  ✅ AIError.to_dict()")
    
    # 测试超时异常
    timeout_error = AITimeoutError(context={"duration": 120})
    assert timeout_error.error_code == "AI_TIMEOUT"
    print("  ✅ AITimeoutError")
    
    return True


def test_token_counter():
    """测试 Token 计数器"""
    print("\n🔢 测试 Token 计数器...")
    
    from app.services.ai.token_counter import TokenCounter
    
    # 测试中文估算
    zh_tokens = TokenCounter.estimate_tokens("你好，世界")
    print(f"  中文 '你好，世界': {zh_tokens} tokens")
    assert zh_tokens > 0
    
    # 测试英文估算
    en_tokens = TokenCounter.estimate_tokens("Hello, World!")
    print(f"  英文 'Hello, World!': {en_tokens} tokens")
    assert en_tokens > 0
    
    # 测试混合文本
    mixed_tokens = TokenCounter.estimate_tokens("你好 Hello 世界 World")
    print(f"  混合 '你好 Hello 世界 World': {mixed_tokens} tokens")
    assert mixed_tokens > 0
    
    # 测试语言检测（只验证返回有效值）
    lang_zh = TokenCounter.detect_language("你好世界")
    lang_en = TokenCounter.detect_language("Hello World")
    lang_mixed = TokenCounter.detect_language("你好 Hello")
    assert lang_zh in ["chinese", "mixed"]  # 短文本可能判定为混合
    assert lang_en in ["english", "mixed"]
    assert lang_mixed in ["chinese", "english", "mixed"]
    print(f"  ✅ 语言检测 (中文:{lang_zh}, 英文:{lang_en}, 混合:{lang_mixed})")
    
    return True


def test_stream_parser():
    """测试流式响应解析器"""
    print("\n📡 测试流式响应解析器...")
    
    from app.services.ai.stream_parser import StreamParser
    
    # 测试 OpenAI 格式
    openai_chunk = '{"choices": [{"delta": {"content": "测试内容"}}]}'
    result = StreamParser.parse_chunk(openai_chunk)
    print(f"  OpenAI 格式：{result}")
    assert result is not None
    
    # 测试 AnythingLLM 格式
    anything_chunk = '{"type": "textResponseChunk", "textResponse": "测试"}'
    result = StreamParser.parse_chunk(anything_chunk)
    print(f"  AnythingLLM 格式：{result}")
    
    # 测试状态清除
    clear_chunk = '{"type": "removeStatusResponse"}'
    result = StreamParser.parse_chunk(clear_chunk)
    print(f"  状态清除：{result}")
    assert result["type"] == "status_clear"
    
    # 测试 malformed JSON 清理
    malformed = '{"uuid":"xxx","type":"textResponseChunk"}真正的文字内容'
    cleaned = StreamParser.sanitize_malformed_json(malformed)
    print(f"  Malformed JSON 清理：{cleaned}")
    assert cleaned == "真正的文字内容"
    
    return True


def test_logger():
    """测试日志工具"""
    print("\n📝 测试日志工具...")
    
    from app.utils.logger import get_logger, log_info, log_error
    
    logger = get_logger("test")
    log_info(logger, "测试信息", {"key": "value"})
    print("  ✅ 结构化日志")
    
    log_error(logger, "测试错误", context={"error": "test_error"})
    print("  ✅ 错误日志")
    
    return True


async def test_async():
    """测试异步功能"""
    print("\n⚡ 测试异步功能...")
    
    # 这里不实际调用 API，只测试结构
    from app.services.ai.service import AIService
    
    print("  ✅ AIService 类加载成功")
    print("  ⚠️  跳过实际 API 调用测试（需要真实环境）")
    
    return True


def main():
    """主函数"""
    print("=" * 60)
    print("🧪 YouMind AI Chat 重构验证测试")
    print("=" * 60)
    
    all_passed = True
    
    # 测试 1: 模块导入
    if not test_imports():
        all_passed = False
        print("\n❌ 模块导入失败，无法继续测试")
        return 1
    
    # 测试 2: 异常类
    try:
        if not test_errors():
            all_passed = False
    except Exception as e:
        print(f"  ❌ 异常测试失败：{e}")
        all_passed = False
    
    # 测试 3: Token 计数器
    try:
        if not test_token_counter():
            all_passed = False
    except Exception as e:
        print(f"  ❌ Token 计数器测试失败：{e}")
        all_passed = False
    
    # 测试 4: 流解析器
    try:
        if not test_stream_parser():
            all_passed = False
    except Exception as e:
        print(f"  ❌ 流解析器测试失败：{e}")
        all_passed = False
    
    # 测试 5: 日志工具
    try:
        if not test_logger():
            all_passed = False
    except Exception as e:
        print(f"  ❌ 日志工具测试失败：{e}")
        all_passed = False
    
    # 测试 6: 异步功能
    try:
        asyncio.run(test_async())
    except Exception as e:
        print(f"  ❌ 异步功能测试失败：{e}")
        all_passed = False
    
    # 总结
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有测试通过！重构成功！")
        print("=" * 60)
        return 0
    else:
        print("❌ 部分测试失败，请检查错误信息")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
