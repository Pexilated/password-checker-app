# password_checker_app.py
# Streamlit Password Strength & (simulated) Breach Checker
# WARNING: don't enter real/important passwords into a public demo.

import re
import io
import pandas as pd
import streamlit as st

# ---------- Simulated breach DB (for demo only) ----------
breached_passwords = {"12345678": 1000000, "qwerty2025": 50}

# ---------- Utility functions ----------
def check_strength(password):
    score = 0
    suggestions = []
    if len(password) >= 8:
        score += 1
    else:
        suggestions.append("Increase length to 8+ characters")
    if re.search(r"[A-Z]", password):
        score += 1
    else:
        suggestions.append("Add uppercase letters")
    if re.search(r"[a-z]", password):
        score += 1
    else:
        suggestions.append("Add lowercase letters")
    if re.search(r"[0-9]", password):
        score += 1
    else:
        suggestions.append("Add numbers")
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 1
    else:
        suggestions.append("Add special characters (!@#$...)")

    if score >= 4:
        category = "Strong"
    elif score >= 2:
        category = "Medium"
    else:
        category = "Weak"

    return score, suggestions, category

def check_breach(password):
    if password in breached_passwords:
        return True, breached_passwords[password]
    return False, 0

# ---------- Streamlit UI ----------
st.set_page_config(page_title="Password Checker", layout="centered")
st.title("🔐 Password Strength & Breach Checker (Demo)")

st.markdown(
    "**Note:** This demo uses a simulated breach database. Do NOT paste real, sensitive passwords into public demos."
)

# Input area: allow multiple passwords separated by commas or newline
input_mode = st.radio("Input mode", ["Single password", "Multiple passwords / CSV"], index=1)

passwords = []
if input_mode == "Single password":
    pw = st.text_input("Enter password:", type="password")
    if pw:
        passwords = [pw.strip()]
else:
    raw = st.text_area("Enter passwords (one per line or comma-separated):")
    if raw:
        # split by newlines or commas
        items = [s.strip() for s in re.split(r"[,\n]+", raw) if s.strip()]
        passwords = items

if passwords:
    results = []
    for pw in passwords:
        score, suggestions, category = check_strength(pw)
        breached, count = check_breach(pw)
        results.append({
            "Password (demo only)": pw,
            "Strength Score": score,
            "Strength Category": category,
            "Suggestions": ", ".join(suggestions) if suggestions else "Strong password!",
            "Breached": "Yes" if breached else "No",
            "Breach Count": count
        })

    df = pd.DataFrame(results)

    # Color-coded display
    def color_row(r):
        if r["Strength Category"] == "Strong":
            color = "#d4f4dd"  # pale green
        elif r["Strength Category"] == "Medium":
            color = "#fff5cc"  # pale yellow
        else:
            color = "#ffd6d6"  # pale red
        breach_color = "#ffd6d6" if r["Breached"] == "Yes" else "white"
        return [
            f"background-color: {color}",
            "",
            "",
            "",
            f"background-color: {breach_color}",
            ""
        ]

    st.subheader("Results")
    styled = df.style.apply(lambda row: color_row(row), axis=1)
    st.dataframe(df, height=300)

    # Summary stats
    counts = df["Strength Category"].value_counts().to_dict()
    breached_count = df[df["Breached"] == "Yes"].shape[0]
    st.markdown("**Summary:**")
    st.write(f"Strong: {counts.get('Strong',0)}  |  Medium: {counts.get('Medium',0)}  |  Weak: {counts.get('Weak',0)}  |  Breached: {breached_count}")

    # CSV download
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    st.download_button("⬇️ Download CSV report", csv_buffer.getvalue(), file_name="password_analysis_report.csv", mime="text/csv")
