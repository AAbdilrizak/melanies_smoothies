# Import Python packages
import streamlit as st
from snowflake.snowpark import Session
import requests
import pandas as pd
from urllib.parse import quote


# ------------------------------------
# Display App Title
# ------------------------------------

st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")


# ------------------------------------
# Customer Name
# ------------------------------------

name_on_order = st.text_input("Name on Smoothie:")


# ------------------------------------
# Connect to Snowflake
# ------------------------------------

session = Session.builder.configs(
    st.secrets["connections"]["snowflake"]
).create()


# ------------------------------------
# Get Fruit Names and Search Terms
# ------------------------------------

my_dataframe = session.sql("""
    SELECT FRUIT_NAME, SEARCH_ON
    FROM SMOOTHIES.PUBLIC.FRUIT_OPTIONS
    ORDER BY FRUIT_NAME
""")

# Convert Snowpark DataFrame into Pandas DataFrame
pd_df = my_dataframe.to_pandas()

# Create fruit list for multiselect
fruit_list = pd_df["FRUIT_NAME"].tolist()


# ------------------------------------
# Select Ingredients
# ------------------------------------

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5
)


# ------------------------------------
# Submit Smoothie Order
# ------------------------------------

submit = st.button("Submit Order")

if submit:

    if not name_on_order.strip():
        st.warning("Please enter your name.")

    elif not ingredients_list:
        st.warning("Please select at least one fruit.")

    else:
        # Build ingredient string using original workshop format
        ingredients_string = ""

        for fruit_chosen in ingredients_list:
            ingredients_string += fruit_chosen

        # SQL INSERT statement
        my_insert_stmt = """
            INSERT INTO SMOOTHIES.PUBLIC.ORDERS
            (INGREDIENTS, NAME_ON_ORDER)
            VALUES (?, ?)
        """

        # Save order into Snowflake
        session.sql(
            my_insert_stmt,
            params=[ingredients_string, name_on_order.strip()]
        ).collect()

        # Display confirmation
        st.success(
            f"Thank you, {name_on_order.strip()}! Your Smoothie is ordered!",
            icon="✅"
        )


# ------------------------------------
# Display Nutrition for Selected Fruits
# ------------------------------------

st.subheader("Fruit Nutrition Information")

if ingredients_list:

    for fruit_chosen in ingredients_list:

        st.write(f"Nutrition information for {fruit_chosen}")

        # Find SEARCH_ON value using Pandas
        matching_rows = pd_df.loc[
            pd_df["FRUIT_NAME"] == fruit_chosen,
            "SEARCH_ON"
        ]

        if matching_rows.empty:
            st.warning(f"No search value found for {fruit_chosen}.")
            continue

        search_on = matching_rows.iloc[0]

        if pd.isna(search_on) or not str(search_on).strip():
            st.warning(
                f"No API search term is available for {fruit_chosen}."
            )
            continue

        # Display search value
        st.write(
            f"The search value for {fruit_chosen} is {search_on}."
        )

        try:
            # Encode API search term
            fruit_name = quote(str(search_on).strip(), safe="")

            # Call
