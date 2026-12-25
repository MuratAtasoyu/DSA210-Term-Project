# Unfollow as a Political Signal: Follower Shocks in the 2023 Turkish Elections

## Abstract
This project looks at whether Twitter users react to political decisions by unfollowing politicians. Using the #Seçim2023 dataset, I followed the daily follower counts of 1,758 Turkish political accounts between July 2022 and June 2023. I built a method to find sudden follower changes ("follower shocks") and prepared a calendar of 24 political events from news sources. My hypothesis was that politicians lose followers on days when they make a political decision, such as supporting a candidate or leaving an alliance. The test did not support this: I failed to reject H₀ (p = 0.94). In most decision events, politicians actually gained followers. Only Sinan Oğan's support for Erdoğan before the run-off caused a clear follower loss. Overall, 82% of all follower shocks were gains, and on days with a sudden follower gain the politician was trending in Turkey about 7 times more often than on normal days. Together, these results suggest that political news mostly brings attention and new followers instead of unfollows.

## 1. Introduction
Polls are slow and expensive, so I wanted to see if something as simple as following or unfollowing a politician could show how people react to political decisions. The idea came from one example in the data. Between the two rounds of the 2023 presidential election, Sinan Oğan's account gained more than 380,000 followers. On 22 May 2023 he announced that he would support Erdoğan in the run-off, and the next day his account had about 89,000 fewer followers.

The main question of this project is whether this is a single case or a general pattern:

- **H₀:** On days with a political decision, a politician's follower change is not different from their normal daily change.
- **H₁:** On days with a political decision, a politician's follower change is lower than their normal daily change.

## 2. Methodology

### 2.1 Data Collection
I used two data sources:

