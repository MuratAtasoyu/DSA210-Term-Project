# DSA210 - Term Project
# Unfollow as a Political Signal: Follower Shocks in the 2023 Turkish Elections

## Project Overview
In this project, I want to find out if Twitter users react to political decisions by following or unfollowing politicians. I use the #Seçim2023 dataset to follow the number of followers of about 1,500 Turkish political accounts from July 2022 to June 2023. My goal is to find the days when an account suddenly gains or loses many followers. I call these days "follower shocks". Then I want to test if these shocks are connected to real political events, for example candidacy announcements, problems inside alliances, or a politician saying which candidate they support.

The idea for this project came from one example in the data. Between the two rounds of the 2023 presidential election, Sinan Oğan's account gained more than 380,000 followers. On 22 May 2023, he said which candidate he would support in the second round. On the next day, his account lost about 89,000 followers. I want to find out if this was a single case or if it is a general pattern.

This README is also the presentation of the project. I will add all results, figures and conclusions here while I work on the project.

## Objectives

### Detecting Follower Shocks
Creating a method that finds unusual follower changes for each account. The method compares each day with that account's own normal daily change.

### Connecting Shocks to Events
Checking if follower shocks happen on days with known political events. For this, I use an event calendar that I prepare before I look at the follower data.

### Explaining Shocks with Trends and Interactions
Using trending topics in different cities to see what people were talking about on shock days. Using retweet/reply networks to see who interacted with the politician before and after the shock.

### Applying Hypothesis Testing
Testing my ideas with a clear H₀ / H₁ structure, not only with graphs that look interesting.

## Motivation

**Measuring Public Reaction**

Polls are slow and expensive, so I wondered if a simple follow or unfollow could show us how people feel about a politician's decision.

**A Different Angle on the Dataset**

Most Twitter election studies focus on tweet numbers or bots, but I was more curious about the follower numbers, which people talk about much less.

**Real-Life Relevance**

Between the elections, the earthquake and the alliances that kept changing, this period had so many surprising political moments that it felt like the right time to study this.

## Dataset
All data comes from the **#Seçim2023** dataset (Najafi et al., 2024). I also use an event calendar that I made from public news sources. These are the files I use and the information in them:

- **account_statistics (Jul 2022 – Jun 2023)**: Statistics of each tracked account, collected almost every day
  - *followers*, *friends* (accounts the user follows), *tweets*, *listed*, *favourites*
- **TwitterAccountList.csv**: 1,588 political accounts
  - *Full name*, *political party*, *role* (for example party leader, deputy chair)
- **trends (12 cities + Turkey)**: Trending topics, collected about every 15–20 minutes
  - *Trend name*, *tweet volume*, *collection time*
- **tweetnet (Mar – Jun 2023)**: Interactions between users
  - *Tweet type* (original, retweet, reply, quote), *the user who was replied to or retweeted*, *hashtags*, *mentions*
- **events.csv (my own file)**: Political events with dates and source links
  - *Date*, *politician*, *event type* ("taking sides", such as supporting a candidate or changing alliance, or "visibility", such as candidacy announcements and election nights)

The raw data is not in this repository because the files are too large (see *How to Reproduce*).

## Tools and Technologies

- **Python**: For data processing and analysis
- **Pandas**: For combining and cleaning the monthly files
- **SciPy**: For the hypothesis tests
- **NetworkX**: For the retweet/reply networks
- **Matplotlib/Seaborn**: For the graphs

## Analysis Plan

### Data Collection & Cleaning
- Combine the monthly account statistics into one table with one row for each account and each day.
- Remove repeated records and make the party names consistent (some names are written in different ways).
- Write down which days are missing. The data has no records for 28–30 April, 26–31 May (including the second round on 28 May) and 10–15 June 2023.
- Use the average daily change between two records. This way, a gap of several days does not look like a one-day shock.
- Keep in mind that the number of accounts in the data grows over time (934 accounts in July 2022, about 1,400 from November 2022, and 1,714 in June 2023).

### Data Exploration
- Draw the follower trends of party leaders and presidential candidates.
- Compare the size of daily follower changes between parties. The parties have very different numbers of accounts (AKP has 556 accounts but İYİ has only 56), so I will take this difference into account.
- Look at how trending topics changed around important events.

### Shock Detection
- For each account, find its normal daily follower change. This is the median of the previous 30 records.
- Find how much this change usually goes up and down. For this, I use the median absolute deviation (MAD).
- Turn each day's change into a robust z-score. This number shows how far a day is from the account's normal days. Days with |z| > 3.5 are shocks (a gain or a loss).
- I use the median and not the mean, because a few extreme days could change what "normal" means.
- Small accounts change very little from day to day, so even a change of a few followers can look huge. To stop this, the "normal spread" is never smaller than 10 followers or 0.1% of the account's followers.
- Some changes are data errors. For example, one account lost 36,944 followers and got 36,998 back two days later. If a change is almost completely reversed within the next two records, I do not count it as a shock.

