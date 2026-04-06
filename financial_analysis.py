
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import warnings
warnings.filterwarnings('ignore')

# ── 1. CREATE DATASET ────────────────────────────────────────────────────────
# Simulated multi-entity financial data (modeled after real corporate structures)

data = {
    'Month': [
        'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ] * 3,
    'Entity': (
        ['Alpha Corp'] * 12 +
        ['Beta LLC']   * 12 +
        ['Gamma Inc']  * 12
    ),
    'Revenue': [
        # Alpha Corp
        210000, 225000, 198000, 240000, 260000, 275000,
        255000, 270000, 290000, 310000, 295000, 330000,
        # Beta LLC
        130000, 125000, 140000, 135000, 150000, 160000,
        155000, 165000, 170000, 180000, 175000, 190000,
        # Gamma Inc
        95000,  102000, 98000, 110000, 115000, 108000,
        120000, 125000, 130000, 140000, 135000, 150000,
    ],
    'Payroll': [
        # Alpha Corp
        85000, 85000, 87000, 87000, 90000, 90000,
        92000, 92000, 95000, 95000, 97000, 97000,
        # Beta LLC
        52000, 52000, 53000, 53000, 55000, 55000,
        56000, 56000, 58000, 58000, 59000, 59000,
        # Gamma Inc
        38000, 38000, 39000, 39000, 40000, 40000,
        41000, 41000, 42000, 42000, 43000, 43000,
    ],
    'Operating_Expenses': [
        # Alpha Corp
        42000, 39000, 45000, 41000, 43000, 50000,
        47000, 44000, 46000, 52000, 49000, 55000,
        # Beta LLC
        26000, 24000, 27000, 25000, 28000, 30000,
        29000, 27000, 31000, 33000, 30000, 34000,
        # Gamma Inc
        19000, 18000, 20000, 19000, 21000, 22000,
        21000, 20000, 23000, 24000, 22000, 25000,
    ],
}

df = pd.DataFrame(data)
df['Total_Expenses'] = df['Payroll'] + df['Operating_Expenses']
df['Net_Income']     = df['Revenue'] - df['Total_Expenses']
df['Profit_Margin']  = (df['Net_Income'] / df['Revenue'] * 100).round(2)
df['Expense_Ratio']  = (df['Total_Expenses'] / df['Revenue'] * 100).round(2)

month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
df['Month'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)
df = df.sort_values(['Entity', 'Month']).reset_index(drop=True)

# ── 2. SUMMARY STATISTICS ────────────────────────────────────────────────────
print("=" * 60)
print("  FINANCIAL PERFORMANCE SUMMARY — ALL ENTITIES")
print("=" * 60)

summary = df.groupby('Entity').agg(
    Total_Revenue    = ('Revenue',        'sum'),
    Total_Payroll    = ('Payroll',        'sum'),
    Total_OpEx       = ('Operating_Expenses', 'sum'),
    Total_Expenses   = ('Total_Expenses', 'sum'),
    Total_Net_Income = ('Net_Income',     'sum'),
    Avg_Profit_Margin= ('Profit_Margin',  'mean'),
).reset_index()

summary['Avg_Profit_Margin'] = summary['Avg_Profit_Margin'].round(1)

for _, row in summary.iterrows():
    print(f"\n{row['Entity']}")
    print(f"  Revenue:        ${row['Total_Revenue']:>12,.0f}")
    print(f"  Payroll:        ${row['Total_Payroll']:>12,.0f}")
    print(f"  Operating Exp:  ${row['Total_OpEx']:>12,.0f}")
    print(f"  Net Income:     ${row['Total_Net_Income']:>12,.0f}")
    print(f"  Avg Margin:      {row['Avg_Profit_Margin']:>11.1f}%")

# Variance analysis
print("\n" + "=" * 60)
print("  VARIANCE ANALYSIS — Q1 vs Q4")
print("=" * 60)

q1_months = ['Jan', 'Feb', 'Mar']
q4_months = ['Oct', 'Nov', 'Dec']

for entity in df['Entity'].unique():
    edf = df[df['Entity'] == entity]
    q1_rev = edf[edf['Month'].isin(q1_months)]['Revenue'].sum()
    q4_rev = edf[edf['Month'].isin(q4_months)]['Revenue'].sum()
    variance = ((q4_rev - q1_rev) / q1_rev * 100)
    print(f"\n{entity}: Q1 Revenue ${q1_rev:,.0f} → Q4 Revenue ${q4_rev:,.0f}  ({variance:+.1f}%)")

# ── 3. VISUALIZATIONS ────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Financial Performance Analysis — Multi-Entity Report', fontsize=15, fontweight='bold', y=1.01)

colors = {'Alpha Corp': '#1F3864', 'Beta LLC': '#2E75B6', 'Gamma Inc': '#9DC3E6'}

# Chart 1 — Revenue trends
ax1 = axes[0, 0]
for entity, grp in df.groupby('Entity'):
    ax1.plot(grp['Month'].astype(str), grp['Revenue'] / 1000, marker='o', label=entity,
             color=colors[entity], linewidth=2, markersize=4)
ax1.set_title('Monthly Revenue by Entity', fontweight='bold')
ax1.set_ylabel('Revenue ($000s)')
ax1.legend(fontsize=8)
ax1.tick_params(axis='x', rotation=45)
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'${x:.0f}K'))
ax1.grid(axis='y', linestyle='--', alpha=0.4)

