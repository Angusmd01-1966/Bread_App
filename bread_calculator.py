import streamlit as st

# -----------------------------
# Recipe definitions (baker's percentages based on TOTAL FLOUR)
# -----------------------------
RECIPES = {
    "Porridge Bread": {
        "ingredients": {
            "Flour (white)": 85,
            "Flour (wholemeal)": 15,
            "Water (main)": 60,
            "Water (porridge)": 5,
            "Starter": 33.33,
            "Salt": 2.5,
            "Porridge oats": 55,
        },
        "starter": {
            "hydration": 100,
            "seed_percent": 20
        },
    },
    "White Sourdough": {
        "ingredients": {
            "Flour (white)": 100,
            "Water": 68,
            "Starter": 20,
            "Salt": 2.2,
        },
        "starter": {
            "hydration": 100,
            "seed_percent": 20,
        },
    },
}

# -----------------------------
# Helper functions
# -----------------------------

def calculate_ingredients(flour_weight, recipe):
    """Return ingredient weights based on total flour weight."""
    ingredients = {}
    for ingredient, percent in recipe.items():
        ingredients[ingredient] = flour_weight * (percent / 100)
    return ingredients


def calculate_starter_build(starter_weight, hydration, seed_percent):
    """Calculate how to build the starter."""
    flour_in_starter = starter_weight / (1 + hydration / 100)
    water_in_starter = starter_weight - flour_in_starter

    seed_flour = flour_in_starter * (seed_percent / 100)
    fresh_flour = flour_in_starter - seed_flour

    seed_starter = seed_flour * (1 + hydration / 100)

    return {
        "Seed starter": seed_starter,
        "Fresh flour": fresh_flour,
        "Fresh water": water_in_starter,
    }


# -----------------------------
# App UI
# -----------------------------

st.set_page_config(page_title="Bread Calculator", layout="centered")

st.title("🍞 Bread Recipe Calculator")
st.write("Scale bread recipes instantly using baker's percentages.")

# Tabs for main calculator vs recipe management
tab1, tab2 = st.tabs(["Calculator", "Manage Recipes"])

with tab1:
    # Inputs
    recipe_name = st.selectbox("Select recipe", list(RECIPES.keys()))

    col1, col2 = st.columns(2)
    with col1:
        loaves = st.number_input("Number of loaves", min_value=1, value=4, step=1)
    with col2:
        loaf_weight = st.number_input("Target loaf weight (g)", min_value=100, value=800, step=50)

    # Option to adjust percentages
    st.markdown("---")
    adjust_percentages = st.checkbox("Adjust ingredient percentages")
    
    recipe_data = RECIPES[recipe_name]
    recipe = recipe_data["ingredients"].copy()
    starter_cfg = recipe_data["starter"]
    
    if adjust_percentages:
        st.subheader("Adjust percentages")
        adjusted_recipe = {}
        for ingredient, default_percent in recipe.items():
            adjusted_recipe[ingredient] = st.number_input(
                f"{ingredient} (%)",
                min_value=0.0,
                value=float(default_percent),
                step=0.1,
                format="%.2f"
            )
        recipe = adjusted_recipe

    # Calculations
    dough_weight = loaves * loaf_weight

    # Total percentage including flour (flour = 100%)
    non_flour_percent = sum(percent for ingredient, percent in recipe.items() if "Flour" not in ingredient)
    total_percent = 100 + non_flour_percent

    # Exact flour weight based on recipe percentages
    flour_weight = dough_weight / (total_percent / 100)

    ingredients = calculate_ingredients(flour_weight, recipe)

    starter_build = None
    if "Starter" in ingredients:
        starter_build = calculate_starter_build(
            ingredients["Starter"],
            starter_cfg["hydration"],
            starter_cfg["seed_percent"],
        )

    # Output
    st.markdown("---")
    st.subheader("Results")
    st.write(f"**Total dough weight:** {dough_weight:.0f} g")
    st.write(f"**Total flour weight:** {flour_weight:.0f} g")

    st.markdown("---")

    st.subheader("Ingredients")
    for ingredient, weight in ingredients.items():
        st.write(f"**{ingredient}:** {weight:.0f} g")

    # Starter build display
    if starter_build:
        st.markdown("---")
        st.subheader("Starter build")
        st.write(f"Starter hydration: **{starter_cfg['hydration']}%**")
        st.write(f"**Flour:** {starter_build['Fresh flour']:.0f} g")
        st.write(f"**Water:** {starter_build['Fresh water']:.0f} g")
        st.write(f"**Starter:** {starter_build['Seed starter']:.0f} g")

with tab2:
    st.subheader("Add New Recipe")
    st.write("Add recipes by copying this template into your code:")
    
    st.code('''
"Recipe Name": {
    "ingredients": {
        "Flour (white)": 100,
        "Water": 70,
        "Starter": 20,
        "Salt": 2.0,
    },
    "starter": {
        "hydration": 100,
        "seed_percent": 20,
    },
},
''', language='python')
    
    st.markdown("---")
    st.subheader("Current Recipes")
    
    for recipe_name, recipe_data in RECIPES.items():
        with st.expander(f"📖 {recipe_name}"):
            st.write("**Ingredients (% of total flour):**")
            for ingredient, percent in recipe_data["ingredients"].items():
                st.write(f"- {ingredient}: {percent}%")
            st.write(f"\n**Starter hydration:** {recipe_data['starter']['hydration']}%")
            st.write(f"**Starter seed percent:** {recipe_data['starter']['seed_percent']}%")

st.markdown("---")
st.caption("Built from baker's percentages · Phone-friendly · Easy to extend")