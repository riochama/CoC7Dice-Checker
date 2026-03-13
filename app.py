import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup

st.title("7版ダイスチェッカー")
st.write("ココフォリアのログをアップロードして、プレイヤーごとのダイス集計を表示します。")

# HTMLファイルアップロード
uploaded_file = st.file_uploader("ココフォリアのHTMLログをアップロード", type="html")

if uploaded_file is not None:
    html_content = uploaded_file.read().decode("utf-8")
    soup = BeautifulSoup(html_content, "html.parser")

    # 仮にログが <div class="log-entry"><span class="name">プレイヤー名</span><span class="result">結果</span></div> の場合
    logs = soup.find_all("div", class_="log-entry")

    data = {}
    for log in logs:
        name_tag = log.find("span", class_="name")
        result_tag = log.find("span", class_="result")
        if not name_tag or not result_tag:
            continue

        name = name_tag.text.strip()
        result = result_tag.text.strip()

        if name not in data:
            data[name] = {
                "クリティカル":0,
                "イクストリーム":0,
                "ハード成功":0,
                "レギュラー成功":0,
                "失敗":0,
                "ファンブル":0
            }

        if result in data[name]:
            data[name][result] += 1

    if data:
        df = pd.DataFrame.from_dict(data, orient="index")
        df.index.name = "名前"

        # 総ダイス数
        df["総ダイス数"] = df.sum(axis=1)

        # 最大値・最小値
        df["最大値"] = df[["クリティカル","イクストリーム","ハード成功","レギュラー成功","失敗","ファンブル"]].max(axis=1)
        df["最小値"] = df[["クリティカル","イクストリーム","ハード成功","レギュラー成功","失敗","ファンブル"]].min(axis=1)

        # 成功率
        df["成功率"] = (
            df[["クリティカル","イクストリーム","ハード成功","レギュラー成功"]].sum(axis=1)
            / df["総ダイス数"]
        )

        st.write("ダイス集計表")
        st.dataframe(df)
    else:
        st.warning("ログからデータが見つかりませんでした。HTMLの構造を確認してください。")
