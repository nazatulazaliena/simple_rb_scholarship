# --- import libraries
import json
from typing import List, Dict, Any, Tuple
import operator
import streamlit as st

#--- Minimal rule engine
# --- Operator mapping
OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "in": lambda a, b: a in b,
    "not_in": lambda a, b: a not in b,
}

#---User's specific scholarship rules
DEFAULT_RULES: List[Dict[str, Any]] = [
    {
        "name": "Top merit candidate",
        "priority": 100,
        "conditions": [
            ["cgpa", ">=", 3.7],
            ["co_curricular_score", ">=", 80],
            ["family_income", "<=", 8000],
            ["disciplinary_actions", "==", 0]
        ],
        "action": {
            "decision": "AWARD_FULL",
            "reason": "Excellent academic & co-curricular performance, with acceptable need"
        }
    },
    {
        "name": "Good candidate - partial scholarship",
        "priority": 80,
        "conditions": [
            ["cgpa", ">=", 3.3],
            ["co_curricular_score", ">=", 60],
            ["family_income", "<=", 12000],
            ["disciplinary_actions", "<=", 1]
        ],
        "action": {
            "decision": "AWARD_PARTIAL",
            "reason": "Good academic & involvement record with moderate need"
        }
    },
    {
        "name": "Need-based review",
        "priority": 70,
        "conditions": [
            ["cgpa", ">=", 2.5],
            ["family_income", "<=", 4000]
        ],
        "action": {
            "decision": "REVIEW",
            "reason": "High need but borderline academic score"
        }
    },
    {
        "name": "Low CGPA – not eligible",
        "priority": 95,
        "conditions": [
            ["cgpa", "<", 2.5]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "CGPA below minimum scholarship requirement"
        }
    },
    {
        "name": "Serious disciplinary record",
        "priority": 90,
        "conditions": [
            ["disciplinary_actions", ">=", 2]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "Too many disciplinary records"
        }
    },
    {
        "name": "High Income - Not eligible",
        "priority": 60,
        "conditions": [
            ["family_income", ">", 15000]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "Family income exceeds maximum threshold for need consideration"
        }
    },
    {
        "name": "Civic Leadership Award",
        "priority": 85,
        "conditions": [
            ["cgpa", ">=", 3.0],
            ["community_service_hours", ">=", 150],
            ["disciplinary_actions", "==", 0]
        ],
        "action": {
            "decision": "AWARD_PARTIAL",
            "reason": "Exceptional community service and satisfactory academic standing"
        }
    },
    {
        "name": "Standard partial award review",
        "priority": 50,
        "conditions": [
            ["cgpa", ">=", 3.0]
        ],
        "action": {
            "decision": "AWARD_PARTIAL",
            "reason": "Meets general academic requirements for standard partial scholarship"
        }
    },
    {
        "name": "Default Review",
        "priority": 1,
        "conditions": [],
        "action": {
            "decision": "REVIEW",
            "reason": "Applicant requires manual review as no specific rule applied"
        }
    }
]
def evaluate_condition(facts: Dict[str, Any], cond: List[Any]) -> bool:
    """Evaluate a single condition: [field, op, value]."""
    if len(cond) != 3:
        return False
    field, op, value = cond
    if field not in facts or op not in OPS:
        return False
    try:
        if isinstance(value, (int, float)) and isinstance(facts[field], str):
            fact_value = float(facts[field])
        else:
            fact_value = facts[field]           
        return OPS[op](fact_value, value)
    except Exception:
        return False

def rule_matches(facts: Dict[str, Any], rule: Dict[str, Any]) -> bool:
    """All conditions must be true (AND)."""
    return all(evaluate_condition(facts, c) for c in rule.get("conditions", []))

