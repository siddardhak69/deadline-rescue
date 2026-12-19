import streamlit as st
import pandas as pd
from main import load_private_receipts

st.set_page_config(page_title="Deadline Rescue", layout="wide")
st.title("🎓 Deadline Rescue")
st.caption("Assignment Backup & Recovery Dashboard")

receipts = load_private_receipts()

if receipts:
    df = pd.DataFrame(receipts)
    a, b, c = st.columns(3)
    a.metric("Total Submissions", len(df))
    b.metric("Verified Backups", sum(r.get("backup_status") == "VERIFIED" for r in receipts))
    c.metric("Late Submissions", sum(r.get("deadline_status") == "LATE" for r in receipts))
    st.subheader("Submission History")
    st.dataframe(df, use_container_width=True)
else:
    st.info("No submissions found")