- **#Seçim2023 dataset (Najafi et al., 2024):** The `account_statistics` files have near-daily follower, friend and tweet counts of political accounts from July 2022 to June 2023. There are 424,502 records for 1,758 accounts.
- **Turkey trends (#Seçim2023):** The top trending topics in Turkey, collected about every 15–20 minutes between July 2022 and June 2023. There are 45,583 different trends over 365 days.
- **`events.csv` (my own file):** 24 political events between December 2022 and June 2023, each with a date, the politician, the event type and a news source. There are 10 "taking sides" events (decisions such as supporting a candidate, leaving or joining an alliance, or leaving the race) and 14 "visibility" events (candidacy announcements, election days, a court decision). I prepared this file before looking at the follower numbers, so that I did not pick the events after seeing the results.

### 2.2 Data Processing
- **Combining the files:** I combined the 12 monthly files into one table with one row per account and day, and removed duplicate records.
- **Missing days:** There is no data for 28–30 April, 26–31 May (including the run-off on 28 May) and 10–15 June 2023. When there is a gap, I divide the change by the number of days, so a gap does not look like a one-day jump.
- **Growing number of accounts:** The data has 934 accounts until October 2022, about 1,400 from November 2022 and 1,714 in June 2023. Because of this, I compare months using shocks per 100 accounts.
- **Shock detection:** For each account, I compared each day's change with the median and the median absolute deviation (MAD) of its previous 30 records and calculated a robust z-score. A day with |z| > 3.5 is a shock. The normal spread is never smaller than 10 followers or 0.1% of the account's followers, because otherwise small accounts produce many false shocks.
- **Data errors:** If a change is almost completely reversed within the next two records, I treat it as a data error. For example, one account lost 36,944 followers and got 36,998 back two days later. I removed 80 such records.
- **Trend matching:** I turned every trend and every account name into a simple form (lowercase, no Turkish characters, no spaces or symbols, no titles such as "Dr."). An account counts as trending on a day if its full name is part of a trend on that day or the day before. I did not use screen names, because they gave wrong matches (for example `milliyet` matched "Milliyetçi"). 275 accounts were trending at least once.
- **Event matching:** I matched every event with the politician's account. All 24 politicians were found, and 20 events had follower data on the event day and the day before.

### 2.3 Tools Used
- **Python & Jupyter Notebook**: For the whole analysis
- **Pandas & NumPy**: For data cleaning and transformation
- **SciPy**: For the t-test and the Wilcoxon signed-rank test
- **Matplotlib**: For the visualizations

## 3. Exploratory Data Analysis (EDA)

### 3.1 Follower Shocks
I found **3,378 shock days** in **634 of the 1,758 accounts**.

| Shock type | Count | Share |
|---|---|---|
| Gain | 2,771 | 82% |
| Loss | 607 | 18% |

![Follower shocks per month](figures/shocks_by_month.png)

Gain shocks are about 4.5 times more common than loss shocks. Gain shocks become more common as the elections get closer and reach their highest level in March 2023, the month when the candidates and the alliances were announced. One possible reason is that new followers come in large groups right after a news story, while people who unfollow usually do it slowly over many days, so their effect is not strong enough on a single day.

The strongest shocks mostly belong to smaller accounts that suddenly became visible. For example, `UlviYonter` gained 224,660 followers in one day on 24 November 2022. I did not check the reason for each of these shocks one by one.

### 3.2 Trending Topics on Shock Days

![Is the politician trending on shock days?](figures/trending_on_shock_days.png)

| Day type | All accounts | Accounts that trended at least once |
|---|---|---|
| Normal day | 0.7% | 4.1% |
| Gain shock | 9.6% | 30.0% |
| Loss shock | 2.8% | 9.1% |

On a normal day, a politician is trending in only 0.7% of the cases. On a gain shock day, this rises to 9.6%. Many accounts never trend at all, so I also looked only at the 233 accounts that trended at least once and had data on those days: for them, the share rises from 4.1% to 30.0%. Loss shocks also happen more often on trending days, but much less than gain shocks. This shows that most shocks are not random or caused by data problems; they happen when people are talking about the politician.

### 3.3 The Example That Started the Project

![Sinan Oğan's followers in May and June 2023](figures/ogan_followers.png)

Oğan's account grew slowly in early May, very fast after the first round, and then dropped sharply after his announcement on 22 May. It did not recover in the following weeks.

## 4. Statistical Modeling: Hypothesis Testing

### 4.1 Method
For each event on day *d*, I measured the follower change from day *d − 1* to day *d + 1*. This two-day window covers the announcement no matter what time of day the data was collected. I compared this change with the same two-day change on each of the 60 days before the event and found its percentile: 0 means it was the worst of those days, 1 means it was the best.

If H₀ is true, the event day is just a normal day, so the mean percentile should be 0.5. If H₁ is true, it should be lower. I used a one-sided one-sample t-test (H₀: mean = 0.5, H₁: mean < 0.5) with α = 0.05. Because the sample is small, I also used the Wilcoxon signed-rank test as a check.

### 4.2 Results

![Follower change on event days](figures/event_percentiles.png)

| Decision events | n | Mean percentile | t | p-value | Wilcoxon p | Decision |
|---|---|---|---|---|---|---|
| All | 7 | 0.743 | 1.81 | 0.940 | 0.922 | Fail to reject H₀ |
| Without Oğan | 6 | 0.867 | 5.97 | 0.999 | 1.000 | Fail to reject H₀ |

Since the p-value is much larger than 0.05, **I fail to reject H₀**. I also report the result without Oğan's event, because it was the example that gave me the idea for the project. Removing it makes the mean percentile even higher.

For comparison, the 11 visibility events had a mean percentile of 0.800.

## 5. Discussion
The result points in the opposite direction of my hypothesis. In 6 of the 7 decision events, the politician gained more followers than on a normal day. Only Oğan's decision was at the very bottom (percentile 0.0, −72,507 followers in two days). Decision days and visibility days also look very similar.

My interpretation is that a political decision is first of all a moment of attention. Many people who did not follow the politician before see them in the news and start following them. Even if some followers leave, the new followers are usually more. Oğan's case may be different because he had just gained hundreds of thousands of new followers after the first round. Some of them may have followed him because they hoped he would not support Erdoğan, and his decision may have made them leave. With this data I cannot test this explanation.

The shock analysis supports the same picture: sudden gains are much more common than sudden losses in the whole dataset, and politicians are often trending on the days when they suddenly gain followers. In other words, public attention is followed by new followers much more often than by unfollows.

## 6. Limitations
- **Only net follower counts:** The dataset shows the total number of followers. I cannot see how many people followed and how many unfollowed on the same day, so a real unfollow reaction can be hidden by new followers.
- **Small sample:** Only 7 decision events could be used. Fatih Erbakan's two events could not be used because his account does not have enough data in the 60 days before them, and Zekeriya Yapıcıoğlu's event had no data on the event day.
- **Trend matching:** Different people with the same name can be mixed up (for example, an account named Mehmet Şimşek that is probably not the minister). Trends that use only a surname, such as "Erdoğan", are not counted, so the real share of trending days is probably higher.
- **Missing days:** There is no data for the run-off (28 May), so I could not study the reactions to the final result.
- **No changes after the results:** I chose the hypothesis before seeing the results, so I did not change it afterwards. The opposite direction (decision days bring more followers) is only an observation and would need a new test with new events.

## 7. Future Work
- Use the retweet and reply data to see who interacted with a politician before and after a shock.
- Build a larger event list with a fixed rule (for example, all deputies who left their party in 2023) to get a bigger sample.

## References
Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w

Iglewicz, B., & Hoaglin, D. C. (1993). *How to Detect and Handle Outliers*. ASQC Quality Press.
