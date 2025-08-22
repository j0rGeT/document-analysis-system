import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import pandas as pd
import numpy as np
from decimal import Decimal
from loguru import logger

@dataclass
class FinancialMetric:
    name: str
    value: float
    currency: str
    period: str
    category: str
    trend: Optional[str] = None

@dataclass
class FinancialRatio:
    name: str
    value: float
    description: str
    benchmark: Optional[float] = None
    status: str = "normal"

@dataclass
class FinancialTrend:
    metric: str
    periods: List[str]
    values: List[float]
    trend_direction: str
    growth_rate: float

@dataclass
class FinancialAnalysisResult:
    document_id: str
    document_type: str
    company_name: str
    reporting_period: str
    key_metrics: List[FinancialMetric]
    financial_ratios: List[FinancialRatio]
    trends: List[FinancialTrend]
    summary: str
    financial_health_score: float
    risk_factors: List[str]

class FinancialReportAnalyzer:
    def __init__(self):
        # Financial statement line items patterns
        self.financial_patterns = {
            "revenue": [
                r"total\s+revenue",
                r"net\s+revenue",
                r"sales",
                r"total\s+sales",
                r"operating\s+revenue"
            ],
            "gross_profit": [
                r"gross\s+profit",
                r"gross\s+income"
            ],
            "operating_income": [
                r"operating\s+income",
                r"operating\s+profit",
                r"earnings\s+before\s+interest"
            ],
            "net_income": [
                r"net\s+income",
                r"net\s+profit",
                r"net\s+earnings",
                r"profit\s+after\s+tax"
            ],
            "total_assets": [
                r"total\s+assets"
            ],
            "total_liabilities": [
                r"total\s+liabilities"
            ],
            "shareholders_equity": [
                r"shareholders?\s+equity",
                r"stockholders?\s+equity",
                r"total\s+equity"
            ],
            "cash": [
                r"cash\s+and\s+cash\s+equivalents",
                r"cash\s+and\s+short.term",
                r"total\s+cash"
            ],
            "debt": [
                r"total\s+debt",
                r"long.term\s+debt",
                r"short.term\s+debt"
            ]
        }
        
        # Currency patterns
        self.currency_patterns = {
            "USD": [r"\$", r"USD", r"US\s+Dollar"],
            "EUR": [r"€", r"EUR", r"Euro"],
            "GBP": [r"£", r"GBP", r"Pound"],
            "JPY": [r"¥", r"JPY", r"Yen"]
        }
        
        # Number patterns for financial values
        self.number_patterns = [
            r"[\$€£¥]?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:million|mil|m)",
            r"[\$€£¥]?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:billion|bil|b)",
            r"[\$€£¥]?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:thousand|k)",
            r"[\$€£¥]?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
        ]

    def analyze_document(self, text: str, document_id: str) -> FinancialAnalysisResult:
        """Perform comprehensive financial report analysis"""
        try:
            # Extract basic information
            company_name = self._extract_company_name(text)
            reporting_period = self._extract_reporting_period(text)
            
            # Extract financial metrics
            key_metrics = self._extract_financial_metrics(text)
            
            # Calculate financial ratios
            financial_ratios = self._calculate_financial_ratios(key_metrics)
            
            # Analyze trends
            trends = self._analyze_trends(text, key_metrics)
            
            # Generate summary
            summary = self._generate_summary(key_metrics, financial_ratios)
            
            # Calculate financial health score
            health_score = self._calculate_health_score(key_metrics, financial_ratios)
            
            # Identify risk factors
            risk_factors = self._identify_risk_factors(key_metrics, financial_ratios)
            
            return FinancialAnalysisResult(
                document_id=document_id,
                document_type="financial",
                company_name=company_name,
                reporting_period=reporting_period,
                key_metrics=key_metrics,
                financial_ratios=financial_ratios,
                trends=trends,
                summary=summary,
                financial_health_score=health_score,
                risk_factors=risk_factors
            )
            
        except Exception as e:
            logger.error(f"Error analyzing financial document: {e}")
            return FinancialAnalysisResult(
                document_id=document_id,
                document_type="financial",
                company_name="Analysis failed",
                reporting_period="",
                key_metrics=[],
                financial_ratios=[],
                trends=[],
                summary="Analysis failed",
                financial_health_score=0.0,
                risk_factors=[]
            )

    def _extract_company_name(self, text: str) -> str:
        """Extract company name from financial report"""
        lines = text.split('\n')
        
        # Look for company name in first few lines
        for line in lines[:10]:
            line = line.strip()
            
            # Common patterns for company names
            if re.search(r'(inc\.|corporation|corp\.|ltd\.|llc|company)', line, re.IGNORECASE):
                return line
            
            # Look for all caps company names
            if (line.isupper() and 
                len(line) > 5 and 
                len(line) < 100 and 
                not re.search(r'(financial|statement|report)', line, re.IGNORECASE)):
                return line
        
        return "Company name not found"

    def _extract_reporting_period(self, text: str) -> str:
        """Extract reporting period"""
        # Look for date patterns
        date_patterns = [
            r'for\s+the\s+year\s+ended\s+([a-zA-Z]+\s+\d{1,2},?\s+\d{4})',
            r'fiscal\s+year\s+(\d{4})',
            r'quarter\s+ended\s+([a-zA-Z]+\s+\d{1,2},?\s+\d{4})',
            r'(\d{1,2}/\d{1,2}/\d{4})',
            r'(q[1-4]\s+\d{4})',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "Period not specified"

    def _extract_financial_metrics(self, text: str) -> List[FinancialMetric]:
        """Extract key financial metrics from text"""
        metrics = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip().lower()
            
            for metric_name, patterns in self.financial_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, line):
                        # Extract numerical value
                        value, currency = self._extract_financial_value(line)
                        
                        if value is not None:
                            metric = FinancialMetric(
                                name=metric_name,
                                value=value,
                                currency=currency,
                                period=self._extract_period_from_line(line),
                                category=self._categorize_metric(metric_name)
                            )
                            metrics.append(metric)
                            break
        
        # Remove duplicates and keep the most complete entries
        unique_metrics = self._deduplicate_metrics(metrics)
        return unique_metrics

    def _extract_financial_value(self, line: str) -> Tuple[Optional[float], str]:
        """Extract financial value and currency from a line"""
        # Default currency
        currency = "USD"
        
        # Detect currency
        for curr, curr_patterns in self.currency_patterns.items():
            for pattern in curr_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    currency = curr
                    break
        
        # Extract number with multipliers
        for pattern in self.number_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                number_str = match.group(1).replace(',', '')
                try:
                    value = float(number_str)
                    
                    # Apply multipliers
                    if re.search(r'billion|bil|b', line, re.IGNORECASE):
                        value *= 1000000000
                    elif re.search(r'million|mil|m', line, re.IGNORECASE):
                        value *= 1000000
                    elif re.search(r'thousand|k', line, re.IGNORECASE):
                        value *= 1000
                    
                    return value, currency
                except ValueError:
                    continue
        
        return None, currency

    def _extract_period_from_line(self, line: str) -> str:
        """Extract time period from a line"""
        period_patterns = [
            r'(q[1-4]\s+\d{4})',
            r'(\d{4})',
            r'(fiscal\s+\d{4})',
            r'(year\s+ended)'
        ]
        
        for pattern in period_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "current"

    def _categorize_metric(self, metric_name: str) -> str:
        """Categorize financial metric"""
        income_statement = ["revenue", "gross_profit", "operating_income", "net_income"]
        balance_sheet = ["total_assets", "total_liabilities", "shareholders_equity", "cash", "debt"]
        
        if metric_name in income_statement:
            return "income_statement"
        elif metric_name in balance_sheet:
            return "balance_sheet"
        else:
            return "other"

    def _deduplicate_metrics(self, metrics: List[FinancialMetric]) -> List[FinancialMetric]:
        """Remove duplicate metrics, keeping the most complete ones"""
        metric_dict = {}
        
        for metric in metrics:
            key = f"{metric.name}_{metric.period}"
            
            if key not in metric_dict or metric.value > metric_dict[key].value:
                metric_dict[key] = metric
        
        return list(metric_dict.values())

    def _calculate_financial_ratios(self, metrics: List[FinancialMetric]) -> List[FinancialRatio]:
        """Calculate key financial ratios"""
        ratios = []
        
        # Create metric lookup
        metric_values = {}
        for metric in metrics:
            metric_values[metric.name] = metric.value
        
        # Return on Assets (ROA)
        if "net_income" in metric_values and "total_assets" in metric_values:
            roa = (metric_values["net_income"] / metric_values["total_assets"]) * 100
            ratios.append(FinancialRatio(
                name="Return on Assets",
                value=roa,
                description="Net income as percentage of total assets",
                benchmark=5.0,
                status="good" if roa > 5.0 else "poor"
            ))
        
        # Return on Equity (ROE)
        if "net_income" in metric_values and "shareholders_equity" in metric_values:
            roe = (metric_values["net_income"] / metric_values["shareholders_equity"]) * 100
            ratios.append(FinancialRatio(
                name="Return on Equity",
                value=roe,
                description="Net income as percentage of shareholders' equity",
                benchmark=15.0,
                status="good" if roe > 15.0 else "poor"
            ))
        
        # Debt-to-Equity Ratio
        if "debt" in metric_values and "shareholders_equity" in metric_values:
            debt_to_equity = metric_values["debt"] / metric_values["shareholders_equity"]
            ratios.append(FinancialRatio(
                name="Debt-to-Equity",
                value=debt_to_equity,
                description="Total debt divided by shareholders' equity",
                benchmark=0.5,
                status="good" if debt_to_equity < 0.5 else "high"
            ))
        
        # Gross Profit Margin
        if "gross_profit" in metric_values and "revenue" in metric_values:
            gross_margin = (metric_values["gross_profit"] / metric_values["revenue"]) * 100
            ratios.append(FinancialRatio(
                name="Gross Profit Margin",
                value=gross_margin,
                description="Gross profit as percentage of revenue",
                benchmark=30.0,
                status="good" if gross_margin > 30.0 else "poor"
            ))
        
        # Operating Margin
        if "operating_income" in metric_values and "revenue" in metric_values:
            operating_margin = (metric_values["operating_income"] / metric_values["revenue"]) * 100
            ratios.append(FinancialRatio(
                name="Operating Margin",
                value=operating_margin,
                description="Operating income as percentage of revenue",
                benchmark=15.0,
                status="good" if operating_margin > 15.0 else "poor"
            ))
        
        return ratios

    def _analyze_trends(self, text: str, metrics: List[FinancialMetric]) -> List[FinancialTrend]:
        """Analyze financial trends from historical data"""
        trends = []
        
        # Look for year-over-year comparisons in text
        yoy_patterns = [
            r'(\w+)\s+(?:increased|decreased|grew|declined)\s+by\s+(\d+(?:\.\d+)?%?)',
            r'(\w+)\s+(?:up|down)\s+(\d+(?:\.\d+)?%?)',
        ]
        
        for pattern in yoy_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                metric_name = match.group(1).lower()
                change_str = match.group(2)
                
                # Extract percentage change
                change_val = float(re.sub(r'%', '', change_str))
                
                # Determine direction
                direction = "increasing" if "increased" in match.group(0).lower() or "up" in match.group(0).lower() else "decreasing"
                
                trend = FinancialTrend(
                    metric=metric_name,
                    periods=["previous", "current"],
                    values=[100.0, 100.0 + change_val if direction == "increasing" else 100.0 - change_val],
                    trend_direction=direction,
                    growth_rate=change_val if direction == "increasing" else -change_val
                )
                trends.append(trend)
        
        return trends

    def _generate_summary(self, metrics: List[FinancialMetric], ratios: List[FinancialRatio]) -> str:
        """Generate financial analysis summary"""
        summary_parts = []
        
        # Revenue summary
        revenue_metric = next((m for m in metrics if m.name == "revenue"), None)
        if revenue_metric:
            summary_parts.append(f"Total revenue: {revenue_metric.currency} {revenue_metric.value:,.0f}")
        
        # Profitability summary
        net_income_metric = next((m for m in metrics if m.name == "net_income"), None)
        if net_income_metric:
            if net_income_metric.value > 0:
                summary_parts.append(f"Profitable with net income of {net_income_metric.currency} {net_income_metric.value:,.0f}")
            else:
                summary_parts.append(f"Loss of {net_income_metric.currency} {abs(net_income_metric.value):,.0f}")
        
        # Key ratios summary
        good_ratios = [r for r in ratios if r.status == "good"]
        if good_ratios:
            summary_parts.append(f"{len(good_ratios)} key ratios are performing well")
        
        poor_ratios = [r for r in ratios if r.status in ["poor", "high"]]
        if poor_ratios:
            summary_parts.append(f"{len(poor_ratios)} ratios need attention")
        
        return ". ".join(summary_parts) if summary_parts else "Financial analysis completed"

    def _calculate_health_score(self, metrics: List[FinancialMetric], ratios: List[FinancialRatio]) -> float:
        """Calculate overall financial health score"""
        score = 50.0  # Base score
        
        # Adjust based on profitability
        net_income_metric = next((m for m in metrics if m.name == "net_income"), None)
        if net_income_metric:
            if net_income_metric.value > 0:
                score += 20
            else:
                score -= 20
        
        # Adjust based on ratio performance
        for ratio in ratios:
            if ratio.status == "good":
                score += 5
            elif ratio.status in ["poor", "high"]:
                score -= 5
        
        # Ensure score is within 0-100 range
        return max(0.0, min(100.0, score))

    def _identify_risk_factors(self, metrics: List[FinancialMetric], ratios: List[FinancialRatio]) -> List[str]:
        """Identify potential financial risk factors"""
        risks = []
        
        # Check for losses
        net_income_metric = next((m for m in metrics if m.name == "net_income"), None)
        if net_income_metric and net_income_metric.value < 0:
            risks.append("Company is reporting losses")
        
        # Check debt levels
        debt_to_equity = next((r for r in ratios if r.name == "Debt-to-Equity"), None)
        if debt_to_equity and debt_to_equity.value > 1.0:
            risks.append("High debt-to-equity ratio indicates leverage risk")
        
        # Check profitability ratios
        roa = next((r for r in ratios if r.name == "Return on Assets"), None)
        if roa and roa.value < 2.0:
            risks.append("Low return on assets indicates poor asset utilization")
        
        # Check liquidity (if cash is very low relative to debt)
        cash_metric = next((m for m in metrics if m.name == "cash"), None)
        debt_metric = next((m for m in metrics if m.name == "debt"), None)
        
        if cash_metric and debt_metric and cash_metric.value < (debt_metric.value * 0.1):
            risks.append("Low cash relative to debt may indicate liquidity concerns")
        
        return risks