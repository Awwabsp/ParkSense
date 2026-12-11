
import streamlit as st
import pandas as pd
from data import parking_spaces
from data import startArduino
import threading
from streamlit_autorefresh import st_autorefresh

st_autorefresh(interval=1000, key="refresh")


st.set_page_config(layout="wide")

# SESSION STATE
if "selected_space" not in st.session_state:
    st.session_state.selected_space = None


@st.cache_resource
def runArduino():
    thread = threading.Thread(target=startArduino, daemon=True)
    thread.start()
    return thread
runArduino()


activities = {
    "Time": [
        "02:45 PM",
        "02:32 PM",
        "02:18 PM",
        "01:56 PM",
        "01:40 PM",
        "01:25 PM",
        "01:10 PM",
        "12:55 PM"
    ],
    "Activity": [
        "Vehicle Entered",
        "Space Reserved",
        "Vehicle Entered",
        "Parking Full",
        "Reservation Cancelled",
        "Vehicle Entered",
        "Space Reserved",
        "Vehicle Entered"
    ],
    "Vehicle ID": [
        "VH-104",
        "VH-108",
        "VH-103",
        "-",
        "VH-108",
        "VH-101",
        "VH-109",
        "VH-102"
    ],
    "Details": [
        "Assigned to P-04",
        "P-07 reserved",
        "Assigned to P-02",
        "No available spaces",
        "P-07 released",
        "Assigned to P-01",
        "P-09 reserved",
        "Assigned to P-05"
    ]
}
df = pd.DataFrame(activities)


reservations = {
    "Reservation ID": [
        "RES-001",
        "RES-002",
        "RES-003",
        "RES-004",
        "RES-005"
    ],
    "Vehicle ID": [
        "VH-104",
        "VH-108",
        "VH-102",
        "VH-105",
        "VH-109"
    ],
    "Space ID": [
        "P-04",
        "P-07",
        "P-02",
        "P-09",
        "P-05"
    ],
    "Reserved By": [
        "Ali Ahmed",
        "Usman Khan",
        "Hamza Ali",
        "Saad Malik",
        "Ahmed Raza"
    ],
    "Date": [
        "05 Dec 2026",
        "05 Dec 2026",
        "05 Dec 2026",
        "05 Dec 2026",
        "06 Dec 2026"
    ],
    "Status": [
        "Confirmed",
        "Confirmed",
        "Pending",
        "Cancelled",
        "Confirmed"
    ]
}

df = pd.DataFrame(reservations)



# SIDEBAR
with st.sidebar:

    with st.container(border=True):
        st.title("Park:blue[Sense]", text_alignment="center",icon=":material/directions_car:",)
        st.caption("Smart Parking System", text_alignment="center")

    with st.container(border=True, gap="medium"):
        st.button("Overview", icon=":material/home:", width="stretch")
        st.button("Reservation", icon=":material/calendar_month:", width="stretch")
        st.button("Analytics", icon=":material/bar_chart:", width="stretch")
        st.button("Settings", icon=":material/home:", width="stretch")

    st.space("stretch")

    with st.container(border=True, gap="large"):
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.badge("Version: 1.0", color="green", width="stretch")




# CALCULATE METRICS
total_spaces = len(parking_spaces)  

available_spaces = 0
occupied_spaces = 0
reserved_spaces = 0

for space in parking_spaces.values():

    if space["status"] == "available":
        available_spaces += 1

    if space["status"] == "reserved":
        reserved_spaces += 1

    if space["status"] == "occupied":
        occupied_spaces += 1

occupancy = occupied_spaces / total_spaces


# MAIN DASHBOARD
with st.container(width="stretch"):
    st.title("Dashboard")

    # METRICS
    with st.container(width="stretch"):
        st.header("Metrics")

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("Total Spaces", total_spaces, border=True)

        with col2:
            st.metric(":green[**Available Spaces**]", available_spaces, border=True)

        with col3:
            st.metric(":red[**Occupied Spaces**]", occupied_spaces, border=True)

        with col4:
            st.metric(":yellow[**Reserved Spaces**]", reserved_spaces, border=True)

        with col5:
            st.metric(":blue[**Occupancy Rate**]", occupancy, format="percent", border=True)


    # PARKING SPACE CARDS
    with st.container(width="stretch"):

        st.header("Parking Lot")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            with st.container(border=True):
                with st.container(horizontal_alignment="center"):
                    st.subheader("P01",text_alignment='center',icon=':material/directions_car:')
                    if parking_spaces["P01"]["status"] == "available":
                        st.badge("Available",color="green")
                    else:
                        st.badge("Occupied",color="red")

                st.button("View Details", width="stretch", key=1)

        with col2:
            with st.container(border=True):
                with st.container(horizontal_alignment="center"):
                    st.subheader("P02",text_alignment='center',icon=':material/directions_car:')
                    if parking_spaces["P02"]["status"] == "available":
                        st.badge("Available",color="green")
                    else:
                        st.badge("Occupied",color="red")

                st.button("View Details", width="stretch", key=2)

        with col3:
            with st.container(border=True):
                with st.container(horizontal_alignment="center"):
                    st.subheader("P03",text_alignment='center',icon=':material/directions_car:')
                    if parking_spaces["P03"]["status"] == "available":
                        st.badge("Available",color="green")
                    else:
                        st.badge("Occupied",color="red")

                st.button("View Details", width="stretch", key=3)

        with col4:
            with st.container(border=True):
                with st.container(horizontal_alignment="center"):
                    st.subheader("P04",text_alignment='center',icon=':material/directions_car:')
                    if parking_spaces["P04"]["status"] == "available":
                        st.badge("Available",color="green")
                    else:
                        st.badge("Occupied",color="red")

                st.button("View Details", width="stretch", key=4)


    # BUTTON SELECTION
    if st.session_state.get("1"):
        st.session_state.selected_space = 1

    if st.session_state.get("2"):
        st.session_state.selected_space = 2

    if st.session_state.get("3"):
        st.session_state.selected_space = 3

    if st.session_state.get("4"):
        st.session_state.selected_space = 4


    # PARKING SPACE DETAILS
    if st.session_state.selected_space is not None:
        current_space = f"P0{st.session_state.selected_space}"
        details = parking_spaces[current_space]
        with st.container(border=True):
            col1, col2 = st.columns([5, 1])
            with col1:
                st.subheader(f"Parking Space: {current_space}")
            with col2:
                if st.button("Close", width="stretch"):
                    st.session_state.selected_space = None
                    st.rerun()
            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Space ID", current_space)
            with col2:
                st.metric("Vehicle ID", details["vehicle"])
            with col3:
                st.metric("Status", details["status"])
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Entry / Reservation Time**")
                st.write(details["time"])
            with col2:
                st.write("**Parking Type**")
                st.write("Standard")

    with st.container(border=True):
        col1,col2 = st.columns(2)
        with col1:
            st.subheader("Recent Activites")
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        with col2:
            st.subheader("Reservations")
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