def run_rules(facts: Dict[str, Any], rules: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Returns (best_action, fired_rules)
    - best_action: chosen by highest priority among fired rules (ties keep the first encountered)
    - fired_rules: list of rule dicts that matched
    """
    fired = [r for r in rules if rule_matches(facts, r)]
    if not fired:
        return ({"decision": "REVIEW", "reason": "No rule matched"}, [])

    fired_sorted = sorted(fired, key=lambda r: r.get("priority", 0), reverse=True)
    best = fired_sorted[0].get("action", {"decision": "REVIEW", "reason": "No action"})
    return best, fired_sorted

#--- Streamlit UI
st.set_page_config(page_title="Rule-Based Scholarship Advisory System", page_icon="🎓", layout="wide")
st.title("🎓 Rule-Based Scholarship Advisory System")
st.caption("Enter applicant facts below and click **Evaluate** to determine the scholarship decision based on the active rules.")

# Default values for inputs
default_cgpa = 3.5
default_family_income = 9000
default_co_curricular = 75
default_community_hours = 50
default_disciplinary = 0
default_semester = 1

with st.sidebar:
    st.header("Applicant Facts")
    # Updated inputs for Scholarship facts
    cgpa = st.number_input("Cumulative GPA (CGPA, Max 4.0)", min_value=0.0, max_value=4.0, step=0.1, value=default_cgpa)
    family_income = st.number_input("Monthly Family Income (MYR)", min_value=0, step=1000, value=default_family_income)
    co_curricular_score = st.number_input("Co-curricular Score (0–100)", min_value=0, max_value=100, step=5, value=default_co_curricular)
    community_service_hours = st.number_input("Community Service Hours", min_value=0, step=10, value=default_community_hours)
    disciplinary_actions = st.number_input("Number of Disciplinary Actions", min_value=0, step=1, value=default_disciplinary)
    current_semester = st.number_input("Current Semester of Study", min_value=1, step=1, value=default_semester)

    st.divider()
    st.header("Rules Configuration (JSON)")
    st.caption("Edit the rule set. Higher priority rules are checked first for the final decision.")
    default_json = json.dumps(DEFAULT_RULES, indent=2)
    rules_text = st.text_area("Edit rules here", value=default_json, height=450)

    run = st.button("Evaluate", type="primary")

facts = {
    "cgpa": float(cgpa),
    "family_income": int(family_income),
    "co_curricular_score": int(co_curricular_score),
    "community_service_hours": int(community_service_hours),
    "disciplinary_actions": int(disciplinary_actions),
    "current_semester": int(current_semester), # Included but not used in rules
}

st.subheader("Applicant Facts for Evaluation")
st.json(facts)

# Parse rules (fall back to defaults if invalid)
try:
    rules = json.loads(rules_text)
    assert isinstance(rules, list), "Rules must be a JSON array"
except Exception as e:
    st.error(f"Invalid rules JSON. Using defaults. Details: {e}")
    rules = DEFAULT_RULES

st.subheader("Active Rules")
with st.expander("Show rules (Sorted by Priority)", expanded=False):
    display_rules = sorted(rules, key=lambda r: r.get("priority", 0), reverse=True)
    st.code(json.dumps(display_rules, indent=2), language="json")

st.divider()

if run:
    action, fired = run_rules(facts, rules)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Final Decision")
        badge = action.get("decision", "REVIEW")
        reason = action.get("reason", "-")
        if badge == "AWARD_FULL":
            st.success(f"AWARD FULL SCHOLARSHIP — {reason}")
        elif badge == "AWARD_PARTIAL":
            st.success(f"AWARD PARTIAL SCHOLARSHIP — {reason}")
        elif badge == "REJECT":
            st.error(f"REJECT — {reason}")
        else: 
            st.warning(f"MANUAL REVIEW REQUIRED — {reason}")

    with col2:
        st.subheader("Matched Rules (Highest Priority Wins)")
        if not fired:
            st.info("No rules matched.")
        else:
            for i, r in enumerate(fired, start=1):
                is_best = (i == 1)
                st.markdown(
                    f"**{i}. {r.get('name','(unnamed)')}** | Priority: {r.get('priority',0)}",
                    unsafe_allow_html=False
                )
                action_badge = r.get('action',{}).get('decision', 'REVIEW')
                color_map = {
                    "AWARD_FULL": "green", 
                    "AWARD_PARTIAL": "lightgreen", 
                    "REJECT": "red", 
                    "REVIEW": "orange"
                }
                
                st.caption(f"Action: :{color_map.get(action_badge, 'gray')}[{action_badge}] | Reason: {r.get('action',{}).get('reason', '-')}")
                
                with st.expander("Conditions Met"):
                    for cond in r.get("conditions", []):
                        st.code(f"Fact '{cond[0]}' {cond[1]} {cond[2]} (Is True: {evaluate_condition(facts, cond)})", language="python")

else:
    st.info("Set applicant data in the sidebar and click **Evaluate**.")