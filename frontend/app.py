import os
import sys
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
import os

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.analyzer import analyze_full_transaction
from backend.predict import analyze_transaction
from backend.database import initialize_database
from backend.analytics import get_analytics
from backend.model_evaluation import evaluate_model
from backend.risk_monitor import get_risk_monitor
from theme import ACTION_COLORS, MATRIX_SCALE, RISK_COLORS, apply_theme


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="FraudGuard",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()

initialize_database()

AMOUNT_COLUMN_CONFIG = {
    "Amount": st.column_config.NumberColumn(
        "Amount (₹)",
        format="₹%.2f"
    )
}


# ============================================================
# SESSION SETTINGS
# ============================================================

if "fraud_threshold" not in st.session_state:
    st.session_state["fraud_threshold"] = 0.80

if "behavior_threshold" not in st.session_state:
    st.session_state["behavior_threshold"] = 40


# ============================================================
# DATA
# ============================================================

@st.cache_data
def load_dataset():
    return pd.read_csv("data/creditcard.csv.gz")


df_dataset = load_dataset()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown(
    '<div style="font-size:44px; font-weight:800; line-height:1.1; '
    'color:#A8E6CF; white-space:nowrap;">FraudGuard</div>',
    unsafe_allow_html=True
)
st.sidebar.caption("AI-Powered Financial Fraud Detection")
st.sidebar.divider()

if 'is_admin' not in st.session_state:
    st.session_state['is_admin'] = False
menu_items = ['Dashboard', 'Transaction Analyzer', 'User Behavior', 'Risk Monitor', 'Fraud Alerts', 'Analytics']
if st.session_state['is_admin']:
    menu_items.extend(['Settings', 'Admin'])
page = st.sidebar.radio('Menu', menu_items, key='nav_menu')
st.sidebar.divider()
st.sidebar.success('● System Online')
with st.sidebar.expander('Admin Login'):
    if st.session_state['is_admin']:
        st.caption('Admin access unlocked.')
        if st.button('Logout', key='admin_logout_btn'):
            st.session_state['is_admin'] = False
            st.session_state['nav_menu'] = 'Dashboard'
            st.rerun()
    else:
        with st.form('admin_login_form', clear_on_submit=True):
            pwd = st.text_input('Password', type='password')
            if st.form_submit_button('Unlock'):
                try:
                    admin_pwd = st.secrets['ADMIN_PASSWORD']
                except Exception:
                    admin_pwd = os.environ.get('ADMIN_PASSWORD', 'admin123')
                if pwd == admin_pwd:
                    st.session_state['is_admin'] = True
                    st.rerun()
                else:
                    st.error('Incorrect password')


# ============================================================
# HELPERS
# ============================================================

def get_severity(action):
    if action == "BLOCK":
        return "CRITICAL"
    elif action == "REVIEW":
        return "HIGH"
    elif action == "MONITOR":
        return "MEDIUM"

    return "LOW"


