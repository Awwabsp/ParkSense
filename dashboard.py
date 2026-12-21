
import streamlit as st
import pandas as pd

from data import (
    parking_spaces,
    activities,
    startArduino,
    get_reservations,
    validate_reservation,
    cancel_reservation,
    open_gate,
    local_time
)

import threading
from streamlit_autorefresh import st_autorefresh


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(layout="wide")


# ==========================================
# SESSION STATE
# ==========================================

if "selected_space" not in st.session_state:
    st.session_state.selected_space = None

# Which sidebar page is open: "Overview" or "Reservation"
if "page" not in st.session_state:
    st.session_state.page = "Overview"

# Reservation ID the admin last checked on the Reservation page
if "checked_id" not in st.session_state:
    st.session_state.checked_id = ""

# Auto refresh only the Overview page, so typing a reservation ID
# on the Reservation page is not interrupted
if st.session_state.page == "Overview":
    st_autorefresh(interval=2000, key="refresh")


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
        if st.button("Overview", icon=":material/home:", width="stretch"):
            st.session_state.page = "Overview"
            st.rerun()

        if st.button("Reservation", icon=":material/calendar_month:", width="stretch"):
            st.session_state.page = "Reservation"
            st.rerun()

        st.button("Analytics", icon=":material/bar_chart:", width="stretch")
        st.button("Settings", icon=":material/home:", width="stretch")

    st.space("stretch")

    with st.container(border=True, gap="large"):
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.badge("Version: 1.0", color="green", width="stretch")


# ==========================================
# ADMIN RESERVATION PAGE
# ==========================================

def format_time(value):

    if not value:
        return "N/A"

    return local_time(value).strftime("%d %b, %I:%M %p")


def show_admin_reservation_page():

    st.title("Reservations")

    # Message from the last button click (gate opened / cancelled)
    if "admin_message" in st.session_state:
        st.success(st.session_state.pop("admin_message"))

    # --------------------------------------
    # CHECK A RESERVATION AT THE GATE
    # --------------------------------------

    with st.container(border=True):

        st.subheader("Check Reservation at Gate")

        with st.form("check_reservation_form"):

            entered_id = st.text_input(
                "Reservation ID",
                placeholder="RES-001"
            )

            check = st.form_submit_button("Check", type="primary")

        if check:
            st.session_state.checked_id = entered_id.strip().upper()

        reservation_id = st.session_state.checked_id

        if reservation_id:

            valid, message, reservation = validate_reservation(reservation_id)

            if valid:
                st.success(message)
            else:
                st.error(message)

            if reservation is not None:

                space_id = reservation.get("Space ID")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Reservation ID", reservation_id)

                with col2:
                    st.metric("Reserved By", reservation.get("Reserved By") or "N/A")

                with col3:
                    st.metric("Vehicle ID", reservation.get("Vehicle ID") or "N/A")

                with col4:
                    st.metric("Space ID", space_id or "N/A")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Start Time", format_time(reservation.get("Start Time")))

                with col2:
                    st.metric("End Time", format_time(reservation.get("End Time")))

                with col3:
                    st.metric("Duration", f"{reservation.get('Duration', 'N/A')} h")

                with col4:
                    st.metric("Status", reservation.get("Status") or "N/A")

                # Warn if another car is physically in the reserved space
                space = parking_spaces.get(space_id)

                if valid and space and space["status"].strip().lower() == "occupied":
                    st.warning(
                        f"{space_id} is currently occupied by another vehicle."
                    )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Open Gate",
                        icon=":material/door_open:",
                        type="primary",
                        width="stretch",
                        disabled=not valid
                    ):
                        open_gate(reservation)
                        st.session_state.admin_message = (
                            f"Gate opening for {reservation.get('Vehicle ID')} "
                            f"(space {space_id})."
                        )
                        st.rerun()

                with col2:
                    can_cancel = reservation.get("Status", "").lower() == "confirmed"

                    if st.button(
                        "Cancel This Reservation",
                        icon=":material/cancel:",
                        width="stretch",
                        disabled=not can_cancel
                    ):
                        cancel_reservation(reservation_id)
                        st.session_state.admin_message = (
                            f"{reservation_id} has been cancelled."
                        )
                        st.rerun()

    # --------------------------------------
    # CANCEL ANY RESERVATION
    # --------------------------------------

    reservations = get_reservations()

    with st.container(border=True):

        st.subheader("Cancel a Reservation")

        confirmed_ids = sorted(
            res_id
            for res_id, reservation in reservations.items()
            if reservation.get("Status", "").lower() == "confirmed"
        )

        if confirmed_ids:

            cancel_id = st.selectbox("Confirmed reservations", confirmed_ids)

            if st.button("Cancel Reservation", icon=":material/cancel:"):
                cancel_reservation(cancel_id)
                st.session_state.admin_message = f"{cancel_id} has been cancelled."
                st.rerun()

        else:
            st.info("There are no confirmed reservations to cancel.")

    # --------------------------------------
    # ALL RESERVATIONS
    # --------------------------------------

    with st.container(border=True):

        st.subheader("All Reservations")

        rows = []

        for res_id, reservation in sorted(reservations.items()):

            rows.append({
                "Reservation ID": res_id,
                "Vehicle ID": reservation.get("Vehicle ID"),
                "Space ID": reservation.get("Space ID"),
                "Reserved By": reservation.get("Reserved By"),
                "Start Time": format_time(reservation.get("Start Time")),
                "End Time": format_time(reservation.get("End Time")),
                "Status": reservation.get("Status")
            })

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )


# Show the Reservation page instead of the Overview when selected
if st.session_state.page == "Reservation":
    show_admin_reservation_page()
    st.stop()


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
