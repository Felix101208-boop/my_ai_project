import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import os

# Page configuration
st.set_page_config(
    page_title="時間分配管理器",
    page_icon="⏰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .task-item {
        padding: 10px;
        border-left: 4px solid #667eea;
        margin: 5px 0;
        background-color: #f8f9fa;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'task_name' not in st.session_state:
    st.session_state.task_name = ""
if 'task_hours' not in st.session_state:
    st.session_state.task_hours = 1

# Load tasks from file if exists
DATA_FILE = "tasks_data.json"

def load_tasks():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_tasks():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(st.session_state.tasks, f, ensure_ascii=False, indent=2)

# Load tasks on startup
if not st.session_state.tasks and os.path.exists(DATA_FILE):
    st.session_state.tasks = load_tasks()

# Title
st.title("⏰ 時間分配管理器")
st.markdown("幫助你合理分佈時間，提高生活效率")

# Sidebar for adding tasks
with st.sidebar:
    st.header("➕ 新增任務")
    
    task_name = st.text_input(
        "任務名稱",
        placeholder="例如：學習、工作、運動...",
        key="task_name_input"
    )
    
    task_hours = st.number_input(
        "分配時間（小時）",
        min_value=0.5,
        max_value=24.0,
        step=0.5,
        value=1.0
    )
    
    task_category = st.selectbox(
        "任務類別",
        ["工作", "學習", "運動", "休閒", "睡眠", "其他"]
    )
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ 新增任務", use_container_width=True):
            if task_name.strip():
                st.session_state.tasks.append({
                    "name": task_name,
                    "hours": task_hours,
                    "category": task_category,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                save_tasks()
                st.success(f"✅ 已新增任務：{task_name}")
                st.rerun()
            else:
                st.error("❌ 請輸入任務名稱")
    
    with col2:
        if st.button("🗑️ 清空所有", use_container_width=True):
            st.session_state.tasks = []
            save_tasks()
            st.success("已清空所有任務")
            st.rerun()

# Main content
if st.session_state.tasks:
    # Calculate statistics
    total_hours = sum(task['hours'] for task in st.session_state.tasks)
    total_tasks = len(st.session_state.tasks)
    avg_hours = total_hours / total_tasks if total_tasks > 0 else 0
    remaining_hours = 24 - total_hours
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 總任務數", f"{total_tasks} 個")
    with col2:
        st.metric("⏱️ 總耗時", f"{total_hours:.1f} 小時")
    with col3:
        st.metric("📈 平均耗時", f"{avg_hours:.1f} 小時")
    with col4:
        if remaining_hours >= 0:
            st.metric("✨ 剩餘時間", f"{remaining_hours:.1f} 小時")
        else:
            st.error(f"超時 {abs(remaining_hours):.1f} 小時")
    
    st.divider()
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["📊 視覺化分析", "📝 任務列表", "💡 時間建議"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart
            df = pd.DataFrame(st.session_state.tasks)
            fig_pie = px.pie(
                df,
                values='hours',
                names='name',
                title="時間分配圓餅圖",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Category distribution
            category_data = df.groupby('category')['hours'].sum().reset_index()
            fig_category = px.bar(
                category_data,
                x='category',
                y='hours',
                title="按類別分配時間",
                color='hours',
                color_continuous_scale='Viridis',
                labels={'category': '類別', 'hours': '時間（小時）'}
            )
            fig_category.update_layout(height=400)
            st.plotly_chart(fig_category, use_container_width=True)
    
    with tab2:
        st.subheader("📋 任務詳情")
        
        # Display tasks with edit/delete options
        for idx, task in enumerate(st.session_state.tasks):
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.markdown(f"**{task['name']}**")
                st.caption(f"類別：{task['category']} | 建立：{task['created_at']}")
            
            with col2:
                st.metric("時間", f"{task['hours']}h", label_visibility="collapsed")
            
            with col3:
                # Calculate percentage
                percentage = (task['hours'] / total_hours * 100) if total_hours > 0 else 0
                st.metric("佔比", f"{percentage:.1f}%", label_visibility="collapsed")
            
            with col4:
                if st.button("❌", key=f"delete_{idx}", use_container_width=True):
                    st.session_state.tasks.pop(idx)
                    save_tasks()
                    st.rerun()
    
    with tab3:
        st.subheader("💡 時間分配建議")
        
        # Provide recommendations
        recommendations = []
        
        if total_hours > 24:
            recommendations.append(
                f"⚠️ **時間超額警告**：你分配了 {total_hours:.1f} 小時，超過一天的 24 小時。"
            )
        
        if remaining_hours > 0 and total_hours < 24:
            recommendations.append(
                f"✨ 你還有 {remaining_hours:.1f} 小時的自由時間，可以用來處理突發事項或放鬆。"
            )
        
        sleep_tasks = [t for t in st.session_state.tasks if t['category'] == '睡眠']
        sleep_hours = sum(t['hours'] for t in sleep_tasks)
        if sleep_hours < 7:
            recommendations.append(
                f"😴 **睡眠提醒**：你分配給睡眠的時間只有 {sleep_hours} 小時，建議至少 7-9 小時。"
            )
        elif sleep_hours > 10:
            recommendations.append(
                f"😴 睡眠時間充足：{sleep_hours} 小時。"
            )
        
        work_tasks = [t for t in st.session_state.tasks if t['category'] == '工作']
        work_hours = sum(t['hours'] for t in work_tasks)
        if work_hours > 12:
            recommendations.append(
                f"⚠️ **工作時間過長**：你分配了 {work_hours:.1f} 小時給工作，建議不超過 10 小時。"
            )
        
        exercise_tasks = [t for t in st.session_state.tasks if t['category'] == '運動']
        exercise_hours = sum(t['hours'] for t in exercise_tasks)
        if exercise_hours < 1:
            recommendations.append(
                f"🏃 **運動提醒**：你的運動時間不足 1 小時，建議至少進行 1-2 小時的運動。"
            )
        
        if avg_hours > 3:
            recommendations.append(
                f"📌 **單任務時間過長**：平均每個任務 {avg_hours:.1f} 小時，建議每個任務不超過 2-3 小時。"
            )
        
        if recommendations:
            for rec in recommendations:
                st.info(rec)
        else:
            st.success("✅ 時間分配看起來很合理！")
        
        st.divider()
        st.subheader("📚 時間管理建議")
        
        with st.expander("🎯 最佳實踐"):
            st.markdown("""
            - **番茄工作法**：25 分鐘工作 + 5 分鐘休息
            - **睡眠時間**：每晚 7-9 小時，保持規律作息
            - **運動時間**：每週至少 150 分鐘中等強度運動
            - **工作時間**：避免連續工作超過 2 小時，需定期休息
            - **學習時間**：利用碎片時間，避免疲勞學習
            - **靈活調整**：根據實際情況定期調整時間計劃
            """)

else:
    # Empty state
    st.info("👋 歡迎使用時間分配管理器！")
    st.markdown("""
    ### 🚀 開始使用
    
    1. **在左側邊欄輸入任務名稱和時間**
    2. **選擇任務類別**
    3. **點擊「新增任務」按鈕**
    4. **查看統計和建議**
    
    ### 功能特性
    - 📊 視覺化時間分配
    - 📈 按類別統計分析
    - 💡 個性化建議
    - 💾 自動保存數據
    - 🎯 時間管理最佳實踐
    """)
    
    st.divider()
    st.subheader("📌 快速開始示例")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("➕ 添加睡眠 (8小時)", use_container_width=True):
            st.session_state.tasks.append({
                "name": "睡眠",
                "hours": 8,
                "category": "睡眠",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_tasks()
            st.rerun()
    
    with col2:
        if st.button("➕ 添加工作 (8小時)", use_container_width=True):
            st.session_state.tasks.append({
                "name": "工作",
                "hours": 8,
                "category": "工作",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_tasks()
            st.rerun()
    
    with col3:
        if st.button("➕ 添加運動 (1小時)", use_container_width=True):
            st.session_state.tasks.append({
                "name": "運動",
                "hours": 1,
                "category": "運動",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_tasks()
            st.rerun()
