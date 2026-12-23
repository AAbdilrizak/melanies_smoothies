# Import Python packages
import streamlit as st
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

# Display the app title
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")

# Customer name
name_on_order = st.text_input("Name on Smoothie:")

# Connect to Snowflake
session = Session.builder.configs(
    st.secrets["connections"]["snowflake"]
).create()

# Get fruit names from Snowflake
my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(col("FRUIT_NAME"))

# Convert dataframe into Python list
fruit_list = [
    row["FRUIT_NAME"]
    for row in my_dataframe.collect()
]

# Select up to 5 ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5
)

# Submit order
submit = st.button("Submit Order")

if submit:

    if not name_on_order.strip():
        st.warning("Please enter your name.")

    elif not ingredients_list:
        st.warning("Please select at least one fruit.")

    else:
        # Join selected fruits with commas
        ingredients_string = ", ".join(ingredients_list)

        # Insert order into Snowflake safely
        my_insert_stmt = """
            INSERT INTO SMOOTHIES.PUBLIC.ORDERS
            (INGREDIENTS, NAME_ON_ORDER)
            VALUES (?, ?)
        """

        session.sql(
            my_insert_stmt,
            params=[ingredients_string, name_on_order]
        ).collect()

        st.success(
            f"Thank you, {name_on_order}! Your Smoothie is ordered!",
            icon="✅"
        )
