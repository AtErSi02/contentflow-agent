import streamlit as st
from dotenv import load_dotenv
from datetime import datetime
import os

# =========================
# 安全的 API Key 配置（必须在所有其他导入之前）
# =========================
def setup_api_keys():
    """将 Streamlit Secrets 注入到环境变量"""
    try:
        # Streamlit Cloud 环境
        if hasattr(st, 'secrets') and st.secrets:
            # 将所有 secrets 注入到环境变量
            for key, value in st.secrets.items():
                os.environ[key] = value
                print(f"✅ Loaded secret: {key}")
            
            # 验证必要的 API key
            if "OPENROUTER_API_KEY" not in os.environ:
                print("⚠️ Warning: OPENROUTER_API_KEY not found in secrets")
            else:
                print("✅ OPENROUTER_API_KEY loaded successfully")
        else:
            # 本地开发环境，使用 .env
            load_dotenv()
            print("✅ Using local .env file")
    except Exception as e:
        print(f"⚠️ Error loading secrets: {e}")
        # 降级到 .env
        load_dotenv()

# 执行配置（必须在导入其他模块之前）
setup_api_keys()

# 现在才导入其他模块
from agent.workflow import workflow
from agent.schema import ContentResult
from agent.tools import rewrite_full_package_tool

# 页面配置
st.set_page_config(
    page_title="ContentFlow Agent",
    page_icon="🚀",
    layout="wide"
)

# Session State
if "history" not in st.session_state:
    st.session_state.history = []

if "current_result" not in st.session_state:
    st.session_state.current_result = None

if "generating" not in st.session_state:
    st.session_state.generating = False

# 添加重写结果的缓存
if "rewrite_xhs" not in st.session_state:
    st.session_state.rewrite_xhs = None

if "rewrite_dy" not in st.session_state:
    st.session_state.rewrite_dy = None

if "rewrite_bz" not in st.session_state:
    st.session_state.rewrite_bz = None

# Header
st.title("🚀 ContentFlow Agent")
st.caption("AI 内容运营 Workflow Skill")

# Debug 信息（可选，部署后可删除）
with st.sidebar:
    with st.expander("🔧 System Status"):
        if os.getenv("OPENROUTER_API_KEY"):
            key_preview = os.getenv("OPENROUTER_API_KEY")[:15] + "..."
            st.success(f"✅ API Key configured: {key_preview}")
        else:
            st.error("❌ OPENROUTER_API_KEY not found!")
            st.info("Please add OPENROUTER_API_KEY in Streamlit Cloud Secrets")

# Layout
history_col, input_col = st.columns([1, 2])

with history_col:
    st.subheader("🕘 历史记录")
    
    if len(st.session_state.history) == 0:
        st.info("暂无历史记录")
    else:
        for item in reversed(st.session_state.history):
            with st.expander(f"{item['time']} - {item['platform']}"):
                st.markdown(f"**风格：** {item['style']}")
                st.markdown(f"**产品：** {item['product_info'][:50]}...")

with input_col:
    st.subheader("⚙️ 内容配置")
    
    platform = st.selectbox(
        "发布平台",
        ["小红书", "抖音", "B站"]
    )
    
    style = st.selectbox(
        "内容风格",
        ["种草风", "干货风", "AI极客风", "情绪风"]
    )
    
    product_info = st.text_area(
        "产品介绍",
        height=300
    )
    
    generate_button = st.button(
        "✨ 生成运营内容",
        use_container_width=True
    )

# =========================
# 处理生成按钮的逻辑
# =========================
if generate_button:
    if not product_info:
        st.error("❌ 请输入产品介绍")
    else:
        try:
            # 显示加载状态
            with st.spinner("🚀 AI 正在生成运营内容，请稍候..."):
                # 调用 workflow（LangGraph 使用 invoke 方法）
                result = workflow.invoke({
                    "platform": platform,
                    "style": style,
                    "product_info": product_info
                })
                
                # 如果返回的是字典，转换为 ContentResult 对象
                if isinstance(result, dict):
                    result = ContentResult(**result)
                
                # 保存到 session state
                st.session_state.current_result = result
                
                # 清空之前的重写结果
                st.session_state.rewrite_xhs = None
                st.session_state.rewrite_dy = None
                st.session_state.rewrite_bz = None
                
                # 添加到历史记录
                st.session_state.history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "platform": platform,
                    "style": style,
                    "product_info": product_info
                })
                
                # 成功提示
                st.success("✅ 内容生成成功！")
                
        except Exception as e:
            st.error(f"❌ 生成失败：{str(e)}")
            st.exception(e)

