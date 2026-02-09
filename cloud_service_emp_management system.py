import streamlit as st
import psycopg2
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------
# 1. DATABASE CONFIGURATION (AZURE POSTGRESQL)
# ---------------------------------------------------------

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "port": "5432"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def init_db():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255),
                department VARCHAR(255),
                salary INT
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        st.error(f"DB Error: {e}")

def run_query(query, params=None):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        rows = cursor.rowcount
        conn.close()
        return rows
    except Exception as e:
        st.error(f"Database Error: {e}")
        return 0

def fetch_data():
    try:
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM employees", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()

# ---------------------------------------------------------
# STREAMLIT UI (SAME AS YOURS)
# ---------------------------------------------------------

init_db()

st.title("Azure Cloud Employee Manager")
st.markdown("### CRUD App using Streamlit + Azure PostgreSQL")

# CREATE
st.header("Add New Employee")
col1, col2, col3 = st.columns(3)
with col1:
    new_name = st.text_input("Name")
with col2:
    new_dept = st.selectbox("Department", ["HR", "IT", "Sales", "Marketing", "Finance"])
with col3:
    new_salary = st.number_input("Salary", min_value=0, step=1000)

if st.button("Add Employee"):
    if new_name:
        sql = "INSERT INTO employees (name, department, salary) VALUES (%s, %s, %s)"
        run_query(sql, (new_name, new_dept, new_salary))
        st.success("Employee Added!")
        st.rerun()
    else:
        st.warning("Enter a name!")

st.divider()

# READ
st.header("Current Database Data")
df = fetch_data()
st.dataframe(df, use_container_width=True)

st.divider()

# UPDATE & DELETE
st.header("Manage Records")
tab1, tab2 = st.tabs(["Update", "Delete"])

# UPDATE TAB
with tab1:
    if not df.empty:
        ids = df['id'].tolist()
        selected_id = st.selectbox("Select ID", ids)
        row = df[df['id'] == selected_id].iloc[0]

        new_name = st.text_input("New Name", value=row['name'])
        new_dept = st.selectbox("New Dept", ["HR","IT","Sales","Marketing","Finance"], 
                                index=["HR","IT","Sales","Marketing","Finance"].index(row['department']))
        new_salary = st.number_input("New Salary", value=int(row['salary']), step=1000)

        if st.button("Update"):
            sql = "UPDATE employees SET name=%s, department=%s, salary=%s WHERE id=%s"
            run_query(sql, (new_name, new_dept, new_salary, selected_id))
            st.success("Updated!")
            st.rerun()
    else:
        st.info("No data")

# DELETE TAB
with tab2:
    if not df.empty:
        del_id = st.selectbox("Select ID to Delete", df['id'].tolist())
        if st.button("Delete", type="primary"):
            run_query("DELETE FROM employees WHERE id=%s", (del_id,))
            st.success("Deleted!")
            st.rerun()
    else:
        st.info("No data")
