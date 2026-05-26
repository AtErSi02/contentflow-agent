from openai import OpenAI
from dotenv import load_dotenv
import os
import streamlit as st

from agent.prompts import (
    TITLE_PROMPT,
    CONTENT_PROMPT,
    TAG_PROMPT,
    KEYWORD_PROMPT,
    FULL_REWRITE_PROMPT
)

from agent.platform_strategy import PLATFORM_STRATEGY


# =========================
# 安全的 API 配置（不依赖 load_dotenv）
# =========================
def get_api_key(key_name: str) -> str:
    """优先从 Streamlit Secrets 获取，其次从环境变量获取"""
    api_key = None
    
    # 1. 尝试从 Streamlit Secrets 获取
    try:
        if hasattr(st, 'secrets') and st.secrets and key_name in st.secrets:
            api_key = st.secrets[key_name]
    except:
        pass
    
    # 2. 如果还没有，尝试从环境变量获取
    if not api_key:
        api_key = os.getenv(key_name)
    
    return api_key

# 获取 API Key
OPENROUTER_API_KEY = get_api_key("OPENROUTER_API_KEY")

# 初始化客户端
if OPENROUTER_API_KEY:
    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )
else:
    client = None
    print("⚠️ Warning: OPENROUTER_API_KEY not found!")


# 标题 Tool
def generate_titles_tool(platform, style, product_info):

    prompt = TITLE_PROMPT.format(
        platform=platform,
        platform_strategy=PLATFORM_STRATEGY[platform],
        style=style,
        product_info=product_info
    )
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        extra_headers={
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "ContentFlow Agent"
        }
    )

    result = response.choices[0].message.content

    titles = result.split("\n")

    clean_titles = [t.strip() for t in titles if t.strip()]

    return clean_titles


# 正文 Tool
def generate_content_tool(
    platform,
    style,
    product_info,
    titles
):

    prompt = CONTENT_PROMPT.format(
        platform=platform,
        platform_strategy=PLATFORM_STRATEGY[platform],
        style=style,
        product_info=product_info,
        titles="\n".join(titles)
    )

    response = client.chat.completions.create(
        model="deepseek/deepseek-chat-v3-0324",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.8
    )

    return response.choices[0].message.content


# Tag Tool
def generate_tags_tool(platform, content):

    prompt = TAG_PROMPT.format(
        platform=platform,
        content=content
    )

    response = client.chat.completions.create(
        model="deepseek/deepseek-chat-v3-0324",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )

    result = response.choices[0].message.content

    tags = result.split("\n")

    clean_tags = [t.strip() for t in tags if t.strip()]

    return clean_tags


# Keyword Tool
def generate_keywords_tool(platform, content):

    prompt = KEYWORD_PROMPT.format(
        platform=platform,
        content=content
    )

    response = client.chat.completions.create(
        model="deepseek/deepseek-chat-v3-0324",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )

    result = response.choices[0].message.content

    keywords = result.split("\n")

    clean_keywords = [
        k.strip()
        for k in keywords
        if k.strip()
    ]

    return clean_keywords


# Full Rewrite Tool
def rewrite_full_package_tool(
    titles,
    content,
    hashtags,
    keywords,
    target_platform
):

    prompt = FULL_REWRITE_PROMPT.format(
        target_platform=target_platform,
        platform_strategy=PLATFORM_STRATEGY[target_platform],
        titles="\n".join(titles),
        content=content,
        hashtags=" ".join(hashtags),
        keywords=" | ".join(keywords)
    )

    response = client.chat.completions.create(
        model="deepseek/deepseek-chat-v3-0324",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.8
    )

    return response.choices[0].message.content