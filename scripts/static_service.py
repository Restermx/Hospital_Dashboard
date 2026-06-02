from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .static_database import fetch_all, fetch_one


RAW_DATA_DIR = Path(__file__).resolve().parents[2] / "FY_Hospital_Raw_Data"


def set_raw_data_dir(path: str | Path) -> None:
    global RAW_DATA_DIR
    candidate = Path(path).expanduser().resolve()
    if not candidate.is_dir():
        raise FileNotFoundError(f"Governance report directory not found: {candidate}")
    RAW_DATA_DIR = candidate


MODULE_TABLES = {
    "hospital_overview": "ads_hospital_overview",
    "dept_performance": "ads_dept_performance",
    "patient_flow": "ads_patient_flow",
    "quality_alert": "dws_quality_monitor_month",
    "inventory": "ads_inventory_alert",
    "finance": "ads_finance_summary",
    "governance_overview": "ads_hospital_overview",
}

WARNING_LEVEL_TEXT = {
    0: "正常",
    1: "关注",
    2: "预警",
    3: "严重",
}

PRESSURE_LEVEL_TEXT = {
    0: "低",
    1: "中",
    2: "高",
    3: "峰值",
}


def _latest_month(table_name: str) -> str | None:
    row = fetch_one(f"SELECT MAX(stat_month) AS latest_month FROM {table_name}")
    return row["latest_month"] if row else None


def _months(table_name: str) -> list[str]:
    rows = fetch_all(f"SELECT DISTINCT stat_month FROM {table_name} ORDER BY stat_month")
    return [row["stat_month"] for row in rows]


def _fetch_selected(table_name: str, month: str | None) -> dict[str, Any]:
    selected_month = month or _latest_month(table_name)
    return (
        fetch_one(
            f"""
            SELECT *
            FROM {table_name}
            WHERE stat_month = ?
            """,
            (selected_month,),
        )
        or {}
    )


def _warning_level(level: Any) -> str:
    try:
        return WARNING_LEVEL_TEXT.get(int(level), "未知")
    except (TypeError, ValueError):
        return "未知"


def _pressure_level(level: Any) -> str:
    try:
        return PRESSURE_LEVEL_TEXT.get(int(level), "未知")
    except (TypeError, ValueError):
        return "未知"


def _flag_status(flag: str | None, positive: str = "正常", negative: str = "关注") -> str:
    return positive if flag == "Y" else negative


def _status_tone(status: str) -> str:
    mapping = {
        "正常": "success",
        "良好": "success",
        "关注": "warning",
        "预警": "warning",
        "严重": "danger",
        "高": "danger",
        "峰值": "danger",
    }
    return mapping.get(status, "neutral")


def _month_change(rows: list[dict[str, Any]], month: str, key: str) -> float | None:
    for index, row in enumerate(rows):
        if row.get("stat_month") != month:
            continue
        if index == 0:
            return None
        previous = rows[index - 1].get(key)
        current = row.get(key)
        if previous in (None, 0) or current is None:
            return None
        return round((float(current) - float(previous)) / float(previous), 4)
    return None


def _build_kpi(
    rows: list[dict[str, Any]],
    month: str,
    key: str,
    label: str,
    unit: str,
    tone: str = "blue",
    is_percent: bool = False,
) -> dict[str, Any]:
    selected = next((row for row in rows if row.get("stat_month") == month), {})
    return {
        "key": key,
        "label": label,
        "value": selected.get(key, 0),
        "unit": unit,
        "isPercent": is_percent,
        "change": _month_change(rows, month, key),
        "tone": tone,
    }


def get_filters() -> dict[str, Any]:
    return {
        "months": _months("ads_hospital_overview"),
        "departments": [
            row["dept_name_std"]
            for row in fetch_all(
                "SELECT DISTINCT dept_name_std FROM ads_dept_performance ORDER BY dept_name_std"
            )
        ],
        "warningFlags": ["Y", "N"],
        "latestMonthByModule": {key: _latest_month(table) for key, table in MODULE_TABLES.items()},
    }


