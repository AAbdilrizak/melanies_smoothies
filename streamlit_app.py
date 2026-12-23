# Import Python packages
import streamlit as st
from snowflake.snowpark import Session
import requests
import pandas as pd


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
# Get Fruit Names from Snowflake
# ------------------------------------

my_dataframe = session.sql("""
    SELECT FRUIT_NAME
    FROM SMOOTHIES.PUBLIC.FRUIT_OPTIONS
    ORDER BY FRUIT_NAME
""")


# Convert dataframe into Python list
fruit_list = [
    row["FRUIT_NAME"]
    for row in my_dataframe.collect()
]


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

        # Join selected fruits with commas
        ingredients_string = ", ".join(ingredients_list)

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
# SmoothieFroot API Integration
# ------------------------------------

st.subheader("SmoothieFroot API")

st.write("Fruit information retrieved from the SmoothieFroot API.")


try:

    # Call the SmoothieFroot API
    smoothiefroot_response = requests.get(
        "https://my.smoothiefroot.com/api/fruit/watermelon",
        timeout=15
    )

    # Check API response
    smoothiefroot_response.raise_for_status()

    # Convert API response to JSON
    smoothiefroot_data = smoothiefroot_response.json()

    # Display JSON response
    st.write("API JSON Response:")
    st.json(smoothiefroot_data)

    # Convert JSON into Pandas DataFrame
    sf_df = pd.json_normalize(smoothiefroot_data)

    # Display DataFrame
    st.write("Fruit Information DataFrame:")
    st.dataframe(
        sf_df,
        use_container_width=True
    )

except requests.exceptions.RequestException:

    st.error(
        "Unable to retrieve fruit information from the SmoothieFroot API."
    )

except (ValueError, TypeError):

    st.error(
        "The API returned data that could not be converted."
    )
