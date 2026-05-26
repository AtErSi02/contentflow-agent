from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END

from openai import OpenAI
from dotenv import load_dotenv

from agent.tools import (
    generate_titles_tool,
    generate_content_tool,
    generate_tags_tool,
    generate_keywords_tool
)

import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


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