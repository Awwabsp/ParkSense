import streamlit as st
from datetime import date, datetime, timedelta

SPACES = ["P01", "P02", "P03", "P04"]


def get_reservations():
    if "reservations" not in st.session_state:
        st.session_state.reservations = []

    return st.session_state.reservations


def free_spaces(start, end):
    booked = []

    for r in get_reservations():
        if start < r["End Time"] and end > r["Start Time"]:
            booked.append(r["Space ID"])

    return [space for space in SPACES if space not in booked]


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

    available = free_spaces(start, end)

    if not available:
        st.warning("No spaces available during this time.")
        return

    st.caption(f"{len(available)} space(s) free")

    with st.form("booking_form"):
        name = st.text_input("Your name")
        vehicle = st.text_input("Vehicle number")
        space_id = st.selectbox("Parking space", available)

        submitted = st.form_submit_button("Reserve", type="primary")

    if submitted:
        name = name.strip()
        vehicle = vehicle.strip().upper()

        earliest = datetime.now() - timedelta(minutes=15)
        earliest = earliest.replace(second=0, microsecond=0)

        duplicate = False

        for r in reservations:
            if r["Vehicle ID"] == vehicle:
                if start < r["End Time"] and end > r["Start Time"]:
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

            reservations.append({
                "Reservation ID": res_id,
                "Vehicle ID": vehicle,
                "Space ID": space_id,
                "Reserved By": name,
                "Start Time": start,
                "End Time": end,
                "Duration": duration,
                "Status": "Confirmed"
            })

            st.session_state.message = (
                f"{space_id} reserved successfully. ID: {res_id}"
            )

            st.rerun()


if __name__ == "__main__":
    st.set_page_config(page_title="Park Sense Reservation")
    show_reservation_page()