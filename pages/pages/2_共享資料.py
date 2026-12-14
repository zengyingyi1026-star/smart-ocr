# -*- coding: utf-8 -*-
import streamlit as st
import urllib.request, json
import fitz
from PIL import Image
from io import BytesIO

st.set_page_config(page_title="共享資料", page_icon="📁", layout="wide")

OWNER, REPO, DIR = "zengyingyi1026-star", "smart-ocr", "files"
API = f"https://api.github.com/repos/{OWNER}/{REPO}/contents/{DIR}"

st.title("📁 共享資料")
st.caption("工作單PDF與圖片在此共享查看（來源：GitHub 倉庫 files 資料夾）")

@st.cache_data(ttl=60, show_spinner=False)
def list_files():
    req = urllib.request.Request(API, headers={"User-Agent": "streamlit-app"})
    with urllib.request.urlopen(req, timeout=15) as r:
        items = json.loads(r.read().decode())
    return [(it["name"], it["download_url"], it["size"])
            for it in items if it["type"] == "file"
            and not it["name"].startswith(".")]

@st.cache_data(ttl=300, show_spinner=False)
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "streamlit-app"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

try:
    files = list_files()
except Exception:
    files = []

if not files:
    st.warning("files 資料夾是空的（或讀取失敗）。請先到 GitHub 上傳文件，等約1分鐘後重新整理此頁。若傳了文件卻一直顯示空的，跟我說一聲（可能倉庫是私有的，需要加鑰匙版本）。")
else:
    st.success(f"共 {len(files)} 份文件")
    for name, url, size in files:
        with st.expander(f"📄 {name}（{size/1024:.0f} KB）"):
            try:
                data = fetch(url)
                low = name.lower()
                if low.endswith(".pdf"):
                    doc = fitz.open(stream=data, filetype="pdf")
                    n = doc.page_count
                    pg = st.number_input("第幾頁", 1, n, 1, key=f"pg_{name}") - 1
                    pix = doc[pg].get_pixmap(matrix=fitz.Matrix(2, 2))
                    st.image(Image.frombytes("RGB", (pix.width, pix.height), pix.samples),
                             use_container_width=True)
                    st.caption(f"共 {n} 頁")
                elif low.endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif")):
                    st.image(Image.open(BytesIO(data)), use_container_width=True)
                else:
                    st.info("此類型不支援線上預覽，請下載查看")
                st.download_button("⬇ 下載", data=data, file_name=name, key=f"dl_{name}")
            except Exception as ex:
                st.error(f"讀取失敗：{ex}")
