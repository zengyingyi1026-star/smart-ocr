# -*- coding: utf-8 -*-
import streamlit as st
import fitz
from PIL import Image

st.set_page_config(page_title="圖片庫", page_icon="📷", layout="wide")

st.title("📷 圖片庫")
st.caption("專門放置工作單原圖、行程表等圖片，供查看與對照")

if "gallery" not in st.session_state:
    st.session_state["gallery"] = []

# ===== 上傳區 =====
ups = st.file_uploader("上傳圖片或PDF（可多選）",
                       type=["png", "jpg", "jpeg", "bmp", "webp", "pdf"],
                       accept_multiple_files=True)
if ups:
    for f in ups:
        st.session_state["gallery"].append({"name": f.name, "data": f.getvalue()})
    st.rerun()

gallery = st.session_state["gallery"]

# ===== 顯示區 =====
if not gallery:
    st.info("還沒有圖片。上傳後會顯示在下方，每頁三張排列。")
else:
    st.markdown(f"目前共 **{len(gallery)}** 份檔案")
    cols = st.columns(3)
    for i, item in enumerate(gallery):
        with cols[i % 3]:
            st.markdown(f"**{item['name']}**")
            data, name = item["data"], item["name"]
            try:
                if name.lower().endswith(".pdf"):
                    doc = fitz.open(stream=data, filetype="pdf")
                    n = doc.page_count
                    pg = st.number_input("第幾頁", 1, n, 1,
                                         key=f"pg{i}") - 1
                    pix = doc[pg].get_pixmap(matrix=fitz.Matrix(2, 2))
                    st.image(Image.frombytes("RGB", (pix.width, pix.height),
                                             pix.samples),
                             use_container_width=True)
                    st.caption(f"共 {n} 頁")
                else:
                    st.image(data, use_container_width=True)
            except Exception as ex:
                st.error(f"無法顯示：{ex}")
            c1, c2 = st.columns(2)
            with c1:
                st.download_button("⬇ 下載", data=data, file_name=name,
                                   key=f"dl{i}",
                                   use_container_width=True)
            with c2:
                if st.button("🗑 刪除", key=f"del{i}", use_container_width=True):
                    st.session_state["gallery"].pop(i)
                    st.rerun()
    st.markdown("---")
    if st.button("🧹 清空全部圖片"):
        st.session_state["gallery"] = []
        st.rerun()
