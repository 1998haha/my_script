import streamlit as st
import json
import os
import matplotlib.pyplot as plt
from collections import Counter

DATA_FILE = "inspirations.json"

def init_data_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def load_inspirations():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_inspirations(inspirations):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(inspirations, f, ensure_ascii=False, indent=2)

def add_inspiration(title, description, label):
    inspirations = load_inspirations()
    new_id = max([i.get("id", 0) for i in inspirations], default=0) + 1
    inspirations.append({
        "id": new_id,
        "title": title,
        "description": description,
        "label": label
    })
    save_inspirations(inspirations)

def delete_inspiration(insp_id):
    inspirations = load_inspirations()
    inspirations = [i for i in inspirations if i.get("id") != insp_id]
    save_inspirations(inspirations)

st.set_page_config(page_title="灵感收集器", page_icon="✨")
st.title("✨ 灵感收集器")

init_data_file()

# 表单区域，添加 clear_on_submit=True
with st.form("new_inspiration", clear_on_submit=True):
    st.subheader("添加新灵感")
    
    title = st.text_input("灵感标题")
    description = st.text_area("详细描述", height=150)
    
    # 标签搜索
    label_search = st.text_input("🔍 搜索标签", placeholder="输入关键词过滤标签...")
    all_labels = ["功能优化", "市场洞察", "技术趋势"]
    
    if label_search.strip():
        filtered_labels = [lbl for lbl in all_labels if label_search.lower() in lbl.lower()]
    else:
        filtered_labels = all_labels
    
    if not filtered_labels:
        st.warning("没有匹配的标签，请调整搜索词")
        label = st.selectbox("标签", ["无匹配标签，请修改搜索词"], disabled=True)
        label_valid = False
    else:
        label = st.selectbox("标签", filtered_labels, index=0)
        label_valid = True
    
    submitted = st.form_submit_button("💾 保存灵感")
    
    if submitted:
        if not title.strip():
            st.error("灵感标题不能为空")
        elif not label_valid:
            st.error("请选择一个有效的标签（当前搜索无匹配结果）")
        else:
            add_inspiration(title, description, label)
            st.success("灵感已保存！")

st.divider()

# ==================== 统计图表 ====================
import altair as alt
import pandas as pd

st.subheader("📊 灵感统计")
inspirations = load_inspirations()

if inspirations:
    # 统计各标签数量
    labels = [i["label"] for i in inspirations]
    label_counts = Counter(labels)
    
    # 构建 DataFrame
    df = pd.DataFrame({
        "标签": list(label_counts.keys()),
        "数量": list(label_counts.values())
    })
    
    # 创建柱状图
    chart = alt.Chart(df).mark_bar().encode(
        x=alt.X("标签", sort=None, title="标签"),
        y=alt.Y("数量", title="数量"),
        color=alt.Color("标签", legend=None)  # 图例可选，这里隐藏避免重复
    ).properties(
        width=500,
        height=400
    )
    
    # 添加数据标签
    text = chart.mark_text(
        align='center',
        baseline='bottom',
        dy=-5  # 偏移量
    ).encode(
        text='数量'
    )
    
    st.altair_chart(chart + text, use_container_width=True)
else:
    st.info("暂无灵感，添加后这里会显示统计图表")


st.divider()

# ==================== 灵感展示区域 ====================
st.subheader("📌 我的灵感库")

inspirations = load_inspirations()  # 重新加载，确保最新

search_term = st.text_input("🔍 搜索灵感标题", placeholder="输入标题关键词...")
if search_term.strip():
    search_lower = search_term.lower()
    inspirations = [i for i in inspirations if search_lower in i["title"].lower()]

if not inspirations:
    st.info("暂无灵感，快添加一条吧～")
else:
    for insp in reversed(inspirations):
        with st.container():
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"**{insp['title']}**  `{insp['label']}`")
                st.markdown(insp['description'])
            with col2:
                if st.button("🗑️ 删除", key=f"del_{insp['id']}"):
                    delete_inspiration(insp['id'])
                    # 注意：没有 st.rerun()，由 Streamlit 自动刷新
            st.divider()