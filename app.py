import streamlit as st

from database import check_database_connection

st.set_page_config(page_title="Koperasi Inventory Management", page_icon="📦", layout="wide")

st.title("Koperasi Inventory Management")
st.caption("Koperasi Lanud Abdulrachman Saleh · Inventory management")
st.info("Initial application scaffold. Inventory modules will be added after the live PostgreSQL schema has been inspected.")

st.subheader("System status")
try:
    db_info = check_database_connection()
    st.success("PostgreSQL connection successful.")
    st.write("Connected database:", db_info["database"])
    st.write("PostgreSQL server version:", db_info["version"])
except Exception as exc:
    st.error("Could not connect to PostgreSQL.")
    st.caption("Check that .env exists, DATABASE_URL is correct, and the database server is reachable.")
    with st.expander("Technical details"):
        st.code(str(exc))

st.divider()
st.subheader("Planned modules")
cols = st.columns(3)
for col, title, description in zip(cols, ["Dashboard", "Item Registry", "Point of Sale"], ["Inventory overview and key indicators.", "Search and inspect existing product records.", "Record sales with transactional stock updates."]):
    with col:
        st.markdown("**" + title + "**")
        st.write(description)
        st.caption("Implementation pending")
