import streamlit as st
import os
import json
from datetime import datetime
from PIL import Image

st.set_page_config(page_title="寵物畫廊", page_icon="🐶", layout="wide")

DATA_FILE = "pets_data.json"
IMAGES_DIR = "pet_images"

os.makedirs(IMAGES_DIR, exist_ok=True)

# Load pets data
if os.path.exists(DATA_FILE):
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            pets = json.load(f)
    except:
        pets = []
else:
    pets = []

st.title("🐾 寵物管理與畫廊")
st.markdown("上傳你的寵物照片或從範例中選擇，並記錄寵物資訊。")

# Sidebar: add pet
with st.sidebar:
    st.header("➕ 新增寵物")
    name = st.text_input("名字")
    species = st.selectbox("種類", ["狗", "貓", "兔", "其他"])
    breed = st.text_input("品種 (可選)")
    age = st.number_input("年齡 (歲)", min_value=0, max_value=50, value=1)
    desc = st.text_area("描述 (可選)")

    st.markdown("---")
    st.subheader("圖片來源")
    source = st.radio("選擇圖片來源", ["上傳本機圖片", "使用範例圖片"])

    uploaded_file = None
    selected_sample = None

    if source == "上傳本機圖片":
        uploaded_file = st.file_uploader("上傳圖片 (jpg/png)", type=['jpg','jpeg','png'])
    else:
        st.markdown("範例圖片：")
        sample_urls = {
            "狗 - 黃金獵犬": "https://images.unsplash.com/photo-1558788353-f76d92427f16?w=1200&q=80",
            "狗 - 柯基": "https://images.unsplash.com/photo-1568572933382-74d440642117?w=1200&q=80",
            "貓 - 虎斑": "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?w=1200&q=80",
            "貓 - 白貓": "https://images.unsplash.com/photo-1517685352821-92cf88aee5a5?w=1200&q=80",
            "兔子": "https://images.unsplash.com/photo-1525253086316-d0c936c814f8?w=1200&q=80"
        }
        cols = st.columns(2)
        keys = list(sample_urls.keys())
        for i, k in enumerate(keys):
            with cols[i % 2]:
                if st.button(k, key=f"sample_{i}"):
                    selected_sample = sample_urls[k]
                    st.session_state['_selected_sample'] = selected_sample
        # persist selection
        if '_selected_sample' in st.session_state and not selected_sample:
            selected_sample = st.session_state['_selected_sample']

    if st.button("✅ 新增寵物"):
        if not name:
            st.error("請輸入寵物名字")
        else:
            img_path = None
            # handle upload
            if uploaded_file is not None:
                try:
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{uploaded_file.name}"
                    file_path = os.path.join(IMAGES_DIR, filename)
                    with open(file_path, 'wb') as f:
                        f.write(uploaded_file.getbuffer())
                    img_path = file_path
                except Exception as e:
                    st.error(f"儲存圖片失敗: {e}")
            elif selected_sample is not None:
                img_path = selected_sample
            else:
                st.info("請上傳或選擇一張圖片")

            if img_path:
                pet = {
                    "name": name,
                    "species": species,
                    "breed": breed,
                    "age": int(age),
                    "desc": desc,
                    "image": img_path,
                    "added": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                pets.append(pet)
                with open(DATA_FILE, 'w', encoding='utf-8') as f:
                    json.dump(pets, f, ensure_ascii=False, indent=2)
                st.success("已新增寵物！")
                # clear sample selection
                if '_selected_sample' in st.session_state:
                    del st.session_state['_selected_sample']
                st.experimental_rerun()

# Main: gallery and list
st.header("📸 寵物畫廊")
if pets:
    # show cards
    for pet in reversed(pets):
        cols = st.columns([1, 3])
        with cols[0]:
            try:
                st.image(pet['image'], width=200)
            except:
                st.write("[圖片無法顯示]")
        with cols[1]:
            st.subheader(f"{pet['name']} ({pet['species']})")
            st.markdown(f"**品種**：{pet.get('breed','-')} 　**年齡**：{pet.get('age','-')} 歲")
            if pet.get('desc'):
                st.write(pet['desc'])
            st.caption(f"新增時間：{pet.get('added')}")
            if st.button("🗑️ 刪除", key=f"del_{pet['added']}"):
                try:
                    # if local image, remove file
                    if pet['image'].startswith(IMAGES_DIR):
                        try:
                            os.remove(pet['image'])
                        except:
                            pass
                    pets.remove(pet)
                    with open(DATA_FILE, 'w', encoding='utf-8') as f:
                        json.dump(pets, f, ensure_ascii=False, indent=2)
                    st.success("已刪除")
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"刪除失敗: {e}")
else:
    st.info("畫廊中目前沒有寵物，請新增一筆。")

st.markdown("---")
st.subheader("🔎 搜尋與匯出")
q = st.text_input("搜尋名字或品種")
if q:
    results = [p for p in pets if q.lower() in p.get('name','').lower() or q.lower() in p.get('breed','').lower()]
    st.write(f"找到 {len(results)} 筆結果")
    for pet in results:
        st.write(f"- {pet['name']} ({pet['species']})")

if st.button("📥 匯出資料 (JSON)"):
    st.download_button("下載 pets_data.json", data=json.dumps(pets, ensure_ascii=False, indent=2), file_name='pets_data.json')
