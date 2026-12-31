import streamlit as st

from src.open_data.world_bank import (
    ATTRIBUTION,
    KENYA_INDICATORS,
    fetch_kenya_indicator,
)

st.title("Kenya Open Data (World Bank)")
st.caption(ATTRIBUTION)

code = st.selectbox(
    "Indicator",
    options=list(KENYA_INDICATORS.keys()),
    format_func=lambda k: f"{KENYA_INDICATORS[k]} ({k})",
)
years = st.slider("Year range", min_value=1990, max_value=2025, value=(2010, 2025))

if st.button("Fetch Kenya Indicator", type="primary"):
    with st.spinner("Querying World Bank API..."):
        df = fetch_kenya_indicator(code, start_year=years[0], end_year=years[1])
    if df.empty:
        st.warning("No observations returned for the selected range.")
    else:
        st.line_chart(df.set_index("year")["value"])
        st.dataframe(df, use_container_width=True)