def get_refresh_info() -> dict[str, Any]:
    profile = fetch_one(
        """
        SELECT table_name, row_count, load_time
        FROM ads_meta_table_profile
        ORDER BY load_time DESC
        LIMIT 1
        """
    )
    return {
        "database": "fy_hospital_dw.db",
        "latestMonth": _latest_month("ads_hospital_overview"),
        "profile": profile,
    }


def get_dashboard_summary(month: str | None = None) -> dict[str, Any]:
    selected_month = month or _latest_month("ads_hospital_overview")
    overview = _fetch_selected("ads_hospital_overview", selected_month)
    finance = _fetch_selected("ads_finance_summary", selected_month)
    inventory = _fetch_selected("ads_inventory_alert", selected_month)
    quality = _fetch_selected("dws_quality_monitor_month", selected_month)

    kpis = [
        {
            "key": "visit_total",
            "label": "门急诊人次",
            "value": overview.get("outpatient_visit_count", 0) + overview.get("emergency_visit_count", 0),
            "unit": "人次",
            "tone": "blue",
        },
        {
            "key": "admission_count",
            "label": "入院人数",
            "value": overview.get("admission_count", 0),
            "unit": "人",
            "tone": "green",
        },
        {
            "key": "total_revenue",
            "label": "总收入",
            "value": finance.get("total_revenue", 0),
            "unit": "元",
            "tone": "amber",
        },
        {
            "key": "stock_alert_count",
            "label": "库存预警",
            "value": inventory.get("stock_alert_count", 0),
            "unit": "项",
            "tone": "purple",
        },
        {
            "key": "quality_event_count",
            "label": "质量事件",
            "value": quality.get("quality_event_count", 0),
            "unit": "例",
            "tone": "rose",
        },
    ]

    warnings = [
        {
            "label": "运营总览",
            "value": _warning_level(overview.get("overview_warning_level")),
            "tone": _status_tone(_warning_level(overview.get("overview_warning_level"))),
        },
        {
            "label": "财务风险",
            "value": _warning_level(finance.get("finance_warning_level")),
            "tone": _status_tone(_warning_level(finance.get("finance_warning_level"))),
        },
        {
            "label": "库存风险",
            "value": _warning_level(inventory.get("inventory_warning_level")),
            "tone": _status_tone(_warning_level(inventory.get("inventory_warning_level"))),
        },
    ]

    return {
        "selectedMonth": selected_month,
        "kpis": kpis,
        "warnings": warnings,
    }


def get_hospital_overview(month: str | None = None) -> dict[str, Any]:
    trend = fetch_all(
        """
        SELECT *
        FROM ads_hospital_overview
        ORDER BY stat_month
        """
    )
    selected_month = month or _latest_month("ads_hospital_overview")
    selected = next((row for row in trend if row.get("stat_month") == selected_month), {})

    kpis = [
        _build_kpi(trend, selected_month, "outpatient_visit_count", "门诊人次", "人次", "blue"),
        _build_kpi(trend, selected_month, "admission_count", "入院人数", "人", "green"),
        _build_kpi(trend, selected_month, "discharge_count", "出院人数", "人", "cyan"),
        _build_kpi(trend, selected_month, "total_revenue", "总收入", "元", "amber"),
        _build_kpi(trend, selected_month, "avg_length_of_stay", "平均住院日", "天", "purple"),
        _build_kpi(trend, selected_month, "patient_load_index", "床位使用指数", "", "rose"),
    ]

    warnings = [
        {
            "label": "总览风险等级",
            "value": _warning_level(selected.get("overview_warning_level")),
            "tone": _status_tone(_warning_level(selected.get("overview_warning_level"))),
        },
        {
            "label": "收入增长状态",
            "value": "良好" if selected.get("revenue_growth_flag") == "Y" else "关注",
            "tone": "success" if selected.get("revenue_growth_flag") == "Y" else "warning",
        },
        {
            "label": "患者负荷",
            "value": "偏高" if float(selected.get("patient_load_index", 0) or 0) >= 1 else "平稳",
            "tone": "warning" if float(selected.get("patient_load_index", 0) or 0) >= 1 else "success",
        },
        {
            "label": "候诊效率",
            "value": "关注" if float(selected.get("avg_consult_wait_minutes", 0) or 0) >= 30 else "正常",
            "tone": "warning" if float(selected.get("avg_consult_wait_minutes", 0) or 0) >= 30 else "success",
        },
    ]

    return {
        "selectedMonth": selected_month,
        "selected": selected,
        "kpis": kpis,
        "visitTrend": trend,
        "revenueTrend": trend,
        "admissionDischargeTrend": trend,
        "stayTrend": trend,
        "revenueMix": [
            {"name": "药品收入", "value": selected.get("total_drug_fee", 0)},
            {"name": "耗材收入", "value": selected.get("total_material_fee", 0)},
            {"name": "服务收入", "value": selected.get("total_service_fee", 0)},
            {"name": "检查收入", "value": selected.get("total_inspection_fee", 0)},
        ],
        "warnings": warnings,
        "table": trend,
    }


