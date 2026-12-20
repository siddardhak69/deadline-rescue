from contextlib import closing
from pathlib import Path
import subprocess
import streamlit as st
from offline_history import ROOT, open_db, recover, snapshot, LIMIT

st.set_page_config(page_title="Deadline Rescue · Local", layout="wide")
st.title("Deadline Rescue")
st.caption("Personal version history  /  On this Mac  /  No cloud sync")
folder = ROOT / "submissions" / "AutoBackup"
folder.mkdir(parents=True, exist_ok=True)
if folder.resolve() != folder:
    st.error("Use a regular AutoBackup folder.")
    st.stop()

def reveal(path):
    subprocess.run(["/usr/bin/open", str(path)], check=True)

with st.sidebar:
    st.header("Local backup")
    st.write("While the launcher runs, files directly inside AutoBackup are checked every 30 seconds. Hidden files, links and files over 32 MiB are skipped.")
    if st.button("Open AutoBackup folder"):
        reveal(folder)
    if st.button("Open recovered copies"):
        (ROOT / "recovered").mkdir(exist_ok=True)
        reveal(ROOT / "recovered")
    st.caption("Local copies use disk space. Keep independent backups of important work. This tool does not submit coursework.")

with closing(open_db(Path.home() / ".deadline-rescue")) as db:
    item = st.file_uploader("Add a file to local backups")
    if item and st.button("Save local backup", type="primary"):
        name = Path(item.name).name
        if not name or name.startswith((".", "~")) or item.size > LIMIT:
            st.error("Choose a visible file up to 32 MiB.")
        else:
            target = folder / name
            try:
                with target.open("xb") as output:
                    output.write(item.getbuffer())
                snapshot(db, target)
                st.success("Added to AutoBackup.")
            except FileExistsError:
                st.warning("This file already exists. Edit the copy in AutoBackup or choose a different name.")
    st.button("Refresh history")
    rows = db.execute("SELECT id,name,saved,length(content),digest FROM versions ORDER BY id DESC").fetchall()
    names = sorted({row[1] for row in rows})
    a,b,c = st.columns(3)
    a.metric("Files",len(names))
    b.metric("Versions",len(rows))
    c.metric("Saved data",f"{sum(row[3] for row in rows)/1048576:.2f} MiB")
    if not names:
        st.info("Add your first file above or drop it into AutoBackup and refresh in 30 seconds.")
    else:
        name = st.selectbox("File", names)
        versions = [row for row in rows if row[1] == name]
        by_id = {row[0]: row for row in versions}
        selected = st.selectbox("Version",list(by_id),format_func=lambda i: f"#{i} · {by_id[i][2]} UTC · {by_id[i][3]:,} bytes")
        if st.button("Verify and recover a copy",type="primary"):
            try:
                out = recover(db,selected,ROOT / "recovered")
                st.success(f"Verified and saved to {out.relative_to(ROOT)}")
            except (ValueError,OSError) as error:
                st.error(str(error))
        st.dataframe([{"Version":r[0],"Saved (UTC)":r[2],"Bytes":r[3],"SHA-256":r[4]} for r in versions],hide_index=True)
