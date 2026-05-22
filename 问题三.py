#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import os
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = r"D:\数维杯\B题"
DATA4_FILE = os.path.join(BASE_DIR, "数据集4：业务规则与资源约束表.xlsx")
INPUT_DIR = os.path.join(BASE_DIR, "问题二_结果")  
OUT_DIR = os.path.join(BASE_DIR, "问题三_结果")
os.makedirs(OUT_DIR, exist_ok=True)

W_URGENCY = 0.35
W_RISK = 0.35
W_REVIEW_NEED = 0.30


W_TIME_SENSITIVITY = 0.40
W_FUND_RELATED = 0.35
W_POLICY_RELATED = 0.25


W_LOW_CONFIDENCE = 0.45
W_MULTI_CATEGORY = 0.30
W_AMBIGUOUS_CONTENT = 0.25


W_TOPIC_AMBIGUITY = 0.30
W_BUSINESS_IMPACT = 0.40
W_COMPLIANCE_NEED = 0.30
FUND_KEYWORDS = ['资金', '预算', '拨款', '财政', '经费', '补贴', '投资', '贷款',
                 '融资', '资助', '基金', '补助', '支付', '结算', '报销',
                 '采购', '招标', '合同款', '薪酬', '工资', '分配']
POLICY_KEYWORDS = ['政策', '法规', '条例', '办法', '细则', '通知', '批复',
                   '规划', '方案', '意见', '决定', '制度', '规定', '标准']
TIME_URGENT_KEYWORDS = ['紧急', '尽快', '立即', '限期', '截止', '加急',
                        '时效', '优先', '限时', '即日', '年度', '季度']

def load_dataset4():
    """加载数据集4：业务规则与资源约束表"""
    try:
        df = pd.read_excel(DATA4_FILE)
        df.columns = [c.strip() for c in df.columns]
        return df
    except Exception as e:
        print(f"数据集4读取失败: {str(e)}")
        return pd.DataFrame()

def load_dataset2_classification():
    """加载问题二中数据集2的分类结果（完全适配问题二输出）"""
    path = os.path.join(INPUT_DIR, "数据集2_完整分类结果.csv")
    if os.path.exists(path):
        df = pd.read_csv(path, encoding='utf-8-sig')
        df.rename(columns={'归属主题': '归属类别', '混淆度': '多类混淆度'}, inplace=True)
        return df
    print("错误：未找到问题二的数据集2分类结果")
    return None

def load_dataset3_classification():
    """加载问题二中数据集3的分类结果（完全适配问题二输出）"""
    path = os.path.join(INPUT_DIR, "数据集3_完整分类结果.csv")
    if os.path.exists(path):
        df = pd.read_csv(path, encoding='utf-8-sig')
        df.rename(columns={'归属主题': '归属类别', '混淆度': '多类混淆度'}, inplace=True)
        df.rename(columns={'记录编号': '文件编号'}, inplace=True)
        return df
    print("错误：未找到问题二的数据集3分类结果")
    return None

def extract_time_info(text):
    """从文本中提取时间信息"""
    if not text or pd.isna(text):
        return None
    text = str(text)
    patterns = [
        r'(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})',
        r'(\d{4})[-/](\d{1,2})',
        r'(\d{4})年(\d{1,2})月',
        r'(\d{4})年',
        r'(\d{4})Q([1-4])',
        r'20\d{2}',
    ]
    for pat in patterns:
        match = re.search(pat, text)
        if match:
            return match.group(0)
    return None