# =========================
# AI生成结果（独立下方区域）
# =========================
st.divider()
st.header("📊 AI生成结果")

# 显示当前结果
if st.session_state.current_result:
    result_data = st.session_state.current_result
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "✨ 标题",
        "📝 正文",
        "🏷️ Tags",
        "📦 JSON"
    ])
    
    with tab1:
        st.subheader("爆款标题")
        for idx, title in enumerate(result_data.titles, start=1):
            st.markdown(f"### {idx}. {title}")
    
    with tab2:
        st.subheader("正文内容")
        st.write(result_data.content)
    
    with tab3:
        st.subheader("Tags")
        st.write(" ".join(result_data.hashtags))
        
        st.subheader("关键词")
        st.write(" | ".join(result_data.keywords))
    
    with tab4:
        st.json(result_data.model_dump())
    
    # =========================
    # 🔥 独立强化模块：内容矩阵 Rewrite
    # =========================
    st.markdown("---")
    st.header("🔥 一键内容矩阵生成")
    st.caption("基于当前内容，一键生成多平台适配版本")
    
    col1, col2, col3 = st.columns(3)
    
    # 小红书
    with col1:
        if platform != "小红书":
            if st.button("📕 生成小红书版本", use_container_width=True, key="btn_xhs"):
                with st.spinner("生成小红书版本..."):
                    rewritten = rewrite_full_package_tool(
                        result_data.titles,
                        result_data.content,
                        result_data.hashtags,
                        result_data.keywords,
                        "小红书"
                    )
                    st.session_state.rewrite_xhs = rewritten
                    st.success("✅ 小红书版本生成完成")
            
            # 显示已生成的内容
            if st.session_state.rewrite_xhs:
                with st.expander("📕 小红书版本内容", expanded=True):
                    st.write(st.session_state.rewrite_xhs)
                    st.caption("💡 提示：可以选中文本后使用 Ctrl+C 复制")
        else:
            st.info("当前已是小红书平台")
    
    # 抖音
    with col2:
        if platform != "抖音":
            if st.button("🎬 生成抖音版本", use_container_width=True, key="btn_dy"):
                with st.spinner("生成抖音版本..."):
                    rewritten = rewrite_full_package_tool(
                        result_data.titles,
                        result_data.content,
                        result_data.hashtags,
                        result_data.keywords,
                        "抖音"
                    )
                    st.session_state.rewrite_dy = rewritten
                    st.success("✅ 抖音版本生成完成")
            
            if st.session_state.rewrite_dy:
                with st.expander("🎬 抖音版本内容", expanded=True):
                    st.write(st.session_state.rewrite_dy)
                    st.caption("💡 提示：可以选中文本后使用 Ctrl+C 复制")
        else:
            st.info("当前已是抖音平台")
    
    # B站
    with col3:
        if platform != "B站":
            if st.button("📺 生成B站版本", use_container_width=True, key="btn_bz"):
                with st.spinner("生成B站版本..."):
                    rewritten = rewrite_full_package_tool(
                        result_data.titles,
                        result_data.content,
                        result_data.hashtags,
                        result_data.keywords,
                        "B站"
                    )
                    st.session_state.rewrite_bz = rewritten
                    st.success("✅ B站版本生成完成")
            
            if st.session_state.rewrite_bz:
                with st.expander("📺 B站版本内容", expanded=True):
                    st.write(st.session_state.rewrite_bz)
                    st.caption("💡 提示：可以选中文本后使用 Ctrl+C 复制")
        else:
            st.info("当前已是B站平台")
    
    # 清空所有重写结果的按钮
    if st.session_state.rewrite_xhs or st.session_state.rewrite_dy or st.session_state.rewrite_bz:
        st.markdown("---")
        col_clear1, col_clear2, col_clear3 = st.columns([1, 1, 4])
        with col_clear1:
            if st.button("🗑️ 清空所有重写结果", use_container_width=True):
                st.session_state.rewrite_xhs = None
                st.session_state.rewrite_dy = None
                st.session_state.rewrite_bz = None
                st.rerun()

else:
    st.info("💡 请在上方配置信息并点击「生成运营内容」按钮")