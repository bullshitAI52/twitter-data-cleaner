import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

# 设置页面配置（必须是第一个 Streamlit 命令）
st.set_page_config(
    page_title="AI 智能数据看板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 以提升颜值
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    .metric-label { font-size: 14px; color: #555; }
    .metric-value { font-size: 28px; font-weight: bold; color: #000; }
    .stApp { background-color: #ffffff; }
    h1, h2, h3 { font-family: 'Helvetica Neue', sans-serif; }
</style>
""", unsafe_allow_html=True)

def main():
    # 侧边栏：控制面板
    with st.sidebar:
        st.title("🎛️ 控制面板")
        st.write("上传数据文件 (CSV/Excel) 自动生成看板")
        
        uploaded_file = st.file_uploader("选择文件", type=['csv', 'xlsx'])
        
        if uploaded_file is None:
            st.info("👆 请先在上方上传数据文件")
            # 生成示例数据供演示
            if st.button("使用示例数据演示"):
                df = px.data.gapminder()
                uploaded_file = "DEMO"
            else:
                st.stop()
        else:
            if uploaded_file == "DEMO":
                df = px.data.gapminder()
                st.success("已加载示例数据")
            else:
                try:
                    if uploaded_file.name.endswith('.csv'):
                        df = pd.read_csv(uploaded_file)
                    else:
                        df = pd.read_excel(uploaded_file)
                except Exception as e:
                    st.error(f"读取文件失败: {e}")
                    st.stop()

    # 主界面
    st.title("📊 企业级智能数据看板")
    st.markdown("---")

    # 数据预览（可折叠）
    with st.expander("📂 查看原始数据预览", expanded=False):
        st.dataframe(df.head(100), use_container_width=True)

    # 智能列识别
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

    if not numeric_cols:
        st.error("数据中没有数值列，无法生成图表。")
        st.stop()

    # --- 第一部分：关键指标 (KPI) ---
    st.subheader("💡 核心指标概览")
    
    # 自动选择前3个数值列作为 KPI
    kpi_cols = numeric_cols[:4]
    cols = st.columns(len(kpi_cols))
    
    for i, col in enumerate(kpi_cols):
        total = df[col].sum()
        avg = df[col].mean()
        
        # 格式化数字
        if total > 10000:
            total_str = f"{total/10000:.2f}万"
        else:
            total_str = f"{total:,.2f}"
            
        with cols[i]:
            st.metric(label=f"总 {col}", value=total_str, delta=f"平均: {avg:,.2f}")

    st.markdown("---")

    # --- 第二部分：交互式可视化 ---
    
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📈 趋势与分布分析")
        
        # 图表配置区
        chart_type = st.selectbox("选择图表类型", ["折线图 (趋势)", "柱状图 (对比)", "散点图 (相关性)"], key='main_chart')
        
        x_axis = st.selectbox("X 轴 (维度)", df.columns, index=0)
        y_axis = st.selectbox("Y 轴 (数值)", numeric_cols, index=0)
        color_dim = st.selectbox("颜色分组 (可选)", ["无"] + categorical_cols, index=0)
        
        color_arg = None if color_dim == "无" else color_dim

        if chart_type == "折线图 (趋势)":
            fig = px.line(df, x=x_axis, y=y_axis, color=color_arg, markers=True, template="plotly_white")
        elif chart_type == "柱状图 (对比)":
            fig = px.bar(df, x=x_axis, y=y_axis, color=color_arg, template="plotly_white")
        elif chart_type == "散点图 (相关性)":
            fig = px.scatter(df, x=x_axis, y=y_axis, color=color_arg, size=y_axis, template="plotly_white")
            
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🍰 占比分析")
        if categorical_cols:
            pie_cat = st.selectbox("选择分类维度", categorical_cols, index=0)
            pie_val = st.selectbox("选择数值维度", numeric_cols, index=0)
            
            # 限制饼图切片数量，避免太乱
            top_n = df.groupby(pie_cat)[pie_val].sum().nlargest(10).reset_index()
            
            fig_pie = px.pie(top_n, names=pie_cat, values=pie_val, hole=0.4, template="plotly_white")
            fig_pie.update_layout(legend_position="bottom")
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("缺乏分类数据，无法生成占比图")

    st.markdown("---")
    
    # --- 第三部分：AI 智能洞察 (模拟) ---
    st.subheader("🤖 AI 智能洞察")
    
    # 这里可以使用简单的规则生成"洞察"，或者接入 OpenAI
    max_val = df[numeric_cols[0]].max()
    max_row = df[df[numeric_cols[0]] == max_val].iloc[0]
    
    insight_text = f"""
    基于数据分析，我们要点如下：
    1. **峰值识别**：在 **{numeric_cols[0]}** 指标上，最高值达到了 **{max_val:,.2f}**。
    2. **数据规模**：当前分析了 **{len(df)}** 条有效数据记录。
    3. **相关性提示**：建议关注 **{x_axis}** 对 **{y_axis}** 的影响趋势。
    """
    st.info(insight_text)

    # --- Part 4: Content Browser (NEW) ---
    st.markdown("---")
    st.subheader("📰 Content Detail Browser")
    
    text_cols = [c for c in df.columns if df[c].dtype == 'object']
    if text_cols:
        search_term = st.text_input("🔍 Search content", "")
        filtered_df = df[df[text_cols[0]].str.contains(search_term, case=False, na=False)] if search_term else df
        
        st.write(f"Showing {len(filtered_df)} entries")
        
        # Selection box for specific entry
        if not filtered_df.empty:
            selected_idx = st.selectbox("Select entry to view details", filtered_df.index)
            selected_row = filtered_df.loc[selected_idx]
            
            with st.container():
                st.markdown(f"### Entry Details")
                inner_col1, inner_col2 = st.columns([1, 4])
                with inner_col1:
                    if 'date' in selected_row: st.write(f"**Date:** {selected_row['date']}")
                    if 'favorites' in selected_row: st.write(f"**Likes:** {selected_row['favorites']}")
                    if 'url' in selected_row: st.write(f"**URL:** [Link]({selected_row['url']})")
                with inner_col2:
                    st.write("**Content:**")
                    st.info(selected_row[text_cols[0]])
        else:
            st.warning("No entries match your search.")

if __name__ == "__main__":
    main()
