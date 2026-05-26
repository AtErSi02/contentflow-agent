from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END

from openai import OpenAI

from agent.tools import (
    generate_titles_tool,
    generate_content_tool,
    generate_tags_tool,
    generate_keywords_tool
)

import os

# =========================
# 安全的 API 客户端初始化（支持 Streamlit Cloud 和本地）
# =========================
def get_openrouter_client():
    """获取 OpenRouter 客户端，优先使用 Streamlit Secrets"""
    api_key = None
    
    # 1. 尝试从 Streamlit Secrets 获取（Cloud 环境）
    try:
        import streamlit as st
        if hasattr(st, 'secrets') and st.secrets:
            if "OPENROUTER_API_KEY" in st.secrets:
                api_key = st.secrets["OPENROUTER_API_KEY"]
                print("✅ Using OPENROUTER_API_KEY from Streamlit Secrets")
            elif "OPENAI_API_KEY" in st.secrets:
                api_key = st.secrets["OPENAI_API_KEY"]
                print("✅ Using OPENAI_API_KEY from Streamlit Secrets")
    except ImportError:
        pass
    except Exception as e:
        print(f"⚠️ Error reading Streamlit secrets: {e}")
    
    # 2. 从环境变量获取（本地或 Docker）
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
        if api_key:
            print("✅ Using API key from environment variable")
    
    # 3. 尝试从 .env 文件加载（本地开发）
    if not api_key:
        try:
            from dotenv import load_dotenv
            load_dotenv()
            api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
            if api_key:
                print("✅ Using API key from .env file")
        except ImportError:
            pass
        except Exception as e:
            print(f"⚠️ Error loading .env: {e}")
    
    # 如果还是没有，抛出清晰的错误信息
    if not api_key:
        raise ValueError(
            "❌ API key not found!\n\n"
            "Please configure your API key:\n"
            "  - For Streamlit Cloud: Add OPENROUTER_API_KEY in Settings → Secrets\n"
            "  - For local development: Create .env file with OPENROUTER_API_KEY=your_key\n"
            "  - Or set environment variable: export OPENROUTER_API_KEY=your_key"
        )
    
    # 创建客户端（支持 OpenRouter）
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    
    return OpenAI(
        api_key=api_key,
        base_url=base_url
    )

# 初始化客户端
client = get_openrouter_client()


# State
class ContentState(TypedDict):
    platform: str
    style: str
    product_info: str

    titles: List[str]
    content: str
    hashtags: List[str]
    keywords: List[str]


# Title Node
def generate_titles(state: ContentState):

    titles = generate_titles_tool(
        state["platform"],
        state["style"],
        state["product_info"]
    )

    return {
        "titles": titles
    }


# Content Node
def generate_content(state: ContentState):

    content = generate_content_tool(
        state["platform"],
        state["style"],
        state["product_info"],
        state["titles"]
    )

    return {
        "content": content
    }


# Tag Node
def generate_tags(state: ContentState):

    tags = generate_tags_tool(
        state["platform"],
        state["content"]
    )

    return {
        "hashtags": tags
    }

# Keyword Node
def generate_keywords(state: ContentState):

    keywords = generate_keywords_tool(
        state["platform"],
        state["content"]
    )

    return {
        "keywords": keywords
    }

# Graph
graph = StateGraph(ContentState)

graph.add_node("generate_titles", generate_titles)
graph.add_node("generate_content", generate_content)
graph.add_node("generate_tags", generate_tags)
graph.add_node("generate_keywords", generate_keywords)

graph.add_edge(START, "generate_titles")
graph.add_edge("generate_titles", "generate_content")
graph.add_edge("generate_content", "generate_tags")
graph.add_edge("generate_tags", "generate_keywords")
graph.add_edge("generate_keywords", END)

workflow = graph.compile()