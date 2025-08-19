import csv
import json
import os
from datetime import datetime

# -----------------------------
# File names
# -----------------------------
INVENTORY_FILE = "inventory.csv"
TRANSACTIONS_FILE = "transactions.json"


# -----------------------------
# Utility Functions
# -----------------------------
def load_inventory():
    inventory = {}
    if os.path.exists(INVENTORY_FILE):
        with open(INVENTORY_FILE, newline="") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                inventory[row["id"]] = {
                    "name": row["name"],
                    "price": float(row["price"]),
                    "stock": int(row["stock"])
                }
    return inventory


def save_inventory(inventory):
    with open(INVENTORY_FILE, "w", newline="") as csvfile:
        fieldnames = ["id", "name", "price", "stock"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for pid, item in inventory.items():
            writer.writerow({
                "id": pid,
                "name": item["name"],
                "price": item["price"],
                "stock": item["stock"]
            })


def load_transactions():
    if os.path.exists(TRANSACTIONS_FILE):
        with open(TRANSACTIONS_FILE, "r") as f:
            return json.load(f)
    return []


def save_transactions(transactions):
    with open(TRANSACTIONS_FILE, "w") as f:
        json.dump(transactions, f, indent=4)


# -----------------------------
# Discount Module
# -----------------------------
def apply_discount(total):
    if total > 500:
        return total * 0.10  # 10% discount
    elif total > 200:
        return total * 0.05  # 5% discount
    return 0


# -----------------------------
# Reports
# -----------------------------
def show_sales_report(transactions):
    total_sales = 0
    for tx in transactions:
        total_sales += tx["total"]
    return total_sales


# -----------------------------
# Console Menu (optional)
# -----------------------------
def main():
    inventory = load_inventory()
    transactions = load_transactions()

    while True:
        print("\n==== Grocery Shop Billing System ====")
        print("1. Add/Update Product")
        print("2. View Inventory")
        print("3. Billing")
        print("4. Sales Report")
        print("5. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            pid = input("Enter product ID: ")
            name = input("Enter product name: ")
            price = float(input("Enter product price: "))
            stock = int(input("Enter stock quantity: "))
            inventory[pid] = {"name": name, "price": price, "stock": stock}
            save_inventory(inventory)
            print("Product added/updated successfully!")

        elif choice == "2":
            print("\n--- Inventory ---")
            for pid, item in inventory.items():
                print(f"{pid}: {item['name']} | Price: {item['price']} | Stock: {item['stock']}")
            print("-----------------")

        elif choice == "3":
            cart = []
            total = 0
            while True:
                pid = input("Enter product ID (or 'done'): ")
                if pid.lower() == "done":
                    break
                if pid not in inventory or inventory[pid]["stock"] <= 0:
                    print("Invalid or out of stock!")
                    continue
                qty = int(input("Enter quantity: "))
                if qty > inventory[pid]["stock"]:
                    print("Not enough stock!")
                    continue
                subtotal = inventory[pid]["price"] * qty
                cart.append({"id": pid, "name": inventory[pid]["name"], "qty": qty,
                             "price": inventory[pid]["price"], "subtotal": subtotal})
                total += subtotal
                inventory[pid]["stock"] -= qty

            discount = apply_discount(total)
            final_total = total - discount

            print("\n--- Bill ---")
            for item in cart:
                print(f"{item['name']} x {item['qty']} = {item['subtotal']}")
            print(f"Subtotal: {total}")
            print(f"Discount: {discount}")
            print(f"Final Total: {final_total}")

            transactions.append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "items": cart,
                "subtotal": total,
                "discount": discount,
                "total": final_total
            })
            save_transactions(transactions)
            save_inventory(inventory)

        elif choice == "4":
            print("\n--- Sales Report ---")
            total_sales = show_sales_report(transactions)
            for tx in transactions:
                print(f"{tx['date']} | Total: {tx['total']}")
            print(f"Total Sales: {total_sales}")
            print("--------------------")

        elif choice == "5":
            break


if __name__ == "__main__":
    main()