def get_dept_performance(month: str | None = None, department: str | None = None) -> dict[str, Any]:
    selected_month = month or _latest_month("ads_dept_performance")
    snapshot = fetch_all(
        """
        SELECT *
        FROM ads_dept_performance
        WHERE stat_month = ?
        ORDER BY display_rank, dept_name_std
        """,
        (selected_month,),
    )
    focus_department = department or (snapshot[0]["dept_name_std"] if snapshot else "")
    focus_trend = fetch_all(
        """
        SELECT *
        FROM ads_dept_performance
        WHERE dept_name_std = ?
        ORDER BY stat_month
        """,
        (focus_department,),
    ) if focus_department else []

    focus = next((row for row in snapshot if row.get("dept_name_std") == focus_department), snapshot[0] if snapshot else {})
    warning_count = sum(1 for row in snapshot if row.get("performance_warning_flag") == "Y")
    avg_score = round(sum(float(row.get("dept_performance_score", 0) or 0) for row in snapshot) / len(snapshot), 2) if snapshot else 0

    kpis = [
        {"key": "department_count", "label": "统计科室数", "value": len(snapshot), "unit": "个", "tone": "blue"},
        {"key": "top_department", "label": "聚焦科室", "value": focus_department or "暂无", "unit": "", "tone": "green"},
        {"key": "dept_total_revenue", "label": "科室收入", "value": focus.get("dept_total_revenue", 0), "unit": "元", "tone": "amber"},
        {"key": "outpatient_visit_count", "label": "门诊量", "value": focus.get("outpatient_visit_count", 0), "unit": "人次", "tone": "cyan"},
        {"key": "dept_performance_score", "label": "绩效得分", "value": focus.get("dept_performance_score", 0), "unit": "分", "tone": "purple"},
        {"key": "warning_count", "label": "预警科室数", "value": warning_count, "unit": "个", "tone": "rose"},
    ]

    warnings = [
        {
            "label": "聚焦科室状态",
            "value": "预警" if focus.get("performance_warning_flag") == "Y" else "正常",
            "tone": "warning" if focus.get("performance_warning_flag") == "Y" else "success",
        },
        {
            "label": "平均绩效",
            "value": f"{avg_score} 分",
            "tone": "neutral",
        },
        {
            "label": "平均住院日",
            "value": f"{round(float(focus.get('avg_length_of_stay', 0) or 0), 2)} 天",
            "tone": "neutral",
        },
    ]

    compare_rows = [focus] if department and focus else snapshot
    table_rows = [row for row in snapshot if row.get("dept_name_std") == focus_department] if department else snapshot

    return {
        "selectedMonth": selected_month,
        "selectedDepartment": focus_department,
        "focus": focus,
        "kpis": kpis,
        "warnings": warnings,
        "ranking": snapshot,
        "visitCompare": compare_rows,
        "surgeryCompare": compare_rows,
        "costRatioCompare": compare_rows,
        "focusTrend": focus_trend,
        "table": table_rows,
    }