def compute_urgency_score(row):
    """计算时效性得分（完全适配问题二字段）"""
    text = str(row.get('文件名', '')) + ' ' + str(row.get('归属类别', ''))
    time_info = str(row.get('时间信息', ''))
    combined_text = (text + ' ' + time_info).lower()

    time_score = 0.0
    urgent_matches = sum(1 for kw in TIME_URGENT_KEYWORDS if kw.lower() in combined_text)
    time_score = min(urgent_matches / 3, 1.0) * 0.5

    time_str = extract_time_info(combined_text)
    if time_str:
        try:
            if 'Q' in time_str:
                year = int(time_str[:4])
                quarter = int(time_str[-1])
                month = quarter * 3
                file_date = datetime(year, month, 1)
            elif len(time_str) >= 7:
                file_date = datetime.strptime(time_str[:7].replace('年', '-').replace('月', ''), '%Y-%m')
            elif len(time_str) >= 4:
                file_date = datetime(int(time_str[:4]), 1, 1)
            else:
                file_date = None
            if file_date:
                days_diff = (datetime(2026, 5, 1) - file_date).days
                time_score += min(max(1 - days_diff / 1095, 0), 1.0) * 0.5
        except:
            pass

    fund_matches = sum(1 for kw in FUND_KEYWORDS if kw.lower() in combined_text)
    fund_score = min(fund_matches / 4, 1.0)

    policy_matches = sum(1 for kw in POLICY_KEYWORDS if kw.lower() in combined_text)
    policy_score = min(policy_matches / 3, 1.0)

    urgency = (W_TIME_SENSITIVITY * time_score +
               W_FUND_RELATED * fund_score +
               W_POLICY_RELATED * policy_score)
    return round(urgency, 4), time_score, fund_score, policy_score

def compute_risk_score(row):
    """计算错分风险得分（完全适配问题二字段）"""
    confidence = row.get('置信度', 0.5)
    if pd.isna(confidence):
        confidence = 0.5
    is_multi = row.get('多类别特征', False)
    multi_confusion = row.get('多类混淆度', 0.0)
    if pd.isna(multi_confusion):
        multi_confusion = 0.0
    

    low_conf_score = 1.0 - confidence
    

    multi_score = float(is_multi) * (0.5 + 0.5 * multi_confusion)

    category = str(row.get('归属类别', ''))
    ambiguous_score = 1.0 if category in ['无法判断', '其他', ''] else 0.0
    
    risk = (W_LOW_CONFIDENCE * low_conf_score +
            W_MULTI_CATEGORY * multi_score +
            W_AMBIGUOUS_CONTENT * ambiguous_score)
    return round(risk, 4), low_conf_score, multi_score, ambiguous_score

def compute_review_necessity_score(row):
    """计算复核必要性得分"""
    text = str(row.get('文件名', '')) + ' ' + str(row.get('归属类别', ''))
    category = str(row.get('归属类别', ''))
    confidence = row.get('置信度', 0.5)
    if pd.isna(confidence):
        confidence = 0.5
    

    topic_ambiguity = 1.0 if category in ['无法判断', '其他', ''] else max(0, 1.0 - confidence)
    
  
    combined = text.lower()
    fund_count = sum(1 for kw in FUND_KEYWORDS if kw.lower() in combined)
    policy_count = sum(1 for kw in POLICY_KEYWORDS if kw.lower() in combined)
    business_impact = min((fund_count * 0.6 + policy_count * 0.4) / 5, 1.0)

    compliance_count = sum(1 for kw in ['法律', '法规', '合同', '协议', '合规', '审计', '监管', '备案', '审批']
                          if kw.lower() in combined)
    compliance_score = min(compliance_count / 3, 1.0)
    
    review_need = (W_TOPIC_AMBIGUITY * topic_ambiguity +
                   W_BUSINESS_IMPACT * business_impact +
                   W_COMPLIANCE_NEED * compliance_score)
    return round(review_need, 4), topic_ambiguity, business_impact, compliance_score

def compute_comprehensive_score(urgency, risk, review_need):
    """计算综合得分"""
    return round(W_URGENCY * urgency + W_RISK * risk + W_REVIEW_NEED * review_need, 4)

def classify_priority(score):
    """根据综合得分划分等级（与题目要求一致）"""
    if score >= 0.5:
        return '高'
    elif score >= 0.25:
        return '中'
    else:
        return '低'

