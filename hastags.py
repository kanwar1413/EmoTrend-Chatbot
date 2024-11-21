import nltk
import praw
import re
from collections import Counter


nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('averaged_perceptron_tagger_eng')

reddit = praw.Reddit(
    client_id='b2ig2efkrpUXd7FW-ytxNA',      # Replace with your Reddit client_id
    client_secret='I26zHjnecz0O_xjKv7Yhn7Ggs4tVjw',  # Replace with your Reddit client_secret
    user_agent='Due_Plastic_4892'     # Replace with your Reddit user_agent
)


def extract_keywords(content):
    """
    Extracts keywords from text content using NLTK's tokenization and POS tagging.
    Filters out URLs and non-alphanumeric tokens.
    """
    tokens = nltk.word_tokenize(content)
    tags = nltk.pos_tag(tokens)
    # Filter out tokens that are URLs or non-alphanumeric (like punctuation)
    keywords = [
        word for word, tag in tags
        if (tag.startswith('NN') or tag == 'JJ' or tag == 'NNP') and re.match(r'\w+', word)
    ]
    return keywords
#
# def generate_hashtags(keywords):
#     # Generate hashtags from keywords
#     hashtags = ['#' + keyword for keyword in keywords]
#     return hashtags
#
# # Prompt the user to enter content
# content = input("Enter the content you want to generate hashtags for: ")
#
# # Extract keywords and generate hashtags
# keywords = extract_keywords(content)
# hashtags = generate_hashtags(keywords)
#
# # Print the resulting hashtags
# print("Generated hashtags:")
# for hashtag in hashtags:
#     print(hashtag)


def search_reddit_for_keywords(keywords, max_results=10):
    """
    Search Reddit posts for the provided keywords and return the most common keywords.
    """
    trending_keywords = []

    for keyword in keywords:
        print(f"Searching for Reddit posts related to '{keyword}'...")

        # Search for posts related to the keyword in all subreddits
        for submission in reddit.subreddit('all').search(keyword, limit=10, time_filter='day'):
            # Extract keywords from the post title and the post's self-text
            post_content = submission.title + " " + submission.selftext
            trending_keywords += extract_keywords(post_content)

    # Count the frequency of each keyword
    keyword_counts = Counter(trending_keywords)

    # Get the top `max_results` most common keywords
    top_keywords = keyword_counts.most_common(max_results)

    return [keyword for keyword, _ in top_keywords]


# Prompt the user to enter a topic
content = input("Enter the topic you'd like trending keywords for (e.g., 'I am an ice cream seller in Toronto'): ")

# Extract keywords from the input content
keywords = extract_keywords(content)

# Fetch the top trending keywords based on the extracted keywords
top_keywords = search_reddit_for_keywords(keywords, max_results=10)

# Print the resulting trending keywords (which are similar to hashtags)
print("\nTop Trending Keywords Related to Your Topic:")
for keyword in top_keywords:
    print(f"#{keyword}")