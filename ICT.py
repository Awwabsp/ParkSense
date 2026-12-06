from datetime import datetime
import streamlit as st
st.set_page_config(page_title="Parking Management System" , layout="wide")
st.markdown("""
<style>
.stApp {
    background-color: #111827;
}
</style>
""", unsafe_allow_html=True)

#SIDEBAR..... 
st.sidebar.title("Parking Management System")
st.sidebar.caption("Smart Parking Solutions")
st.sidebar.divider()
st.sidebar.button("Overview", type="primary")
st.sidebar.button("System Settings")
st.sidebar.divider()

#Dashboard heading
st.title("Parking Management Dashboard")
st.caption("Real time overview of the parking lot")

#Displaying date and time

@st.fragment(run_every=1)
def display_clock():
    now = datetime.now()
    st.subheader(now.strftime("%A, %d %B %Y | %I:%M:%S %p"))

display_clock()

#Reserved and Occupied spots
total = 20
occupied_spots = [2, 5, 8, 11, 12, 14, 15, 20]
reserved_spots = [3, 13]

occupied = len(occupied_spots)
reserved = len(reserved_spots)
available = total - occupied - reserved

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Spaces", total, border=True)
c2.metric("Occupied", occupied, border=True)
c3.metric("Available", available, border=True)
c4.metric("Reserved", reserved, border=True)
c5.metric("Occupancy Rate", f"{occupied / total:.0%}", border=True)

st.progress(occupied / total)


st.subheader("Parking Lot")

st.markdown(":green[● Available]   :red[● Occupied]   :orange[● Reserved]")


#First row

p1, p2, p3, p4 = st.columns(4)

with p1.container(border=True):
    st.markdown("**:material/directions_car: P01**", text_alignment="center")
    if 1 in occupied_spots:
        st.error("Occupied")
    elif 1 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p2.container(border=True):
    st.markdown("**:material/directions_car: P02**", text_alignment="center")
    if 2 in occupied_spots:
        st.error("Occupied")
    elif 2 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p3.container(border=True):
    st.markdown("**:material/directions_car: P03**", text_alignment="center")
    if 3 in occupied_spots:
        st.error("Occupied")
    elif 3 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p4.container(border=True):
    st.markdown("**:material/directions_car: P04**", text_alignment="center")
    if 4 in occupied_spots:
        st.error("Occupied")
    elif 4 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")


#SECOND ROW

p5, p6, p7, p8 = st.columns(4)

with p5.container(border=True):
    st.markdown("**:material/directions_car: P05**", text_alignment="center")
    if 5 in occupied_spots:
        st.error("Occupied")
    elif 5 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p6.container(border=True):
    st.markdown("**:material/directions_car: P06**", text_alignment="center")
    if 6 in occupied_spots:
        st.error("Occupied")
    elif 6 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p7.container(border=True):
    st.markdown("**:material/directions_car: P07**", text_alignment="center")
    if 7 in occupied_spots:
        st.error("Occupied")
    elif 7 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p8.container(border=True):
    st.markdown("**:material/directions_car: P08**", text_alignment="center")
    if 8 in occupied_spots:
        st.error("Occupied")
    elif 8 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")


#THIRD ROW

p9, p10, p11, p12 = st.columns(4)

with p9.container(border=True):
    st.markdown("**:material/directions_car: P09**", text_alignment="center")
    if 9 in occupied_spots:
        st.error("Occupied")
    elif 9 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p10.container(border=True):
    st.markdown("**:material/directions_car: P10**", text_alignment="center")
    if 10 in occupied_spots:
        st.error("Occupied")
    elif 10 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p11.container(border=True):
    st.markdown("**:material/directions_car: P11**", text_alignment="center")
    if 11 in occupied_spots:
        st.error("Occupied")
    elif 11 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p12.container(border=True):
    st.markdown("**:material/directions_car: P12**", text_alignment="center")
    if 12 in occupied_spots:
        st.error("Occupied")
    elif 12 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")


#FOURTH ROW

p13, p14, p15, p16 = st.columns(4)

with p13.container(border=True):
    st.markdown("**:material/directions_car: P13**", text_alignment="center")
    if 13 in occupied_spots:
        st.error("Occupied")
    elif 13 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p14.container(border=True):
    st.markdown("**:material/directions_car: P14**", text_alignment="center")
    if 14 in occupied_spots:
        st.error("Occupied")
    elif 14 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p15.container(border=True):
    st.markdown("**:material/directions_car: P15**", text_alignment="center")
    if 15 in occupied_spots:
        st.error("Occupied")
    elif 15 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p16.container(border=True):
    st.markdown("**:material/directions_car: P16**", text_alignment="center")
    if 16 in occupied_spots:
        st.error("Occupied")
    elif 16 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")


#FIFTH ROW

p17, p18, p19, p20 = st.columns(4)

with p17.container(border=True):
    st.markdown("**:material/directions_car: P17**", text_alignment="center")
    if 17 in occupied_spots:
        st.error("Occupied")
    elif 17 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p18.container(border=True):
    st.markdown("**:material/directions_car: P18**", text_alignment="center")
    if 18 in occupied_spots:
        st.error("Occupied")
    elif 18 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p19.container(border=True):
    st.markdown("**:material/directions_car: P19**", text_alignment="center")
    if 19 in occupied_spots:
        st.error("Occupied")
    elif 19 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")

with p20.container(border=True):
    st.markdown("**:material/directions_car: P20**", text_alignment="center")
    if 20 in occupied_spots:
        st.error("Occupied")
    elif 20 in reserved_spots:
        st.warning("Reserved")
    else:
        st.success("Available")


#Recent activity
st.subheader("Recent Activity")
activity = [
    {"Vehicle ID": "SDR-467", "Spot": "P02", "Action": "Entry", "Time": "10:32 AM"},
    {"Vehicle ID": "AER-676", "Spot": "P05", "Action": "Entry", "Time": "10:15 AM"},
    {"Vehicle ID": "MIO-767", "Spot": "P01", "Action": "Exit", "Time": "10:05 AM"},
]
st.table(activity)

#Reservations
reservations = {
    "ID": ["R-01", "R-02"],
    "Vehicle ID": ["ALA-231", "BEY-801"],
    "Owner Name": ["Awab", "Abdur rehman"],
    "Spot": [f"P{spot:02d}" for spot in reserved_spots]
}

st.subheader("Reservations")
st.table(reservations)

st.divider()

last_updated = datetime.now().strftime("%b %d, %Y - %I:%M %p")

st.caption(f"Last updated: {last_updated}")
