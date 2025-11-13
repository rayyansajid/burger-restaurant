import json
import streamlit as st
from fpdf import FPDF
from pathlib import Path
from datetime import datetime

LOGO_PATH = Path("BurgerCorp.png")

@st.cache_resource
def load_logo():
    if LOGO_PATH.exists():
        return str(LOGO_PATH)
    return None

CACHED_LOGO_PATH = load_logo()

MENU_FILE = Path("menu.json")
DEALS_FILE = Path("deals.json")
RECEIPT_FILE = Path("receipt_counter.json")

def load_data(file, default):
    if file.exists():
        return json.loads(file.read_text())
    file.write_text(json.dumps(default))
    return default

def save_data(file, data):
    file.write_text(json.dumps(data, indent=2))

@st.cache_resource
def load_all_data():
    return (
        load_data(MENU_FILE, {}),
        load_data(DEALS_FILE, {}),
        load_data(RECEIPT_FILE, {"count": 0})
    )

menu, deals, receipt_data = load_all_data()

# menu = load_data(MENU_FILE, {})
# deals = load_data(DEALS_FILE, {})
# receipt_data = load_data(RECEIPT_FILE, {"count": 0})

st.set_page_config(page_title="Burger Corporation", layout="wide")
cols = st.columns(2)
with cols[0]:
    st.title("🍔 Burger Corporation")
with cols[1]:
    st.image(str(LOGO_PATH), width=180)
st.markdown(
    """
    <style>
        .main {background-color: #fffdf7;}
        div[data-testid="stHeader"] {background-color: #ffcf4b;}
        h1 {text-align:center; color:#b33e00;}
        .stButton>button {background-color:#ffcf4b; color:#000; border-radius:6px; font-weight:bold;}
        .stButton>button:hover {background-color:#ffb300; color:#fff;}
        .item-card {border:1px solid #eee; border-radius:8px; padding:1rem; background:#fff;}
    </style>
    """, unsafe_allow_html=True
)

# st.title("🍔 Burger Corporation")

tabs = st.tabs(["🧾 Receipt Generator", "🍟 Item Adder", "🥤 Deal Constructor"])

with tabs[0]:
    st.header("Receipt Generator")

    if not menu and not deals:
        st.info("No items or deals available. Please add them first.")
    else:
        item_cols = st.columns(2)
        selections = {}

        with item_cols[0]:
            st.subheader("Items")
            for item, price in menu.items():
                qty = st.number_input(f"{item} (pkr {price})", min_value=0, max_value=50, key=f"item_{item}")
                if qty > 0:
                    selections[item] = {"price": price, "qty": qty}

        with item_cols[1]:
            st.subheader("Deals")
            for deal, details in deals.items():
                qty = st.number_input(f"{deal} (pkr {details['price']})", min_value=0, max_value=50, key=f"deal_{deal}")
                if qty > 0:
                    selections[deal] = {"price": details["price"], "qty": qty}

        left, right = st.columns(2)
        with left:
            customer_name = st.text_input("Customer Name")
        with right:
            delivery_fee = st.number_input("Delivery Fee (pkr )", min_value=0.0, step=0.5)
        if st.button("Generate PDF Receipt", use_container_width=True):
            if not selections:
                st.warning("Please select at least one item or deal.")
            elif not customer_name:
                st.warning("Please enter a customer name.")
            else:
                receipt_data["count"] += 1
                save_data(RECEIPT_FILE, receipt_data)
                receipt_no = receipt_data["count"]
                date_str = datetime.now().strftime("%Y-%m-%d %H:%M")

                subtotal = sum(v["price"] * v["qty"] for v in selections.values())
                total = subtotal + delivery_fee

                pdf = FPDF()
                pdf.add_page()

                # Header background
                pdf.set_fill_color(255, 207, 75)
                pdf.rect(0, 0, 210, 35, "F")
                

                # Logo placement
                if CACHED_LOGO_PATH:
                    logo_width = 50  # width in mm
                    page_width = pdf.w  # total page width
                    x_position = (page_width - logo_width) / 2  # center it
                    pdf.image(str(CACHED_LOGO_PATH), x=x_position, y=0, w=logo_width)
                    pdf.ln(logo_width / 2 + 5)  # add a bit of spacing below the logo

                # Title beside logo
                pdf.set_text_color(0, 0, 0)
                # pdf.set_font("Courier", "B", 22)
                # pdf.cell(0, 10, "Burger Corporation", ln=True, align="C")
                pdf.set_font("Courier", "I", 11)
                pdf.cell(0, 8, "It's freaking Good...", ln=True, align="C")

                # if LOGO_PATH.exists():
                #     pdf.image(str(LOGO_PATH), x=150, y=28, w=50)

                # pdf.ln(15)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Courier", "", 12)
                pdf.cell(0, 8, f"Receipt No: {receipt_no}", ln=True)
                pdf.cell(0, 8, f"Customer: {customer_name}", ln=True)
                pdf.cell(0, 8, f"Date: {date_str}", ln=True)
                pdf.ln(5)

                pdf.set_draw_color(200, 200, 200)
                pdf.line(10, pdf.get_y(), 200, pdf.get_y())
                pdf.ln(8)

                pdf.set_font("Courier", "B", 13)
                pdf.cell(90, 10, "Item", border="B")
                pdf.cell(25, 10, "Qty", border="B", align="C")
                pdf.cell(35, 10, "Price", border="B", align="C")
                pdf.cell(35, 10, "Total", border="B", align="C", ln=True)
                pdf.set_font("Courier", "", 12)

                for k, v in selections.items():
                    pdf.cell(90, 8, k)
                    pdf.cell(25, 8, str(v["qty"]), align="C")
                    pdf.cell(35, 8, f"{int(v['price'])}", align="C")
                    pdf.cell(35, 8, f"{int(v['price'] * v['qty'])}", align="C", ln=True)

                pdf.ln(5)
                pdf.line(10, pdf.get_y(), 200, pdf.get_y())
                pdf.ln(5)

                pdf.cell(150, 8, "Subtotal:", align="R")
                pdf.cell(35, 8, f"{int(subtotal)}", align="R", ln=True)
                pdf.cell(150, 8, "Delivery Fee:", align="R")
                pdf.cell(35, 8, f"{int(delivery_fee)}", align="R", ln=True)
                pdf.set_font("Courier", "B", 12)
                pdf.cell(150, 10, "Grand Total:", align="R")
                pdf.cell(35, 10, f"{int(total)}", align="R", ln=True)

                pdf.ln(10)
                pdf.set_draw_color(230, 230, 230)
                pdf.line(10, pdf.get_y(), 200, pdf.get_y())
                pdf.ln(5)
                pdf.set_font("Courier", "I", 11)
                pdf.set_text_color(100, 100, 100)
                pdf.cell(0, 10, "Thank you for ordering with Burger Corporation!", ln=True, align="C")
                pdf.cell(0, 8, "Visit again for more delicious burgers!", ln=True, align="C")

                file_path = f"receipt_{receipt_no}_{customer_name.replace(' ', '_')}.pdf"
                pdf.output(file_path)

                with open(file_path, "rb") as f:
                    st.download_button(
                        f"Download Receipt #{receipt_no}",
                        data=f,
                        file_name=file_path,
                        mime="application/pdf",
                        use_container_width=True
                    )
