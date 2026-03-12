"""
Token Billing Service - 基于 OpenRouter 定价的 Token 消耗计费系统

定价逻辑：
- OpenRouter 定价单位: $/token (如 prompt: 0.000002 = $2/百万 token)
- 换算: 100 积分 = 1 人民币
- 汇率: 1 USD ≈ 7.2 CNY (可配置)

计费公式:
积分消耗 = (prompt_tokens × prompt_price + completion_tokens × completion_price) 
          × USD_TO_CNY × CREDITS_PER_CNY
"""

from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
import uuid

from app.core.database import Base
from app.models.models import User, Transaction


# ============ 配置常量 ============
CREDITS_PER_CNY = 100  # 100 积分 = 1 人民币
USD_TO_CNY = 7.2       # 美元兑人民币汇率


# ============ 模型定价表 ============
class ModelPricing(Base):
    """模型定价信息表"""
    __tablename__ = "model_pricing"
    
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
    model_id: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)  # 如 "qwen/qwen3.5-plus-02-15"
    model_name: Mapped[str] = mapped_column(nullable=False)  # 显示名称
    provider: Mapped[str] = mapped_column(nullable=False)    # 如 "qwen", "openai", "anthropic"
    
    # OpenRouter 定价 (单位: $/token)
    prompt_price: Mapped[float] = mapped_column(nullable=False)      # 输入 token 价格
    completion_price: Mapped[float] = mapped_column(nullable=False)  # 输出 token 价格
    
    # 可选定价
    image_price: Mapped[Optional[float]] = mapped_column(nullable=True)
    audio_price: Mapped[Optional[float]] = mapped_column(nullable=True)
    cache_read_price: Mapped[Optional[float]] = mapped_column(nullable=True)
    
    # 元数据
    context_length: Mapped[int] = mapped_column(default=4096)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "model_id": self.model_id,
            "model_name": self.model_name,
            "provider": self.provider,
            "prompt_price": self.prompt_price,
            "completion_price": self.completion_price,
            "prompt_price_per_million": self.prompt_price * 1_000_000,
            "completion_price_per_million": self.completion_price * 1_000_000,
            "context_length": self.context_length,
            "is_active": self.is_active,
        }


