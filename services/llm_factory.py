from typing import Optional, Literal
from langchain_openai import ChatOpenAI
from config import (
    OPENAI_API_KEY, 
    OPENAI_MODEL, 
    ANTHROPIC_API_KEY, 
    ANTHROPIC_MODEL,
    setup_logger
)

logger = setup_logger(__name__)

LLMProvider = Literal["openai", "anthropic"]


def create_llm(
    provider: LLMProvider = "openai",
    model: Optional[str] = None,
    temperature: float = 0.0,
    **kwargs
):
    if provider == "openai":
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured")
        
        model = model or OPENAI_MODEL
        logger.info(f"Creating OpenAI model: {model}")
        
        return ChatOpenAI(
            api_key=OPENAI_API_KEY,
            model=model,
            temperature=temperature,
            **kwargs
        )
    
    elif provider == "anthropic":
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not configured")
        
        from langchain_anthropic import ChatAnthropic
        
        model = model or "claude-3-5-sonnet-20241022"
        logger.info(f"Creating Anthropic client with model: {model}")
        
        return ChatAnthropic(
            api_key=ANTHROPIC_API_KEY,
            model=model,
            temperature=temperature,
            **kwargs
        )
    
    else:
        raise ValueError(f"Provider '{provider}' not suported.")