def get_patient_flow(month: str | None = None) -> dict[str, Any]:
    trend = fetch_all(
        """
        SELECT *
        FROM ads_patient_flow
        ORDER BY stat_month
        """
    )
    selected_month = month or _latest_month("ads_patient_flow")
    selected = next((row for row in trend if row.get("stat_month") == selected_month), {})

    kpis = [
        _build_kpi(trend, selected_month, "total_registration_count", "挂号总量", "人次", "blue"),
        _build_kpi(trend, selected_month, "revisit_rate", "复诊率", "%", "green", True),
        _build_kpi(trend, selected_month, "avg_queue_wait_minutes", "排队时长", "分钟", "amber"),
        _build_kpi(trend, selected_month, "avg_consult_wait_minutes", "候诊时长", "分钟", "cyan"),
        _build_kpi(trend, selected_month, "outpatient_to_inpatient_rate", "门转住院率", "%", "purple", True),
        {"key": "flow_pressure_level", "label": "流量压力等级", "value": _pressure_level(selected.get("flow_pressure_level")), "unit": "", "tone": "rose"},
    ]

    warnings = [
        {
            "label": "排队预警",
            "value": "预警" if selected.get("wait_time_warning_flag") == "Y" else "正常",
            "tone": "warning" if selected.get("wait_time_warning_flag") == "Y" else "success",
        },
        {
            "label": "复诊预警",
            "value": "预警" if selected.get("revisit_warning_flag") == "Y" else "正常",
            "tone": "warning" if selected.get("revisit_warning_flag") == "Y" else "success",
        },
        {
            "label": "流量等级",
            "value": _pressure_level(selected.get("flow_pressure_level")),
            "tone": _status_tone(_pressure_level(selected.get("flow_pressure_level"))),
        },
    ]

    return {
        "selectedMonth": selected_month,
        "selected": selected,
        "kpis": kpis,
        "warnings": warnings,
        "registrationTrend": trend,
        "revisitTrend": trend,
        "queueTrend": trend,
        "consultTrend": trend,
        "conversionTrend": trend,
        "table": trend,
    }


def get_quality_alert(month: str | None = None) -> dict[str, Any]:
    trend = fetch_all(
        """
        SELECT *
        FROM dws_quality_monitor_month
        ORDER BY stat_month
        """
    )
    selected_month = month or _latest_month("dws_quality_monitor_month")
    selected = next((row for row in trend if row.get("stat_month") == selected_month), {})

    warnings = [
        {
            "label": "院感发生率",
            "value": _quality_status(selected.get("infection_rate", 0), 0.05),
            "tone": _status_tone(_quality_status(selected.get("infection_rate", 0), 0.05)),
        },
        {
            "label": "ICU 转入率",
            "value": _quality_status(selected.get("icu_transfer_rate", 0), 0.08),
            "tone": _status_tone(_quality_status(selected.get("icu_transfer_rate", 0), 0.08)),
        },
        {
            "label": "再入院率",
            "value": _quality_status(selected.get("readmission_30d_rate", 0), 0.04),
            "tone": _status_tone(_quality_status(selected.get("readmission_30d_rate", 0), 0.04)),
        },
    ]

    kpis = [
        _build_kpi(trend, selected_month, "inpatient_case_count", "住院病例", "例", "blue"),
        _build_kpi(trend, selected_month, "infection_rate", "院感发生率", "%", "green", True),
        _build_kpi(trend, selected_month, "icu_transfer_rate", "ICU 转入率", "%", "amber", True),
        _build_kpi(trend, selected_month, "unplanned_reoperation_rate", "非计划再手术率", "%", "cyan", True),
        _build_kpi(trend, selected_month, "readmission_30d_rate", "再入院率", "%", "purple", True),
        _build_kpi(trend, selected_month, "quality_event_count", "质量事件数", "例", "rose"),
    ]

    return {
        "selectedMonth": selected_month,
        "selected": selected,
        "kpis": kpis,
        "warnings": warnings,
        "inpatientTrend": trend,
        "infectionTrend": trend,
        "icuTrend": trend,
        "reoperationTrend": trend,
        "readmissionTrend": trend,
        "overlongStayTrend": trend,
        "table": trend,
    }