# ============ 计费服务 ============
class TokenBillingService:
    """Token 消耗计费服务"""
    
    # 内置常用模型定价 (从 OpenRouter API 同步)
    # 价格单位: $/token
    DEFAULT_PRICING = {
        "neversleep/llama-3.1-lumimaid-8b": {
            "model_name": "NeverSleep: Lumimaid v0.2 8B",
            "provider": "neversleep",
            "prompt_price": 9e-08,
            "completion_price": 6e-07,
            "context_length": 32768,
        },
        "moonshot/kimi-k2.5": {
            "model_name": "moonshot/kimi-k2.5",
            "provider": "moonshot",
            "prompt_price": 0.000002,
            "completion_price": 0.000006,
            "context_length": 8192,
        },
        "mistralai/mistral-small-creative": {
            "model_name": "Mistral: Mistral Small Creative",
            "provider": "mistralai",
            "prompt_price": 1e-07,
            "completion_price": 3e-07,
            "context_length": 32768,
        },
        "allenai/olmo-3-32b-think": {
            "model_name": "AllenAI: Olmo 3 32B Think",
            "provider": "allenai",
            "prompt_price": 1.5e-07,
            "completion_price": 5e-07,
            "context_length": 65536,
        },
        "minimax/minimax-m2.5": {
            "model_name": "MiniMax: MiniMax M2.5",
            "provider": "minimax",
            "prompt_price": 3e-07,
            "completion_price": 1.1e-06,
            "context_length": 196608,
        },
        "x-ai/grok-code-fast-1": {
            "model_name": "xAI: Grok Code Fast 1",
            "provider": "x-ai",
            "prompt_price": 2e-07,
            "completion_price": 1.5e-06,
            "context_length": 256000,
        },
        "minimax/minimax-m2-her": {
            "model_name": "MiniMax: MiniMax M2-her",
            "provider": "minimax",
            "prompt_price": 3e-07,
            "completion_price": 1.2e-06,
            "context_length": 65536,
        },
        "stepfun/step-3.5-flash:free": {
            "model_name": "StepFun: Step 3.5 Flash (free)",
            "provider": "stepfun",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 256000,
        },
        "allenai/molmo-2-8b": {
            "model_name": "AllenAI: Molmo2 8B",
            "provider": "allenai",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 36864,
        },
        "kwaipilot/kat-coder-pro": {
            "model_name": "Kwaipilot: KAT-Coder-Pro V1",
            "provider": "kwaipilot",
            "prompt_price": 2.07e-07,
            "completion_price": 8.28e-07,
            "context_length": 256000,
        },
        "openrouter/qwen/qwen3.5-plus-02-15": {
            "model_name": "openrouter/qwen/qwen3.5-plus-02-15",
            "provider": "openrouter",
            "prompt_price": 0.000002,
            "completion_price": 0.000006,
            "context_length": 8192,
        },
        "google/gemma-2-27b-it": {
            "model_name": "Google: Gemma 2 27B",
            "provider": "google",
            "prompt_price": 6.5e-07,
            "completion_price": 6.5e-07,
            "context_length": 8192,
        },
        "qwen/qwen2.5-vl-72b-instruct": {
            "model_name": "Qwen: Qwen2.5 VL 72B Instruct",
            "provider": "qwen",
            "prompt_price": 8e-07,
            "completion_price": 8e-07,
            "context_length": 32768,
        },
        "z-ai/glm-4.5-air:free": {
            "model_name": "Z.ai: GLM 4.5 Air (free)",
            "provider": "z-ai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "openai/gpt-oss-20b:free": {
            "model_name": "OpenAI: gpt-oss-20b (free)",
            "provider": "openai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "openai/gpt-4.1-nano": {
            "model_name": "OpenAI: GPT-4.1 Nano",
            "provider": "openai",
            "prompt_price": 1e-07,
            "completion_price": 4e-07,
            "context_length": 1047576,
        },
        "meta-llama/llama-3.2-3b-instruct": {
            "model_name": "Meta: Llama 3.2 3B Instruct",
            "provider": "meta-llama",
            "prompt_price": 2e-08,
            "completion_price": 2e-08,
            "context_length": 131072,
        },
        "bytedance/ui-tars-1.5-7b": {
            "model_name": "ByteDance: UI-TARS 7B ",
            "provider": "bytedance",
            "prompt_price": 1e-07,
            "completion_price": 2e-07,
            "context_length": 128000,
        },
        "qwen/qwen3-next-80b-a3b-thinking": {
            "model_name": "Qwen: Qwen3 Next 80B A3B Thinking",
            "provider": "qwen",
            "prompt_price": 1.5e-07,
            "completion_price": 1.2e-06,
            "context_length": 128000,
        },
        "mistralai/mistral-small-24b-instruct-2501": {
            "model_name": "Mistral: Mistral Small 3",
            "provider": "mistralai",
            "prompt_price": 5e-08,
            "completion_price": 8e-08,
            "context_length": 32768,
        },
        "google/gemma-3-12b-it": {
            "model_name": "Google: Gemma 3 12B",
            "provider": "google",
            "prompt_price": 4e-08,
            "completion_price": 1.3e-07,
            "context_length": 131072,
        },
        "stepfun/step-3.5-flash": {
            "model_name": "StepFun: Step 3.5 Flash",
            "provider": "stepfun",
            "prompt_price": 1e-07,
            "completion_price": 3e-07,
            "context_length": 256000,
        },
        "nvidia/nemotron-nano-9b-v2:free": {
            "model_name": "NVIDIA: Nemotron Nano 9B V2 (free)",
            "provider": "nvidia",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 128000,
        },
        "openrouter/bodybuilder": {
            "model_name": "Body Builder (beta)",
            "provider": "openrouter",
            "prompt_price": -1.0,
            "completion_price": -1.0,
            "context_length": 128000,
        },
        "qwen/qwen3-coder:free": {
            "model_name": "Qwen: Qwen3 Coder 480B A35B (free)",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 262000,
        },
        "mistralai/mistral-nemo": {
            "model_name": "Mistral: Mistral Nemo",
            "provider": "mistralai",
            "prompt_price": 2e-08,
            "completion_price": 4e-08,
            "context_length": 131072,
        },
        "ibm-granite/granite-4.0-h-micro": {
            "model_name": "IBM: Granite 4.0 Micro",
            "provider": "ibm-granite",
            "prompt_price": 1.7e-08,
            "completion_price": 1.1e-07,
            "context_length": 131000,
        },
        "google/gemma-2-9b-it": {
            "model_name": "Google: Gemma 2 9B",
            "provider": "google",
            "prompt_price": 3e-08,
            "completion_price": 9e-08,
            "context_length": 8192,
        },
        "allenai/olmo-3.1-32b-instruct": {
            "model_name": "AllenAI: Olmo 3.1 32B Instruct",
            "provider": "allenai",
            "prompt_price": 2e-07,
            "completion_price": 6e-07,
            "context_length": 65536,
        },
        "nvidia/nemotron-nano-12b-v2-vl:free": {
            "model_name": "NVIDIA: Nemotron Nano 12B 2 VL (free)",
            "provider": "nvidia",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 128000,
        },
        "arcee-ai/coder-large": {
            "model_name": "Arcee AI: Coder Large",
            "provider": "arcee-ai",
            "prompt_price": 5e-07,
            "completion_price": 8e-07,
            "context_length": 32768,
        },
        "openai/gpt-oss-safeguard-20b": {
            "model_name": "OpenAI: gpt-oss-safeguard-20b",
            "provider": "openai",
            "prompt_price": 7.5e-08,
            "completion_price": 3e-07,
            "context_length": 131072,
        },
        "mistralai/voxtral-small-24b-2507": {
            "model_name": "Mistral: Voxtral Small 24B 2507",
            "provider": "mistralai",
            "prompt_price": 1e-07,
            "completion_price": 3e-07,
            "context_length": 32000,
        },
        "qwen/qwen3-vl-8b-instruct": {
            "model_name": "Qwen: Qwen3 VL 8B Instruct",
            "provider": "qwen",
            "prompt_price": 8e-08,
            "completion_price": 5e-07,
            "context_length": 131072,
        },
        "qwen/qwen-plus-2025-07-28:thinking": {
            "model_name": "Qwen: Qwen Plus 0728 (thinking)",
            "provider": "qwen",
            "prompt_price": 4e-07,
            "completion_price": 1.2e-06,
            "context_length": 1000000,
        },
        "qwen/qwen3-30b-a3b-thinking-2507": {
            "model_name": "Qwen: Qwen3 30B A3B Thinking 2507",
            "provider": "qwen",
            "prompt_price": 5.1e-08,
            "completion_price": 3.4e-07,
            "context_length": 32768,
        },
        "z-ai/glm-4.7": {
            "model_name": "Z.ai: GLM 4.7",
            "provider": "z-ai",
            "prompt_price": 3e-07,
            "completion_price": 1.4e-06,
            "context_length": 202752,
        },
        "google/gemma-3n-e2b-it:free": {
            "model_name": "Google: Gemma 3n 2B (free)",
            "provider": "google",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 8192,
        },
        "qwen/qwen2.5-coder-7b-instruct": {
            "model_name": "Qwen: Qwen2.5 Coder 7B Instruct",
            "provider": "qwen",
            "prompt_price": 3e-08,
            "completion_price": 9e-08,
            "context_length": 32768,
        },
        "meta-llama/llama-3-70b-instruct": {
            "model_name": "Meta: Llama 3 70B Instruct",
            "provider": "meta-llama",
            "prompt_price": 5.1e-07,
            "completion_price": 7.4e-07,
            "context_length": 8192,
        },
        "mistralai/mistral-large-2512": {
            "model_name": "Mistral: Mistral Large 3 2512",
            "provider": "mistralai",
            "prompt_price": 5e-07,
            "completion_price": 1.5e-06,
            "context_length": 262144,
        },
        "mistralai/codestral-2508": {
            "model_name": "Mistral: Codestral 2508",
            "provider": "mistralai",
            "prompt_price": 3e-07,
            "completion_price": 9e-07,
            "context_length": 256000,
        },
        "nousresearch/hermes-3-llama-3.1-405b:free": {
            "model_name": "Nous: Hermes 3 405B Instruct (free)",
            "provider": "nousresearch",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "z-ai/glm-4.6v": {
            "model_name": "Z.ai: GLM 4.6V",
            "provider": "z-ai",
            "prompt_price": 3e-07,
            "completion_price": 9e-07,
            "context_length": 131072,
        },
        "mistralai/mistral-small-3.1-24b-instruct:free": {
            "model_name": "Mistral: Mistral Small 3.1 24B (free)",
            "provider": "mistralai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 128000,
        },
        "mistralai/mistral-7b-instruct": {
            "model_name": "Mistral: Mistral 7B Instruct",
            "provider": "mistralai",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 32768,
        },
        "meta-llama/llama-3.2-11b-vision-instruct": {
            "model_name": "Meta: Llama 3.2 11B Vision Instruct",
            "provider": "meta-llama",
            "prompt_price": 4.9e-08,
            "completion_price": 4.9e-08,
            "context_length": 131072,
        },
        "mistralai/ministral-14b-2512": {
            "model_name": "Mistral: Ministral 3 14B 2512",
            "provider": "mistralai",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 262144,
        },
        "openai/gpt-4o-mini-search-preview": {
            "model_name": "OpenAI: GPT-4o-mini Search Preview",
            "provider": "openai",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 128000,
        },
        "deepseek/deepseek-chat-v3.1": {
            "model_name": "DeepSeek: DeepSeek V3.1",
            "provider": "deepseek",
            "prompt_price": 1.5e-07,
            "completion_price": 7.5e-07,
            "context_length": 32768,
        },
        "baidu/ernie-4.5-vl-28b-a3b": {
            "model_name": "Baidu: ERNIE 4.5 VL 28B A3B",
            "provider": "baidu",
            "prompt_price": 1.4e-07,
            "completion_price": 5.6e-07,
            "context_length": 30000,
        },
        "nvidia/nemotron-nano-9b-v2": {
            "model_name": "NVIDIA: Nemotron Nano 9B V2",
            "provider": "nvidia",
            "prompt_price": 4e-08,
            "completion_price": 1.6e-07,
            "context_length": 131072,
        },
        "cohere/command-r7b-12-2024": {
            "model_name": "Cohere: Command R7B (12-2024)",
            "provider": "cohere",
            "prompt_price": 3.75e-08,
            "completion_price": 1.5e-07,
            "context_length": 128000,
        },
        "qwen/qwen-plus-2025-07-28": {
            "model_name": "Qwen: Qwen Plus 0728",
            "provider": "qwen",
            "prompt_price": 4e-07,
            "completion_price": 1.2e-06,
            "context_length": 1000000,
        },
        "meta-llama/llama-3.2-1b-instruct": {
            "model_name": "Meta: Llama 3.2 1B Instruct",
            "provider": "meta-llama",
            "prompt_price": 2.7e-08,
            "completion_price": 2e-07,
            "context_length": 60000,
        },
        "google/gemini-2.5-flash-lite-preview-09-2025": {
            "model_name": "Google: Gemini 2.5 Flash Lite Preview 09-2025",
            "provider": "google",
            "prompt_price": 1e-07,
            "completion_price": 4e-07,
            "context_length": 1048576,
        },
        "x-ai/grok-3-mini": {
            "model_name": "xAI: Grok 3 Mini",
            "provider": "x-ai",
            "prompt_price": 3e-07,
            "completion_price": 5e-07,
            "context_length": 131072,
        },
        "mistralai/mistral-7b-instruct-v0.1": {
            "model_name": "Mistral: Mistral 7B Instruct v0.1",
            "provider": "mistralai",
            "prompt_price": 1.1e-07,
            "completion_price": 1.9e-07,
            "context_length": 2824,
        },
        "openrouter/z-ai/glm-5": {
            "model_name": "openrouter/z-ai/glm-5",
            "provider": "openrouter",
            "prompt_price": 0.000002,
            "completion_price": 0.000006,
            "context_length": 8192,
        },
        "openai/gpt-4o-mini-2024-07-18": {
            "model_name": "OpenAI: GPT-4o-mini (2024-07-18)",
            "provider": "openai",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 128000,
        },
        "upstage/solar-pro-3:free": {
            "model_name": "Upstage: Solar Pro 3 (free)",
            "provider": "upstage",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 128000,
        },
        "google/gemma-3-27b-it:free": {
            "model_name": "Google: Gemma 3 27B (free)",
            "provider": "google",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "gryphe/mythomax-l2-13b": {
            "model_name": "MythoMax 13B",
            "provider": "gryphe",
            "prompt_price": 6e-08,
            "completion_price": 6e-08,
            "context_length": 4096,
        },
        "qwen/qwen-2.5-72b-instruct": {
            "model_name": "Qwen2.5 72B Instruct",
            "provider": "qwen",
            "prompt_price": 1.2e-07,
            "completion_price": 3.9e-07,
            "context_length": 32768,
        },
        "openai/gpt-4o-mini": {
            "model_name": "OpenAI: GPT-4o-mini",
            "provider": "openai",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 128000,
        },
        "cognitivecomputations/dolphin-mistral-24b-venice-edition:free": {
            "model_name": "Venice: Uncensored (free)",
            "provider": "cognitivecomputations",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 32768,
        },
        "allenai/olmo-2-0325-32b-instruct": {
            "model_name": "AllenAI: Olmo 2 32B Instruct",
            "provider": "allenai",
            "prompt_price": 5e-08,
            "completion_price": 2e-07,
            "context_length": 128000,
        },
        "cohere/command-r-08-2024": {
            "model_name": "Cohere: Command R (08-2024)",
            "provider": "cohere",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 128000,
        },
        "google/gemma-3n-e4b-it:free": {
            "model_name": "Google: Gemma 3n 4B (free)",
            "provider": "google",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 8192,
        },
        "qwen/qwen3-235b-a22b-2507": {
            "model_name": "Qwen: Qwen3 235B A22B Instruct 2507",
            "provider": "qwen",
            "prompt_price": 7.1e-08,
            "completion_price": 1e-07,
            "context_length": 262144,
        },
        "qwen/qwen3-vl-32b-instruct": {
            "model_name": "Qwen: Qwen3 VL 32B Instruct",
            "provider": "qwen",
            "prompt_price": 1.04e-07,
            "completion_price": 4.16e-07,
            "context_length": 131072,
        },
        "openrouter/auto": {
            "model_name": "Auto Router",
            "provider": "openrouter",
            "prompt_price": -1.0,
            "completion_price": -1.0,
            "context_length": 2000000,
        },
        "thedrummer/skyfall-36b-v2": {
            "model_name": "TheDrummer: Skyfall 36B V2",
            "provider": "thedrummer",
            "prompt_price": 5.5e-07,
            "completion_price": 8e-07,
            "context_length": 32768,
        },
        "z-ai/glm-4-32b": {
            "model_name": "Z.ai: GLM 4 32B ",
            "provider": "z-ai",
            "prompt_price": 1e-07,
            "completion_price": 1e-07,
            "context_length": 128000,
        },
        "qwen/qwen-2.5-coder-32b-instruct": {
            "model_name": "Qwen2.5 Coder 32B Instruct",
            "provider": "qwen",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 32768,
        },
        "qwen/qwq-32b": {
            "model_name": "Qwen: QwQ 32B",
            "provider": "qwen",
            "prompt_price": 1.5e-07,
            "completion_price": 4e-07,
            "context_length": 32768,
        },
        "z-ai/glm-4.5-air": {
            "model_name": "Z.ai: GLM 4.5 Air",
            "provider": "z-ai",
            "prompt_price": 1.3e-07,
            "completion_price": 8.5e-07,
            "context_length": 131072,
        },
        "openai/gpt-oss-120b": {
            "model_name": "OpenAI: gpt-oss-120b",
            "provider": "openai",
            "prompt_price": 3.9e-08,
            "completion_price": 1.9e-07,
            "context_length": 131072,
        },
        "nvidia/nemotron-nano-12b-v2-vl": {
            "model_name": "NVIDIA: Nemotron Nano 12B 2 VL",
            "provider": "nvidia",
            "prompt_price": 7e-08,
            "completion_price": 2e-07,
            "context_length": 131072,
        },
        "deepseek/deepseek-v3.1-terminus": {
            "model_name": "DeepSeek: DeepSeek V3.1 Terminus",
            "provider": "deepseek",
            "prompt_price": 2.1e-07,
            "completion_price": 7.9e-07,
            "context_length": 163840,
        },
        "google/gemma-3-27b-it": {
            "model_name": "Google: Gemma 3 27B",
            "provider": "google",
            "prompt_price": 4e-08,
            "completion_price": 1.5e-07,
            "context_length": 128000,
        },
        "deepseek/deepseek-r1-distill-qwen-32b": {
            "model_name": "DeepSeek: R1 Distill Qwen 32B",
            "provider": "deepseek",
            "prompt_price": 2.9e-07,
            "completion_price": 2.9e-07,
            "context_length": 32768,
        },
        "meta-llama/llama-3.3-70b-instruct": {
            "model_name": "Meta: Llama 3.3 70B Instruct",
            "provider": "meta-llama",
            "prompt_price": 1e-07,
            "completion_price": 3.2e-07,
            "context_length": 131072,
        },
        "arcee-ai/trinity-large-preview:free": {
            "model_name": "Arcee AI: Trinity Large Preview (free)",
            "provider": "arcee-ai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131000,
        },
        "amazon/nova-lite-v1": {
            "model_name": "Amazon: Nova Lite 1.0",
            "provider": "amazon",
            "prompt_price": 6e-08,
            "completion_price": 2.4e-07,
            "context_length": 300000,
        },
        "meituan/longcat-flash-chat": {
            "model_name": "Meituan: LongCat Flash Chat",
            "provider": "meituan",
            "prompt_price": 2e-07,
            "completion_price": 8e-07,
            "context_length": 131072,
        },
        "deepseek/deepseek-v3.1-terminus:exacto": {
            "model_name": "DeepSeek: DeepSeek V3.1 Terminus (exacto)",
            "provider": "deepseek",
            "prompt_price": 2.1e-07,
            "completion_price": 7.9e-07,
            "context_length": 163840,
        },
        "openai/gpt-oss-120b:exacto": {
            "model_name": "OpenAI: gpt-oss-120b (exacto)",
            "provider": "openai",
            "prompt_price": 3.9e-08,
            "completion_price": 1.9e-07,
            "context_length": 131072,
        },
        "arcee-ai/trinity-mini": {
            "model_name": "Arcee AI: Trinity Mini",
            "provider": "arcee-ai",
            "prompt_price": 4.5e-08,
            "completion_price": 1.5e-07,
            "context_length": 131072,
        },
        "sao10k/l3.3-euryale-70b": {
            "model_name": "Sao10K: Llama 3.3 Euryale 70B",
            "provider": "sao10k",
            "prompt_price": 6.5e-07,
            "completion_price": 7.5e-07,
            "context_length": 131072,
        },
        "baidu/ernie-4.5-21b-a3b": {
            "model_name": "Baidu: ERNIE 4.5 21B A3B",
            "provider": "baidu",
            "prompt_price": 7e-08,
            "completion_price": 2.8e-07,
            "context_length": 120000,
        },
        "qwen/qwen3-vl-30b-a3b-instruct": {
            "model_name": "Qwen: Qwen3 VL 30B A3B Instruct",
            "provider": "qwen",
            "prompt_price": 1.3e-07,
            "completion_price": 5.2e-07,
            "context_length": 131072,
        },
        "deepseek/deepseek-r1-distill-llama-70b": {
            "model_name": "DeepSeek: R1 Distill Llama 70B",
            "provider": "deepseek",
            "prompt_price": 7e-07,
            "completion_price": 8e-07,
            "context_length": 131072,
        },
        "mistralai/mistral-small-3.2-24b-instruct": {
            "model_name": "Mistral: Mistral Small 3.2 24B",
            "provider": "mistralai",
            "prompt_price": 6e-08,
            "completion_price": 1.8e-07,
            "context_length": 131072,
        },
        "deepseek/deepseek-chat": {
            "model_name": "DeepSeek: DeepSeek V3",
            "provider": "deepseek",
            "prompt_price": 3.2e-07,
            "completion_price": 8.9e-07,
            "context_length": 163840,
        },
        "eleutherai/llemma_7b": {
            "model_name": "EleutherAI: Llemma 7b",
            "provider": "eleutherai",
            "prompt_price": 8e-07,
            "completion_price": 1.2e-06,
            "context_length": 4096,
        },
        "qwen/qwen3-coder-flash": {
            "model_name": "Qwen: Qwen3 Coder Flash",
            "provider": "qwen",
            "prompt_price": 3e-07,
            "completion_price": 1.5e-06,
            "context_length": 1000000,
        },
        "google/gemma-3n-e4b-it": {
            "model_name": "Google: Gemma 3n 4B",
            "provider": "google",
            "prompt_price": 2e-08,
            "completion_price": 4e-08,
            "context_length": 32768,
        },
        "baidu/ernie-4.5-300b-a47b": {
            "model_name": "Baidu: ERNIE 4.5 300B A47B ",
            "provider": "baidu",
            "prompt_price": 2.8e-07,
            "completion_price": 1.1e-06,
            "context_length": 123000,
        },
        "alibaba/tongyi-deepresearch-30b-a3b": {
            "model_name": "Tongyi DeepResearch 30B A3B",
            "provider": "alibaba",
            "prompt_price": 9e-08,
            "completion_price": 4.5e-07,
            "context_length": 131072,
        },
        "thedrummer/unslopnemo-12b": {
            "model_name": "TheDrummer: UnslopNemo 12B",
            "provider": "thedrummer",
            "prompt_price": 4e-07,
            "completion_price": 4e-07,
            "context_length": 32768,
        },
        "opengvlab/internvl3-78b": {
            "model_name": "OpenGVLab: InternVL3 78B",
            "provider": "opengvlab",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 32768,
        },
        "qwen/qwen-2.5-7b-instruct": {
            "model_name": "Qwen: Qwen2.5 7B Instruct",
            "provider": "qwen",
            "prompt_price": 4e-08,
            "completion_price": 1e-07,
            "context_length": 32768,
        },
        "bytedance-seed/seed-1.6-flash": {
            "model_name": "ByteDance Seed: Seed 1.6 Flash",
            "provider": "bytedance-seed",
            "prompt_price": 7.5e-08,
            "completion_price": 3e-07,
            "context_length": 262144,
        },
        "qwen/qwen3-235b-a22b-thinking-2507": {
            "model_name": "Qwen: Qwen3 235B A22B Thinking 2507",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "essentialai/rnj-1-instruct": {
            "model_name": "EssentialAI: Rnj 1 Instruct",
            "provider": "essentialai",
            "prompt_price": 1.5e-07,
            "completion_price": 1.5e-07,
            "context_length": 32768,
        },
        "qwen/qwen-2.5-vl-7b-instruct": {
            "model_name": "Qwen: Qwen2.5-VL 7B Instruct",
            "provider": "qwen",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 32768,
        },
        "thedrummer/rocinante-12b": {
            "model_name": "TheDrummer: Rocinante 12B",
            "provider": "thedrummer",
            "prompt_price": 1.7e-07,
            "completion_price": 4.3e-07,
            "context_length": 32768,
        },
        "mistralai/mixtral-8x7b-instruct": {
            "model_name": "Mistral: Mixtral 8x7B Instruct",
            "provider": "mistralai",
            "prompt_price": 5.4e-07,
            "completion_price": 5.4e-07,
            "context_length": 32768,
        },
        "prime-intellect/intellect-3": {
            "model_name": "Prime Intellect: INTELLECT-3",
            "provider": "prime-intellect",
            "prompt_price": 2e-07,
            "completion_price": 1.1e-06,
            "context_length": 131072,
        },
        "mistralai/ministral-3b-2512": {
            "model_name": "Mistral: Ministral 3 3B 2512",
            "provider": "mistralai",
            "prompt_price": 1e-07,
            "completion_price": 1e-07,
            "context_length": 131072,
        },
        "qwen/qwen3-vl-30b-a3b-thinking": {
            "model_name": "Qwen: Qwen3 VL 30B A3B Thinking",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "qwen/qwen3-vl-8b-thinking": {
            "model_name": "Qwen: Qwen3 VL 8B Thinking",
            "provider": "qwen",
            "prompt_price": 1.17e-07,
            "completion_price": 1.365e-06,
            "context_length": 131072,
        },
        "openai/gpt-oss-120b:free": {
            "model_name": "OpenAI: gpt-oss-120b (free)",
            "provider": "openai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "nvidia/llama-3.3-nemotron-super-49b-v1.5": {
            "model_name": "NVIDIA: Llama 3.3 Nemotron Super 49B V1.5",
            "provider": "nvidia",
            "prompt_price": 1e-07,
            "completion_price": 4e-07,
            "context_length": 131072,
        },
        "meta-llama/llama-3.1-70b-instruct": {
            "model_name": "Meta: Llama 3.1 70B Instruct",
            "provider": "meta-llama",
            "prompt_price": 4e-07,
            "completion_price": 4e-07,
            "context_length": 131072,
        },
        "deepseek/deepseek-v3.2-speciale": {
            "model_name": "DeepSeek: DeepSeek V3.2 Speciale",
            "provider": "deepseek",
            "prompt_price": 4e-07,
            "completion_price": 1.2e-06,
            "context_length": 163840,
        },
        "openai/gpt-5-nano": {
            "model_name": "OpenAI: GPT-5 Nano",
            "provider": "openai",
            "prompt_price": 5e-08,
            "completion_price": 4e-07,
            "context_length": 400000,
        },
        "qwen/qwen3-vl-235b-a22b-instruct": {
            "model_name": "Qwen: Qwen3 VL 235B A22B Instruct",
            "provider": "qwen",
            "prompt_price": 2e-07,
            "completion_price": 8.8e-07,
            "context_length": 262144,
        },
        "qwen/qwen3-30b-a3b-instruct-2507": {
            "model_name": "Qwen: Qwen3 30B A3B Instruct 2507",
            "provider": "qwen",
            "prompt_price": 9e-08,
            "completion_price": 3e-07,
            "context_length": 262144,
        },
        "arcee-ai/spotlight": {
            "model_name": "Arcee AI: Spotlight",
            "provider": "arcee-ai",
            "prompt_price": 1.8e-07,
            "completion_price": 1.8e-07,
            "context_length": 131072,
        },
        "qwen/qwen3-30b-a3b": {
            "model_name": "Qwen: Qwen3 30B A3B",
            "provider": "qwen",
            "prompt_price": 8e-08,
            "completion_price": 2.8e-07,
            "context_length": 40960,
        },
        "nvidia/nemotron-3-nano-30b-a3b:free": {
            "model_name": "NVIDIA: Nemotron 3 Nano 30B A3B (free)",
            "provider": "nvidia",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 256000,
        },
        "meta-llama/llama-3.1-8b-instruct": {
            "model_name": "Meta: Llama 3.1 8B Instruct",
            "provider": "meta-llama",
            "prompt_price": 2e-08,
            "completion_price": 5e-08,
            "context_length": 16384,
        },
        "nousresearch/hermes-2-pro-llama-3-8b": {
            "model_name": "NousResearch: Hermes 2 Pro - Llama-3 8B",
            "provider": "nousresearch",
            "prompt_price": 1.4e-07,
            "completion_price": 1.4e-07,
            "context_length": 8192,
        },
        "qwen/qwen3-coder-next": {
            "model_name": "Qwen: Qwen3 Coder Next",
            "provider": "qwen",
            "prompt_price": 1.2e-07,
            "completion_price": 7.5e-07,
            "context_length": 262144,
        },
        "nex-agi/deepseek-v3.1-nex-n1": {
            "model_name": "Nex AGI: DeepSeek V3.1 Nex N1",
            "provider": "nex-agi",
            "prompt_price": 2.7e-07,
            "completion_price": 1e-06,
            "context_length": 131072,
        },
        "x-ai/grok-4.1-fast": {
            "model_name": "xAI: Grok 4.1 Fast",
            "provider": "x-ai",
            "prompt_price": 2e-07,
            "completion_price": 5e-07,
            "context_length": 2000000,
        },
        "meta-llama/llama-4-scout": {
            "model_name": "Meta: Llama 4 Scout",
            "provider": "meta-llama",
            "prompt_price": 8e-08,
            "completion_price": 3e-07,
            "context_length": 327680,
        },
        "tencent/hunyuan-a13b-instruct": {
            "model_name": "Tencent: Hunyuan A13B Instruct",
            "provider": "tencent",
            "prompt_price": 1.4e-07,
            "completion_price": 5.7e-07,
            "context_length": 131072,
        },
        "meta-llama/llama-3.3-70b-instruct:free": {
            "model_name": "Meta: Llama 3.3 70B Instruct (free)",
            "provider": "meta-llama",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 128000,
        },
        "qwen/qwen3-next-80b-a3b-instruct:free": {
            "model_name": "Qwen: Qwen3 Next 80B A3B Instruct (free)",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 262144,
        },
        "mancer/weaver": {
            "model_name": "Mancer: Weaver (alpha)",
            "provider": "mancer",
            "prompt_price": 7.5e-07,
            "completion_price": 1e-06,
            "context_length": 8000,
        },
        "qwen/qwen3-14b": {
            "model_name": "Qwen: Qwen3 14B",
            "provider": "qwen",
            "prompt_price": 6e-08,
            "completion_price": 2.4e-07,
            "context_length": 40960,
        },
        "sao10k/l3-lunaris-8b": {
            "model_name": "Sao10K: Llama 3 8B Lunaris",
            "provider": "sao10k",
            "prompt_price": 4e-08,
            "completion_price": 5e-08,
            "context_length": 8192,
        },
        "x-ai/grok-3-mini-beta": {
            "model_name": "xAI: Grok 3 Mini Beta",
            "provider": "x-ai",
            "prompt_price": 3e-07,
            "completion_price": 5e-07,
            "context_length": 131072,
        },
        "liquid/lfm-2.5-1.2b-instruct:free": {
            "model_name": "LiquidAI: LFM2.5-1.2B-Instruct (free)",
            "provider": "liquid",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 32768,
        },
        "liquid/lfm-2.2-6b": {
            "model_name": "LiquidAI: LFM2-2.6B",
            "provider": "liquid",
            "prompt_price": 1e-08,
            "completion_price": 2e-08,
            "context_length": 32768,
        },
        "amazon/nova-micro-v1": {
            "model_name": "Amazon: Nova Micro 1.0",
            "provider": "amazon",
            "prompt_price": 3.5e-08,
            "completion_price": 1.4e-07,
            "context_length": 128000,
        },
        "google/gemma-3-4b-it:free": {
            "model_name": "Google: Gemma 3 4B (free)",
            "provider": "google",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 32768,
        },
        "mistralai/mistral-saba": {
            "model_name": "Mistral: Saba",
            "provider": "mistralai",
            "prompt_price": 2e-07,
            "completion_price": 6e-07,
            "context_length": 32768,
        },
        "mistralai/mistral-small-3.1-24b-instruct": {
            "model_name": "Mistral: Mistral Small 3.1 24B",
            "provider": "mistralai",
            "prompt_price": 3.5e-07,
            "completion_price": 5.6e-07,
            "context_length": 128000,
        },
        "tngtech/deepseek-r1t2-chimera": {
            "model_name": "TNG: DeepSeek R1T2 Chimera",
            "provider": "tngtech",
            "prompt_price": 2.5e-07,
            "completion_price": 8.5e-07,
            "context_length": 163840,
        },
        "deepseek/deepseek-chat-v3-0324": {
            "model_name": "DeepSeek: DeepSeek V3 0324",
            "provider": "deepseek",
            "prompt_price": 1.9e-07,
            "completion_price": 8.7e-07,
            "context_length": 163840,
        },
        "inception/mercury": {
            "model_name": "Inception: Mercury",
            "provider": "inception",
            "prompt_price": 2.5e-07,
            "completion_price": 1e-06,
            "context_length": 128000,
        },
        "openrouter/minimax/minimax-m2.5": {
            "model_name": "openrouter/minimax/minimax-m2.5",
            "provider": "openrouter",
            "prompt_price": 0.000002,
            "completion_price": 0.000006,
            "context_length": 8192,
        },
        "meta-llama/llama-guard-3-8b": {
            "model_name": "Llama Guard 3 8B",
            "provider": "meta-llama",
            "prompt_price": 2e-08,
            "completion_price": 6e-08,
            "context_length": 131072,
        },
        "thedrummer/cydonia-24b-v4.1": {
            "model_name": "TheDrummer: Cydonia 24B V4.1",
            "provider": "thedrummer",
            "prompt_price": 3e-07,
            "completion_price": 5e-07,
            "context_length": 131072,
        },
        "google/gemma-3-4b-it": {
            "model_name": "Google: Gemma 3 4B",
            "provider": "google",
            "prompt_price": 4e-08,
            "completion_price": 8e-08,
            "context_length": 131072,
        },
        "meta-llama/llama-3-8b-instruct": {
            "model_name": "Meta: Llama 3 8B Instruct",
            "provider": "meta-llama",
            "prompt_price": 3e-08,
            "completion_price": 4e-08,
            "context_length": 8192,
        },
        "undi95/remm-slerp-l2-13b": {
            "model_name": "ReMM SLERP 13B",
            "provider": "undi95",
            "prompt_price": 4.5e-07,
            "completion_price": 6.5e-07,
            "context_length": 6144,
        },
        "google/gemma-3-12b-it:free": {
            "model_name": "Google: Gemma 3 12B (free)",
            "provider": "google",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 32768,
        },
        "x-ai/grok-4-fast": {
            "model_name": "xAI: Grok 4 Fast",
            "provider": "x-ai",
            "prompt_price": 2e-07,
            "completion_price": 5e-07,
            "context_length": 2000000,
        },
        "nvidia/nemotron-3-nano-30b-a3b": {
            "model_name": "NVIDIA: Nemotron 3 Nano 30B A3B",
            "provider": "nvidia",
            "prompt_price": 5e-08,
            "completion_price": 2e-07,
            "context_length": 262144,
        },
        "anthropic/claude-3-haiku": {
            "model_name": "Anthropic: Claude 3 Haiku",
            "provider": "anthropic",
            "prompt_price": 2.5e-07,
            "completion_price": 1.25e-06,
            "context_length": 200000,
        },
        "mistralai/mistral-7b-instruct-v0.2": {
            "model_name": "Mistral: Mistral 7B Instruct v0.2",
            "provider": "mistralai",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 32768,
        },
        "google/gemini-2.0-flash-001": {
            "model_name": "Google: Gemini 2.0 Flash",
            "provider": "google",
            "prompt_price": 1e-07,
            "completion_price": 4e-07,
            "context_length": 1048576,
        },
        "baidu/ernie-4.5-vl-424b-a47b": {
            "model_name": "Baidu: ERNIE 4.5 VL 424B A47B ",
            "provider": "baidu",
            "prompt_price": 4.2e-07,
            "completion_price": 1.25e-06,
            "context_length": 123000,
        },
        "allenai/olmo-3-7b-instruct": {
            "model_name": "AllenAI: Olmo 3 7B Instruct",
            "provider": "allenai",
            "prompt_price": 1e-07,
            "completion_price": 2e-07,
            "context_length": 65536,
        },
        "microsoft/wizardlm-2-8x22b": {
            "model_name": "WizardLM-2 8x22B",
            "provider": "microsoft",
            "prompt_price": 6.2e-07,
            "completion_price": 6.2e-07,
            "context_length": 65535,
        },
        "allenai/olmo-3.1-32b-think": {
            "model_name": "AllenAI: Olmo 3.1 32B Think",
            "provider": "allenai",
            "prompt_price": 1.5e-07,
            "completion_price": 5e-07,
            "context_length": 65536,
        },
        "minimax/minimax-m2": {
            "model_name": "MiniMax: MiniMax M2",
            "provider": "minimax",
            "prompt_price": 2.55e-07,
            "completion_price": 1e-06,
            "context_length": 196608,
        },
        "xiaomi/mimo-v2-flash": {
            "model_name": "Xiaomi: MiMo-V2-Flash",
            "provider": "xiaomi",
            "prompt_price": 9e-08,
            "completion_price": 2.9e-07,
            "context_length": 262144,
        },
        "qwen/qwen3-coder": {
            "model_name": "Qwen: Qwen3 Coder 480B A35B",
            "provider": "qwen",
            "prompt_price": 2.2e-07,
            "completion_price": 1e-06,
            "context_length": 262144,
        },
        "openai/gpt-4.1-mini": {
            "model_name": "OpenAI: GPT-4.1 Mini",
            "provider": "openai",
            "prompt_price": 4e-07,
            "completion_price": 1.6e-06,
            "context_length": 1047576,
        },
        "openai/gpt-oss-20b": {
            "model_name": "OpenAI: gpt-oss-20b",
            "provider": "openai",
            "prompt_price": 3e-08,
            "completion_price": 1.4e-07,
            "context_length": 131072,
        },
        "mistralai/devstral-small": {
            "model_name": "Mistral: Devstral Small 1.1",
            "provider": "mistralai",
            "prompt_price": 1e-07,
            "completion_price": 3e-07,
            "context_length": 131072,
        },
        "nousresearch/hermes-3-llama-3.1-70b": {
            "model_name": "Nous: Hermes 3 70B Instruct",
            "provider": "nousresearch",
            "prompt_price": 3e-07,
            "completion_price": 3e-07,
            "context_length": 65536,
        },
        "arcee-ai/trinity-mini:free": {
            "model_name": "Arcee AI: Trinity Mini (free)",
            "provider": "arcee-ai",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "minimax/minimax-m2.1": {
            "model_name": "MiniMax: MiniMax M2.1",
            "provider": "minimax",
            "prompt_price": 2.7e-07,
            "completion_price": 9.5e-07,
            "context_length": 196608,
        },
        "arcee-ai/virtuoso-large": {
            "model_name": "Arcee AI: Virtuoso Large",
            "provider": "arcee-ai",
            "prompt_price": 7.5e-07,
            "completion_price": 1.2e-06,
            "context_length": 131072,
        },
        "meta-llama/llama-3.2-3b-instruct:free": {
            "model_name": "Meta: Llama 3.2 3B Instruct (free)",
            "provider": "meta-llama",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "qwen/qwen3-8b": {
            "model_name": "Qwen: Qwen3 8B",
            "provider": "qwen",
            "prompt_price": 5e-08,
            "completion_price": 4e-07,
            "context_length": 32000,
        },
        "nousresearch/hermes-4-70b": {
            "model_name": "Nous: Hermes 4 70B",
            "provider": "nousresearch",
            "prompt_price": 1.3e-07,
            "completion_price": 4e-07,
            "context_length": 131072,
        },
        "sao10k/l3.1-euryale-70b": {
            "model_name": "Sao10K: Llama 3.1 Euryale 70B v2.2",
            "provider": "sao10k",
            "prompt_price": 6.5e-07,
            "completion_price": 7.5e-07,
            "context_length": 32768,
        },
        "baidu/ernie-4.5-21b-a3b-thinking": {
            "model_name": "Baidu: ERNIE 4.5 21B A3B Thinking",
            "provider": "baidu",
            "prompt_price": 7e-08,
            "completion_price": 2.8e-07,
            "context_length": 131072,
        },
        "google/gemini-2.0-flash-lite-001": {
            "model_name": "Google: Gemini 2.0 Flash Lite",
            "provider": "google",
            "prompt_price": 7.5e-08,
            "completion_price": 3e-07,
            "context_length": 1048576,
        },
        "allenai/olmo-3-7b-think": {
            "model_name": "AllenAI: Olmo 3 7B Think",
            "provider": "allenai",
            "prompt_price": 1.2e-07,
            "completion_price": 2e-07,
            "context_length": 65536,
        },
        "deepseek/deepseek-v3.2": {
            "model_name": "DeepSeek: DeepSeek V3.2",
            "provider": "deepseek",
            "prompt_price": 2.5e-07,
            "completion_price": 4e-07,
            "context_length": 163840,
        },
        "minimax/minimax-01": {
            "model_name": "MiniMax: MiniMax-01",
            "provider": "minimax",
            "prompt_price": 2e-07,
            "completion_price": 1.1e-06,
            "context_length": 1000192,
        },
        "qwen/qwen2.5-vl-32b-instruct": {
            "model_name": "Qwen: Qwen2.5 VL 32B Instruct",
            "provider": "qwen",
            "prompt_price": 2e-07,
            "completion_price": 6e-07,
            "context_length": 128000,
        },
        "morph/morph-v3-fast": {
            "model_name": "Morph: Morph V3 Fast",
            "provider": "morph",
            "prompt_price": 8e-07,
            "completion_price": 1.2e-06,
            "context_length": 81920,
        },
        "qwen/qwen3-coder-30b-a3b-instruct": {
            "model_name": "Qwen: Qwen3 Coder 30B A3B Instruct",
            "provider": "qwen",
            "prompt_price": 7e-08,
            "completion_price": 2.7e-07,
            "context_length": 160000,
        },
        "google/gemini-2.5-flash-lite": {
            "model_name": "Google: Gemini 2.5 Flash Lite",
            "provider": "google",
            "prompt_price": 1e-07,
            "completion_price": 4e-07,
            "context_length": 1048576,
        },
        "qwen/qwen3-vl-235b-a22b-thinking": {
            "model_name": "Qwen: Qwen3 VL 235B A22B Thinking",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 131072,
        },
        "z-ai/glm-4.7-flash": {
            "model_name": "Z.ai: GLM 4.7 Flash",
            "provider": "z-ai",
            "prompt_price": 6e-08,
            "completion_price": 4e-07,
            "context_length": 202752,
        },
        "mistralai/ministral-8b-2512": {
            "model_name": "Mistral: Ministral 3 8B 2512",
            "provider": "mistralai",
            "prompt_price": 1.5e-07,
            "completion_price": 1.5e-07,
            "context_length": 262144,
        },
        "qwen/qwen3-4b:free": {
            "model_name": "Qwen: Qwen3 4B (free)",
            "provider": "qwen",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 40960,
        },
        "qwen/qwen-plus": {
            "model_name": "Qwen: Qwen-Plus",
            "provider": "qwen",
            "prompt_price": 4e-07,
            "completion_price": 1.2e-06,
            "context_length": 1000000,
        },
        "meta-llama/llama-guard-2-8b": {
            "model_name": "Meta: LlamaGuard 2 8B",
            "provider": "meta-llama",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 8192,
        },
        "deepseek/deepseek-v3.2-exp": {
            "model_name": "DeepSeek: DeepSeek V3.2 Exp",
            "provider": "deepseek",
            "prompt_price": 2.7e-07,
            "completion_price": 4.1e-07,
            "context_length": 163840,
        },
        "perplexity/sonar": {
            "model_name": "Perplexity: Sonar",
            "provider": "perplexity",
            "prompt_price": 1e-06,
            "completion_price": 1e-06,
            "context_length": 127072,
        },
        "openrouter/free": {
            "model_name": "Free Models Router",
            "provider": "openrouter",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 200000,
        },
        "alfredpros/codellama-7b-instruct-solidity": {
            "model_name": "AlfredPros: CodeLLaMa 7B Instruct Solidity",
            "provider": "alfredpros",
            "prompt_price": 8e-07,
            "completion_price": 1.2e-06,
            "context_length": 4096,
        },
        "qwen/qwen3-32b": {
            "model_name": "Qwen: Qwen3 32B",
            "provider": "qwen",
            "prompt_price": 8e-08,
            "completion_price": 2.4e-07,
            "context_length": 40960,
        },
        "mistralai/mistral-7b-instruct-v0.3": {
            "model_name": "Mistral: Mistral 7B Instruct v0.3",
            "provider": "mistralai",
            "prompt_price": 2e-07,
            "completion_price": 2e-07,
            "context_length": 32768,
        },
        "meta-llama/llama-4-maverick": {
            "model_name": "Meta: Llama 4 Maverick",
            "provider": "meta-llama",
            "prompt_price": 1.5e-07,
            "completion_price": 6e-07,
            "context_length": 1048576,
        },
        "qwen/qwen-vl-plus": {
            "model_name": "Qwen: Qwen VL Plus",
            "provider": "qwen",
            "prompt_price": 2.1e-07,
            "completion_price": 6.3e-07,
            "context_length": 131072,
        },
        "liquid/lfm-2.5-1.2b-thinking:free": {
            "model_name": "LiquidAI: LFM2.5-1.2B-Thinking (free)",
            "provider": "liquid",
            "prompt_price": 0.0,
            "completion_price": 0.0,
            "context_length": 32768,
        },
        "inception/mercury-coder": {
            "model_name": "Inception: Mercury Coder",
            "provider": "inception",
            "prompt_price": 2.5e-07,
            "completion_price": 1e-06,
            "context_length": 128000,
        },
        "meta-llama/llama-guard-4-12b": {
            "model_name": "Meta: Llama Guard 4 12B",
            "provider": "meta-llama",
            "prompt_price": 1.8e-07,
            "completion_price": 1.8e-07,
            "context_length": 163840,
        },
        "microsoft/phi-4": {
            "model_name": "Microsoft: Phi 4",
            "provider": "microsoft",
            "prompt_price": 6e-08,
            "completion_price": 1.4e-07,
            "context_length": 16384,
        },
        "qwen/qwen3-next-80b-a3b-instruct": {
            "model_name": "Qwen: Qwen3 Next 80B A3B Instruct",
            "provider": "qwen",
            "prompt_price": 9e-08,
            "completion_price": 1.1e-06,
            "context_length": 262144,
        },
        "liquid/lfm2-8b-a1b": {
            "model_name": "LiquidAI: LFM2-8B-A1B",
            "provider": "liquid",
            "prompt_price": 1e-08,
            "completion_price": 2e-08,
            "context_length": 32768,
        },
        "qwen/qwen-turbo": {
            "model_name": "Qwen: Qwen-Turbo",
            "provider": "qwen",
            "prompt_price": 5e-08,
            "completion_price": 2e-07,
            "context_length": 131072,
        },
    }
    def __init__(self, db: AsyncSession):
        self.db = db
    
    def calculate_credits(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model_id: str,
    ) -> int:
        """
        计算积分消耗
        
        Args:
            prompt_tokens: 输入 token 数量
            completion_tokens: 输出 token 数量
            model_id: 模型 ID (如 "qwen/qwen3.5-plus-02-15")
        
        Returns:
            消耗的积分数量 (整数，向上取整)
        """
        # 获取模型定价
        pricing = self.DEFAULT_PRICING.get(model_id)
        if not pricing:
            # 未知模型，使用默认低价
            pricing = {
                "prompt_price": 0.000005,  # $5/M (Safe Fallback)
                "completion_price": 0.000015,  # $15/M (Safe Fallback)
            }
        
        prompt_price = pricing["prompt_price"]
        completion_price = pricing["completion_price"]
        
        # 计算美元成本
        usd_cost = (prompt_tokens * prompt_price) + (completion_tokens * completion_price)
        
        # 转换为积分
        cny_cost = usd_cost * USD_TO_CNY
        credits = cny_cost * CREDITS_PER_CNY
        
        # 向上取整，最少 1 积分
        import math
        return max(1, math.ceil(credits))
    
    def get_pricing_info(self, model_id: str) -> Dict[str, Any]:
        """获取模型定价信息"""
        pricing = self.DEFAULT_PRICING.get(model_id, {
            "model_name": model_id,
            "provider": "unknown",
            "prompt_price": 0.000001,
            "completion_price": 0.000003,
            "context_length": 4096,
        })
        
        return {
            "model_id": model_id,
            "model_name": pricing["model_name"],
            "provider": pricing["provider"],
            "prompt_price_per_million": pricing["prompt_price"] * 1_000_000,
            "completion_price_per_million": pricing["completion_price"] * 1_000_000,
            "context_length": pricing.get("context_length", 4096),
        }
    
    async def deduct_tokens(
        self,
        user_id: str,
        prompt_tokens: int,
        completion_tokens: int,
        model_id: str,
        reason: str = "chat_generation",
        project_id: Optional[str] = None,
        message_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        扣除用户 token 并记录详细流水
        
        Returns:
            {
                "success": bool,
                "credits_deducted": int,
                "balance_after": int,
                "error": Optional[str]
            }
        """
        # 计算积分
        credits = self.calculate_credits(prompt_tokens, completion_tokens, model_id)
        
        # 获取用户当前余额
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            return {"success": False, "error": "User not found"}
        
        if user.credits_balance < credits:
            return {
                "success": False,
                "error": "Insufficient credits",
                "credits_needed": credits,
                "balance": user.credits_balance,
            }
        
        # 扣减积分
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(
                credits_balance=User.credits_balance - credits,
                credits_used=User.credits_used + credits,
            )
        )
        await self.db.execute(stmt)
        
        # 创建详细流水记录
        transaction = Transaction(
            user_id=user_id,
            amount=-credits,
            reason=reason,
            # 新增字段（需要更新 Transaction 模型）
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            model_id=model_id,
            project_id=project_id,
            message_id=message_id,
        )
        self.db.add(transaction)
        await self.db.commit()
        
        return {
            "success": True,
            "credits_deducted": credits,
            "balance_after": user.credits_balance - credits,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "model_id": model_id,
        }
    
    async def get_user_usage(
        self,
        user_id: str,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """获取用户消费记录"""
        from sqlalchemy import desc
        
        result = await self.db.execute(
            select(Transaction)
            .where(Transaction.user_id == user_id)
            .order_by(desc(Transaction.created_at))
            .limit(limit)
        )
        transactions = result.scalars().all()
        
        # 计算总消耗
        total_credits_used = sum(
            abs(t.amount) for t in transactions if t.amount < 0
        )
        total_prompt_tokens = sum(
            t.prompt_tokens or 0 for t in transactions
        )
        total_completion_tokens = sum(
            t.completion_tokens or 0 for t in transactions
        )
        
        return {
            "total_credits_used": total_credits_used,
            "total_prompt_tokens": total_prompt_tokens,
            "total_completion_tokens": total_completion_tokens,
            "total_tokens": total_prompt_tokens + total_completion_tokens,
            "transactions": [
                {
                    "id": t.id,
                    "amount": t.amount,
                    "reason": t.reason,
                    "prompt_tokens": t.prompt_tokens,
                    "completion_tokens": t.completion_tokens,
                    "model_id": t.model_id,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                }
                for t in transactions
            ],
        }
    
    async def estimate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model_id: str,
    ) -> Dict[str, Any]:
        """预估消耗"""
        credits = self.calculate_credits(prompt_tokens, completion_tokens, model_id)
        pricing = self.get_pricing_info(model_id)
        
        return {
            "model_id": model_id,
            "model_name": pricing["model_name"],
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "estimated_credits": credits,
            "estimated_cny": credits / CREDITS_PER_CNY,
            "pricing": pricing,
        }


# 便捷函数
def get_model_pricing_list() -> list:
    """获取所有模型定价列表"""
    return [
        {
            "model_id": model_id,
            "model_name": data["model_name"],
            "provider": data["provider"],
            "prompt_price_per_million": data["prompt_price"] * 1_000_000,
            "completion_price_per_million": data["completion_price"] * 1_000_000,
            "context_length": data.get("context_length", 4096),
        }
        for model_id, data in TokenBillingService.DEFAULT_PRICING.items()
    ]