with tabs[1]:
    st.header("Item Adder")

    col1, col2 = st.columns([2, 1])
    with col1:
        item_name = st.text_input("Item Name", key="new_item_name")
    with col2:
        item_price = st.number_input("Item Price ($)", min_value=0.0, step=0.5, key="new_item_price")

    if st.button("Add Item", use_container_width=True):
        if not item_name:
            st.warning("Enter an item name.")
        elif item_name in menu:
            st.warning("Item already exists.")
        else:
            menu[item_name] = item_price
            save_data(MENU_FILE, menu)
            st.success(f"Added '{item_name}' to menu.")
            st.rerun()

    if menu:
        st.subheader("Current Menu")

        # initialize edit state
        if "edit_item" not in st.session_state:
            st.session_state.edit_item = None

        cols = st.columns(3)
        for i, (item, price) in enumerate(menu.items()):
            with cols[i % 3]:
                st.markdown(
                    f"<div class='item-card'><h5>{item}</h5><b>${price:.2f}</b></div>",
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns([1, 1])
                if b1.button("✏️ Edit", key=f"edit_{item}"):
                    st.session_state.edit_item = item
                if b2.button("🗑️ Delete", key=f"delete_{item}"):
                    del menu[item]
                    save_data(MENU_FILE, menu)
                    st.success(f"Deleted '{item}' from menu.")
                    st.rerun()

        # edit form
        if st.session_state.edit_item:
            st.markdown("---")
            st.subheader(f"Editing '{st.session_state.edit_item}'")
            edit_name = st.text_input(
                "New Name", value=st.session_state.edit_item, key="edit_name_input"
            )
            edit_price = st.number_input(
                "New Price ($)",
                min_value=0.0,
                step=0.5,
                value=float(menu[st.session_state.edit_item]),
                key="edit_price_input",
            )
            colx1, colx2 = st.columns(2)
            if colx1.button("Save Changes", use_container_width=True):
                old_name = st.session_state.edit_item
                if not edit_name:
                    st.warning("Item name cannot be empty.")
                elif edit_name != old_name and edit_name in menu:
                    st.warning("An item with that name already exists.")
                else:
                    del menu[old_name]
                    menu[edit_name] = edit_price
                    save_data(MENU_FILE, menu)
                    st.session_state.edit_item = None
                    st.success(f"Updated item '{edit_name}'.")
                    st.rerun()

            if colx2.button("Cancel Edit", use_container_width=True):
                st.session_state.edit_item = None
                st.rerun()
with tabs[2]:
    st.header("Deal Constructor")
    if not menu:
        st.info("Add items before creating a deal.")
    else:
        col1, col2 = st.columns([2, 1])
        with col1:
            deal_name = st.text_input("Deal Name")
            deal_items = st.multiselect("Select Items", list(menu.keys()))
        with col2:
            deal_price = st.number_input("Deal Price ($)", min_value=0.0, step=0.5)

        if st.button("Create Deal", use_container_width=True):
            if not deal_name:
                st.warning("Enter a deal name.")
            elif not deal_items:
                st.warning("Select items for the deal.")
            elif deal_name in deals:
                st.warning("Deal already exists.")
            else:
                deals[deal_name] = {"items": deal_items, "price": deal_price}
                save_data(DEALS_FILE, deals)
                st.success(f"Deal '{deal_name}' created successfully.")
                st.rerun()
        if deals:
            st.subheader("Existing Deals")
            cols = st.columns(2)
            for i, (d, v) in enumerate(deals.items()):
                with cols[i % 2]:
                    items_str = ", ".join(v["items"])
                    st.markdown(f"<div class='item-card'><h5>{d}</h5><p>{items_str}</p><b>${v['price']:.2f}</b></div>", unsafe_allow_html=True)