def run_resource_constraint_simulation(df_all, df4, review_threshold=0.25,
                                       hours_per_review=0.5):
    """在三种资源约束场景下模拟文件处理与分流

    修复:
    1. daily_labor 参与约束: 人工工时按每份复核耗时转换为复核能力上限
    2. 积压文件不归入自动归档: 应复核但未处理者保持积压，不入auto
    """
    scenarios = {}
    window_days = 30

    should_review = df_all[df_all['综合得分'] >= review_threshold].sort_values('综合得分', ascending=False)
    should_auto = df_all[df_all['综合得分'] < review_threshold].sort_values('综合得分', ascending=False)

    high_pri_fids = set(should_review[should_review['综合等级'] == '高']['文件编号'])
    mid_pri_fids = set(should_review[should_review['综合等级'] == '中']['文件编号'])
    auto_candidates_fids = set(should_auto['文件编号'])

    for _, row in df4.iterrows():
        scenario_id = row['场景编号']
        daily_labor = float(row['每日可用人工工时（小时）'])
        auto_capacity = float(row['自动归档能力上限（份/天）'])
        review_capacity = float(row['人工复核能力上限（份/天）'])

        # 人工工时约束 → 有效复核能力 (取 min(配置上限, 工时上限))
        labor_based_review_cap = int(daily_labor / hours_per_review) if hours_per_review > 0 else 0
        effective_review_cap = min(review_capacity, labor_based_review_cap)

        total_files = len(df_all)
        total_should_review = len(should_review)
        total_should_auto = len(should_auto)

        max_reviewable = int(effective_review_cap * window_days)
        max_autoable = int(auto_capacity * window_days)

        # 按优先级分配复核名额
        reviewed_fids = set()
        remaining = max_reviewable

        for fid in sorted(high_pri_fids,
                          key=lambda x: should_review.loc[should_review['文件编号'] == x, '综合得分'].max()
                          if len(should_review.loc[should_review['文件编号'] == x]) > 0 else 0,
                          reverse=True):
            if remaining > 0:
                reviewed_fids.add(fid)
                remaining -= 1

        for fid in sorted(mid_pri_fids,
                          key=lambda x: should_review.loc[should_review['文件编号'] == x, '综合得分'].max()
                          if len(should_review.loc[should_review['文件编号'] == x]) > 0 else 0,
                          reverse=True):
            if remaining > 0:
                reviewed_fids.add(fid)
                remaining -= 1

        # 积压文件: 应复核但未复核者，不入自动归档
        backlog_fids = (high_pri_fids | mid_pri_fids) - reviewed_fids
        backlog = len(backlog_fids)

        # 自动归档: 仅处理明确无需复核的文件
        auto_fids = auto_candidates_fids - backlog_fids
        auto_count = min(len(auto_fids), max_autoable)

        # 预计完成天数 (含积压追补)
        est_review = len(reviewed_fids) / effective_review_cap if effective_review_cap > 0 else 0
        if backlog > 0 and effective_review_cap > 0:
            est_review += backlog / effective_review_cap
        est_auto = auto_count / auto_capacity if auto_capacity > 0 else 0
        estimated_days = max(est_review, est_auto)

        total_high = len(high_pri_fids)
        total_mid = len(mid_pri_fids)
        total_low = len(auto_candidates_fids - (high_pri_fids | mid_pri_fids))

        high_coverage = round(len(high_pri_fids & reviewed_fids) / max(total_high, 1) * 100, 2)
        mid_coverage = round(len(mid_pri_fids & reviewed_fids) / max(total_mid, 1) * 100, 2)
        low_auto_coverage = round(auto_count / max(total_low, 1) * 100, 2)

        scenarios[scenario_id] = {
            '场景编号': scenario_id,
            '人工工时(小时/天)': daily_labor,
            '自动归档上限(份/天)': auto_capacity,
            '人工复核上限(份/天)': review_capacity,
            '工时限制后有效复核上限(份/天)': effective_review_cap,
            '文件总数': total_files,
            '应复核文件数': total_should_review,
            '应自动归档数': total_should_auto,
            '实际复核数': len(reviewed_fids),
            '实际自动归档数': auto_count,
            '复核积压数': backlog,
            '预计完成天数': round(estimated_days, 2),
            '高优先级复核覆盖率': high_coverage,
            '中优先级复核覆盖率': mid_coverage,
            '低优先级自动归档覆盖率': low_auto_coverage,
            '总体处理覆盖率': round((len(reviewed_fids) + auto_count) / total_files * 100, 2),
        }
    return scenarios

