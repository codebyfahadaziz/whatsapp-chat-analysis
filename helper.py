import pandas as pd
from urlextract import URLExtract
from collections import Counter
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import emoji
import seaborn as sns


extract = URLExtract()

def fetch_stats(selected_user, df):
    if selected_user == 'Overall':
        # total messages
        num_messages = df.shape[0]

        # total words
        words = []
        for message in df['message']:
            if pd.notnull(message):
                words.extend(str(message).split())

        # total media files
        media_files = df[df['message'].astype(str).str.contains('<Media omitted>', na=False)].shape[0]

        # total links
        links = []
        for message in df['message']:
            if pd.notnull(message):
                links.extend(extract.find_urls(str(message)))

        return num_messages, len(words), media_files, len(links)

    else:
        # filter for selected user
        new_df = df[df['user'] == selected_user]

        num_messages = new_df.shape[0]

        words = []
        for message in new_df['message']:
            if pd.notnull(message):
                words.extend(str(message).split())

        # media files for this user
        media_files = new_df[new_df['message'].astype(str).str.contains('<Media omitted>', na=False)].shape[0]

        # links for this user
        links = []
        for message in new_df['message']:
            if pd.notnull(message):
                links.extend(extract.find_urls(str(message)))

        return num_messages, len(words), media_files, len(links)


def most_busy_person(df):
    x = df['user'].value_counts().head()
    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'}
    )
    return x, df


def most_common_words(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    # remove group notifications and media messages
    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    # stopwords list
    stopwords = set([
        "the", "and", "to", "a", "is", "in", "for", "of", "on", "it", "this",
        "that", "i", "you", "me", "we", "they", "he", "she", "at", "by"
    ])

    words = []
    for message in temp['message'].dropna().astype(str):
        for word in message.lower().split():
            if word not in stopwords and not word.startswith("<"):
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20),
                                  columns=['Word', 'Count'])
    return most_common_df


# remove stop words
stopwords = set([
    "the", "and", "to", "a", "is", "in", "for", "of", "on", "it", "this",
    "that", "i", "you", "me", "we", "they", "he", "she", "at", "by"
])

def remove_stop_words(message):
    y = []
    for word in str(message).lower().split():
        if word not in stopwords:
            y.append(word)
    return " ".join(y)


# create wordcloud
def create_wordcloud(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    # apply stopword removal
    df['message'] = df['message'].apply(remove_stop_words)

    # join all messages
    text = df['message'].str.cat(sep=" ")

    wc = WordCloud(width=800, height=800,
                   background_color='white',
                   max_words=1000,
                   max_font_size=100)

    df_wc = wc.generate(text)
    return df_wc

def emoji_helper(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    all_emojis = []
    for message in df['message'].dropna().astype(str):
        all_emojis.extend([c for c in message if emoji.is_emoji(c)])

    emoji_df = pd.DataFrame(Counter(all_emojis).most_common(20),
                            columns=['Emoji', 'Count'])
    return emoji_df



def monthly_timeline(selected_user, df):
    timeline = df.groupby(df['date'].dt.to_period("M")).size().reset_index(name="Messages")
    timeline['month'] = timeline['date'].dt.strftime("%Y-%m")
    return timeline




# ============= HELPERS ============= #
extract = URLExtract()

def fetch_stats(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]
    num_words = sum(len(str(m).split()) for m in df['message'].dropna())
    num_media = df[df['message'].astype(str).str.contains('<Media omitted>', na=False)].shape[0]
    num_links = sum(len(extract.find_urls(str(m))) for m in df['message'].dropna())

    return num_messages, num_words, num_media, num_links


def message_type_breakdown(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    counts = {
        "Text": df[~df['message'].astype(str).str.contains('<Media omitted>', na=False)
                  & ~df['message'].astype(str).str.contains("http", na=False)].shape[0],
        "Media": df[df['message'].astype(str).str.contains('<Media omitted>', na=False)].shape[0],
        "Links": sum(len(extract.find_urls(str(m))) for m in df['message'].dropna()),
        "Emoji": sum(1 for m in df['message'].dropna().astype(str) for c in m if emoji.is_emoji(c))
    }
    return pd.DataFrame(list(counts.items()), columns=["Type", "Count"])


def monthly_timeline(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    df['month'] = df['date'].dt.to_period("M")
    timeline = df.groupby("month").size().reset_index(name="Messages")
    return timeline


def activity_heatmap(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    df['day'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    heatmap_data = df.groupby(["day", "hour"]).size().unstack(fill_value=0)
    return heatmap_data


