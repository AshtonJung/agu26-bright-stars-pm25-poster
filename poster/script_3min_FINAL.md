# AGU26 Bright STaRS iPoster — 3-minute presentation script (Ashton Jung, Abstract 2070542)

Spoken text only counts toward the word total. Opening and closing: on camera. Middle: narrate over the poster.

### 0:00–0:20  |  ON CAMERA  (37 words)
Hi, I'm Ashton Jung, a student at Troy High School in Fullerton, California. When PM2.5 spikes in Orange County, it doesn't stay high. I wanted to know how fast it recovers, and whether wind and rain matter.

### 0:20–0:55  |  POSTER: Model panel (equations)  (79 words)
My question is whether one first-order equation can describe daily PM2.5. Picture a tub with a faucet and a drain. Each day, PM2.5, C, gains a baseline amount, alpha, and loses a fraction, k, of what is already there. That fraction is beta-one times wind, plus beta-two times precipitation, plus beta-three for background loss. With the weather held fixed, there is one equilibrium, alpha over k, and the daily update is stable when k is between zero and two.

### 0:55–1:15  |  POSTER: Question & Data, then Methods  (56 words)
I used EPA daily PM2.5 from two Orange County monitors and NOAA wind and precipitation from John Wayne Airport: 4,337 days from 2014 to 2025, and 4,320 pairs of consecutive days. I fit the one-day update by least squares. After I submitted my abstract, I corrected the weather station, so a few numbers differ from it.

### 1:15–1:55  |  POSTER: One-Day-Ahead Fit, Return Tendency, Parameters  (86 words)
The one-day-ahead error is 4.30 micrograms per cubic meter RMSE, and 2.79 MAE. All three removal coefficients are positive. On an average day the removal rate is 0.35 per day: about 59 percent background loss, 38 percent wind, and 3 percent precipitation. The data show the pattern the model describes: when PM2.5 is below 5, the next-day change averages plus 1.8; above 25, minus 7.4. The model struggles with peaks: when next-day PM2.5 was above 25, the fit was too low 88 percent of the time.

### 1:55–2:25  |  POSTER: Stability & Recovery  (76 words)
On every day in the record, k is between 0.22 and 1.66, so the update is stable under each day's weather. If I add a 25-microgram pulse and hold the weather fixed, it decays back to the same equilibrium. That equilibrium ranges from 5.5 in heavy rain to 13.4 in calm, dry weather, and removing 90 percent of the pulse takes about 2 days versus 7. This part comes from the fitted equation, not from measurements.

### 2:25–2:45  |  POSTER: Limitations  (31 words)
The limits: removal is linear and spatially uniform, emissions are constant, the weather comes from one airport, and the fit statistics are in-sample. The coefficients describe association with weather, not cause.

### 2:45–3:00  |  ON CAMERA  (33 words)
What I like about this model is that every coefficient has a physical meaning, so recovery time comes straight out of the equation. Thanks for watching, and I'd be glad to answer questions.

**Total spoken words: 398**