### Hypothesis Testing
- **H₀:** On days with a political decision, a politician's follower change is not different from their normal daily change.
- **H₁:** On days with a political decision, a politician's follower change is lower than their normal daily change.

The test will use a significance level of α = 0.05. This means I reject H₀ only if the p-value is smaller than 0.05.

The event days come from `data/events.csv`. I prepared this file from news sources before I analyzed the follower numbers. It has 24 events between December 2022 and June 2023:
- 10 "taking sides" events: decisions such as supporting a candidate, leaving or joining an alliance, or leaving the race.
- 14 "visibility" events: candidacy announcements, election days and a court decision.

Sinan Oğan's decision is the example that gave me the idea for this project. For this reason, I will report the result both with and without this event.

## Visualization
- Line plots of follower numbers with event days marked on the timeline.
- Bar plots of the number of gain and loss shocks for each party.
- Heatmaps that show which politicians were trending in which cities on shock days.
- Network graphs that compare who interacted with a politician before and after a shock.

## Example Analysis
- Look at Sinan Oğan's follower change before and after he announced his support on 22 May 2023.
- Compare "taking sides" events (supporting a candidate, changing party or alliance) with "visibility" events (candidacy announcements, election nights) to see which type causes stronger reactions.
- Check if politicians are trending more often on their shock days than on normal days.
- Compare how many shocks are gains and how many are losses.
- Check if politicians who changed parties or alliances lost followers on the day of the change.
- Compare the follower changes of candidates after the first round (14 May 2023) and during the second-round period (25 May – 1 June 2023, because daily data for 26–31 May is missing).

## Results

### The example that started the project

![Sinan Oğan's followers in May and June 2023](figures/ogan_followers.png)

After the first round, Sinan Oğan's account grew very fast. After he announced his support for Erdoğan on 22 May, it lost about 89,000 followers in one day. This is the only clear "unfollow reaction" in my event list.

### Hypothesis test

For each event, I compared the follower change around the event day with the same change on each of the 60 days before. The result is a percentile: 0 means it was the worst day of those 60 days, 1 means it was the best day. If H₀ is true, the average percentile should be about 0.5.

![Follower change on event days](figures/event_percentiles.png)

| Decision events | n | Mean percentile | t | p-value | Decision |
|---|---|---|---|---|---|
| All | 7 | 0.743 | 1.81 | 0.940 | Fail to reject H₀ |
| Without Oğan | 6 | 0.867 | 5.97 | 0.999 | Fail to reject H₀ |

The p-value is much larger than 0.05, so **I fail to reject H₀**. The Wilcoxon test gives the same result (p = 0.92).

The data even points in the opposite direction: in 6 of the 7 decision events, the politician *gained* more followers than on a normal day. Only Oğan's decision fell to the bottom (percentile 0.0). Visibility events had a similar average (0.800, n = 11), so decision days and visibility days look alike. A possible explanation is that a political decision brings a lot of attention, and the new followers who come with this attention are more than the people who unfollow.

**Limitations:**
- The dataset only has the total number of followers. I cannot see how many people followed and how many unfollowed on the same day, so a real unfollow reaction can be hidden by new followers.
- Only 7 decision events could be used, which is a small sample. Fatih Erbakan's two events could not be used because his account does not have enough follower data in the 60 days before them.
- I chose this hypothesis before looking at the results, so I do not change it now. The opposite direction (decision days bring more followers) is only an observation, and it would need a new test with new events.

## Conclusion
At the end of this project, I want to answer these questions:
- Do political decisions cause follower losses that we can measure?
- Do people react more strongly when a politician takes sides than when a politician just becomes more visible?
- Can trending topics explain why a shock happened?
- Are follower shocks mostly gains or losses?

---

## How to Reproduce the Analysis & Project Structure

**Project Structure:**
* `src/01_build_account_stats.py`: Combines the monthly account statistics into one table and shows the missing days.
* `src/02_check_events.py`: Finds the account of the politician in each event and checks if there is follower data on the event day.
* `src/03_detect_shocks.py`: Calculates daily follower changes and finds follower shocks.
* `src/04_test_hypothesis.py`: Runs the hypothesis test on the decision events.
* `src/05_make_figures.py`: Draws the figures used in this README.
* `data/events.csv`: Political event calendar with dates, event types and source links.
* `data/raw/`: Original #Seçim2023 files (not in the repository).
* `data/processed/`: Cleaned tables made by the scripts (not in the repository).
* `notebooks/`: Notebooks for exploring the data.
* `figures/`: Figures used in this README.

**Instructions:**
1. Clone the repository.
2. Download the #Seçim2023 dataset from Harvard Dataverse.
3. Put the `account_statistics_*.jsons.gz` files into `data/raw/profiles/`.
4. Run `python src/01_build_account_stats.py`.
5. Run `python src/02_check_events.py`.
6. Run `python src/03_detect_shocks.py`.
7. Run `python src/04_test_hypothesis.py`.
8. Run `python src/05_make_figures.py`.

## References
Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
