import streamlit as st
import requests
from PIL import Image

st.set_page_config(page_title="Детектирование яблок", layout="wide")
st.title("🍎 Детектирование яблок и сортировка по размеру")

uploaded_file = st.file_uploader("Загрузите фото с фруктами", type=["jpg", "png", "jpeg"])

if uploaded_file:
    img = Image.open(uploaded_file)
    st.image(img, caption="Исходное изображение", use_container_width=True)
    
    if st.button("🔍 Детектировать"):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "image/jpeg")}
        response = requests.post("http://localhost:8000/detect", files=files)
        
        if response.status_code == 200:
            data = response.json()
            st.success(f"✅ Найдено объектов: {data['total_objects']}")
            st.info(f"🍎 Яблок всего: {data['apples_total']}")
            
            col1, col2, col3, col4 = st.columns(4)
            sizes = data["apples_by_size"]
            col1.metric("🔴 Маленькие (S)", sizes["S"])
            col2.metric("🟡 Средние (M)", sizes["M"])
            col3.metric("🟢 Большие (L)", sizes["L"])
            col4.metric("🟢 XL", sizes["XL"])
            
            st.subheader("📊 Все детекции")
            st.json(data["detections"])
        else:
            st.error(f"❌ Ошибка сервера: {response.status_code}")