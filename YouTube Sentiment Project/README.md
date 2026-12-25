# YouTube Sentiment Project

**Stories (Digital Life, a series of four):**
1. [Two weeks on YouTube: GTA 6, Avengers and K-pop took over the trending list](https://socialinsightshub.com/stories/youtube-watching.html)
2. [Music gets love, Gaming gets hype: what YouTube comments say about each category](https://socialinsightshub.com/stories/youtube-categories.html)
3. [Does trending make YouTube comments meaner?](https://socialinsightshub.com/stories/youtube-trending.html)
4. [What YouTube viewers really think, and what creators and brands can do](https://socialinsightshub.com/stories/youtube-viewers.html)

This folder holds the result tables behind the stories. They come from my part of **TrendLens**, a team project that followed YouTube's trending list in 24 countries (12 to 27 November 2026).

- **Team:** Worakamon (Roni) Punark, Shizi Wang, Aleksandra Evdokimova, Yiting (Candy) Lu
- **My part:** collecting the trending data (YouTube Data API v3), the comment sentiment analysis, and the dashboard
- **Full dashboard:** https://worakamonpunark.github.io/TrendLens/
- **Code, notebooks and pipeline:** https://github.com/worakamonpunark/TrendLens

## What is here

`data/` has the small result tables (CSV) that the Hub's charts and story text read. Raw comments are not copied here; they stay in the TrendLens repository.

| File | Used for |
|---|---|
| `sentiment_feeling_shares_by_category.csv` | Positive / neutral / negative shares by category (XLM-RoBERTa) |
| `sentiment_trending_vs_control_by_category.csv` | Trending vs matched non-trending videos, by category |
| `sentiment_matched_pairs_trending_vs_control.csv` | 4,540 matched pairs |
| `sentiment_content_sentiment.csv` | Score by kind of video, and GTA 6 vs other videos |
| `sentiment_gaming_best_vs_worst_features.csv` | Most vs least positive quarter of Gaming videos |
| `sentiment_by_best_rank.csv`, `sentiment_performance_correlation.csv` | Rank, views and engagement vs sentiment |
| `sentiment_trending_vs_control_by_video_length.csv`, `sentiment_by_comment_length_xlmr.csv` | Video length and comment length |
| `sentiment_gemini_shares_random_sample.csv`, `sentiment_method_accuracy_vs_hand_labels.csv` | Overall shares (Gemini) and model accuracy vs 73 hand labels |
| `category_insights.csv`, `sentiment_gaming_winning_factors.csv` | Gemini readings behind the tips for creators and brands |
| `sentiment_gaming_sentiment_by_game.csv`, `overview_data_coverage.csv` | Score by game; data coverage |
| `category_video_summaries.csv`, `sentiment_content_topics_by_category.csv`, `trends_emerging_keywords.csv`, `trends_daily_keyword_trends.csv`, `content_by_category.csv` | Part 1: Gemini reading of top clips, topics, rising title words, videos by category |
| `sentiment_method_agreement.csv`, `sentiment_trending_vs_control_xlmr_difference.csv`, `sentiment_popular_videos_gemini_reading.csv` | Model agreement, trending gap by model, Gemini reading of the most negative / positive popular videos  |

## Method in short

- Trending videos and matched control videos (not trending, same category, similar date and channel size) for the US, Canada, the UK and Australia.
- About 10 random comments per video, scored by VADER, XLM-RoBERTa and Gemini. Accuracy against 73 comments I labelled by hand: 56%, 74% and 81%.
- XLM-RoBERTa compares groups; Gemini gives the overall shares. About two weeks of data in the GTA 6 launch window: associations, not causes.

To update the story, re-run the TrendLens analysis, copy the new tables into `data/` and run `python dashboard/export_static.py`.
