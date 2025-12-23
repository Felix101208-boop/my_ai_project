import streamlit as st
import os
import json
from datetime import datetime, date
import pandas as pd
from datetime import datetime as _dt

st.set_page_config(page_title="飲食與熱量追蹤", page_icon="🥗", layout="wide")

DATA_FILE = "diet_data.json"
FOOD_FILE = "food_db.json"

# Ensure files
if not os.path.exists(FOOD_FILE):
    # small sample food database (per 100g unless noted)
    sample = {
        "白米(100g)": {"cal":130, "protein":2.7, "fat":0.3, "carbs":28},
        "雞胸肉(100g)": {"cal":165, "protein":31, "fat":3.6, "carbs":0},
        "蘋果(100g)": {"cal":52, "protein":0.3, "fat":0.2, "carbs":14},
        "牛油(10g)": {"cal":72, "protein":0.0, "fat":8.1, "carbs":0},
        "蛋(1顆,50g)": {"cal":78, "protein":6.3, "fat":5.3, "carbs":0.6},
        "燕麥片(100g)": {"cal":389, "protein":16.9, "fat":6.9, "carbs":66.3}
    }
    with open(FOOD_FILE, 'w', encoding='utf-8') as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)

if os.path.exists(DATA_FILE):
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        data = {"meals": []}
else:
    data = {"meals": []}

with open(FOOD_FILE, 'r', encoding='utf-8') as f:
    food_db = json.load(f)

st.title('🥗 飲食與熱量追蹤（簡易版）')
st.markdown('記錄餐次、估算熱量與三大營養素（蛋白質/脂肪/碳水），查看每日總計與圖表。')

# Sidebar: add meal
with st.sidebar:
    st.header('➕ 新增餐次')
    meal_date = st.date_input('日期', value=date.today())
    meal_time = st.time_input('時間', value=datetime.now().time())
    meal_name = st.selectbox('餐別', ['早餐','午餐','晚餐','點心','其他'])

    st.markdown('---')
    st.subheader('新增食物項目')
    food_choice = st.selectbox('從資料庫選擇', ['-- 自選 --'] + list(food_db.keys()))
    qty = st.number_input('分量 (g 或 適用單位)', min_value=1.0, value=100.0)
    custom_name = st.text_input('自訂食物名稱 (若使用自訂則填寫)')
    c_cal = st.number_input('卡路里 (kcal)', min_value=0.0, value=0.0)
    c_pro = st.number_input('蛋白質 (g)', min_value=0.0, value=0.0)
    c_fat = st.number_input('脂肪 (g)', min_value=0.0, value=0.0)
    c_carb = st.number_input('碳水 (g)', min_value=0.0, value=0.0)

    def _trigger_rerun():
        try:
            st.experimental_rerun()
        except Exception:
            try:
                params = st.experimental_get_query_params()
                params['_refresh'] = _dt.now().isoformat()
                st.experimental_set_query_params(**params)
            except Exception:
                st.warning('請手動重新整理頁面以更新顯示')

    if st.button('➕ 新增到餐次'):
        # determine source
        if custom_name.strip():
            name = custom_name.strip()
            cal = c_cal
            pro = c_pro
            fat = c_fat
            carb = c_carb
        elif food_choice != '-- 自選 --':
            name = food_choice
            # food_db values are per 100g unless unit indicates otherwise
            base = food_db[food_choice]
            # determine multiplier from qty. If item name contains '1顆' or '10g' assume qty is in grams by user
            multiplier = qty / 100.0
            # special-case if the food key indicates per piece like '(1顆' then treat qty as "pieces"
            cal = base.get('cal',0) * multiplier
            pro = base.get('protein',0) * multiplier
            fat = base.get('fat',0) * multiplier
            carb = base.get('carbs',0) * multiplier
        else:
            st.error('請選擇資料庫食物或填寫自訂食物與營養值')
            st.stop()

        entry = {
            'datetime': datetime.combine(meal_date, meal_time).isoformat(),
            'meal': meal_name,
            'food': name,
            'qty': qty,
            'cal': round(float(cal),1),
            'protein': round(float(pro),1),
            'fat': round(float(fat),1),
            'carbs': round(float(carb),1)
        }
        data['meals'].append(entry)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        st.success('已新增餐項')
        _trigger_rerun()

    st.markdown('---')
    st.subheader('管理食物庫')
    if st.button('💾 匯出食物庫'):
        st.download_button('下載 food_db.json', data=json.dumps(food_db, ensure_ascii=False, indent=2), file_name='food_db.json')
    new_food_name = st.text_input('新增食物名稱')
    nf_cal = st.number_input('卡路里 (per 100g)', min_value=0.0, value=0.0, key='nf_cal')
    nf_pro = st.number_input('蛋白質 (g per 100g)', min_value=0.0, value=0.0, key='nf_pro')
    nf_fat = st.number_input('脂肪 (g per 100g)', min_value=0.0, value=0.0, key='nf_fat')
    nf_carb = st.number_input('碳水 (g per 100g)', min_value=0.0, value=0.0, key='nf_carb')
    if st.button('➕ 新增食物庫項目'):
        if new_food_name.strip():
            food_db[new_food_name.strip()] = {'cal': nf_cal, 'protein': nf_pro, 'fat': nf_fat, 'carbs': nf_carb}
            with open(FOOD_FILE, 'w', encoding='utf-8') as f:
                json.dump(food_db, f, ensure_ascii=False, indent=2)
            st.success('已加入食物庫')
            _trigger_rerun()

# Main area
st.header('📅 最近餐次')
if not data['meals']:
    st.info('尚未有任何餐次紀錄，請使用左側新增。')
else:
    df = pd.DataFrame(data['meals'])
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.sort_values('datetime', ascending=False)
    st.dataframe(df[['datetime','meal','food','qty','cal','protein','fat','carbs']].head(50), use_container_width=True)

    # Daily totals
    df['date'] = df['datetime'].dt.date
    daily = df.groupby('date')[['cal','protein','fat','carbs']].sum().reset_index()

    st.markdown('---')
    st.subheader('📈 日總計趨勢')
    st.line_chart(daily.set_index('date')[['cal','protein','fat','carbs']])

    st.markdown('---')
    st.subheader('🔎 查詢日期')
    qdate = st.date_input('選擇日期', value=date.today())
    qdf = df[df['date'] == qdate]
    if not qdf.empty:
        st.write(f"{qdate} 總熱量: {qdf['cal'].sum():.1f} kcal")
        st.table(qdf[['datetime','meal','food','qty','cal','protein','fat','carbs']])
    else:
        st.info('該日期無紀錄')

st.markdown('---')
st.header('📥 匯出/管理')
if st.button('📥 匯出所有紀錄 (JSON)'):
    st.download_button('下載 diet_data.json', data=json.dumps(data, ensure_ascii=False, indent=2), file_name='diet_data.json')

confirm_clear = st.checkbox('我確認要清除所有紀錄（勾選後點擊按鈕）')
if st.button('🧾 清除所有紀錄'):
    if confirm_clear:
        data['meals'] = []
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        st.success('已清除')
        st.experimental_rerun()
    else:
        st.error('請先勾選確認框以清除所有紀錄')

st.caption('提示：食物資料庫的數值以 per 100g 為基準（除非名稱標註單位），可自訂新增食物。')