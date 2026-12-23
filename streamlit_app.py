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

# Collect fruit data from Snowflake
fruit_rows = my_dataframe.collect()

# Fruit names displayed to customers
fruit_list = [
    row["FRUIT_NAME"]
    for row in fruit_rows
]

# Map displayed fruit names to API search terms
fruit_search_map = {
    row["FRUIT_NAME"]: row["SEARCH_ON"]
    for row in fruit_rows
}


# ------------------------------------
# Select Ingredients
# ------------------------------------

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5
)


# ------------------------------------
# Display Nutrition for Selected Fruits
# ------------------------------------

st.subheader("Fruit Nutrition Information")

if ingredients_list:

    for fruit_chosen in ingredients_list:

        st.write(f"Nutrition information for {fruit_chosen}")

        # Get API search term from Snowflake
        fruit_name = fruit_search_map.get(fruit_chosen)

        if not fruit_name:
            st.warning(
                f"No API search term is available for {fruit_chosen}."
            )
            continue

        try:
            # Encode search term for URL
            fruit_name = quote(fruit_name.strip(), safe="")

            # Call SmoothieFroot API
            smoothiefroot_response = requests.get(
                f"https://my.smoothiefroot.com/api/fruit/{fruit_name}",
                timeout=15
            )

            # Check API response
            smoothiefroot_response.raise_for_status()

            # Convert API response to JSON
            smoothiefroot_data = smoothiefroot_response.json()

            # Convert JSON into a Pandas DataFrame
            sf_df = pd.json_normalize(smoothiefroot_data)

            # Display nutrition information
            st.dataframe(sf_df, use_container_width=True)

        except requests.exceptions.RequestException:
            st.warning(
                f"Nutrition information is unavailable for {fruit_chosen}."
            )

        except (ValueError, TypeError):
            st.warning(
                f"Unable to process nutrition data for {fruit_chosen}."
            )

else:
    st.info("Select some fruits to view their nutritional information.")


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
        # Join selected fruits with commas
        ingredients_