# Chart 2 — Expense breakdown (stacked bar, consolidated)
ax2 = axes[0, 1]
monthly = df.groupby('Month')[['Payroll', 'Operating_Expenses']].sum() / 1000
monthly.plot(kind='bar', stacked=True, ax=ax2, color=['#1F3864', '#9DC3E6'], edgecolor='none')
ax2.set_title('Total Expense Breakdown by Month', fontweight='bold')
ax2.set_ylabel('Expenses ($000s)')
ax2.set_xlabel('')
ax2.tick_params(axis='x', rotation=45)
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'${x:.0f}K'))
ax2.legend(['Payroll', 'Operating Expenses'], fontsize=8)
ax2.grid(axis='y', linestyle='--', alpha=0.4)

# Chart 3 — Profit margin trend
ax3 = axes[1, 0]
for entity, grp in df.groupby('Entity'):
    ax3.plot(grp['Month'].astype(str), grp['Profit_Margin'], marker='s', label=entity,
             color=colors[entity], linewidth=2, markersize=4)
ax3.set_title('Profit Margin % by Entity', fontweight='bold')
ax3.set_ylabel('Margin (%)')
ax3.legend(fontsize=8)
ax3.tick_params(axis='x', rotation=45)
ax3.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'{x:.0f}%'))
ax3.grid(axis='y', linestyle='--', alpha=0.4)

# Chart 4 — Annual net income comparison
ax4 = axes[1, 1]
net = summary.set_index('Entity')['Total_Net_Income'] / 1000
bars = ax4.bar(net.index, net.values, color=[colors[e] for e in net.index], edgecolor='none', width=0.5)
ax4.set_title('Annual Net Income by Entity', fontweight='bold')
ax4.set_ylabel('Net Income ($000s)')
ax4.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'${x:.0f}K'))
ax4.grid(axis='y', linestyle='--', alpha=0.4)
for bar in bars:
    ax4.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
             f'${bar.get_height():.0f}K', ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('financial_analysis_charts.png', dpi=150, bbox_inches='tight')
print("\n[Charts saved to financial_analysis_charts.png]")

# ── 4. EXPORT CLEAN DATA ─────────────────────────────────────────────────────
df.to_csv('financial_data_clean.csv', index=False)
print("[Clean dataset saved to financial_data_clean.csv]")
print("\nAnalysis complete.")
