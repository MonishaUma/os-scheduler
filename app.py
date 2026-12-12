import streamlit as st
import pandas as pd

st.set_page_config(page_title="OS Scheduler", layout="wide")
st.title("🖥️ OS CPU Scheduling Visualizer")
st.write("FCFS | SJF | Round Robin - hello!")

st.sidebar.header("Process Details")
num = st.sidebar.number_input("No. of Processes", 1, 10, 3)
algo = st.sidebar.selectbox("Select Algorithm", ["FCFS", "SJF", "Round Robin"])
quantum = 2
if algo == "Round Robin":
    quantum = st.sidebar.number_input("Time Quantum", 1, 10, 2)

processes = []
for i in range(num):
    st.sidebar.write(f"--- P{i+1} ---")
    at = st.sidebar.number_input(f"P{i+1} Arrival", 0, 100, 0, key=f"at{i}")
    bt = st.sidebar.number_input(f"P{i+1} Burst", 1, 100, 5, key=f"bt{i}")
    processes.append({"Process": f"P{i+1}", "Arrival": at, "Burst": bt})

def calculate_fcfs_sjf(procs, is_sjf):
    time = 0
    results = []
    gantt = []
    remaining = procs[:]
    while remaining:
        avail = [p for p in remaining if p["Arrival"] <= time]
        if not avail:
            time = min(p["Arrival"] for p in remaining)
            avail = [p for p in remaining if p["Arrival"] <= time]
        if is_sjf:
            avail = sorted(avail, key=lambda x: x["Burst"])
        else:
            avail = sorted(avail, key=lambda x: x["Arrival"])
        p = avail[0]
        remaining.remove(p)
        start = max(time, p["Arrival"])
        finish = start + p["Burst"]
        time = finish
        results.append({"Process": p["Process"], "Arrival": p["Arrival"], "Burst": p["Burst"], "Finish": finish, "Waiting": start - p["Arrival"], "Turnaround": finish - p["Arrival"]})
        gantt.append(f"{p['Process']} ({start}-{finish})")
    return results, gantt

def calculate_rr(procs, q):
    procs = sorted(procs, key=lambda x: x["Arrival"])
    time = 0
    remaining_bt = {p["Process"]: p["Burst"] for p in procs}
    finish_time = {}
    gantt = []
    queue = []
    idx = 0
    while len(finish_time) < len(procs):
        while idx < len(procs) and procs[idx]["Arrival"] <= time:
            queue.append(procs[idx]["Process"])
            idx += 1
        if not queue:
            time = procs[idx]["Arrival"]
            continue
        curr = queue.pop(0)
        exec_time = min(q, remaining_bt[curr])
        start = time
        time += exec_time
        remaining_bt[curr] -= exec_time
        gantt.append(f"{curr} ({start}-{time})")
        while idx < len(procs) and procs[idx]["Arrival"] <= time:
            queue.append(procs[idx]["Process"])
            idx += 1
        if remaining_bt[curr] > 0:
            queue.append(curr)
        else:
            finish_time[curr] = time
    results = []
    for p in procs:
        ft = finish_time[p["Process"]]
        results.append({"Process": p["Process"], "Arrival": p["Arrival"], "Burst": p["Burst"], "Finish": ft, "Waiting": ft - p["Arrival"] - p["Burst"], "Turnaround": ft - p["Arrival"]})
    return results, gantt

if st.button("🚀 Calculate", use_container_width=True):
    if algo in ["FCFS", "SJF"]:
        results, gantt = calculate_fcfs_sjf(processes, algo=="SJF")
    else:
        results, gantt = calculate_rr(processes, quantum)
    df = pd.DataFrame(results)
    st.subheader(f"Result - {algo}")
    st.table(df)
    st.success(f"Gantt Chart: {' → '.join(gantt)}")
    col1, col2 = st.columns(2)
    col1.metric("Avg Waiting Time", f"{df['Waiting'].mean():.2f}")
    col2.metric("Avg Turnaround Time", f"{df['Turnaround'].mean():.2f}")
    st.bar_chart(df.set_index("Process")["Waiting"])