def get_inventory(month: str | None = None) -> dict[str, Any]:
    trend = fetch_all(
        """
        SELECT *
        FROM ads_inventory_alert
        ORDER BY stat_month
        """
    )
    selected_month = month or _latest_month("ads_inventory_alert")
    selected = next((row for row in trend if row.get("stat_month") == selected_month), {})

    kpis = [
        _build_kpi(trend, selected_month, "total_ending_stock_value", "库存总额", "元", "blue"),
        _build_kpi(trend, selected_month, "total_outbound_qty", "总出库量", "件", "green"),
        _build_kpi(trend, selected_month, "avg_monthly_turnover_days", "周转天数", "天", "amber"),
        _build_kpi(trend, selected_month, "stock_alert_count", "低库存预警", "项", "cyan"),
        _build_kpi(trend, selected_month, "expiry_alert_count", "临期预警", "项", "purple"),
        _build_kpi(trend, selected_month, "negative_stock_count", "负库存", "项", "rose"),
    ]

    warnings = [
        {
            "label": "库存预警等级",
            "value": _warning_level(selected.get("inventory_warning_level")),
            "tone": _status_tone(_warning_level(selected.get("inventory_warning_level"))),
        },
        {
            "label": "周转状态",
            "value": _flag_status(selected.get("turnover_warning_flag"), "正常", "关注"),
            "tone": "warning" if selected.get("turnover_warning_flag") == "Y" else "success",
        },
        {
            "label": "效期状态",
            "value": _flag_status(selected.get("expiry_warning_flag"), "预警", "正常"),
            "tone": "warning" if selected.get("expiry_warning_flag") == "Y" else "success",
        },
    ]

    return {
        "selectedMonth": selected_month,
        "selected": selected,
        "kpis": kpis,
        "warnings": warnings,
        "inventoryValueTrend": trend,
        "outboundTrend": trend,
        "turnoverTrend": trend,
        "alertTrend": trend,
        "consumeMix": [
            {"name": "高值耗材", "value": selected.get("high_value_material_outbound_qty", 0)},
            {"name": "检测试剂", "value": selected.get("test_reagent_outbound_qty", 0)},
            {"name": "药品", "value": selected.get("drug_outbound_qty", 0)},
        ],
        "table": trend,
    }


def get_finance(month: str | None = None) -> dict[str, Any]:
    trend = fetch_all(
        """
        SELECT *
        FROM ads_finance_summary
        ORDER BY stat_month
        """
    )
    selected_month = month or _latest_month("ads_finance_summary")
    selected = next((row for row in trend if row.get("stat_month") == selected_month), {})
    dept_revenue = fetch_all(
        """
        SELECT dept_name_std, dept_total_revenue
        FROM ads_dept_performance
        WHERE stat_month = ?
        ORDER BY dept_total_revenue DESC, dept_name_std
        """,
        (selected_month,),
    )

    kpis = [
        _build_kpi(trend, selected_month, "total_revenue", "总收入", "元", "blue"),
        _build_kpi(trend, selected_month, "outpatient_revenue", "门诊收入", "元", "green"),
        _build_kpi(trend, selected_month, "inpatient_revenue", "住院收入", "元", "amber"),
        _build_kpi(trend, selected_month, "avg_cost_per_visit", "均次门诊费用", "元", "cyan"),
        _build_kpi(trend, selected_month, "avg_cost_per_admission", "次均住院费用", "元", "purple"),
        _build_kpi(trend, selected_month, "insurance_reject_rate", "医保拒付率", "%", "rose", True),
    ]

    warnings = [
        {
            "label": "财务预警等级",
            "value": _warning_level(selected.get("finance_warning_level")),
            "tone": _status_tone(_warning_level(selected.get("finance_warning_level"))),
        },
        {
            "label": "拒付状态",
            "value": _flag_status(selected.get("reject_rate_warning_flag"), "预警", "正常"),
            "tone": "warning" if selected.get("reject_rate_warning_flag") == "Y" else "success",
        },
        {
            "label": "自费结构",
            "value": _flag_status(selected.get("self_pay_ratio_warning_flag"), "预警", "正常"),
            "tone": "warning" if selected.get("self_pay_ratio_warning_flag") == "Y" else "success",
        },
    ]

    return {
        "selectedMonth": selected_month,
        "selected": selected,
        "kpis": kpis,
        "warnings": warnings,
        "revenueTrend": trend,
        "incomeCompareTrend": trend,
        "structure": [
            {"name": "药品收入", "value": selected.get("total_drug_fee", 0)},
            {"name": "耗材收入", "value": selected.get("total_material_fee", 0)},
            {"name": "服务收入", "value": selected.get("total_service_fee", 0)},
            {"name": "检查收入", "value": selected.get("total_inspection_fee", 0)},
        ],
        "costTrend": trend,
        "riskTrend": trend,
        "deptRevenue": dept_revenue,
        "table": trend,
    }


