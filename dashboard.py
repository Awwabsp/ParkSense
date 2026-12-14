
import streamlit as st
import pandas as pd

from data import (
    parking_spaces,
    activities,
    startArduino,
    get_reservations
)

import threading
from streamlit_autorefresh import st_autorefresh


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(layout="wide")
st_autorefresh(interval=2000, key="refresh")


# ==========================================
# SESSION STATE
# ==========================================

if "selected_space" not in st.session_state:
    st.session_state.selected_space = None


# ==========================================
# ARDUINO THREAD
# ==========================================

@st.cache_resource
def runArduino():
    thread = threading.Thread(target=startArduino, daemon=True)
    thread.start()
    return thread


runArduino()


# ==========================================
# GET DATA
# ==========================================

reservations = get_reservations()

df_activities = pd.DataFrame.from_dict(
    activities,
    orient="index"
)

# Only confirmed reservations
confirmed_reservations = {
    res_id: reservation
    for res_id, reservation in reservations.items()
    if reservation.get("Status", "").lower() == "confirmed"
}

# Get unique reserved parking spaces
reserved_spaces = set(
    reservation["Space ID"]
    for reservation in confirmed_reservations.values()
)

# Reservations dataframe
reservation_rows = []

for res_id, reservation in reservations.items():

    reservation_rows.append({
        "Reservation ID": res_id,
        "Vehicle ID": reservation.get("Vehicle ID"),
        "Space ID": reservation.get("Space ID"),
        "Reserved By": reservation.get("Reserved By"),
        "Start Time": reservation.get("Start Time"),
        "End Time": reservation.get("End Time"),
        "Status": reservation.get("Status")
    })

df_reservations = pd.DataFrame(reservation_rows)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    with st.container(border=True):
        st.title(
            "Park:blue[Sense]",
            text_alignment="center",
            icon=":material/directions_car:"
        )

        st.caption(
            "Smart Parking System",
            text_alignment="center"
        )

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


# ==========================================
# CALCULATE METRICS
# ==========================================

total_spaces = len(parking_spaces)

available_spaces = 0
occupied_spaces = 0
reserved_count = len(reserved_spaces)

for space_id, space in parking_spaces.items():

    status = space["status"].strip().lower()

    if status == "occupied":
        occupied_spaces += 1

    elif status == "available" and space_id not in reserved_spaces:
        available_spaces += 1

occupancy = (
    occupied_spaces / total_spaces
    if total_spaces > 0
    else 0
)


# ==========================================
# MAIN DASHBOARD
# ==========================================

with st.container(width="stretch"):

    st.title("Dashboard")

    # ======================================
    # METRICS
    # ======================================

    with st.container(width="stretch"):

        st.header("Metrics")

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric(
                "Total Spaces",
                total_spaces,
                border=True
            )

        with col2:
            st.metric(
                ":green[**Available Spaces**]",
                available_spaces,
                border=True
            )

        with col3:
            st.metric(
                ":red[**Occupied Spaces**]",
                occupied_spaces,
                border=True
            )

        with col4:
            st.metric(
                ":yellow[**Reserved Spaces**]",
                reserved_count,
                border=True
            )

        with col5:
            st.metric(
                ":blue[**Occupancy Rate**]",
                occupancy,
                format="percent",
                border=True
            )

        # SHOW WHICH SPACES ARE RESERVED

        st.caption(
            "Reserved parking spaces: "
            + (
                ", ".join(sorted(reserved_spaces))
                if reserved_spaces
                else "None"
            )
        )


    # ======================================
    # PARKING SPACE CARDS
    # ======================================

    with st.container(width="stretch"):

        st.header("Parking Lot")

        columns = st.columns(4)

        for i, (space_id, space) in enumerate(
            sorted(parking_spaces.items())
        ):

            with columns[i % 4]:

                with st.container(border=True):

                    with st.container(
                        horizontal_alignment="center"
                    ):

                        st.subheader(
                            space_id,
                            text_alignment="center",
                            icon=":material/directions_car:"
                        )

                        status = space["status"].strip().lower()

                        if status == "occupied":
                            st.badge("Occupied", color="red")

                        elif space_id in reserved_spaces or status == "reserved":
                            st.badge("Reserved", color="orange")

                        else:
                            st.badge("Available", color="green")

                    if st.button(
                        "View Details",
                        width="stretch",
                        key=f"view_{space_id}"
                    ):
                        st.session_state.selected_space = space_id


    # ======================================
    # PARKING SPACE DETAILS
    # ======================================

    if st.session_state.selected_space is not None:

        current_space = st.session_state.selected_space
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
                st.metric("Vehicle ID", details["vehicle"] or "N/A")

            with col3:
                st.metric("Status", details["status"].title())

            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Entry / Reservation Time**")
                st.write(details["time"])

            with col2:
                st.write("**Parking Type**")
                st.write("Standard")


    # ======================================
    # RECENT ACTIVITIES AND RESERVATIONS
    # ======================================

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Recent Activities")

            st.dataframe(
                df_activities,
                use_container_width=True,
                hide_index=True
            )

        with col2:

            st.subheader("Reservations")

            st.dataframe(
                df_reservations,
                use_container_width=True,
                hide_index=True
            )
