# DSA210 - Term Project
# Unfollow as a Political Signal: Follower Shocks in the 2023 Turkish Elections

## Project Overview
In this project, I am investigating whether Twitter users react to political decisions by following or unfollowing politicians. Using the #Seçim2023 dataset, I track the follower counts of around 1,500 Turkish political accounts between July 2022 and June 2023. My goal is to find the days where an account suddenly gains or loses a large number of followers ("follower shocks") and to test whether these shocks are connected to real political events such as candidacy announcements, alliance crises and endorsements.

The idea came from a single example in the data. Between the two rounds of the 2023 presidential election, Sinan Oğan's account gained more than 380,000 followers. On 22 May 2023 he announced which candidate he would support in the run-off, and in the following day his account lost roughly 89,000 followers. I want to find out whether this is a one-time case or a general pattern.

This README is also the presentation of the project. All findings, figures and conclusions will be added here as the project progresses.

## Objectives

### Detecting Follower Shocks
Building a method that flags unusual follower changes for each account, based on that account's own normal daily change.

### Connecting Shocks to Events
Checking whether follower shocks happen on days with known political events, using an event calendar that I prepare before looking at the follower data.

### Explaining Shocks with Trends and Interactions
Using city-level trending topics and retweet/reply networks to see what people were talking about on shock days and who was interacting with the politician before and after.

### Applying Hypothesis Testing
Testing my claims with a clear H₀ / H₁ structure instead of relying only on interesting-looking graphs.

## Motivation

**Measuring Public Reaction**

Polls are expensive and slow. If follower counts react quickly to political decisions, they can be used as a cheap, real-time signal of how the public responds to a politician.

**A Different Angle on the Dataset**

Most analyses of election data on Twitter focus on tweet volumes or bots. This project looks at follower changes over time, which is a less explored side of the #Seçim2023 dataset.

**Real-Life Relevance**

The 2023 elections, the 6 February earthquake and the changing alliances created a period full of sudden political events, which makes it a good setting to study public reactions.

## Dataset
All data comes from the **#Seçim2023** dataset (Najafi et al., 2024), combined with an event calendar that I build from public news sources. The files I use and the variables they include:

- **account_statistics (Jul 2022 – Jun 2023)**: Near-daily statistics of each tracked account
  - *followers*, *friends* (accounts followed), *tweets*, *listed*, *favourites*
- **TwitterAccountList.csv**: 1,588 political accounts
  - *Full name*, *political party*, *role* (e.g. party leader, deputy chair)
- **trends (12 cities + Turkey)**: Trending topics collected every ~15–20 minutes
  - *Trend name*, *tweet volume*, *collection time*
- **tweetnet (Mar – Jun 2023)**: Interactions between users
  - *Tweet type* (original, retweet, reply, quote), *referenced user*, *hashtags*, *mentions*
- **events.csv (own)**: Political events with dates and source links
  - *Date*, *politician*, *event type* ("taking sides" such as endorsements and alliance changes, or "visibility" such as candidacy announcements and election nights)

The raw data is not stored in this repository because of its size (see *How to Reproduce*).

## Tools and Technologies

- **Python**: For data processing and analysis
- **Pandas**: For merging and cleaning the monthly files
- **SciPy**: For the hypothesis tests
- **NetworkX**: For the retweet/reply networks
- **Matplotlib/Seaborn**: For the visualizations

## Analysis Plan

### Data Collection & Cleaning
- Merge the monthly account statistics into a single table with one row per account and day.
- Remove duplicate records and standardize party labels (some labels are inconsistent).
- Document missing days. The data has no records for 28–30 April, 26–31 May (including the run-off on 28 May) and 10–15 June 2023.
- Use the average daily change between two records, so that a gap of several days does not look like a single-day shock.
- Take into account that the number of tracked accounts grows over time (934 accounts in July 2022, about 1,400 from November 2022, 1,714 in June 2023).

### Data Exploration
- Visualize follower trends of party leaders and presidential candidates.
- Compare the size of daily follower changes across parties, adjusted for the number of accounts per party (AKP has 556 accounts while İYİ has only 56).
- Look at how trending topics changed around major events.

### Shock Detection
- For each account, calculate the typical daily follower change and how much it usually varies.
- Flag days where the change is far outside this normal range as shocks (gain or loss).

### Hypothesis Testing
- **H₀:** On days with a political decision, a politician's follower change is not different from their normal daily change.
- **H₁:** On days with a political decision, a politician's follower change is lower than their normal daily change.

The test will use a significance level of α = 0.05.

The event days come from `data/events.csv`, which I prepared from news sources before analyzing the follower numbers. It has 24 events between December 2022 and June 2023: 10 "taking sides" events (decisions such as endorsements, leaving or joining an alliance, withdrawing from the race) and 14 "visibility" events (candidacy announcements, election days, a court decision). Since Sinan Oğan's endorsement is the example that inspired the project, I will report the result both with and without this event.

## Visualization
- Line plots of follower counts with event days marked on the timeline.
- Bar plots of the number of gain and loss shocks per party.
- Heatmaps showing which politicians were trending in which cities on shock days.
- Network graphs comparing who interacted with a politician before and after a shock.

## Example Analysis
- Analyze the follower change of Sinan Oğan before and after the 22 May 2023 endorsement.
- Compare "taking sides" events (endorsements, alliance or party changes) with "visibility" events (candidacy announcements, election nights) to see which type causes stronger reactions.
- Check whether politicians are trending more often on their shock days than on normal days.
- Compare how many shocks are gains and how many are losses.
- Check whether politicians who changed parties or alliances lost followers on the day of the change.
- Compare the follower changes of candidates after the first round (14 May 2023) and across the run-off period (25 May – 1 June 2023, since daily data for 26–31 May is missing).

## Results
*This section will be updated with figures and findings as the analysis is completed.*

## Conclusion
At the end of this project, I want to answer these questions:
- Do political decisions cause measurable follower losses?
- Do people react more strongly when a politician takes sides than when a politician simply becomes more visible?
- Can trending topics explain why a shock happened?
- Are follower shocks mostly gains or losses?

---

## How to Reproduce the Analysis & Project Structure

**Project Structure:**
* `src/01_build_account_stats.py`: Merges the monthly account statistics into one table and reports missing days.
* `src/02_check_events.py`: Matches each event with the politician's account and checks whether follower data exists on the event day.
* `data/events.csv`: Political event calendar with dates, event types and source links.
* `data/raw/`: Original #Seçim2023 files (not included in the repository).
* `data/processed/`: Cleaned tables created by the scripts (not included in the repository).
* `notebooks/`: Exploration notebooks.
* `figures/`: Figures used in this README.

**Instructions:**
1. Clone the repository.
2. Download the #Seçim2023 dataset from Harvard Dataverse.
3. Put the `account_statistics_*.jsons.gz` files into `data/raw/profiles/`.
4. Run `python src/01_build_account_stats.py`.
5. Run `python src/02_check_events.py`.

## References
Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
