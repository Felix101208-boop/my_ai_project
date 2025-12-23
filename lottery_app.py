import streamlit as st
import random
import pandas as pd
from datetime import datetime
import json
import os

# Page configuration
st.set_page_config(
    page_title="抽籤大師",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .lottery-result {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 15px;
        color: white;
        text-align: center;
        font-size: 48px;
        font-weight: bold;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
        animation: bounce 0.5s ease-in-out;
    }
    @keyframes bounce {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    .option-badge {
        background-color: #f0f2f6;
        padding: 10px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        border: 2px solid #667eea;
    }
    .stats-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'options' not in st.session_state:
    st.session_state.options = []
if 'weights' not in st.session_state:
    st.session_state.weights = []
if 'history' not in st.session_state:
    st.session_state.history = []
if 'last_winner' not in st.session_state:
    st.session_state.last_winner = None

# Data persistence
DATA_FILE = "lottery_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                st.session_state.options = data.get('options', [])
                st.session_state.weights = data.get('weights', [1] * len(data.get('options', [])))
                st.session_state.history = data.get('history', [])
        except:
            pass

def save_data():
    data = {
        'options': st.session_state.options,
        'weights': st.session_state.weights,
        'history': st.session_state.history
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Load data on startup
load_data()

# Title
st.title("🎰 抽籤大師")
st.markdown("一個簡單好用的抽籤應用 - 讓選擇變得輕鬆有趣！")

# Sidebar for adding options
with st.sidebar:
    st.header("⚙️ 管理選項")
    
    tab_add, tab_manage = st.tabs(["➕ 添加", "📋 管理"])
    
    with tab_add:
        st.subheader("新增選項")
        
        new_option = st.text_input(
            "選項名稱",
            placeholder="例如：去公園、看電影、打遊戲...",
            key="new_option"
        )
        
        new_weight = st.slider(
            "權重（概率）",
            min_value=1,
            max_value=10,
            value=1,
            help="數字越大，被選中的概率越高"
        )
        
        if st.button("✅ 添加選項", use_container_width=True):
            if new_option.strip():
                if new_option not in st.session_state.options:
                    st.session_state.options.append(new_option)
                    st.session_state.weights.append(new_weight)
                    save_data()
                    st.success(f"✅ 已添加：{new_option}")
                    st.rerun()
                else:
                    st.error("❌ 該選項已存在")
            else:
                st.error("❌ 請輸入選項名稱")
    
    with tab_manage:
        st.subheader("管理選項")
        
        if st.session_state.options:
            for idx, (option, weight) in enumerate(zip(st.session_state.options, st.session_state.weights)):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**{option}**")
                
                with col2:
                    new_weight = st.number_input(
                        f"權重 {idx}",
                        min_value=1,
                        max_value=10,
                        value=weight,
                        label_visibility="collapsed",
                        key=f"weight_{idx}"
                    )
                    st.session_state.weights[idx] = new_weight
                
                with col3:
                    if st.button("❌", key=f"delete_{idx}", use_container_width=True):
                        st.session_state.options.pop(idx)
                        st.session_state.weights.pop(idx)
                        save_data()
                        st.rerun()
            
            # Save weights changes
            if st.button("💾 保存更改", use_container_width=True):
                save_data()
                st.success("已保存")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 重置權重", use_container_width=True):
                    st.session_state.weights = [1] * len(st.session_state.options)
                    save_data()
                    st.rerun()
            
            with col2:
                if st.button("🗑️ 清空所有", use_container_width=True):
                    st.session_state.options = []
                    st.session_state.weights = []
                    st.session_state.history = []
                    save_data()
                    st.success("已清空所有")
                    st.rerun()
        else:
            st.info("還沒有任何選項，請先添加")

# Main content
if st.session_state.options:
    # Display current options
    st.subheader("📋 當前選項")
    
    cols = st.columns(min(len(st.session_state.options), 4))
    for idx, (option, weight) in enumerate(zip(st.session_state.options, st.session_state.weights)):
        with cols[idx % len(cols)]:
            st.markdown(f"""
            <div class="option-badge">
                {option}<br/>
                <small>權重: {weight}</small>
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    
    # Lottery section
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        lottery_count = st.number_input(
            "抽籤次數",
            min_value=1,
            max_value=20,
            value=1,
            step=1,
            help="一次可以多個結果"
        )
        
        if st.button("🎯 開始抽籤！", use_container_width=True, key="lottery_btn"):
            # Perform lottery
            winners = random.choices(
                st.session_state.options,
                weights=st.session_state.weights,
                k=lottery_count
            )
            
            st.session_state.last_winner = winners
            
            # Add to history
            for winner in winners:
                st.session_state.history.append({
                    "result": winner,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            
            save_data()
            st.rerun()
    
    # Display result
    if st.session_state.last_winner:
        st.divider()
        st.subheader("🎉 抽籤結果")
        
        if len(st.session_state.last_winner) == 1:
            st.markdown(
                f"<div class='lottery-result'>{st.session_state.last_winner[0]}</div>",
                unsafe_allow_html=True
            )
        else:
            # Multiple results
            for idx, winner in enumerate(st.session_state.last_winner, 1):
                col = st.columns([1, 3, 1])[1]
                col.success(f"第 {idx} 個: **{winner}**")
    
    st.divider()
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📊 統計分析", "📜 抽籤歷史", "🎲 高級選項"])
    
    with tab1:
        if st.session_state.history:
            # Calculate statistics
            df_history = pd.DataFrame(st.session_state.history)
            result_counts = df_history['result'].value_counts()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("📊 總抽籤次數", len(st.session_state.history))
            
            with col2:
                st.metric("🏆 最多結果", result_counts.index[0] if len(result_counts) > 0 else "N/A")
            
            with col3:
                st.metric("📈 出現次數", result_counts.values[0] if len(result_counts) > 0 else 0)
            
            st.divider()
            
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("結果分布（條形圖）")
                st.bar_chart(result_counts)
            
            with col2:
                st.subheader("結果分布（百分比）")
                percentages = (result_counts / len(st.session_state.history) * 100).round(1)
                st.write(percentages)
        else:
            st.info("還沒有抽籤記錄")
    
    with tab2:
        st.subheader("抽籤歷史記錄")
        
        if st.session_state.history:
            # Display history with most recent first
            for idx, record in enumerate(reversed(st.session_state.history)):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**{record['result']}**")
                
                with col2:
                    st.caption(record['time'])
                
                with col3:
                    if st.button("❌", key=f"delete_history_{idx}", use_container_width=True):
                        st.session_state.history.pop(len(st.session_state.history) - 1 - idx)
                        save_data()
                        st.rerun()
            
            if st.button("🗑️ 清除所有歷史", use_container_width=True):
                st.session_state.history = []
                save_data()
                st.rerun()
        else:
            st.info("還沒有抽籤歷史")
    
    with tab3:
        st.subheader("🎲 高級抽籤模式")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🎯 排除選項")
            selected_exclude = st.multiselect(
                "選擇要排除的選項",
                st.session_state.options,
                key="exclude_options"
            )
            
            if st.button("🎯 抽籤（排除）", use_container_width=True):
                available_options = [
                    opt for opt, w in zip(st.session_state.options, st.session_state.weights)
                    if opt not in selected_exclude
                ]
                available_weights = [
                    w for opt, w in zip(st.session_state.options, st.session_state.weights)
                    if opt not in selected_exclude
                ]
                
                if available_options:
                    winner = random.choices(available_options, weights=available_weights, k=1)[0]
                    st.session_state.last_winner = [winner]
                    st.session_state.history.append({
                        "result": winner,
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                    save_data()
                    st.rerun()
                else:
                    st.error("❌ 所有選項都被排除了")
        
        with col2:
            st.markdown("#### 🔄 連續抽籤")
            continuous_count = st.number_input(
                "抽籤直到重複",
                min_value=2,
                max_value=10,
                value=3,
                help="不斷抽籤，直到出現相同的結果"
            )
            
            if st.button("🔄 開始連續抽籤", use_container_width=True):
                results = []
                count = 0
                max_attempts = 1000
                
                while count < max_attempts:
                    winner = random.choices(
                        st.session_state.options,
                        weights=st.session_state.weights,
                        k=1
                    )[0]
                    results.append(winner)
                    
                    if len(results) >= continuous_count and len(set(results[-continuous_count:])) == 1:
                        break
                    
                    count += 1
                
                # Display results
                st.write(f"**抽籤次數: {len(results)}**")
                st.success(f"**最終結果: {results[-1]}**")
                
                # Add all to history
                for result in results:
                    st.session_state.history.append({
                        "result": result,
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                
                save_data()
                
                with st.expander("查看詳細過程"):
                    for idx, result in enumerate(results, 1):
                        st.write(f"{idx}. {result}")

else:
    # Empty state
    st.info("👋 歡迎使用抽籤大師！")
    st.markdown("""
    ### 🚀 開始使用
    
    1. **在左側邊欄添加選項**
    2. **設置每個選項的權重（可選）**
    3. **點擊「開始抽籤」按鈕**
    4. **查看結果和統計**
    
    ### 功能特性
    - 🎯 基礎抽籤
    - ⚖️ 加權抽籤（不同概率）
    - 📊 結果統計分析
    - 📜 完整歷史記錄
    - 🎲 高級抽籤模式
    - 💾 自動保存數據
    """)
    
    st.divider()
    st.subheader("📌 快速開始示例")
    
    col1, col2, col3, col4 = st.columns(4)
    
    quick_options = [
        ("去公園", "col1"),
        ("看電影", "col2"),
        ("打遊戲", "col3"),
        ("學習", "col4")
    ]
    
    with col1:
        if st.button("➕ 去公園", use_container_width=True):
            st.session_state.options.append("去公園")
            st.session_state.weights.append(1)
            save_data()
            st.rerun()
    
    with col2:
        if st.button("➕ 看電影", use_container_width=True):
            st.session_state.options.append("看電影")
            st.session_state.weights.append(1)
            save_data()
            st.rerun()
    
    with col3:
        if st.button("➕ 打遊戲", use_container_width=True):
            st.session_state.options.append("打遊戲")
            st.session_state.weights.append(1)
            save_data()
            st.rerun()
    
    with col4:
        if st.button("➕ 學習", use_container_width=True):
            st.session_state.options.append("學習")
            st.session_state.weights.append(1)
            save_data()
            st.rerun()
