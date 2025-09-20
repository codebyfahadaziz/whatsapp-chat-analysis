import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

import helper as h   # all functions are inside helper.py

# ============= STREAMLIT APP ============= #
st.set_page_config(page_title="WhatsApp Analyzer", layout="wide")

st.sidebar.title("📊 WhatsApp Chat Analyzer")
uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type=["csv"])

if uploaded_file is not None:
    # ===== Load Data =====
    df = pd.read_csv(uploaded_file)
    st.write("Columns in CSV:", df.columns.tolist())

    # ✅ Create datetime column from year, month, day, hour, minute
    if set(["year", "month", "day", "hour", "minute"]).issubset(df.columns):
        if df["month"].dtype == object:  # means it's strings, not numbers
            df["month"] = pd.to_datetime(df["month"], format="%B").dt.month

            # Now safely create datetime
        df["date"] = pd.to_datetime(df[["year", "month", "day", "hour", "minute"]])
        df["date"] = pd.to_datetime(df[["year", "month", "day", "hour", "minute"]])
    else:
        st.error("❌ CSV must contain year, month, day, hour, and minute columns.")
        st.stop()

    # ===== User Selection =====
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis for", user_list)

    if st.sidebar.button("Show Analysis"):
        # ========== STATS ==========
        num_messages, num_words, media_files, links = h.fetch_stats(selected_user, df)
        st.subheader("📌 Key Statistics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Messages", num_messages)
        col2.metric("Total Words", num_words)
        col3.metric("Media Shared", media_files)
        col4.metric("Links Shared", links)

        # ========== MOST BUSY USERS ==========
        if selected_user == "Overall":
            st.subheader("👥 Most Busy Users")
            x, new_df = h.most_busy_person(df)
            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color="blue")
                plt.xticks(rotation=90)
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)

        # ========== WORDCLOUD ==========
        st.subheader("☁️ Word Cloud")
        df_wc = h.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots()
        ax.imshow(df_wc)
        ax.axis("off")
        st.pyplot(fig)

        # ========== MOST COMMON WORDS ==========
        st.subheader("🔠 Most Common Words")
        most_common_df = h.most_common_words(selected_user, df)
        fig, ax = plt.subplots()
        ax.bar(most_common_df['Word'], most_common_df['Count'], color="blue")
        plt.xticks(rotation=90)
        st.pyplot(fig)
        st.dataframe(most_common_df)

        # ========== EMOJI ANALYSIS ==========
        st.subheader("😀 Emoji Analysis")
        emoji_df = h.emoji_helper(selected_user, df)
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emoji_df)
        with col2:
            chart_type = st.radio("Choose Chart Type:", ("Bar Chart", "Pie Chart"), horizontal=True)
            if chart_type == "Bar Chart":
                emoji_sorted = emoji_df.sort_values(by="Count", ascending=True)
                fig, ax = plt.subplots()
                colors = ["red"] + ["skyblue"] * (len(emoji_sorted) - 1)
                ax.barh(emoji_sorted['Emoji'], emoji_sorted['Count'], color=colors)
                ax.set_xlabel("Count")
                ax.set_ylabel("Emoji")
                for i, v in enumerate(emoji_sorted['Count']):
                    ax.text(v + 0.5, i, str(v), va="center")
                st.pyplot(fig)
            else:  # Pie Chart
                top_n = 5
                emoji_sorted = emoji_df.sort_values(by="Count", ascending=False)
                top_emojis = emoji_sorted.head(top_n)
                others = pd.DataFrame([["Others", emoji_sorted['Count'][top_n:].sum()]],
                                      columns=['Emoji', 'Count'])
                final_df = pd.concat([top_emojis, others])
                fig, ax = plt.subplots()
                ax.pie(final_df['Count'],
                       labels=final_df['Emoji'],
                       autopct="%0.1f%%",
                       startangle=90,
                       counterclock=False)
                st.pyplot(fig)

        # ========== MESSAGE TYPE BREAKDOWN ==========
        st.subheader("📂 Message Type Breakdown")
        type_df = h.message_type_breakdown(selected_user, df)
        fig, ax = plt.subplots()
        ax.pie(type_df["Count"], labels=type_df["Type"], autopct="%0.1f%%", startangle=90)
        st.pyplot(fig)

        # ========== MONTHLY TIMELINE ==========
        st.subheader("📅 Monthly Activity Timeline")
        try:
            # Convert month names (like "March") to numbers


            timeline = h.monthly_timeline(selected_user, df)
            st.write("🔍 Timeline preview:", timeline.head())  # debug preview
            month_col = [c for c in timeline.columns if "month" in c.lower()][0]
            msg_col = [c for c in timeline.columns if "message" in c.lower() or "count" in c.lower()][0]
            fig, ax = plt.subplots()
            ax.plot(timeline[month_col].astype(str), timeline[msg_col], marker="o", color="blue")
            ax.set_xlabel("Month")
            ax.set_ylabel("Messages")
            plt.xticks(rotation=45)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"⚠️ Error in monthly timeline: {e}")

        # ========== ACTIVITY HEATMAP ==========
        st.subheader("⏰ Weekly Activity Heatmap (Day vs Hour)")
        heatmap_data = h.activity_heatmap(selected_user, df)
        fig, ax = plt.subplots(figsize=(10, 4))
        sns.heatmap(heatmap_data, cmap="Blues", ax=ax)
        st.pyplot(fig)



