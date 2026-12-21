    
import streamlit as st
from datetime import date, datetime, timedelta
from data import get_available_spaces, get_reservations, save_reservations

def free_spaces(start, end):

    booked = []

    for r in get_reservations().values():

        # Cancelled and completed reservations no longer block a space
        if r.get("Status", "").lower() in ["cancelled", "completed"]:
            continue

        reservation_start = r["Start Time"].replace(tzinfo=None)
        reservation_end = r["End Time"].replace(tzinfo=None)

        if start < reservation_end and end > reservation_start:
            booked.append(r["Space ID"])

    spaces = get_available_spaces()

    return [space for space in spaces if space not in booked]


def show_reservation_page():

    reservations = get_reservations()

    st.title("Reservation Portal")

    if "message" in st.session_state:
        st.success(st.session_state.pop("message"))

    day = st.date_input(
        "Date",
        min_value=date.today(),
        max_value=date.today() + timedelta(days=7)
    )

    arrival = st.time_input("Arrival time")

    duration = st.selectbox(
        "Reservation duration (hours)",
        [1, 2, 3, 4, 5, 6, 7, 8]
    )

    start = datetime.combine(day, arrival)
    end = start + timedelta(hours=duration)

    st.caption(f"Departure: {end.strftime('%d %b, %I:%M %p')}")

    @st.fragment(run_every="2s")
    def availability():

        available = free_spaces(start, end)

        if available:
            st.success(f"{len(available)} space(s) available")
            st.write("Available spaces:", ", ".join(available))
        else:
            st.warning("No spaces available during this time.")

    availability()

    available = free_spaces(start, end)

    if not available:
        return

    with st.form("booking_form"):

        name = st.text_input("Your name")
        vehicle = st.text_input("Vehicle number")

        space_id = st.selectbox("Parking space", available)

        submitted = st.form_submit_button(
            "Reserve",
            type="primary"
        )

    if submitted:

        name = name.strip()
        vehicle = vehicle.strip().upper()

        earliest = datetime.now() - timedelta(minutes=15)
        earliest = earliest.replace(second=0, microsecond=0)

        duplicate = False

        for r in reservations.values():

            if r.get("Status", "").lower() in ["cancelled", "completed"]:
                continue

            if r["Vehicle ID"] == vehicle:

                # Remove the timezone label, same as free_spaces()
                r_start = r["Start Time"].replace(tzinfo=None)
                r_end = r["End Time"].replace(tzinfo=None)

                if start < r_end and end > r_start:
                    duplicate = True
                    break

        if not name or not vehicle:
            st.error("Please enter all details.")

        elif start < earliest:
            st.error("Arrival time has already passed.")

        elif duplicate:
            st.error("This vehicle already has a reservation during this time.")

        elif space_id not in free_spaces(start, end):
            st.error("This space is no longer available.")

        else:

            res_id = f"RES-{len(reservations) + 1:03d}"

            reservations[res_id] = {
                "Vehicle ID": vehicle,
                "Space ID": space_id,
                "Reserved By": name,
                "Start Time": start,
                "End Time": end,
                "Duration": duration,
                "Status": "Confirmed"
            }
            save_reservations(reservations)

            st.session_state.message = (
                f"{space_id} reserved successfully. ID: {res_id}"
            )

            print(reservations)

            st.rerun()


show_reservation_page()
