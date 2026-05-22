##!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')


BASE_DIR = r"D:\数维杯\B题"
INPUT_DIR = os.path.join(BASE_DIR, "问题三_结果")  #
OUT_DIR = os.path.join(BASE_DIR, "问题三_结果")

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def load_data():
    """加载问题三的结果数据"""
    data = {}
    
    
    df2_path = os.path.join(INPUT_DIR, "问题三_数据集2等级划分结果.csv")
    if os.path.exists(df2_path):
        data['df2'] = pd.read_csv(df2_path, encoding='utf-8-sig')
        print(f"✅ 数据集2等级划分结果：{len(data['df2'])} 个文件")
    else:
        print(f"❌ 未找到数据集2等级划分结果")
        data['df2'] = pd.DataFrame()
    
 
    df3_path = os.path.join(INPUT_DIR, "问题三_数据集3等级划分结果.csv")
    if os.path.exists(df3_path):
        data['df3'] = pd.read_csv(df3_path, encoding='utf-8-sig')
        print(f"✅ 数据集3等级划分结果：{len(data['df3'])} 条记录")
    else:
        print(f"❌ 未找到数据集3等级划分结果")
        data['df3'] = pd.DataFrame()
    
    scenario_path = os.path.join(INPUT_DIR, "问题三_资源约束场景对比.csv")
    if os.path.exists(scenario_path):
        data['scenario'] = pd.read_csv(scenario_path, encoding='utf-8-sig')
        print(f"✅ 资源约束场景对比：{len(data['scenario'])} 个场景")
    else:
        print(f"❌ 未找到资源约束场景对比")
        data['scenario'] = pd.DataFrame()
    
    return data

def plot_level_distribution(data):
    """数据集2与数据集3 等级分布对比（2合1饼图）"""
    if data['df2'].empty or data['df3'].empty:
        print("⚠️ 跳过等级分布图")
        return
    
    fig1, (ax1a, ax1b) = plt.subplots(1, 2, figsize=(14, 6))
    colors_level = {'高': '#E74C3C', '中': '#F39C12', '低': '#27AE60'}
    
    
    level2 = data['df2']['综合等级'].value_counts()
    c2 = [colors_level[lv] for lv in level2.index]
    ax1a.pie(level2.values, labels=level2.index, autopct='%1.1f%%', colors=c2,
             explode=(0.05, 0.02, 0.08), startangle=90, textprops={'fontsize': 12})
    ax1a.set_title(f'数据集2 等级分布\n(共{len(data["df2"])}个文件)', fontsize=14, fontweight='bold', pad=15)
    

    level3 = data['df3']['综合等级'].value_counts()
    c3 = [colors_level[lv] for lv in level3.index]
    ax1b.pie(level3.values, labels=level3.index, autopct='%1.1f%%', colors=c3,
             explode=(0.05, 0.02, 0), startangle=90, textprops={'fontsize': 12})
    ax1b.set_title(f'数据集3 等级分布\n(共{len(data["df3"])}条记录)', fontsize=14, fontweight='bold', pad=15)
    
    plt.tight_layout()
    fig1.savefig(os.path.join(OUT_DIR, "问题三_等级分布.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 等级分布图已保存")

def plot_three_dimensions(data):
    """综合得分散点图（紧急程度×错分风险，颜色=复核必要性）2合1"""
    if data['df2'].empty or data['df3'].empty:
        print("⚠️ 跳过三维度散点图")
        return
    
    fig2, (ax2a, ax2b) = plt.subplots(1, 2, figsize=(16, 7))
    
    
    sc_a = ax2a.scatter(data['df2']['紧急程度得分'], data['df2']['错分风险得分'],
                        c=data['df2']['复核必要性得分'], cmap='RdYlGn_r', s=25, alpha=0.6, edgecolors='none')
    ax2a.set_xlabel('紧急程度', fontsize=11)
    ax2a.set_ylabel('错分风险', fontsize=11)
    ax2a.set_title('数据集2 三维度分布', fontsize=14, fontweight='bold')
    ax2a.spines['top'].set_visible(False)
    ax2a.spines['right'].set_visible(False)
    cbar_a = plt.colorbar(sc_a, ax=ax2a, shrink=0.85)
    cbar_a.set_label('复核必要性', fontsize=10)
    
    
    sc_b = ax2b.scatter(data['df3']['紧急程度得分'], data['df3']['错分风险得分'],
                        c=data['df3']['复核必要性得分'], cmap='RdYlGn_r', s=10, alpha=0.4, edgecolors='none')
    ax2b.set_xlabel('紧急程度', fontsize=11)
    ax2b.set_ylabel('错分风险', fontsize=11)
    ax2b.set_title('数据集3 三维度分布', fontsize=14, fontweight='bold')
    ax2b.spines['top'].set_visible(False)
    ax2b.spines['right'].set_visible(False)
    cbar_b = plt.colorbar(sc_b, ax=ax2b, shrink=0.85)
    cbar_b.set_label('复核必要性', fontsize=10)
    
    plt.tight_layout()
    fig2.savefig(os.path.join(OUT_DIR, "问题三_三维度散点图.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 三维度散点图已保存")

def plot_resource_constraint(data):
    """三场景资源约束对比（3合1柱状图）"""
    if data['scenario'].empty:
        print("⚠️ 跳过资源约束对比图")
        return
    
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    x3 = np.arange(len(data['scenario']))
    w3 = 0.22
    
    ax3.bar(x3 - w3, data['scenario']['实际复核数'], w3, label='实际复核', color='#E74C3C', edgecolor='white')
    ax3.bar(x3, data['scenario']['实际自动归档数'], w3, label='自动归档', color='#27AE60', edgecolor='white')
    ax3.bar(x3 + w3, data['scenario']['复核积压数'], w3, label='复核积压', color='#F39C12', edgecolor='white')
    
    ax3.set_xticks(x3)
    ax3.set_xticklabels([f"场景{s['场景编号']}\n人工{s['人工工时(小时/天)']}h\n复核{s['人工复核上限(份/天)']}份/天" 
                        for _, s in data['scenario'].iterrows()], fontsize=9)
    ax3.set_title('三场景资源约束下文件处理分流', fontsize=16, fontweight='bold', pad=15)
    ax3.set_ylabel('文件数量', fontsize=12)
    ax3.legend(fontsize=10, loc='upper left')
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    
   
    for i, (review, auto, backlog) in enumerate(zip(data['scenario']['实际复核数'], 
                                                    data['scenario']['实际自动归档数'], 
                                                    data['scenario']['复核积压数'])):
        ax3.text(i - w3, review + 20, str(review), ha='center', fontsize=9, fontweight='bold')
        ax3.text(i, auto + 20, str(auto), ha='center', fontsize=9, fontweight='bold')
        ax3.text(i + w3, backlog + 20, str(backlog), ha='center', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    fig3.savefig(os.path.join(OUT_DIR, "问题三_资源约束对比.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 资源约束对比图已保存")

def plot_coverage(data):
    """三场景各优先级覆盖率（折线图）"""
    if data['scenario'].empty:
        print("⚠️ 跳过覆盖率折线图")
        return
    
    fig4, ax4 = plt.subplots(figsize=(9, 6))
    
    ax4.plot(data['scenario']['场景编号'], data['scenario']['高优先级复核覆盖率'], 'o-',
             color='#E74C3C', linewidth=2.5, markersize=10, label='高优先级复核覆盖率')
    ax4.plot(data['scenario']['场景编号'], data['scenario']['中优先级复核覆盖率'], 's-',
             color='#F39C12', linewidth=2.5, markersize=10, label='中优先级复核覆盖率')
    ax4.plot(data['scenario']['场景编号'], data['scenario']['低优先级自动归档覆盖率'], '^:',
             color='#27AE60', linewidth=2.5, markersize=10, label='低优先级归档覆盖率')
    ax4.plot(data['scenario']['场景编号'], data['scenario']['总体处理覆盖率'], 'D-.',
             color='#8E44AD', linewidth=2.5, markersize=10, label='总体处理覆盖率')
    
    ax4.set_title('三场景各优先级处理覆盖率', fontsize=16, fontweight='bold', pad=15)
    ax4.set_ylabel('覆盖率 (%)', fontsize=12)
    ax4.set_xlabel('场景', fontsize=12)
    ax4.set_ylim(0, 105)
    ax4.legend(fontsize=9, loc='lower left')
    ax4.grid(True, alpha=0.3, linestyle='--')
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    
    plt.tight_layout()
    fig4.savefig(os.path.join(OUT_DIR, "问题三_覆盖率折线图.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 覆盖率折线图已保存")

def plot_score_distribution(data):
    """综合得分分布直方图"""
    if data['df2'].empty or data['df3'].empty:
        print("⚠️ 跳过综合得分分布图")
        return
    
    fig5, ax5 = plt.subplots(figsize=(10, 6))
    
    ax5.hist(data['df2']['综合得分'], bins=35, alpha=0.6, label='数据集2', color='#3498DB', edgecolor='white')
    ax5.hist(data['df3']['综合得分'], bins=35, alpha=0.6, label='数据集3', color='#E74C3C', edgecolor='white')
    
    ax5.axvline(x=0.5, color='#E74C3C', linestyle='--', linewidth=2.5, label='高阈值 (0.5)')
    ax5.axvline(x=0.25, color='#F39C12', linestyle='--', linewidth=2.5, label='中阈值 (0.25)')
    
    ax5.set_title('综合得分分布与等级划分阈值', fontsize=16, fontweight='bold', pad=15)
    ax5.set_xlabel('综合得分', fontsize=12)
    ax5.set_ylabel('频数', fontsize=12)
    ax5.legend(fontsize=10)
    ax5.spines['top'].set_visible(False)
    ax5.spines['right'].set_visible(False)
    
    plt.tight_layout()
    fig5.savefig(os.path.join(OUT_DIR, "问题三_综合得分分布.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 综合得分分布图已保存")

def plot_weights():
    """权重参数体系柱状图"""
    fig6, ax6 = plt.subplots(figsize=(12, 6))
    
    weight_labels = ['时效\n敏感性', '资金\n关联性', '政策\n关联性',
                     '低置信\n度风险', '多类别\n混淆', '归属\n不明确',
                     '主题\n模糊度', '业务\n影响度', '合规\n需求度']
    sub_weights = [0.40, 0.35, 0.25, 0.45, 0.30, 0.25, 0.30, 0.40, 0.30]
    colors_sub = ['#E74C3C', '#E74C3C', '#E74C3C',
                  '#F39C12', '#F39C12', '#F39C12',
                  '#3498DB', '#3498DB', '#3498DB']
    
    bars = ax6.bar(range(len(weight_labels)), sub_weights, color=colors_sub,
                   edgecolor='white', width=0.6, alpha=0.9)
    
    ax6.set_xticks(range(len(weight_labels)))
    ax6.set_xticklabels(weight_labels, fontsize=9)
    ax6.set_ylabel('权重值', fontsize=12)
    ax6.set_title('三维度九因子权重参数体系', fontsize=16, fontweight='bold', pad=15)
    ax6.spines['top'].set_visible(False)
    ax6.spines['right'].set_visible(False)
    
  
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='#E74C3C', label='紧急程度(总权重0.35)'),
                       Patch(facecolor='#F39C12', label='错分风险(总权重0.35)'),
                       Patch(facecolor='#3498DB', label='复核必要性(总权重0.30)')]
    ax6.legend(handles=legend_elements, fontsize=10, loc='upper right')
    
 
    for bar, val in zip(bars, sub_weights):
        ax6.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.008,
                 f'{val:.2f}', ha='center', fontsize=10, fontweight='bold')
    
    ax6.set_ylim(0, max(sub_weights) * 1.15)
    plt.tight_layout()
    fig6.savefig(os.path.join(OUT_DIR, "问题三_权重参数体系.png"), dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ 权重参数体系图已保存")

def main():
    print("=" * 70)
    print("           2026数维杯B题 问题三 —— 结果可视化")
    print("=" * 70)
    
    data = load_data()
    
    if data['df2'].empty and data['df3'].empty:
        print("\n错误：没有可可视化的数据，请先运行问题三主程序")
        return
    
    print("\n正在生成可视化图表...")
    plot_level_distribution(data)
    plot_three_dimensions(data)
    plot_resource_constraint(data)
    plot_coverage(data)
    plot_score_distribution(data)
    plot_weights()
    
    print(f"\n✅ 所有可视化图表已保存至：{OUT_DIR}")
    print("=" * 70)

if __name__ == '__main__':
    main()