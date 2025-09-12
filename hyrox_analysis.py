#!/usr/bin/env python3
"""
HYROX Results Analysis Script
Analyzes the correlation between top 3 finishes and time spent at each station.
Creates visualizations and statistical analysis of HYROX performance data.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import pearsonr, spearmanr
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class HyroxAnalyzer:
    def __init__(self, csv_file="hyrox_results.csv"):
        """Initialize the analyzer with HYROX results data"""
        self.csv_file = csv_file
        self.df = None
        self.workout_columns = [
            'Running_1', 'Running_2', 'Running_3', 'Running_4', 
            'Running_5', 'Running_6', 'Running_7', 'Running_8',
            'SkiErg_1000m', 'Sled_Push_50m', 'Sled_Pull_50m', 
            'Burpee_Broad_Jump_80m', 'Row_1000m', 'Farmers_Carry_200m', 
            'Sandbag_Lunges_100m', 'Wall_Balls', 'Roxzone_Time'
        ]
        self.all_workout_columns = self.workout_columns
        self.load_data()
    
    def load_data(self):
        """Load and preprocess the HYROX results data"""
        print("Loading HYROX results data...")
        self.df = pd.read_csv(self.csv_file)
        
        # Convert Rank to numeric, handling any non-numeric values
        self.df['Rank'] = pd.to_numeric(self.df['Rank'], errors='coerce')
        
        # Convert Rank_AG to numeric, handling any non-numeric values
        self.df['Rank_AG'] = pd.to_numeric(self.df['Rank_AG'], errors='coerce')
        
        # Create top 3 indicator based on age group ranking
        self.df['Top3_AG'] = self.df['Rank_AG'] <= 3
        
        # Convert time columns to seconds
        self.convert_times_to_seconds()
        
        print(f"Loaded {len(self.df)} records")
        print(f"Top 3 athletes (overall): {self.df['Rank'] <= 3}")
        print(f"Top 3 athletes (age group): {self.df['Top3_AG'].sum()}")
    
    def convert_times_to_seconds(self):
        """Convert all time columns from MM:SS format to seconds"""
        for col in self.workout_columns + ['Total_Time']:
            if col in self.df.columns:
                self.df[f'{col}_seconds'] = self.df[col].apply(self.time_to_seconds)
        
        # Skip combined running time for now
    
    def time_to_seconds(self, time_str):
        """Convert time string (MM:SS or HH:MM:SS) to seconds"""
        if pd.isna(time_str) or time_str in ['N/A', '–', '-', '']:
            return np.nan
        
        try:
            # Handle different time formats
            if ':' in str(time_str):
                parts = str(time_str).split(':')
                if len(parts) == 2:  # MM:SS format
                    minutes, seconds = parts
                    return int(minutes) * 60 + int(seconds)
                elif len(parts) == 3:  # HH:MM:SS format
                    hours, minutes, seconds = parts
                    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)
            else:
                return np.nan
        except (ValueError, AttributeError):
            return np.nan
    
    def add_combined_running_time(self):
        """Add a column that combines all 8 running times"""
        running_columns = [f'Running_{i}_seconds' for i in range(1, 9)]
        
        # Calculate combined running time (sum of all 8 runs)
        self.df['Combined_Running_Time_seconds'] = 0
        valid_runs = 0
        
        for col in running_columns:
            if col in self.df.columns:
                # Add running time, treating NaN as 0 for this calculation
                self.df['Combined_Running_Time_seconds'] += self.df[col].fillna(0)
                valid_runs += 1
        
        # Convert back to MM:SS format for readability
        self.df['Combined_Running_Time'] = self.df['Combined_Running_Time_seconds'].apply(
            lambda x: f"{int(x//60):02d}:{int(x%60):02d}" if not pd.isna(x) and x > 0 else "N/A"
        )
        
        print(f"Added combined running time column (sum of {valid_runs} runs)")
    
    def analyze_top3_correlations(self):
        """Analyze correlations between top 3 age group finishes and station times"""
        print("\n" + "="*60)
        print("TOP 3 AGE GROUP vs STATION TIME CORRELATION ANALYSIS")
        print("="*60)
        
        # Calculate correlations for each station
        correlations = {}
        
        for col in self.workout_columns:
            if f'{col}_seconds' in self.df.columns:
                # Remove NaN values for correlation calculation
                valid_data = self.df[['Top3_AG', f'{col}_seconds']].dropna()
                
                if len(valid_data) > 10:  # Need sufficient data points
                    # Convert Top3_AG to numeric (0/1) for correlation
                    top3_numeric = valid_data['Top3_AG'].astype(int)
                    station_times = valid_data[f'{col}_seconds']
                    
                    # Calculate Pearson correlation
                    pearson_corr, pearson_p = pearsonr(top3_numeric, station_times)
                    
                    # Calculate Spearman correlation
                    spearman_corr, spearman_p = spearmanr(top3_numeric, station_times)
                    
                    correlations[col] = {
                        'pearson_corr': pearson_corr,
                        'pearson_p': pearson_p,
                        'spearman_corr': spearman_corr,
                        'spearman_p': spearman_p,
                        'n_samples': len(valid_data)
                    }
        
        # Create correlation summary
        corr_df = pd.DataFrame(correlations).T
        corr_df = corr_df.sort_values('pearson_corr', ascending=False)
        
        print("\nCorrelation Summary (Pearson):")
        print("-" * 50)
        for station, data in corr_df.iterrows():
            print(f"{station:25} | r={data['pearson_corr']:6.3f} | p={data['pearson_p']:8.4f} | n={data['n_samples']:4.0f}")
        
        return corr_df
    
    def create_training_priority_matrix(self):
        """Create a training priority matrix based on performance gaps and correlations"""
        print("\nCreating training priority matrix...")
        
        # Calculate priority scores for each station
        priority_data = {}
        
        for col in self.workout_columns:
            if f'{col}_seconds' in self.df.columns:
                top3_data = self.df[self.df['Top3_AG']][f'{col}_seconds'].dropna()
                other_data = self.df[~self.df['Top3_AG']][f'{col}_seconds'].dropna()
                
                if len(top3_data) > 0 and len(other_data) > 0:
                    # Calculate performance gap
                    gap_percentage = ((other_data.mean() - top3_data.mean()) / other_data.mean()) * 100
                    
                    # Calculate correlation with age group rank
                    valid_data = self.df[['Rank_AG', f'{col}_seconds']].dropna()
                    if len(valid_data) > 10:
                        corr, p_val = pearsonr(valid_data['Rank_AG'], valid_data[f'{col}_seconds'])
                    else:
                        corr, p_val = 0, 1
                    
                    # Calculate priority score (weighted combination)
                    priority_score = (gap_percentage * 0.6) + (abs(corr) * 100 * 0.4)
                    
                    priority_data[col] = {
                        'gap_percentage': gap_percentage,
                        'correlation': corr,
                        'priority_score': priority_score,
                        'top3_avg': top3_data.mean(),
                        'other_avg': other_data.mean(),
                        'time_saved': other_data.mean() - top3_data.mean()
                    }
        
        # Sort by priority score
        sorted_priorities = sorted(priority_data.items(), key=lambda x: x[1]['priority_score'], reverse=True)
        
        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Priority Score Ranking
        stations = [item[0].replace('_', ' ') for item in sorted_priorities]
        scores = [item[1]['priority_score'] for item in sorted_priorities]
        
        bars1 = ax1.barh(range(len(stations)), scores, color='red', alpha=0.7)
        ax1.set_yticks(range(len(stations)))
        ax1.set_yticklabels(stations)
        ax1.set_xlabel('Priority Score')
        ax1.set_title('Training Priority Ranking', fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, score) in enumerate(zip(bars1, scores)):
            ax1.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{score:.1f}', ha='left', va='center', fontsize=8)
        
        # Plot 2: Performance Gap vs Correlation
        gaps = [item[1]['gap_percentage'] for item in sorted_priorities]
        correlations = [abs(item[1]['correlation']) for item in sorted_priorities]
        
        scatter = ax2.scatter(gaps, correlations, s=100, alpha=0.7, c=scores, cmap='RdYlGn_r')
        ax2.set_xlabel('Performance Gap (%)')
        ax2.set_ylabel('Correlation with Age Group Rank')
        ax2.set_title('Performance Gap vs Correlation', fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # Add station labels
        for i, station in enumerate(stations):
            ax2.annotate(station, (gaps[i], correlations[i]), 
                        xytext=(5, 5), textcoords='offset points', fontsize=8)
        
        # Add colorbar
        plt.colorbar(scatter, ax=ax2, label='Priority Score')
        
        # Plot 3: Time Savings Potential
        time_savings = [item[1]['time_saved'] for item in sorted_priorities]
        bars3 = ax3.bar(range(len(stations)), time_savings, color='blue', alpha=0.7)
        ax3.set_xlabel('Stations (Ranked by Priority)')
        ax3.set_ylabel('Potential Time Savings (seconds)')
        ax3.set_title('Time Savings Potential', fontweight='bold')
        ax3.set_xticks(range(len(stations)))
        ax3.set_xticklabels(stations, rotation=45, ha='right')
        ax3.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, saving) in enumerate(zip(bars3, time_savings)):
            ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{saving:.0f}s', ha='center', va='bottom', fontsize=8)
        
        # Plot 4: Top 10 Priority Stations
        top_10 = sorted_priorities[:10]
        top_10_stations = [item[0].replace('_', ' ') for item in top_10]
        top_10_scores = [item[1]['priority_score'] for item in top_10]
        
        bars4 = ax4.barh(range(len(top_10_stations)), top_10_scores, color='green', alpha=0.7)
        ax4.set_yticks(range(len(top_10_stations)))
        ax4.set_yticklabels(top_10_stations)
        ax4.set_xlabel('Priority Score')
        ax4.set_title('Top 10 Training Priorities', fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, score) in enumerate(zip(bars4, top_10_scores)):
            ax4.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{score:.1f}', ha='left', va='center', fontsize=8)
        
        plt.tight_layout()
        plt.savefig('hyrox_training_priority_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Training priority matrix saved as 'hyrox_training_priority_matrix.png'")
        
        # Print top 10 priorities
        print("\n🎯 TOP 10 TRAINING PRIORITIES:")
        for i, (station, data) in enumerate(top_10, 1):
            print(f"{i:2d}. {station.replace('_', ' '):<25} | Score: {data['priority_score']:5.1f} | "
                  f"Gap: {data['gap_percentage']:5.1f}% | Time Saved: {data['time_saved']:4.0f}s")
        
        return priority_data
    
    def create_age_group_performance_breakdown(self):
        """Create analysis showing performance patterns by age group"""
        print("\nCreating age group performance breakdown...")
        
        # Calculate top 3 performance by age group
        age_group_stats = {}
        
        for age_group in self.df['Age_Group'].unique():
            if pd.notna(age_group) and age_group != 'Unknown':
                group_data = self.df[self.df['Age_Group'] == age_group]
                top3_in_group = group_data[group_data['Top3_AG']]
                others_in_group = group_data[~group_data['Top3_AG']]
                
                if len(top3_in_group) > 0 and len(others_in_group) > 0:
                    age_group_stats[age_group] = {
                        'total_athletes': len(group_data),
                        'top3_count': len(top3_in_group),
                        'avg_total_time_top3': top3_in_group['Total_Time_seconds'].mean() if 'Total_Time_seconds' in top3_in_group.columns else 0,
                        'avg_total_time_others': others_in_group['Total_Time_seconds'].mean() if 'Total_Time_seconds' in others_in_group.columns else 0
                    }
        
        # Create visualization
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Plot 1: Athletes per age group
        age_groups = list(age_group_stats.keys())
        athlete_counts = [age_group_stats[ag]['total_athletes'] for ag in age_groups]
        top3_counts = [age_group_stats[ag]['top3_count'] for ag in age_groups]
        
        x = np.arange(len(age_groups))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, athlete_counts, width, label='Total Athletes', color='lightblue', alpha=0.8)
        bars2 = ax1.bar(x + width/2, top3_counts, width, label='Top 3 Athletes', color='gold', alpha=0.8)
        
        ax1.set_xlabel('Age Group')
        ax1.set_ylabel('Number of Athletes')
        ax1.set_title('Athletes by Age Group', fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(age_groups, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 10,
                    f'{int(height)}', ha='center', va='bottom')
        
        for bar in bars2:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Plot 2: Performance gap by age group
        performance_gaps = []
        for ag in age_groups:
            if age_group_stats[ag]['avg_total_time_others'] > 0:
                gap = (age_group_stats[ag]['avg_total_time_others'] - age_group_stats[ag]['avg_total_time_top3']) / age_group_stats[ag]['avg_total_time_others'] * 100
                performance_gaps.append(gap)
            else:
                performance_gaps.append(0)
        
        bars3 = ax2.bar(age_groups, performance_gaps, color='green', alpha=0.7)
        ax2.set_xlabel('Age Group')
        ax2.set_ylabel('Performance Gap (%)')
        ax2.set_title('Top 3 Performance Advantage by Age Group', fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
        
        # Add value labels
        for bar, gap in zip(bars3, performance_gaps):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{gap:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('hyrox_age_group_breakdown.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Age group breakdown saved as 'hyrox_age_group_breakdown.png'")
    
    def create_top3_performance_analysis(self):
        """Create detailed analysis of top 3 performance patterns"""
        print("\nCreating top 3 performance analysis...")
        
        # Calculate mean times for top 3 age group vs others
        top3_means = {}
        other_means = {}
        
        for col in self.workout_columns:
            if f'{col}_seconds' in self.df.columns:
                top3_data = self.df[self.df['Top3_AG']][f'{col}_seconds'].dropna()
                other_data = self.df[~self.df['Top3_AG']][f'{col}_seconds'].dropna()
                
                if len(top3_data) > 0:
                    top3_means[col] = top3_data.mean()
                if len(other_data) > 0:
                    other_means[col] = other_data.mean()
        
        # Create comparison plot
        stations = list(top3_means.keys())
        top3_values = [top3_means[station] for station in stations]
        other_values = [other_means[station] for station in stations]
        
        # Calculate percentage differences
        pct_diffs = [(other - top3) / other * 100 for top3, other in zip(top3_values, other_values)]
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 12))
        
        # Plot 1: Absolute times
        x = np.arange(len(stations))
        width = 0.35
        
        ax1.bar(x - width/2, top3_values, width, label='Top 3 AG', color='gold', alpha=0.8)
        ax1.bar(x + width/2, other_values, width, label='Others', color='lightblue', alpha=0.8)
        
        ax1.set_xlabel('Stations')
        ax1.set_ylabel('Mean Time (seconds)')
        ax1.set_title('Mean Station Times: Top 3 Age Group vs Others', fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels([s.replace('_', ' ') for s in stations], rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Percentage differences
        colors = ['green' if diff > 0 else 'red' for diff in pct_diffs]
        bars = ax2.bar(x, pct_diffs, color=colors, alpha=0.7)
        ax2.set_xlabel('Stations')
        ax2.set_ylabel('Performance Advantage (%)')
        ax2.set_title('Top 3 Age Group Performance Advantage by Station', fontweight='bold')
        ax2.set_xticks(x)
        ax2.set_xticklabels([s.replace('_', ' ') for s in stations], rotation=45, ha='right')
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar, diff in zip(bars, pct_diffs):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + (0.5 if height > 0 else -0.5),
                    f'{diff:.1f}%', ha='center', va='bottom' if height > 0 else 'top')
        
        plt.tight_layout()
        plt.savefig('hyrox_top3_performance_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return pct_diffs, stations
    
    def create_station_difficulty_progression(self):
        """Create analysis showing station difficulty and progression patterns"""
        print("\nCreating station difficulty progression analysis...")
        
        # Calculate difficulty metrics for each station
        station_difficulty = {}
        
        for col in self.workout_columns:
            if f'{col}_seconds' in self.df.columns:
                station_times = self.df[f'{col}_seconds'].dropna()
                if len(station_times) > 0:
                    # Calculate various difficulty metrics
                    station_difficulty[col] = {
                        'mean_time': station_times.mean(),
                        'std_time': station_times.std(),
                        'cv': station_times.std() / station_times.mean(),  # Coefficient of variation
                        'median_time': station_times.median(),
                        'q75_time': station_times.quantile(0.75),
                        'q25_time': station_times.quantile(0.25),
                        'iqr': station_times.quantile(0.75) - station_times.quantile(0.25)
                    }
        
        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Mean times by station
        stations = list(station_difficulty.keys())
        mean_times = [station_difficulty[s]['mean_time'] for s in stations]
        station_names = [s.replace('_', ' ') for s in stations]
        
        bars1 = ax1.bar(range(len(stations)), mean_times, color='skyblue', alpha=0.7)
        ax1.set_xlabel('Stations')
        ax1.set_ylabel('Mean Time (seconds)')
        ax1.set_title('Average Station Times', fontweight='bold')
        ax1.set_xticks(range(len(stations)))
        ax1.set_xticklabels(station_names, rotation=45, ha='right')
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, time) in enumerate(zip(bars1, mean_times)):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 5,
                    f'{time:.0f}s', ha='center', va='bottom', fontsize=8)
        
        # Plot 2: Coefficient of variation (consistency indicator)
        cv_values = [station_difficulty[s]['cv'] for s in stations]
        bars2 = ax2.bar(range(len(stations)), cv_values, color='orange', alpha=0.7)
        ax2.set_xlabel('Stations')
        ax2.set_ylabel('Coefficient of Variation')
        ax2.set_title('Station Consistency (Lower = More Consistent)', fontweight='bold')
        ax2.set_xticks(range(len(stations)))
        ax2.set_xticklabels(station_names, rotation=45, ha='right')
        ax2.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, cv) in enumerate(zip(bars2, cv_values)):
            ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.01,
                    f'{cv:.3f}', ha='center', va='bottom', fontsize=8)
        
        # Plot 3: IQR (spread indicator)
        iqr_values = [station_difficulty[s]['iqr'] for s in stations]
        bars3 = ax3.bar(range(len(stations)), iqr_values, color='green', alpha=0.7)
        ax3.set_xlabel('Stations')
        ax3.set_ylabel('Interquartile Range (seconds)')
        ax3.set_title('Station Time Spread (Higher = More Variable)', fontweight='bold')
        ax3.set_xticks(range(len(stations)))
        ax3.set_xticklabels(station_names, rotation=45, ha='right')
        ax3.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, iqr) in enumerate(zip(bars3, iqr_values)):
            ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                    f'{iqr:.0f}s', ha='center', va='bottom', fontsize=8)
        
        # Plot 4: Running progression (if running stations exist)
        running_stations = [s for s in stations if 'Running' in s]
        if len(running_stations) >= 4:
            running_times = [station_difficulty[s]['mean_time'] for s in running_stations]
            run_numbers = [int(s.split('_')[1]) for s in running_stations]
            
            ax4.plot(run_numbers, running_times, 'o-', linewidth=2, markersize=8, color='red')
            ax4.set_xlabel('Run Number')
            ax4.set_ylabel('Mean Time (seconds)')
            ax4.set_title('Running Time Progression', fontweight='bold')
            ax4.grid(True, alpha=0.3)
            
            # Add trend line
            if len(run_numbers) > 1:
                z = np.polyfit(run_numbers, running_times, 1)
                p = np.poly1d(z)
                ax4.plot(run_numbers, p(run_numbers), "r--", alpha=0.5, label=f'Trend: {z[0]:.1f}s/run')
                ax4.legend()
        else:
            ax4.text(0.5, 0.5, 'Insufficient running data', ha='center', va='center', transform=ax4.transAxes)
            ax4.set_title('Running Time Progression', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('hyrox_station_difficulty_progression.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Station difficulty progression saved as 'hyrox_station_difficulty_progression.png'")
    
    def generate_summary_statistics(self):
        """Generate comprehensive summary statistics"""
        print("\n" + "="*60)
        print("COMPREHENSIVE SUMMARY STATISTICS")
        print("="*60)
        
        # Basic statistics
        print(f"\nDataset Overview:")
        print(f"Total athletes: {len(self.df)}")
        print(f"Top 3 athletes (overall): {(self.df['Rank'] <= 3).sum()}")
        print(f"Top 3 athletes (age group): {self.df['Top3_AG'].sum()}")
        print(f"Top 10 athletes: {(self.df['Rank'] <= 10).sum()}")
        print(f"Top 100 athletes: {(self.df['Rank'] <= 100).sum()}")
        
        # Age group distribution
        print(f"\nAge Group Distribution:")
        age_dist = self.df['Age_Group'].value_counts()
        for age_group, count in age_dist.items():
            print(f"  {age_group}: {count} athletes")
        
        # Top 3 by age group
        print(f"\nTop 3 Athletes by Age Group:")
        for age_group in self.df['Age_Group'].unique():
            if pd.notna(age_group):
                top3_in_group = self.df[(self.df['Age_Group'] == age_group) & (self.df['Top3_AG'])]
                if len(top3_in_group) > 0:
                    print(f"  {age_group}: {len(top3_in_group)} top 3 athletes")
        
        # Station performance summary
        print(f"\nStation Performance Summary (Top 3 Age Group vs Others):")
        print("-" * 60)
        print(f"{'Station':<25} {'Top 3 Avg':<12} {'Others Avg':<12} {'Difference':<12}")
        print("-" * 60)
        
        for col in self.workout_columns:
            if f'{col}_seconds' in self.df.columns:
                top3_data = self.df[self.df['Top3_AG']][f'{col}_seconds'].dropna()
                other_data = self.df[~self.df['Top3_AG']][f'{col}_seconds'].dropna()
                
                if len(top3_data) > 0 and len(other_data) > 0:
                    top3_avg = top3_data.mean()
                    other_avg = other_data.mean()
                    diff = other_avg - top3_avg
                    
                    print(f"{col.replace('_', ' '):<25} {top3_avg:<12.1f} {other_avg:<12.1f} {diff:<12.1f}")
    
    def run_complete_analysis(self):
        """Run the complete analysis suite"""
        print("Starting comprehensive HYROX analysis...")
        print("="*60)
        
        # Run all analysis components
        self.generate_summary_statistics()
        correlations = self.analyze_top3_correlations()
        priority_data = self.create_training_priority_matrix()
        self.create_age_group_performance_breakdown()
        pct_diffs, stations = self.create_top3_performance_analysis()
        self.create_station_difficulty_progression()
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE!")
        print("="*60)
        print("Generated files:")
        print("- hyrox_training_priority_matrix.png")
        print("- hyrox_age_group_breakdown.png") 
        print("- hyrox_top3_performance_analysis.png")
        print("- hyrox_station_difficulty_progression.png")
        
        return correlations, pct_diffs, stations, priority_data
    
    def analyze_top3_training_focus(self):
        """Analyze which stations/runs to focus on for top 3 performance"""
        print("\n" + "="*80)
        print("TOP 3 TRAINING FOCUS ANALYSIS")
        print("="*80)
        
        # Calculate performance gaps for each station
        performance_gaps = {}
        
        for col in self.all_workout_columns:
            if f'{col}_seconds' in self.df.columns:
                top3_data = self.df[self.df['Top3_AG']][f'{col}_seconds'].dropna()
                other_data = self.df[~self.df['Top3_AG']][f'{col}_seconds'].dropna()
                
                if len(top3_data) > 0 and len(other_data) > 0:
                    top3_avg = top3_data.mean()
                    other_avg = other_data.mean()
                    gap_seconds = other_avg - top3_avg
                    gap_percentage = (gap_seconds / other_avg) * 100
                    
                    # Calculate correlation with age group rank
                    valid_data = self.df[['Rank_AG', f'{col}_seconds']].dropna()
                    if len(valid_data) > 10:
                        corr, p_val = pearsonr(valid_data['Rank_AG'], valid_data[f'{col}_seconds'])
                    else:
                        corr, p_val = np.nan, np.nan
                    
                    performance_gaps[col] = {
                        'top3_avg': top3_avg,
                        'other_avg': other_avg,
                        'gap_seconds': gap_seconds,
                        'gap_percentage': gap_percentage,
                        'correlation': corr,
                        'p_value': p_val,
                        'top3_std': top3_data.std(),
                        'other_std': other_data.std()
                    }
        
        # Sort by gap percentage (biggest performance advantage for top 3)
        sorted_gaps = sorted(performance_gaps.items(), 
                           key=lambda x: x[1]['gap_percentage'], reverse=True)
        
        print("\nPERFORMANCE GAPS: Top 3 Age Group vs Others")
        print("-" * 80)
        print(f"{'Station':<25} {'Top3 Avg':<10} {'Others Avg':<11} {'Gap (s)':<8} {'Gap (%)':<8} {'Corr':<6}")
        print("-" * 80)
        
        for station, data in sorted_gaps:
            station_name = station.replace('_', ' ').replace('Combined Running Time', 'Combined Running')
            print(f"{station_name:<25} {data['top3_avg']:<10.1f} {data['other_avg']:<11.1f} "
                  f"{data['gap_seconds']:<8.1f} {data['gap_percentage']:<8.1f} {data['correlation']:<6.3f}")
        
        # Focus recommendations
        print("\n" + "="*80)
        print("TRAINING FOCUS RECOMMENDATIONS FOR TOP 3 FINISH")
        print("="*80)
        
        # Top 5 stations with biggest performance gaps
        top_5_gaps = sorted_gaps[:5]
        
        print("\n🎯 TOP 5 STATIONS TO FOCUS ON (Biggest Performance Gaps):")
        for i, (station, data) in enumerate(top_5_gaps, 1):
            station_name = station.replace('_', ' ').replace('Combined Running Time', 'Combined Running')
            print(f"{i}. {station_name}")
            print(f"   - Top 3 age group advantage: {data['gap_percentage']:.1f}% faster")
            print(f"   - Time gap: {data['gap_seconds']:.1f} seconds")
            print(f"   - Correlation with age group rank: {data['correlation']:.3f}")
            print()
        
        # Running analysis
        print("🏃 RUNNING ANALYSIS:")
        running_cols = [col for col in self.all_workout_columns if 'Running' in col]
        running_gaps = [(col, performance_gaps[col]) for col in running_cols if col in performance_gaps]
        
        if running_gaps:
            avg_running_gap = np.mean([data['gap_percentage'] for _, data in running_gaps])
            combined_running_gap = performance_gaps.get('Combined_Running_Time', {}).get('gap_percentage', 0)
            
            print(f"   - Average individual run advantage: {avg_running_gap:.1f}%")
            print(f"   - Combined running advantage: {combined_running_gap:.1f}%")
            print(f"   - Running represents {len(running_cols)} out of {len(self.all_workout_columns)} stations")
            
            # Individual run analysis
            print("\n   Individual Run Performance:")
            for col, data in running_gaps:
                run_num = col.split('_')[1] if 'Running_' in col else 'Combined'
                print(f"   - Run {run_num}: {data['gap_percentage']:.1f}% advantage")
        
        # Station-specific recommendations
        print("\n💪 STATION-SPECIFIC RECOMMENDATIONS:")
        
        # High impact, high correlation stations
        high_impact = [(col, data) for col, data in performance_gaps.items() 
                      if data['gap_percentage'] > 5 and abs(data['correlation']) > 0.3]
        
        if high_impact:
            print("   High Impact Stations (5%+ gap, strong correlation):")
            for col, data in high_impact:
                station_name = col.replace('_', ' ').replace('Combined Running Time', 'Combined Running')
                print(f"   - {station_name}: {data['gap_percentage']:.1f}% gap, r={data['correlation']:.3f}")
        
        # Create visualization for training focus
        self.create_training_focus_visualization(performance_gaps)
        
        return performance_gaps
    
    def create_training_focus_visualization(self, performance_gaps):
        """Create visualization showing training focus recommendations"""
        print("\nCreating training focus visualization...")
        
        # Prepare data for plotting
        stations = []
        gaps = []
        correlations = []
        colors = []
        
        for col, data in performance_gaps.items():
            station_name = col.replace('_', ' ').replace('Combined Running Time', 'Combined Running')
            stations.append(station_name)
            gaps.append(data['gap_percentage'])
            correlations.append(abs(data['correlation']))
            
            # Color coding: green for high impact, blue for medium, red for low
            if data['gap_percentage'] > 5 and abs(data['correlation']) > 0.3:
                colors.append('green')
            elif data['gap_percentage'] > 3 or abs(data['correlation']) > 0.2:
                colors.append('orange')
            else:
                colors.append('red')
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
        
        # Plot 1: Performance Gap vs Station
        y_pos = np.arange(len(stations))
        bars1 = ax1.barh(y_pos, gaps, color=colors, alpha=0.7)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(stations)
        ax1.set_xlabel('Performance Gap (%)')
        ax1.set_title('Top 3 Age Group Performance Advantage by Station', fontweight='bold', fontsize=14)
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (bar, gap) in enumerate(zip(bars1, gaps)):
            ax1.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2, 
                    f'{gap:.1f}%', va='center', fontsize=9)
        
        # Plot 2: Correlation vs Performance Gap (scatter)
        scatter = ax2.scatter(gaps, correlations, c=colors, s=100, alpha=0.7)
        ax2.set_xlabel('Performance Gap (%)')
        ax2.set_ylabel('Correlation with Age Group Rank (absolute)')
        ax2.set_title('Training Focus Matrix', fontweight='bold', fontsize=14)
        ax2.grid(True, alpha=0.3)
        
        # Add station labels
        for i, station in enumerate(stations):
            ax2.annotate(station, (gaps[i], correlations[i]), 
                        xytext=(5, 5), textcoords='offset points', fontsize=8)
        
        # Add quadrant lines
        ax2.axhline(y=0.3, color='gray', linestyle='--', alpha=0.5)
        ax2.axvline(x=5, color='gray', linestyle='--', alpha=0.5)
        
        # Add quadrant labels
        ax2.text(0.05, 0.95, 'High Impact\nFocus Here!', transform=ax2.transAxes, 
                fontsize=10, fontweight='bold', color='green', va='top')
        ax2.text(0.95, 0.05, 'Low Impact\nLower Priority', transform=ax2.transAxes, 
                fontsize=10, fontweight='bold', color='red', ha='right')
        
        plt.tight_layout()
        plt.savefig('hyrox_training_focus_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Training focus visualization saved as 'hyrox_training_focus_analysis.png'")

def main():
    """Main function to run the analysis"""
    try:
        # Initialize analyzer
        analyzer = HyroxAnalyzer()
        
        # Run complete analysis
        correlations, pct_diffs, stations, priority_data = analyzer.run_complete_analysis()
        
        # Run the new training focus analysis
        print("\n" + "="*80)
        print("RUNNING TRAINING FOCUS ANALYSIS")
        print("="*80)
        performance_gaps = analyzer.analyze_top3_training_focus()
        
        print(f"\nAnalysis completed successfully!")
        print(f"Check the generated PNG files for visualizations.")
        print(f"New files: hyrox_training_priority_matrix.png, hyrox_age_group_breakdown.png, hyrox_station_difficulty_progression.png")
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