def _compute_all_scores(df, dataset_label):
    """为给定 DataFrame 计算所有维度得分并添加列（避免重复代码）

    修复: 提取 df2/df3 重复处理逻辑为公共函数
    """
    print(f"\n[{dataset_label}] 正在处理各维度得分...")
    for idx, row in df.iterrows():
        urgency, t_s, f_s, p_s = compute_urgency_score(row)
        risk, lc_s, m_s, a_s = compute_risk_score(row)
        review, ta_s, bi_s, c_s = compute_review_necessity_score(row)

        df.at[idx, '紧急程度得分'] = urgency
        df.at[idx, '时效敏感性'] = round(t_s, 4)
        df.at[idx, '资金关联性'] = round(f_s, 4)
        df.at[idx, '政策关联性'] = round(p_s, 4)
        df.at[idx, '错分风险得分'] = risk
        df.at[idx, '低置信度风险'] = round(lc_s, 4)
        df.at[idx, '多类别混淆风险'] = round(m_s, 4)
        df.at[idx, '归属不明确风险'] = round(a_s, 4)
        df.at[idx, '复核必要性得分'] = review
        df.at[idx, '主题模糊度'] = round(ta_s, 4)
        df.at[idx, '业务影响度'] = round(bi_s, 4)
        df.at[idx, '合规需求度'] = round(c_s, 4)
        df.at[idx, '综合得分'] = compute_comprehensive_score(urgency, risk, review)
        df.at[idx, '综合等级'] = classify_priority(df.at[idx, '综合得分'])
    return df

