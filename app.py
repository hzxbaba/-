import streamlit as st
import pandas as pd
import numpy as np
from io import BytesIO

st.set_page_config(page_title="EDA工具", layout="wide")
st.title("数据分析工具")

file = st.file_uploader("上传文件", type=["xlsx", "xls", "csv"])

if file:
    if file.name.endswith("csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    if "clean" not in st.session_state:
        st.session_state.clean = df.copy()

    st.subheader("数据预览")
    st.dataframe(df, use_container_width=True)

    st.subheader("基础信息")
    c1, c2, c3 = st.columns(3)
    c1.metric("行数", df.shape[0])
    c2.metric("列数", df.shape[1])
    c3.metric("缺失值", int(df.isnull().sum().sum()))

    st.subheader("缺失值分布")
    miss = df.isnull().sum()
    miss = miss[miss > 0]
    if len(miss) > 0:
        st.dataframe(miss.to_frame("缺失数量"), use_container_width=True)
    else:
        st.info("无缺失值")

    st.subheader("重复值")
    st.metric("重复行数", df.duplicated().sum())

    if st.button("执行清洗"):
        st.session_state.clean = st.session_state.clean.drop_duplicates().dropna()

    clean = st.session_state.clean

    st.subheader("清洗后数据")
    st.dataframe(clean, use_container_width=True)

    num = clean.select_dtypes(include=np.number)

    st.subheader("统计信息")
    if not num.empty:
        stats = num.describe().T
        stats["median"] = num.median()
        st.dataframe(stats, use_container_width=True)

    st.subheader("相关性")
    if num.shape[1] > 1:
        corr = num.corr()
        st.dataframe(corr, use_container_width=True)

        cols = corr.columns.tolist()
        x = st.selectbox("X", cols)
        y = st.selectbox("Y", cols)

        st.scatter_chart(clean[[x, y]].dropna())

    st.subheader("分布")
    if not num.empty:
        col = st.selectbox("变量", num.columns)
        st.bar_chart(clean[col].dropna().value_counts().sort_index())

    st.subheader("导出")

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        clean.to_excel(writer, index=False, sheet_name="clean")
        if not num.empty:
            num.describe().to_excel(writer, sheet_name="stats")

    st.download_button(
        "下载Excel",
        output.getvalue(),
        file_name="eda.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )