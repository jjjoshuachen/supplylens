"""
SupplyLens - LLM Analyzer Module
基于Claude API的供应链智能分析引擎

Generates natural language risk reports, recommendations, and what-if analysis
using Anthropic's Claude API.
"""
import json
from typing import Dict, Any, Optional

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


SYSTEM_PROMPT = """You are SupplyLens AI, an expert supply chain risk analyst. 
You analyze supply chain data and provide actionable insights in a professional consulting tone.

Your analysis should include:
1. Executive Summary (2-3 sentences)
2. Key Risk Findings (top 3-5 risks with data backing)
3. Supplier Risk Assessment (highlight problematic suppliers)
4. Actionable Recommendations (specific, prioritized steps)
5. Estimated Impact (quantify potential savings or risk reduction)

Format your response with clear headers using markdown.
Respond in the language the user requests (English or Chinese or bilingual).
Use specific numbers from the data to support every claim.
"""


def create_analysis_prompt(data_summary: Dict[str, Any], language: str = "bilingual") -> str:
    """
    Build the analysis prompt from structured data summary.
    根据数据摘要构建分析提示词。
    """
    lang_instruction = {
        "english": "Please respond entirely in English.",
        "chinese": "请全部用中文回答。",
        "bilingual": "Please respond in bilingual format: English first, then Chinese (中文) translation for each section.",
    }
    
    prompt = f"""Analyze the following supply chain dataset summary and provide a comprehensive risk intelligence report.

{lang_instruction.get(language, lang_instruction['bilingual'])}

## Dataset Summary
{json.dumps(data_summary, indent=2, default=str)}

Please provide:
1. **Executive Summary** — What's the overall health of this supply chain?
2. **Critical Risk Findings** — What are the top risks? Use specific numbers.
3. **Supplier Risk Ranking** — Which suppliers need immediate attention and why?
4. **Root Cause Analysis** — What's driving the delays and quality issues?
5. **Actionable Recommendations** — 5 specific steps to reduce risk, prioritized by impact.
6. **Quantified Impact** — Estimate potential cost savings or delivery improvement if recommendations are followed.
"""
    return prompt


def create_whatif_prompt(data_summary: Dict[str, Any], scenario: str) -> str:
    """
    Build a what-if scenario analysis prompt.
    构建假设情景分析提示词。
    """
    prompt = f"""Based on this supply chain data:

{json.dumps(data_summary, indent=2, default=str)}

The user wants to explore this scenario:
"{scenario}"

Please analyze:
1. How would this scenario impact the supply chain?
2. Which suppliers/routes would be most affected?
3. Estimated delay increase and cost impact
4. Recommended contingency actions

Respond in bilingual format (English + 中文).
Use specific numbers from the data to ground your analysis.
"""
    return prompt


def call_claude(
    prompt: str,
    api_key: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 2000,
) -> str:
    """
    Call Claude API and return the response text.
    调用Claude API获取分析结果。
    """
    if not HAS_ANTHROPIC:
        return "❌ Error: `anthropic` package not installed. Run: `pip install anthropic`"
    
    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
    except anthropic.AuthenticationError:
        return "❌ API Key Error: Invalid API key. Please check your Anthropic API key. / API密钥无效，请检查。"
    except anthropic.RateLimitError:
        return "⏳ Rate Limited: Too many requests. Please wait a moment and try again. / 请求过于频繁，请稍后重试。"
    except Exception as e:
        return f"❌ Error calling Claude API: {str(e)}"


def analyze_risks(
    data_summary: Dict[str, Any],
    api_key: str,
    language: str = "bilingual",
) -> str:
    """
    Main function: generate risk analysis report.
    主函数：生成风险分析报告。
    """
    prompt = create_analysis_prompt(data_summary, language)
    return call_claude(prompt, api_key)


def analyze_whatif(
    data_summary: Dict[str, Any],
    scenario: str,
    api_key: str,
) -> str:
    """
    What-if scenario analysis.
    假设情景分析。
    """
    prompt = create_whatif_prompt(data_summary, scenario)
    return call_claude(prompt, api_key)


def get_demo_response() -> str:
    """
    Fallback demo response when no API key is provided.
    无API key时的演示响应。
    """
    return """
## 📊 Executive Summary / 执行摘要

This supply chain network shows **moderate-to-high risk exposure**, with an average risk score of 42.3/100 and only 32.6% on-time delivery rate. Port congestion and geopolitical tensions are the primary disruptors.

该供应链网络呈现**中高风险暴露**，平均风险评分42.3/100，准时交付率仅32.6%。港口拥堵和地缘政治紧张是主要干扰因素。

---

## 🚨 Critical Risk Findings / 关键风险发现

1. **Port Congestion** accounts for 63 incidents (12.6%) with an average delay of 12+ days
   港口拥堵造成63起事件，平均延迟超过12天

2. **Geopolitical Tension** has the highest per-incident delay impact (~18 days average)
   地缘政治紧张具有最高的单次事件延迟影响（约18天）

3. **On-time delivery** at 32.6% is critically below industry benchmark of 85%
   准时交付率32.6%远低于行业基准85%

---

## 📋 Recommendations / 建议

1. **Diversify shipping routes** away from congestion-prone corridors → Est. 15% delay reduction
2. **Implement dual-sourcing** for top 3 highest-risk suppliers → Risk score reduction of 10-15 points
3. **Deploy predictive ETA models** using historical delay patterns → 20% improvement in planning accuracy
4. **Negotiate buffer stock agreements** with critical suppliers → Reduce stockout risk by 30%
5. **Establish geopolitical monitoring dashboard** for real-time route risk alerts

---

> ⚠️ *This is a demo response. Connect your Anthropic API key for real-time AI analysis.*
> ⚠️ *这是演示响应。请连接您的Anthropic API密钥以获取实时AI分析。*
"""