def main():
    print("=" * 70)
    print("           2026数维杯B题 问题三 —— 文件等级划分与复核决策")
    print("=" * 70)
    
 
    df2 = load_dataset2_classification()
    df3 = load_dataset3_classification()
    df4 = load_dataset4()
    
    if df2 is None or df3 is None or df4.empty:
        print("\n错误：无法加载必要数据，请先运行问题二代码并检查数据集4路径")
        return
    
    print(f"\n数据集4 资源约束场景:")
    for _, r in df4.iterrows():
        print(f"  场景{r['场景编号']}: 人工{r['每日可用人工工时（小时）']}h/天, "
              f"自动{r['自动归档能力上限（份/天）']}份/天, "
              f"复核{r['人工复核能力上限（份/天）']}份/天")

    df2 = _compute_all_scores(df2, '1/2 数据集2')
    df3 = _compute_all_scores(df3, '2/2 数据集3')

    print("\n" + "=" * 50)
    print("【等级划分统计结果】")
    print("=" * 50)
    
    print("\n数据集2 等级分布:")
    level_dist2 = df2['综合等级'].value_counts()
    for lv in ['高', '中', '低']:
        count = level_dist2.get(lv, 0)
        percent = round(count / len(df2) * 100, 2)
        print(f"  {lv}优先级: {count} 个文件 ({percent}%)")
    
    print("\n数据集3 等级分布:")
    level_dist3 = df3['综合等级'].value_counts()
    for lv in ['高', '中', '低']:
        count = level_dist3.get(lv, 0)
        percent = round(count / len(df3) * 100, 2)
        print(f"  {lv}优先级: {count} 条记录 ({percent}%)")
    

    common_cols = ['文件编号', '归属类别', '置信度', '多类别特征', '候选主题',
                   '多类混淆度', '紧急程度得分', '错分风险得分', '复核必要性得分',
                   '综合得分', '综合等级']
    df2_sub = df2[[c for c in common_cols if c in df2.columns]].copy()
    df2_sub['来源数据集'] = '数据集2'
    df3_sub = df3[[c for c in common_cols if c in df3.columns]].copy()
    df3_sub['来源数据集'] = '数据集3'
    df_all = pd.concat([df2_sub, df3_sub], ignore_index=True)
    df_all = df_all.sort_values('综合得分', ascending=False)
    
  
    print("\n" + "=" * 50)
    print("【人工复核决策结果】")
    print("=" * 50)
    
    threshold_high = 0.5
    threshold_mid = 0.25
    need_review = df_all[df_all['综合得分'] >= threshold_mid]
    no_review = df_all[df_all['综合得分'] < threshold_mid]
    
    print(f"需要人工复核: {len(need_review)} 个文件（阈值≥{threshold_mid}）")
    print(f"  其中高优先级: {len(need_review[need_review['综合等级']=='高'])}")
    print(f"  其中中优先级: {len(need_review[need_review['综合等级']=='中'])}")
    print(f"可自动归档: {len(no_review)} 个文件")
    print(f"  其中低优先级: {len(no_review[no_review['综合等级']=='低'])}")
    

    print("\n" + "=" * 50)
    print("【三种资源约束场景模拟比较】")
    print("=" * 50)
    
    scenarios = run_resource_constraint_simulation(df_all, df4)
    scenario_df = pd.DataFrame(list(scenarios.values()))
    
    for _, s in scenario_df.iterrows():
        print(f"\n场景{s['场景编号']}:")
        print(f"  资源配置: 人工{s['人工工时(小时/天)']}h/天, 自动归档{s['自动归档上限(份/天)']}份/天, 人工复核{s['人工复核上限(份/天)']}份/天")
        print(f"  处理结果: 实际复核{s['实际复核数']}份, 自动归档{s['实际自动归档数']}份, 复核积压{s['复核积压数']}份")
        print(f"  预计完成: {s['预计完成天数']} 天")
        print(f"  覆盖率: 高优先级={s['高优先级复核覆盖率']}%, 中优先级={s['中优先级复核覆盖率']}%, 总体={s['总体处理覆盖率']}%")
    
    print("\n" + "=" * 50)
    print("正在保存结果文件...")
    
    csv2_path = os.path.join(OUT_DIR, '问题三_数据集2等级划分结果.csv')
    df2.to_csv(csv2_path, index=False, encoding='utf-8-sig')
    print("✅ 数据集2等级划分结果已保存")
    
    csv3_path = os.path.join(OUT_DIR, '问题三_数据集3等级划分结果.csv')
    df3.to_csv(csv3_path, index=False, encoding='utf-8-sig')
    print("✅ 数据集3等级划分结果已保存")
    
    all_csv = os.path.join(OUT_DIR, '问题三_全量文件等级与复核决策.csv')
    df_all.to_csv(all_csv, index=False, encoding='utf-8-sig')
    print("✅ 全量文件等级与复核决策已保存")
    
    scenario_csv = os.path.join(OUT_DIR, '问题三_资源约束场景对比.csv')
    scenario_df.to_csv(scenario_csv, index=False, encoding='utf-8-sig')
    print("✅ 资源约束场景对比已保存")
    
    
    weights = {
        '参数': ['W_URGENCY', 'W_RISK', 'W_REVIEW_NEED',
                 'W_TIME_SENSITIVITY', 'W_FUND_RELATED', 'W_POLICY_RELATED',
                 'W_LOW_CONFIDENCE', 'W_MULTI_CATEGORY', 'W_AMBIGUOUS_CONTENT',
                 'W_TOPIC_AMBIGUITY', 'W_BUSINESS_IMPACT', 'W_COMPLIANCE_NEED',
                 '等级阈值_高', '等级阈值_中'],
        '权重值': [W_URGENCY, W_RISK, W_REVIEW_NEED,
                  W_TIME_SENSITIVITY, W_FUND_RELATED, W_POLICY_RELATED,
                  W_LOW_CONFIDENCE, W_MULTI_CATEGORY, W_AMBIGUOUS_CONTENT,
                  W_TOPIC_AMBIGUITY, W_BUSINESS_IMPACT, W_COMPLIANCE_NEED,
                  0.5, 0.25],
        '说明': ['紧急程度总权重', '错分风险总权重', '复核必要性总权重',
                '时效敏感性(紧急度子权重)', '资金关联性(紧急度子权重)', '政策关联性(紧急度子权重)',
                '低置信度(错分风险子权重)', '多类别特征(错分风险子权重)', '归属不明确(错分风险子权重)',
                '主题归属模糊(复核子权重)', '业务影响程度(复核子权重)', '合规需求程度(复核子权重)',
                '≥0.5为高优先级', '≥0.25为中优先级']
    }
    weights_df = pd.DataFrame(weights)
    weights_csv = os.path.join(OUT_DIR, '问题三_权重参数体系.csv')
    weights_df.to_csv(weights_csv, index=False, encoding='utf-8-sig')
    print("✅ 权重参数体系已保存")
    
    print(f"\n所有结果已保存至: {OUT_DIR}")
    print("=" * 70)
    
    return df2, df3, df_all, scenario_df

if __name__ == '__main__':
    df2, df3, df_all, scenario_df = main()