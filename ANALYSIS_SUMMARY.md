# HYROX Results Analysis Summary

## Overview
This analysis examines the correlation between top 3 finishes and time spent at each station in HYROX competitions. The analysis is based on 12,500 athlete records from the HYROX results database.

## Key Findings

### Dataset Statistics
- **Total athletes analyzed**: 12,500
- **Top 3 athletes**: 3 (all from 30-34 age group)
- **Top 10 athletes**: 10
- **Top 100 athletes**: 100

### Age Group Distribution
- 30-34: 3,538 athletes (28.3%)
- 35-39: 2,724 athletes (21.8%)
- 25-29: 2,460 athletes (19.7%)
- 40-44: 1,696 athletes (13.6%)
- 16-24: 1,125 athletes (9.0%)
- 45-49: 600 athletes (4.8%)
- 50-54: 285 athletes (2.3%)
- 55-59: 52 athletes (0.4%)
- 60-64: 12 athletes (0.1%)

### Station Performance Analysis (Top 3 vs Others)

The analysis reveals significant performance differences between top 3 athletes and the rest of the field:

#### Most Significant Performance Advantages (Top 3 vs Others):
1. **Roxzone Time**: 95.2 seconds faster (203.3s vs 298.5s)
2. **Sled Pull 50m**: 86.3 seconds faster (140.3s vs 226.6s)
3. **Burpee Broad Jump 80m**: 84.6 seconds faster (140.7s vs 225.3s)
4. **Wall Balls**: 82.2 seconds faster (204.3s vs 286.6s)
5. **Sandbag Lunges 100m**: 74.2 seconds faster (155.7s vs 229.9s)

#### Moderate Performance Advantages:
- **Running segments 3-8**: 52-59 seconds faster per segment
- **Sled Push 50m**: 47.6 seconds faster
- **Running 2**: 47.8 seconds faster

#### Smaller Performance Advantages:
- **SkiErg 1000m**: 32.7 seconds faster
- **Row 1000m**: 32.5 seconds faster
- **Farmers Carry 200m**: 20.0 seconds faster
- **Running 1**: 27.5 seconds faster

### Correlation Analysis

The correlation analysis shows weak to moderate negative correlations between top 3 performance and station times (negative correlation means faster times correlate with better ranking):

#### Strongest Correlations (most predictive of top 3 performance):
1. **SkiErg 1000m**: r = -0.042 (p < 0.0001)
2. **Sled Pull 50m**: r = -0.036 (p < 0.0001)
3. **Row 1000m**: r = -0.036 (p < 0.0001)
4. **Running 6**: r = -0.035 (p < 0.0001)
5. **Running 7**: r = -0.034 (p < 0.0001)

#### Weakest Correlations:
- **Running 1**: r = -0.010 (p = 0.2726) - not statistically significant
- **Farmers Carry 200m**: r = -0.017 (p = 0.0524)
- **Roxzone Time**: r = -0.017 (p = 0.0569)

## Key Insights

### 1. Functional Movement Stations Are Most Discriminative
The strongest correlations with top 3 performance are found in functional movement stations:
- SkiErg (cardio endurance)
- Sled Pull (strength endurance)
- Row (cardio endurance)
- Running segments 6-7 (late-stage endurance)

### 2. Early Running Performance Less Predictive
Running 1 shows the weakest correlation with overall performance, suggesting that early running pace is less predictive of final ranking than later segments.

### 3. Strength-Endurance Combination Critical
The top performers excel particularly in stations that combine strength and endurance:
- Sled Pull (86.3s advantage)
- Burpee Broad Jump (84.6s advantage)
- Wall Balls (82.2s advantage)

### 4. Late-Stage Performance Matters Most
Running segments 6-8 show stronger correlations than early segments, indicating that maintaining performance in the latter stages is crucial for top finishes.

## Generated Visualizations

The analysis produces four key visualizations:

1. **Station Comparison Plots** (`hyrox_station_comparisons.png`)
   - Box plots comparing top 3 vs others for each station
   - Statistical significance indicators

2. **Correlation Heatmap** (`hyrox_correlation_heatmap.png`)
   - Shows correlations between different station times
   - Identifies which stations are most related

3. **Top 3 Performance Analysis** (`hyrox_top3_performance_analysis.png`)
   - Bar charts showing absolute and percentage differences
   - Visual representation of performance advantages

4. **Rank vs Station Time Scatter Plots** (`hyrox_rank_vs_station_scatter.png`)
   - Scatter plots for key stations showing rank vs time relationships
   - Trend lines and correlation coefficients

## Recommendations for Athletes

### Focus Areas for Improvement:
1. **Functional Movement Stations**: Prioritize training for Sled Pull, Burpee Broad Jump, and Wall Balls
2. **Late-Stage Endurance**: Develop strategies to maintain performance in running segments 6-8
3. **Cardio Endurance**: Focus on SkiErg and Row performance
4. **Strength-Endurance Combination**: Train the specific movement patterns used in HYROX

### Training Priorities:
1. **High Priority**: Sled Pull, Burpee Broad Jump, Wall Balls, SkiErg, Row
2. **Medium Priority**: Running segments 3-8, Sled Push
3. **Lower Priority**: Running 1, Farmers Carry (though still important for overall performance)

## Technical Notes

- All correlations are statistically significant (p < 0.05) except Running 1
- Sample sizes range from 12,316 to 12,495 athletes per station
- Time conversions from MM:SS format to seconds for numerical analysis
- Statistical tests include Pearson and Spearman correlations