def build_behavioral_explanations(inputs):
    amount = float(inputs["amount"])
    usual_amount = float(inputs["usual_amount"])
    tx_hour = int(inputs["transaction_hour"])
    usual_hour = int(inputs["usual_hour"])
    new_device = bool(inputs["new_device"])
    unusual_location = bool(inputs["unusual_location"])
    rapid_tx = int(inputs["rapid_transactions"])

    amount_ratio = amount / max(usual_amount, 1.0)
    if amount_ratio > 1.2:
        amount_impact = round(min((amount_ratio - 1.0) * 0.4, 1.0), 4)
    else:
        amount_impact = -0.25

    raw_hour_diff = abs(tx_hour - usual_hour)
    hour_diff = min(raw_hour_diff, 24 - raw_hour_diff)
    if hour_diff >= 3:
        hour_impact = round(min(hour_diff / 12.0, 1.0), 4)
    else:
        hour_impact = -0.20

    device_impact = 0.65 if new_device else -0.20
    location_impact = 0.65 if unusual_location else -0.20
    rapid_impact = round(min(rapid_tx * 0.2, 1.0), 4) if rapid_tx > 0 else -0.15

    factors = [
        {
            "feature": "Amount vs Usual",
            "value": f"₹{amount:,.2f} (usual ₹{usual_amount:,.2f})",
            "impact": amount_impact,
            "effect": "Increases Risk" if amount_impact > 0 else "Reduces Risk"
        },
        {
            "feature": "Transaction Hour",
            "value": f"{tx_hour:02d}:00 (usual {usual_hour:02d}:00)",
            "impact": hour_impact,
            "effect": "Increases Risk" if hour_impact > 0 else "Reduces Risk"
        },
        {
            "feature": "New / Unrecognized Device",
            "value": "Yes" if new_device else "No",
            "impact": device_impact,
            "effect": "Increases Risk" if device_impact > 0 else "Reduces Risk"
        },
        {
            "feature": "Unusual Location",
            "value": "Yes" if unusual_location else "No",
            "impact": location_impact,
            "effect": "Increases Risk" if location_impact > 0 else "Reduces Risk"
        },
        {
            "feature": "Rapid Transactions",
            "value": str(rapid_tx),
            "impact": rapid_impact,
            "effect": "Increases Risk" if rapid_impact > 0 else "Reduces Risk"
        }
    ]

    factors.sort(key=lambda x: abs(x["impact"]), reverse=True)
    return factors


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.title("Fraud Detection Dashboard")

    st.caption(
        "Real-Time Financial Fraud Monitoring System"
    )

    analytics = get_analytics()
    df = analytics["data"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Transactions Analyzed",
        analytics["total_transactions"]
    )

    col2.metric(
        "High Risk",
        analytics["high_risk"]
    )

    col3.metric(
        "Blocked",
        analytics["blocked"]
    )

    col4.metric(
        "Under Review",
        analytics["reviewed"]
    )

    st.divider()

    if df.empty:

        st.info(
            "No transactions analyzed yet. "
            "Go to Transaction Analyzer to analyze your first transaction."
        )

    else:

        left, right = st.columns(2)

        with left:

            st.subheader("Risk Distribution")

            risk_data = pd.DataFrame({
                "Risk Level": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                ],
                "Transactions": [
                    analytics["low_risk"],
                    analytics["medium_risk"],
                    analytics["high_risk"]
                ]
            })

            fig = px.bar(
                risk_data,
                x="Risk Level",
                color="Risk Level",
                color_discrete_map=RISK_COLORS,
                y="Transactions",
                text="Transactions"
            )

            fig.update_layout(
                template="mint_cocoa",
                showlegend=False,
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        with right:

            st.subheader("Transaction Actions")

            action_data = pd.DataFrame({
                "Action": [
                    "APPROVE",
                    "MONITOR",
                    "REVIEW",
                    "BLOCK"
                ],
                "Transactions": [
                    analytics["approved"],
                    int(
                        (df["Action"] == "MONITOR").sum()
                    ),
                    analytics["reviewed"],
                    analytics["blocked"]
                ]
            })

            fig = px.pie(
                action_data,
                names="Action",
                color="Action",
                color_discrete_map=ACTION_COLORS,
                values="Transactions",
                hole=0.45
            )

            fig.update_layout(
                template="mint_cocoa",
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        st.subheader("Recent Transactions")

        recent = df.head(10).copy()

        recent["Fraud Probability"] = (
            recent["Fraud Probability"] * 100
        ).round(2)

        st.dataframe(
            recent,
            column_config=AMOUNT_COLUMN_CONFIG,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# TRANSACTION ANALYZER
# ============================================================

elif page == "Transaction Analyzer":

    st.title("Transaction Analyzer")

    st.caption(
        "Analyze a transaction using behavioral and ML fraud detection."
    )

    st.divider()

    st.subheader("Active Detection Configuration")

    config1, config2 = st.columns(2)

    config1.metric(
        "Fraud Probability Threshold",
        f"{st.session_state['fraud_threshold'] * 100:.0f}%"
    )

    config2.metric(
        "Behavior Risk Threshold",
        f"{st.session_state['behavior_threshold']}/100"
    )

    st.caption(
        "Thresholds are controlled from Settings and apply to newly analyzed transactions."
    )

    st.divider()

    # --------------------------------------------------------
    # TRANSACTION SOURCE
    # --------------------------------------------------------

    tx_mode = st.radio(
        "Transaction Source",
        [
            "New Transaction",
            "Historical Transaction (creditcard.csv)"
        ],
        horizontal=True
    )

    st.divider()

    selected_row = None

    if tx_mode == "New Transaction":

        st.subheader("New Transaction")

        col1, col2, col3 = st.columns(3)

        with col1:

            amount = st.number_input(
                "Transaction Amount (₹)",
                min_value=0.0,
                value=1000.0,
                step=100.0,
                key="new_amount"
            )

        with col2:

            transaction_hour = st.slider(
                "Transaction Hour",
                0,
                23,
                14,
                key="new_hour"
            )

        with col3:

            usual_amount = st.number_input(
                "User's Usual Transaction Amount (₹)",
                min_value=0.0,
                value=2000.0,
                step=100.0,
                key="new_usual_amount"
            )

        tx_type_label = "NEW"
        historical_label = "Not Available"

    else:

        st.subheader("Historical Transaction")

        col1, col2, col3 = st.columns(3)

        with col1:

            sample_filter = st.selectbox(
                "Filter Dataset",
                [
                    "All Transactions",
                    "Fraud Only (Class = 1)",
                    "Legitimate Only (Class = 0)"
                ]
            )

        if sample_filter == "Fraud Only (Class = 1)":
            filtered_dataset = df_dataset[df_dataset["Class"] == 1]
        elif sample_filter == "Legitimate Only (Class = 0)":
            filtered_dataset = df_dataset[df_dataset["Class"] == 0]
        else:
            filtered_dataset = df_dataset

        with col2:

            row_index = st.number_input(
                "Row Index",
                min_value=0,
                max_value=max(len(filtered_dataset) - 1, 0),
                value=0,
                step=1,
                key=f"hist_row_{sample_filter}"
            )

        with col3:

            usual_amount = st.number_input(
                "User's Usual Transaction Amount (₹)",
                min_value=0.0,
                value=2000.0,
                step=100.0,
                key="hist_usual_amount"
            )

        if filtered_dataset.empty:
            st.error("No rows match the selected filter.")
            st.stop()

        selected_row = filtered_dataset.iloc[int(row_index)]
        amount = float(selected_row["Amount"])
        transaction_hour = int((float(selected_row["Time"]) // 3600) % 24)
        tx_type_label = "HISTORICAL"
        historical_label = (
            "Fraud (1)"
            if int(selected_row["Class"]) == 1
            else "Legitimate (0)"
        )

    st.divider()

    st.subheader("Behavioral Signals")

    col1, col2, col3 = st.columns(3)

    with col1:

        usual_hour = st.slider(
            "User's Usual Transaction Hour",
            0,
            23,
            14
        )

    with col2:

        new_device = st.checkbox(
            "New / Unrecognized Device"
        )

    with col3:

        unusual_location = st.checkbox(
            "Unusual Location"
        )

    rapid_transactions = st.number_input(
        "Transactions in Last Few Minutes",
        min_value=0,
        max_value=20,
        value=0,
        step=1
    )

    st.divider()

    st.subheader("Transaction Information")

    info1, info2, info3 = st.columns(3)

    info1.metric(
        "Transaction Type",
        tx_type_label
    )

    info2.metric(
        "Amount (₹)",
        f"₹{amount:,.2f}"
    )

    info3.metric(
        "Historical Label",
        historical_label
    )

    st.divider()

    if st.button(
        "Analyze Transaction",
        type="primary",
        use_container_width=True
    ):

        if tx_mode == "New Transaction":
            transaction = {
                "Time": float(transaction_hour * 3600),
                "Amount": float(amount)
            }
        else:
            transaction = {
                k: float(v)
                for k, v in selected_row.drop(labels=["Class"]).items()
            }

        result = analyze_full_transaction(
            transaction=transaction,
            usual_amount=float(usual_amount),
            usual_hour=int(usual_hour),
            transaction_hour=int(transaction_hour),
            new_device=new_device,
            unusual_location=unusual_location,
            rapid_transactions=int(rapid_transactions),
            fraud_threshold=st.session_state["fraud_threshold"],
            behavior_threshold=st.session_state["behavior_threshold"]
        )

        st.session_state["last_analysis"] = result
        st.session_state["last_inputs"] = {
            "amount": float(amount),
            "usual_amount": float(usual_amount),
            "transaction_hour": int(transaction_hour),
            "usual_hour": int(usual_hour),
            "new_device": bool(new_device),
            "unusual_location": bool(unusual_location),
            "rapid_transactions": int(rapid_transactions)
        }

    if "last_analysis" in st.session_state:

        result = st.session_state["last_analysis"]

        st.divider()

        st.subheader("AI Risk Assessment")

        c1, c2, c3, c4 = st.columns(4)

        if result["model_risk"] == "N/A":

            c1.metric(
                "ML Probability",
                "N/A"
            )

            c2.metric(
                "ML Risk",
                "N/A"
            )

        else:

            c1.metric(
                "Fraud Probability",
                f"{result['fraud_probability'] * 100:.2f}%"
            )

            c2.metric(
                "Model Risk",
                result["model_risk"]
            )

        c3.metric(
            "Behavior Score",
            f"{result['behavior_score']}/100"
        )

        c4.metric(
            "Final Action",
            result["action"]
        )

        st.caption(
            f"Analysis mode: {result['analysis_mode']}"
        )

        st.divider()

        if result["severity"] == "CRITICAL":

            st.error(
                f"CRITICAL ALERT — Recommended Action: {result['action']}"
            )

        elif result["severity"] == "HIGH":

            st.error(
                f"HIGH RISK ALERT — Recommended Action: {result['action']}"
            )

        elif result["severity"] == "MEDIUM":

            st.warning(
                f"MEDIUM RISK — Recommended Action: {result['action']}"
            )

        else:

            st.success(
                f"LOW RISK — Recommended Action: {result['action']}"
            )

        st.metric(
            "Combined Risk Score",
            f"{result['combined_score']}/100"
        )

        st.subheader("Behavioral Risk Factors")

        if result["behavior_flags"]:

            for flag in result["behavior_flags"]:
                st.warning(flag)

        else:

            st.success(
                "No abnormal behavioral signals detected."
            )

        st.subheader("Explainable AI — Top Factors")

        if result.get("top_factors"):

            explanation_df = pd.DataFrame(
                result["top_factors"]
            )

            explanation_df["impact"] = (
                explanation_df["impact"].round(4)
            )
            explanation_df["effect"] = explanation_df["impact"].apply(
                lambda x: "Increases Risk" if x >= 0 else "Reduces Risk"
            )

            plot_df = explanation_df.iloc[::-1]

            fig = px.bar(
                plot_df,
                x="impact",
                y="feature",
                color="effect",
                color_discrete_map={
                    "Increases Risk": "#FF6B6B",
                    "Reduces Risk": "#A8E6CF"
                },
                orientation="h",
                title="Top Features Influencing Prediction (SHAP)"
            )

            fig.update_layout(
                template="mint_cocoa",
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

            st.dataframe(
                explanation_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            last_inputs = st.session_state.get("last_inputs", {
                "amount": float(amount),
                "usual_amount": float(usual_amount),
                "transaction_hour": int(transaction_hour),
                "usual_hour": int(usual_hour),
                "new_device": bool(new_device),
                "unusual_location": bool(unusual_location),
                "rapid_transactions": int(rapid_transactions)
            })

            explanation_df = pd.DataFrame(
                build_behavioral_explanations(last_inputs)
            )

            plot_df = explanation_df.iloc[::-1]

            fig = px.bar(
                plot_df,
                x="impact",
                y="feature",
                color="effect",
                color_discrete_map={
                    "Increases Risk": "#FF6B6B",
                    "Reduces Risk": "#A8E6CF"
                },
                orientation="h",
                title="Behavioral Factors Influencing Risk Score"
            )

            fig.update_layout(
                template="mint_cocoa",
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

            st.dataframe(
                explanation_df,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# USER BEHAVIOR
# ============================================================

elif page == "User Behavior":

    st.title("User Behavior Analysis")

    st.caption(
        "Analyze behavioral anomalies and transaction patterns."
    )

    analytics = get_analytics()
    df = analytics["data"]

    behavior_threshold = st.session_state[
        "behavior_threshold"
    ]

    high_behavior_threshold = min(
        behavior_threshold + 30,
        100
    )

    if df.empty:

        st.info(
            "No behavioral data available yet. "
            "Analyze transactions first."
        )

    else:

        average_score = df[
            "Behavior Score"
        ].mean()

        high_behavior = int(
            (
                df["Behavior Score"]
                >= high_behavior_threshold
            ).sum()
        )

        medium_behavior = int(
            (
                (df["Behavior Score"] >= behavior_threshold)
                &
                (
                    df["Behavior Score"]
                    < high_behavior_threshold
                )
            ).sum()
        )

        low_behavior = int(
            (
                df["Behavior Score"]
                < behavior_threshold
            ).sum()
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Average Behavior Score",
            f"{average_score:.1f}/100"
        )

        col2.metric(
            "High Risk",
            high_behavior
        )

        col3.metric(
            "Medium Risk",
            medium_behavior
        )

        col4.metric(
            "Low Risk",
            low_behavior
        )

        st.caption(
            f"Current behavior thresholds: "
            f"Medium ≥ {behavior_threshold}, "
            f"High ≥ {high_behavior_threshold}"
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            behavior_distribution = pd.DataFrame({
                "Risk Level": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                ],
                "Transactions": [
                    low_behavior,
                    medium_behavior,
                    high_behavior
                ]
            })

            fig = px.bar(
                behavior_distribution,
                x="Risk Level",
                color="Risk Level",
                color_discrete_map=RISK_COLORS,
                y="Transactions",
                text="Transactions",
                title="Behavior Risk Distribution"
            )

            fig.update_layout(
                template="mint_cocoa",
                showlegend=False,
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        with right:

            trend_df = df.sort_values(
                "ID"
            ).tail(50)

            fig = px.line(
                trend_df,
                x="ID",
                y="Behavior Score",
                markers=True,
                title="Behavior Score Trend"
            )

            fig.add_hline(
                y=behavior_threshold,
                line_dash="dash",
                annotation_text="Medium Risk"
            )

            fig.add_hline(
                y=high_behavior_threshold,
                line_dash="dash",
                annotation_text="High Risk"
            )

            fig.update_layout(
                template="mint_cocoa",
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        st.subheader("Transaction Behavior")

        behavior_table = df[
            [
                "ID",
                "Timestamp",
                "Amount",
                "Behavior Score",
                "Risk Level",
                "Action"
            ]
        ]

        st.dataframe(
            behavior_table,
            column_config=AMOUNT_COLUMN_CONFIG,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# RISK MONITOR
# ============================================================

elif page == "Risk Monitor":

    st.title("Risk Monitor")

    st.caption(
        "Monitor fraud risk across analyzed transactions."
    )

    analytics = get_analytics()
    df = analytics["data"]

    monitor = get_risk_monitor()

    fraud_threshold = st.session_state[
        "fraud_threshold"
    ]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current Risk",
        monitor["current_risk"]
    )

    col2.metric(
        "Risk Score",
        f"{monitor['risk_score']}/100"
    )

    col3.metric(
        "High-Risk Transactions",
        monitor["high_risk_count"]
    )

    col4.metric(
        "Blocked Transactions",
        analytics["blocked"]
    )

    st.divider()

    if df.empty:

        st.info(
            "No risk data available yet."
        )

    else:

        left, right = st.columns(2)

        with left:

            risk_distribution = pd.DataFrame({
                "Risk Level": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                ],
                "Transactions": [
                    analytics["low_risk"],
                    analytics["medium_risk"],
                    analytics["high_risk"]
                ]
            })

            fig = px.bar(
                risk_distribution,
                x="Risk Level",
                color="Risk Level",
                color_discrete_map=RISK_COLORS,
                y="Transactions",
                text="Transactions",
                title="Risk Distribution"
            )

            fig.update_layout(
                template="mint_cocoa",
                showlegend=False,
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        with right:

            trend_df = df.sort_values(
                "ID"
            ).tail(50).copy()

            trend_df[
                "Fraud Probability (%)"
            ] = (
                trend_df["Fraud Probability"] * 100
            )

            fig = px.line(
                trend_df,
                x="ID",
                y="Fraud Probability (%)",
                markers=True,
                title="Fraud Probability Trend"
            )

            fig.add_hline(
                y=fraud_threshold * 100,
                line_dash="dash",
                annotation_text="Configured Fraud Threshold"
            )

            fig.update_layout(
                template="mint_cocoa",
                height=350
            )

            st.plotly_chart(
                fig,
                theme=None,
                use_container_width=True
            )

        st.subheader("Recommended Actions")

        action_data = pd.DataFrame({
            "Action": [
                "APPROVE",
                "MONITOR",
                "REVIEW",
                "BLOCK"
            ],
            "Transactions": [
                analytics["approved"],
                int(
                    (df["Action"] == "MONITOR").sum()
                ),
                analytics["reviewed"],
                analytics["blocked"]
            ]
        })

        fig = px.pie(
            action_data,
            names="Action",
            color="Action",
            color_discrete_map=ACTION_COLORS,
            values="Transactions",
            hole=0.45
        )

        fig.update_layout(
            template="mint_cocoa",
            height=400
        )

        st.plotly_chart(
            fig,
            theme=None,
            use_container_width=True
        )

        st.subheader("High-Risk Activity")

        high_risk = df[
            (df["Risk Level"] == "HIGH")
            |
            (df["Action"] == "BLOCK")
        ]

        if high_risk.empty:

            st.success(
                "No high-risk transactions detected."
            )

        else:

            st.dataframe(
                high_risk,
                column_config=AMOUNT_COLUMN_CONFIG,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# FRAUD ALERTS
# ============================================================

elif page == "Fraud Alerts":

    st.title("Fraud Alerts")

    st.caption(
        "Central alert queue for suspicious transactions."
    )

    analytics = get_analytics()
    df = analytics["data"]

    if df.empty:

        st.success(
            "No fraud alerts yet."
        )

    else:

        alerts = df[
            df["Action"].isin(
                [
                    "BLOCK",
                    "REVIEW",
                    "MONITOR"
                ]
            )
        ].copy()

        alerts["Severity"] = alerts[
            "Action"
        ].apply(get_severity)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Alerts",
            len(alerts)
        )

        col2.metric(
            "Critical",
            int(
                (alerts["Severity"] == "CRITICAL").sum()
            )
        )

        col3.metric(
            "High",
            int(
                (alerts["Severity"] == "HIGH").sum()
            )
        )

        col4.metric(
            "Medium",
            int(
                (alerts["Severity"] == "MEDIUM").sum()
            )
        )

        st.divider()

        filter1, filter2, filter3 = st.columns(3)

        with filter1:

            severity_filter = st.selectbox(
                "Severity",
                [
                    "All",
                    "CRITICAL",
                    "HIGH",
                    "MEDIUM"
                ]
            )

        with filter2:

            action_filter = st.selectbox(
                "Action",
                [
                    "All",
                    "BLOCK",
                    "REVIEW",
                    "MONITOR"
                ]
            )

        with filter3:

            search_id = st.text_input(
                "Transaction ID",
                placeholder="Search by ID"
            )

        filtered = alerts.copy()

        if severity_filter != "All":

            filtered = filtered[
                filtered["Severity"] == severity_filter
            ]

        if action_filter != "All":

            filtered = filtered[
                filtered["Action"] == action_filter
            ]

        if search_id.strip():

            try:

                transaction_id = int(
                    search_id.strip()
                )

                filtered = filtered[
                    filtered["ID"] == transaction_id
                ]

            except ValueError:

                st.warning(
                    "Transaction ID must be a number."
                )

        st.subheader("Alert Queue")

        if filtered.empty:

            st.info(
                "No alerts match the selected filters."
            )

        else:

            display = filtered[
                [
                    "ID",
                    "Timestamp",
                    "Amount",
                    "Fraud Probability",
                    "Risk Level",
                    "Behavior Score",
                    "Severity",
                    "Action"
                ]
            ].copy()

            display[
                "Fraud Probability"
            ] = (
                display["Fraud Probability"] * 100
            ).round(2)

            st.dataframe(
                display,
                column_config=AMOUNT_COLUMN_CONFIG,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Alert Details")

            selected_alert_id = st.selectbox(
                "Select Transaction",
                filtered["ID"].tolist()
            )

            alert = filtered[
                filtered["ID"] == selected_alert_id
            ].iloc[0]

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Transaction ID",
                int(alert["ID"])
            )

            col2.metric(
                "Amount (₹)",
                f"₹{alert['Amount']:,.2f}"
            )

            col3.metric(
                "Fraud Probability",
                f"{alert['Fraud Probability'] * 100:.2f}%"
            )

            col4.metric(
                "Behavior Score",
                f"{alert['Behavior Score']}/100"
            )

            st.write(
                f"**Severity:** {alert['Severity']}"
            )

            st.write(
                f"**Risk Level:** {alert['Risk Level']}"
            )

            st.write(
                f"**Recommended Action:** {alert['Action']}"
            )

            if alert["Action"] == "BLOCK":

                st.error(
                    "Critical alert: transaction exceeded the blocking threshold."
                )

            elif alert["Action"] == "REVIEW":

                st.warning(
                    "High-priority alert: transaction requires manual review."
                )

            else:

                st.info(
                    "Medium-priority alert: transaction should be monitored."
                )


# ============================================================
# ANALYTICS
# ============================================================

elif page == "Analytics":

    st.title("Fraud Analytics")

    st.caption(
        "Historical fraud detection statistics, transaction analytics and model performance."
    )

    analytics = get_analytics()
    df = analytics["data"]

    fraud_threshold = st.session_state[
        "fraud_threshold"
    ]

    st.subheader("Transaction Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Analyzed Transactions",
        analytics["total_transactions"]
    )

    col2.metric(
        "Total Amount (₹)",
        f"₹{analytics['total_amount']:,.2f}"
    )

    col3.metric(
        "Avg Fraud Probability",
        f"{analytics['average_fraud_probability'] * 100:.2f}%"
    )

    col4.metric(
        "Blocked",
        analytics["blocked"]
    )

    st.divider()

    if not df.empty:

        amount_data = df.sort_values(
            "ID"
        ).tail(50)

        fig = px.line(
            amount_data,
            x="ID",
            y="Amount",
            markers=True,
            title="Transaction Amount Trend (₹)"
        )

        fig.update_layout(
            template="mint_cocoa",
            height=350
        )

        st.plotly_chart(
            fig,
            theme=None,
            use_container_width=True
        )

        st.subheader(
            "Fraud Probability Analysis"
        )

        probability_data = df.sort_values(
            "ID"
        ).tail(100).copy()

        probability_data[
            "Fraud Probability (%)"
        ] = (
            probability_data["Fraud Probability"] * 100
        )

        fig = px.scatter(
            probability_data,
            x="ID",
            y="Fraud Probability (%)",
            size="Behavior Score",
            hover_data=[
                "Amount",
                "Risk Level",
                "Action"
            ],
            title="Fraud Probability by Transaction"
        )

        fig.add_hline(
            y=fraud_threshold * 100,
            line_dash="dash",
            annotation_text="Configured Fraud Threshold"
        )

        fig.update_layout(
            template="mint_cocoa",
            height=400
        )

        st.plotly_chart(
            fig,
            theme=None,
            use_container_width=True
        )

    # --------------------------------------------------------
    # MODEL PERFORMANCE
    # --------------------------------------------------------

    st.divider()

    st.subheader("ML Model Performance")

    st.caption(
        "Evaluation on the held-out 20% test split using the same preprocessing and split configuration used during model training."
    )

    with st.spinner(
        "Evaluating fraud detection model..."
    ):

        evaluation = evaluate_model()

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Accuracy",
        f"{evaluation['accuracy'] * 100:.2f}%"
    )

    col2.metric(
        "Precision",
        f"{evaluation['precision'] * 100:.2f}%"
    )

    col3.metric(
        "Recall",
        f"{evaluation['recall'] * 100:.2f}%"
    )

    col4.metric(
        "F1 Score",
        f"{evaluation['f1'] * 100:.2f}%"
    )

    col5.metric(
        "ROC-AUC",
        f"{evaluation['roc_auc']:.4f}"
    )

    st.markdown(
        """
        **What these metrics mean**

        - **Precision:** Of transactions predicted as fraud, how many were actually fraud.
        - **Recall:** Of actual fraudulent transactions, how many the model detected.
        - **F1 Score:** Balance between precision and recall.
        - **ROC-AUC:** Measures how well the model separates fraudulent and legitimate transactions across thresholds.
        - **Accuracy:** Percentage of all test transactions classified correctly.
        """
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Confusion Matrix")

        matrix = evaluation["confusion_matrix"]

        matrix_df = pd.DataFrame(
            matrix,
            index=[
                "Actual Legitimate",
                "Actual Fraud"
            ],
            columns=[
                "Predicted Legitimate",
                "Predicted Fraud"
            ]
        )

        fig = px.imshow(
            matrix_df,
            text_auto=True,
            color_continuous_scale=MATRIX_SCALE,
            title="Model Classification Results"
        )

        fig.update_layout(
            template="mint_cocoa",
            height=400
        )

        st.plotly_chart(
            fig,
            theme=None,
            use_container_width=True
        )

    with right:

        st.subheader("Classification Report")

        report = evaluation[
            "classification_report"
        ]

        report_rows = []

        for label in ["0", "1"]:

            if label in report:

                report_rows.append({
                    "Class": (
                        "Legitimate"
                        if label == "0"
                        else "Fraud"
                    ),
                    "Precision": round(
                        report[label]["precision"],
                        4
                    ),
                    "Recall": round(
                        report[label]["recall"],
                        4
                    ),
                    "F1 Score": round(
                        report[label]["f1-score"],
                        4
                    ),
                    "Support": int(
                        report[label]["support"]
                    )
                })

        report_df = pd.DataFrame(
            report_rows
        )

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("Model Interpretation")

    st.info(
        "Because fraudulent transactions are rare compared with legitimate transactions in this dataset, accuracy alone should not be used to judge the fraud model. Precision, recall, F1-score and ROC-AUC provide additional information about fraud detection performance."
    )

    if not df.empty:

        st.divider()

        st.subheader("Transaction History")

        history = df.copy()

        history[
            "Fraud Probability"
        ] = (
            history["Fraud Probability"] * 100
        ).round(2)

        history[
            "Amount"
        ] = history["Amount"].round(2)

        st.dataframe(
            history,
            column_config=AMOUNT_COLUMN_CONFIG,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# SETTINGS
# ============================================================

elif page == "Settings":

    st.title("Settings")

    st.caption(
        "Configure FraudGuard detection parameters."
    )

    st.divider()

    st.subheader("Detection Thresholds")

    fraud_threshold = st.slider(
        "Fraud Probability Threshold",
        min_value=0.50,
        max_value=0.99,
        value=st.session_state["fraud_threshold"],
        step=0.01,
        key="fraud_threshold"
    )

    behavior_threshold = st.slider(
        "Behavior Risk Threshold",
        min_value=20,
        max_value=90,
        value=st.session_state["behavior_threshold"],
        step=5,
        key="behavior_threshold"
    )

    high_behavior_threshold = min(
        behavior_threshold + 30,
        100
    )

    st.divider()

    col1, col2 = st.columns(2)

    col1.metric(
        "Fraud Threshold",
        f"{fraud_threshold * 100:.0f}%"
    )

    col2.metric(
        "Behavior Threshold",
        f"{behavior_threshold}/100"
    )

    st.divider()

    st.subheader("How Detection Works")

    st.write(
        f"**Fraud threshold:** A fraud probability of "
        f"{fraud_threshold * 100:.0f}% or higher can trigger a BLOCK decision."
    )

    st.write(
        f"**Behavior threshold:** A behavior score of "
        f"{behavior_threshold}/100 or higher is treated as at least medium behavioral risk."
    )

    st.write(
        f"**High behavioral risk:** A behavior score of "
        f"{high_behavior_threshold}/100 or higher is classified as high behavioral risk."
    )

    st.write(
        "**Final decision:** The Risk Engine combines available ML information with behavioral risk to determine APPROVE, MONITOR, REVIEW, or BLOCK."
    )

    st.divider()

    st.subheader("Model Configuration")

    st.write("Model: XGBoost")
    st.write("Explainability: SHAP")
    st.write("Behavior Analysis: Rule-Based Risk Engine")

    st.info(
        "Threshold changes apply to newly analyzed transactions during the current dashboard session. They do not retrain the XGBoost model or recalculate transactions already stored in the database."
    )


# ============================================================
# ADMIN
# ============================================================

elif page == "Admin":

    st.title("Admin Panel")

    st.caption(
        "FraudGuard system administration and component status."
    )

    analytics = get_analytics()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Stored Transactions",
        analytics["total_transactions"]
    )

    col2.metric(
        "Blocked Transactions",
        analytics["blocked"]
    )

    col3.metric(
        "Under Review",
        analytics["reviewed"]
    )

    st.divider()

    st.subheader("System Status")

    model_exists = os.path.exists(
        "models/fraud_model.pkl"
    )

    scaler_exists = os.path.exists(
        "models/scaler.pkl"
    )

    dataset_exists = os.path.exists(
        "data/creditcard.csv.gz"
    )

    database_exists = os.path.exists(
        "data/fraudguard.db"
    )

    status_data = pd.DataFrame({
        "Component": [
            "Fraud Model",
            "Scaler",
            "Historical Dataset",
            "FraudGuard Database",
            "Risk Engine",
            "Analytics Engine",
            "Alert Engine"
        ],
        "Status": [
            "ONLINE"
            if model_exists
            else "OFFLINE",

            "ONLINE"
            if scaler_exists
            else "OFFLINE",

            "ONLINE"
            if dataset_exists
            else "OFFLINE",

            "ONLINE"
            if database_exists
            else "OFFLINE",

            "ONLINE",
            "ONLINE",
            "ONLINE"
        ]
    })

    st.dataframe(
        status_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Dataset Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Dataset Rows",
        f"{len(df_dataset):,}"
    )

    col2.metric(
        "Dataset Features",
        len(df_dataset.columns) - 1
    )

    col3.metric(
        "Historical Fraud Cases",
        int(df_dataset["Class"].sum())
    )

    st.divider()

    st.subheader("Stored Transactions")

    stored_data = analytics["data"]

    if stored_data.empty:

        st.info(
            "No transactions have been analyzed yet."
        )

    else:

        st.dataframe(
            stored_data,
            column_config=AMOUNT_COLUMN_CONFIG,
            use_container_width=True,
            hide_index=True
        )