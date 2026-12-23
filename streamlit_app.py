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
# Display Nutrition for Selected Fruits
# ------------------------------------

st.subheader("Fruit Nutrition Information")

if ingredients_list:

    for fruit_chosen in ingredients_list:

        st.write(f"Nutrition information for {fruit_chosen}")

        try:
            # Convert selected fruit into API search term
            fruit_name = fruit_chosen
