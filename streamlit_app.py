# Import Python packages
import streamlit as st
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

# Display the app title
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")

# Add text input for customer's name
name_on_order = st.text_input("Name on Smoothie:")

# Connect to Snowflake
session = Session.builder.configs(
    st.secrets["connections"]["snowflake"]
).create()

# Get fruit names from Snowflake
my_dataframe = session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS").select(col("FRUIT_NAME"))

# Keep the dataframe hidden
# st.dataframe(data=my_dataframe, use_container_width=True)

# Convert dataframe into a Python list
fruit_list = [
    row["FRUIT_NAME"]
    for row in my_dataframe.collect()
]

# Create multiselect widget
# NEW: Limit customers to a maximum of 5 fruits
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5
)

# Convert selected fruits into a string
if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen

    # Build the SQL INSERT statement with TWO columns
    my_insert_stmt = """INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                        (INGREDIENTS, NAME_ON_ORDER)
                        VALUES ('""" + ingredients_string + """', '""" + name_on_order + """')"""

    # Display SQL for testing
    st.write(my_insert_stmt)

    # Submit button
    submit = st.button("Submit Order")

    # Insert order when button is clicked
    if submit:
        session.sql(my_insert_stmt).collect()

        st.success(
            f'Thank you, {name_on_order}! Your Smoothie is ordered!',
            icon="✅"
        )
