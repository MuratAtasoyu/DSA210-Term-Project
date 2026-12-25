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
Using the trending topics in Turkey to check whether a politician was trending on their shock days. Using retweet/reply networks to see who interacted with the politician before and after the shock.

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
- **trends (Turkey, Jul 2022 – Jun 2023)**: The top trending topics in Turkey, collected about every 15–20 minutes
  - *Trend name*, *tweet volume*, *collection time*
- **events.csv (my own file)**: Political events with dates and source links
  - *Date*, *politician*, *event type* ("taking sides", such as supporting a candidate or changing alliance, or "visibility", such as candidacy announcements and election nights)

The #Seçim2023 files I use are in the `data/` folder. The dataset has a CC0 license, so it can be shared freely.

## Tools and Technologies

- **Python**: Main language for the analysis
- **Jupyter Notebook**: For running the analysis step by step
- **Pandas & NumPy**: For combining, cleaning and transforming the monthly files
- **SciPy**: For the hypothesis tests (t-test and Wilcoxon test)
- **Matplotlib**: For the graphs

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

The event days come from `events.csv`. I prepared this file from news sources before I analyzed the follower numbers. It has 24 events between December 2022 and June 2023:
- 10 "taking sides" events: decisions such as supporting a candidate, leaving or joining an alliance, or leaving the race.
- 14 "visibility" events: candidacy announcements, election days and a court decision.

Sinan Oğan's decision is the example that gave me the idea for this project. For this reason, I will report the result both with and without this event.

## Visualization
- Line plot of follower numbers with event days marked on the timeline.
- Dot plot of the percentile of each event, grouped by event type.
- Bar plot of gain and loss shocks for each month.
- Bar plot that compares how often politicians were trending on shock days and on normal days.
- Network graphs that compare who interacted with a politician before and after a shock.

## Example Analysis
- Look at Sinan Oğan's follower change before and after he announced his support on 22 May 2023.
- Compare "taking sides" events (supporting a candidate, changing party or alliance) with "visibility" events (candidacy announcements, election nights) to see which type causes stronger reactions.
- Check if politicians are trending more often on their shock days than on normal days.
- Compare how many shocks are gains and how many are losses.
- Check if politicians who changed parties or alliances lost followers on the day of the change.
- Compare the follower changes of candidates after the first round (14 May 2023) and during the second-round period (25 May – 1 June 2023, because daily data for 26–31 May is missing).

## Key Results

![Sinan Oğan's followers in May and June 2023](figures/ogan_followers.png)

After he announced his support for Erdoğan on 22 May 2023, Sinan Oğan's account lost about 89,000 followers in one day. However, this is the only clear "unfollow reaction" in my event list.

![Follower change on event days](figures/event_percentiles.png)

| Decision events | n | Mean percentile | p-value | Decision |
|---|---|---|---|---|
| All | 7 | 0.743 | 0.940 | Fail to reject H₀ |
| Without Oğan | 6 | 0.867 | 0.999 | Fail to reject H₀ |

- **I fail to reject H₀.** In 6 of the 7 decision events, the politician actually *gained* more followers than on a normal day.
- Decision days and visibility days look very similar, so a political decision seems to bring attention and new followers more than unfollows.
- In the whole dataset, 82% of the 3,378 follower shocks are gains and only 18% are losses.
- On days with a sudden follower gain, the politician was trending in Turkey about 7 times more often than on normal days (30.0% vs 4.1% for accounts that trended at least once). So the shocks match real public attention.

The full methodology, all results and the limitations are in the **[Final Report](final_report.md)**.

## Conclusion
- **Do political decisions cause follower losses that we can measure?** Mostly no. Only Sinan Oğan's support for Erdoğan caused a clear loss. In 6 of the 7 decision events, the politician gained followers.
- **Do people react more strongly when a politician takes sides than when a politician just becomes more visible?** No. Both types of events bring more followers than a normal day, and they look very similar.
- **Can trending topics explain why a shock happened?** Partly. Politicians trend much more often on their shock days, so many shocks come from moments of high public attention.
- **Are follower shocks mostly gains or losses?** Mostly gains (82%). Sudden losses are rare.

---

## How to Reproduce the Analysis & Project Structure

**Project Structure:**
* `final_report.md`: The final report with the methodology, results, discussion and limitations.
* `analysis.ipynb`: The main Jupyter Notebook with all the steps: data cleaning, event matching, shock detection, hypothesis testing and visualizations.
* `events.csv`: My political event calendar with dates, event types and source links.
* `figures/`: Figures used in this README.
* `requirements.txt`: The Python libraries needed to run the code.
* `data/`: The #Seçim2023 files used in the analysis: monthly account statistics and Turkey-wide trends.

**Instructions:**
1. Clone the repository.
2. Install the libraries: `pip install -r requirements.txt`
3. Open Jupyter Notebook and run `analysis.ipynb` from top to bottom.

## References
Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
