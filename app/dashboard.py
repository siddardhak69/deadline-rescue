import streamlit as st
from cloud_backup import connect, require_versions, upload as save_version
from pathlib import Path
from uuid import uuid4

st.set_page_config(
    page_title="Deadline Rescue",
    page_icon="☁️",
    layout="wide"
)

try:
    s3, bucket = connect()
except ValueError as error:
    st.warning(str(error))
    st.stop()
folder = Path(__file__).resolve().parent.parent / "recovered"
folder.mkdir(exist_ok=True)

st.title("☁️ Deadline Rescue")
st.caption("Cloud-Based Assignment Backup & Recovery")

def get_versions():
    versions = []
    pages = s3.get_paginator("list_object_versions")
    for page in pages.paginate(Bucket=bucket):
        versions.extend(page.get("Versions", []))
    return versions

try:
    versions = get_versions()
except Exception as error:
    st.error(str(error))
    st.stop()

keys = sorted(set(v["Key"] for v in versions))

a, b, c = st.columns(3)
a.metric("Cloud Files", len(keys))
b.metric("Saved Versions", len(versions))
c.metric("Recovered Files", len(list(folder.glob("*"))))

upload, recovery, history = st.tabs([
    "Upload Assignment",
    "Recover File",
    "Version History"
])

with upload:
    file = st.file_uploader("Choose an assignment")
    if file:
        st.info(f"File size: {file.size:,} bytes")
        if st.button("Backup to AWS", type="primary"):
            try:
                require_versions(s3, bucket)
                save_version(s3, bucket, f"submissions/{Path(file.name).name}", file.getvalue())
                st.session_state["message"] = "Backup successful"
                st.rerun()
            except Exception as error:
                st.error(str(error))

    if "message" in st.session_state:
        st.success(st.session_state.pop("message"))

with recovery:
    if keys:
        key = st.selectbox("Select file", keys)
        items = sorted(
            [v for v in versions if v["Key"] == key],
            key=lambda v: v["LastModified"],
            reverse=True
        )

        index = st.selectbox(
            "Select version",
            range(len(items)),
            format_func=lambda i: (
                f"Version {len(items)-i} | "
                f"{items[i]['LastModified'].strftime('%Y-%m-%d %H:%M:%S UTC')}"
                + (" | Latest" if items[i]["IsLatest"] else "")
            )
        )

        if st.button("Recover Selected Version", type="primary"):
            try:
                destination = folder / (
                    f"{uuid4().hex[:8]}_{Path(key).name}"
                )
                s3.download_file(
                    bucket,
                    key,
                    str(destination),
                    ExtraArgs={"VersionId": items[index]["VersionId"]}
                )
                st.success(f"Recovered into recovered/{destination.name}")
                st.download_button(
                    "Download File",
                    destination.read_bytes(),
                    file_name=Path(key).name
                )
            except Exception as error:
                st.error(str(error))
    else:
        st.info("No files available")

with history:
    st.dataframe(
        [
            {
                "File": v["Key"],
                "Size (bytes)": v["Size"],
                "Uploaded (UTC)": v["LastModified"].strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "Status": "Latest" if v["IsLatest"] else "Previous"
            }
            for v in versions
        ],
        use_container_width=True
    )

st.sidebar.title("Deadline Rescue")
st.sidebar.success("AWS S3 Connected")
st.sidebar.write(f"Region: {s3.meta.region_name}")
st.sidebar.write("Storage: Amazon S3")
if st.sidebar.button("Refresh Dashboard"):
    st.rerun()