def _quality_status(current: float, threshold: float) -> str:
    current_value = float(current or 0)
    if current_value >= threshold * 1.2:
        return "严重"
    if current_value >= threshold:
        return "预警"
    return "正常"


def _raw_data_dir() -> Path:
    return RAW_DATA_DIR


def _read_csv_rows(file_name: str) -> list[dict[str, str]]:
    path = _raw_data_dir() / file_name
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def _read_json(file_name: str) -> dict[str, Any]:
    path = _raw_data_dir() / file_name
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _safe_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def get_governance_overview(month: str | None = None) -> dict[str, Any]:
    selected_month = month or _latest_month("ads_hospital_overview")
    quality_rows = _read_csv_rows("data_quality_report.csv")
    standard_rows = _read_csv_rows("data_standardization_report.csv")
    governance_summary = _read_json("data_governance_summary.json")
    manifest = _read_json("generation_manifest.json")

    issue_rows = fetch_all(
        """
        SELECT issue_type, SUM(issue_count) AS issue_count
        FROM dwd_meta_cleaning_log
        GROUP BY issue_type
        ORDER BY issue_count DESC, issue_type
        """
    )
    dwd_profiles = fetch_all(
        """
        SELECT table_name, row_count, valid_for_analysis_rate, primary_key_uniqueness_rate, duplicate_count
        FROM dwd_meta_table_profile
        ORDER BY table_name
        """
    )
    ods_profiles = fetch_all(
        """
        SELECT table_name, row_count
        FROM ods_meta_table_profile
        ORDER BY table_name
        """
    )
    dws_profiles = fetch_all(
        """
        SELECT table_name, row_count, remark
        FROM dws_meta_table_profile
        ORDER BY table_name
        """
    )
    ads_profiles = fetch_all(
        """
        SELECT table_name, row_count, remark
        FROM ads_meta_table_profile
        ORDER BY table_name
        """
    )

    table_profile_rows = [row for row in quality_rows if row.get("report_section") == "table_profile"]
    grouped_quality: dict[str, dict[str, Any]] = {}
    for row in table_profile_rows:
        table_name = row["table_name"]
        grouped_quality.setdefault(table_name, {"table_name": table_name})
        grouped_quality[table_name][row["metric_name"]] = _safe_float(row["metric_value"])
        grouped_quality[table_name][f"{row['metric_name']}_desc"] = row.get("metric_desc", "")

    quality_table = []
    for table_name, metrics in grouped_quality.items():
        quality_table.append(
            {
                "table_name": table_name,
                "record_count": metrics.get("record_count", 0),
                "missing_rate": metrics.get("missing_rate", 0),
                "duplicate_rate": metrics.get("duplicate_rate", 0),
                "primary_key_uniqueness_rate": metrics.get("primary_key_uniqueness_rate", 0),
            }
        )
    quality_table.sort(key=lambda row: row["record_count"], reverse=True)

    avg_mapping_rate = round(
        sum(_safe_float(row.get("mapping_coverage_rate")) for row in standard_rows) / len(standard_rows),
        4,
    ) if standard_rows else 0
    avg_standardization_rate = round(
        sum(_safe_float(row.get("standardization_success_rate")) for row in standard_rows) / len(standard_rows),
        4,
    ) if standard_rows else 0
    avg_missing_rate = round(
        sum(_safe_float(row["missing_rate"]) for row in quality_table) / len(quality_table),
        4,
    ) if quality_table else 0
    avg_duplicate_rate = round(
        sum(_safe_float(row["duplicate_rate"]) for row in quality_table) / len(quality_table),
        4,
    ) if quality_table else 0

    total_rows = sum(_safe_float(row["row_count"]) for row in dwd_profiles)
    analyzable_ratio = round(
        sum(_safe_float(row["row_count"]) * _safe_float(row["valid_for_analysis_rate"]) for row in dwd_profiles)
        / total_rows,
        4,
    ) if total_rows else 0
    pk_uniqueness = round(
        sum(_safe_float(row["primary_key_uniqueness_rate"]) for row in dwd_profiles) / len(dwd_profiles),
        4,
    ) if dwd_profiles else 0

    issue_distribution = [
        {"name": row["issue_type"], "value": row["issue_count"]}
        for row in issue_rows[:8]
    ]
    top_risk_items = sorted(
        governance_summary.get("quality_rule_counts", {}).items(),
        key=lambda item: item[1],
        reverse=True,
    )[:6]
    top_risks = [
        {
            "label": name,
            "value": f"{count} 条",
            "tone": "warning" if index < 3 else "neutral",
        }
        for index, (name, count) in enumerate(top_risk_items)
    ]

    layer_stats = [
        {"layer": "ODS", "table_count": len(ods_profiles), "row_count": sum(_safe_float(row["row_count"]) for row in ods_profiles)},
        {"layer": "DWD", "table_count": len(dwd_profiles), "row_count": sum(_safe_float(row["row_count"]) for row in dwd_profiles)},
        {"layer": "DWS", "table_count": len(dws_profiles), "row_count": sum(_safe_float(row["row_count"]) for row in dws_profiles)},
        {"layer": "ADS", "table_count": len(ads_profiles), "row_count": sum(_safe_float(row["row_count"]) for row in ads_profiles)},
    ]

    governance_cards = [
        {"key": "source_table_count", "label": "源数据表数量", "value": len(ods_profiles), "unit": "张", "tone": "blue"},
        {"key": "dirty_issue_type_count", "label": "脏数据类型数", "value": len(issue_rows), "unit": "类", "tone": "rose"},
        {"key": "mapping_coverage_rate", "label": "映射成功率", "value": avg_mapping_rate, "unit": "%", "tone": "green", "isPercent": True},
        {"key": "pk_uniqueness", "label": "主键唯一率", "value": pk_uniqueness, "unit": "%", "tone": "cyan", "isPercent": True},
        {"key": "missing_rate", "label": "平均缺失率", "value": avg_missing_rate, "unit": "%", "tone": "amber", "isPercent": True},
        {"key": "analyzable_ratio", "label": "可分析比例", "value": analyzable_ratio, "unit": "%", "tone": "purple", "isPercent": True},
    ]

    quality_warnings = [
        {
            "label": "重复率",
            "value": f"{round(avg_duplicate_rate * 100, 2)}%",
            "tone": "warning" if avg_duplicate_rate > 0 else "success",
        },
        {
            "label": "标准化成功率",
            "value": f"{round(avg_standardization_rate * 100, 2)}%",
            "tone": "success" if avg_standardization_rate >= 0.75 else "warning",
        },
        {
            "label": "项目重点",
            "value": " / ".join(manifest.get("focus", [])[:2]),
            "tone": "neutral",
        },
    ]

    standardization_table = [
        {
            "table_name": row["table_name"],
            "record_count": _safe_float(row.get("record_count")),
            "standardization_success_rate": _safe_float(row.get("standardization_success_rate")),
            "mapping_coverage_rate": _safe_float(row.get("mapping_coverage_rate")),
            "anomaly_record_rate": _safe_float(row.get("anomaly_record_rate")),
            "valid_for_analysis_rate": _safe_float(row.get("valid_for_analysis_rate")),
        }
        for row in standard_rows
    ]

    return {
        "selectedMonth": selected_month,
        "kpis": governance_cards,
        "warnings": quality_warnings,
        "issueDistribution": issue_distribution,
        "layerStats": layer_stats,
        "qualityTable": quality_table,
        "standardizationTable": standardization_table,
        "topRisks": top_risks,
        "sourceSystems": governance_summary.get("source_systems", []),
        "governanceOutputs": manifest.get("governance_outputs", []),
        "notes": [
            {"label": "统计说明", "text": "治理概览主要来自 ODS/DWD/DWS/ADS 元数据表与治理报表文件。"},
            {"label": "口径说明", "text": "可分析比例优先基于 DWD 明细表 valid_for_analysis_rate 的加权结果。"},
            {"label": "脏数据口径", "text": "脏数据类型分布基于 dwd_meta_cleaning_log 与治理摘要中的质量规则计数。"},
        ],
    }
