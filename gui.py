import tkinter as tk
from tkinter import ttk, messagebox
import backend


class GroceryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Grocery Shop Billing System")
        self.root.geometry("700x500")

        self.inventory = backend.load_inventory()
        self.transactions = backend.load_transactions()

        title = tk.Label(root, text="Grocery Shop Billing System", font=("Arial", 18, "bold"), pady=10)
        title.pack()

        
        frame = tk.Frame(root)
        frame.pack(pady=20)

        tk.Button(frame, text="Add/Update Product", width=20, command=self.add_product).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(frame, text="View Inventory", width=20, command=self.view_inventory).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(frame, text="Billing", width=20, command=self.billing).grid(row=1, column=0, padx=10, pady=10)
        tk.Button(frame, text="Sales Report", width=20, command=self.sales_report).grid(row=1, column=1, padx=10, pady=10)
        tk.Button(frame, text="Exit", width=20, command=root.quit).grid(row=2, column=0, columnspan=2, pady=20)

    def add_product(self):
        win = tk.Toplevel(self.root)
        win.title("Add / Update Product")

        tk.Label(win, text="Product ID").grid(row=0, column=0, padx=5, pady=5)
        tk.Label(win, text="Name").grid(row=1, column=0, padx=5, pady=5)
        tk.Label(win, text="Price").grid(row=2, column=0, padx=5, pady=5)
        tk.Label(win, text="Stock").grid(row=3, column=0, padx=5, pady=5)

        pid = tk.Entry(win)
        name = tk.Entry(win)
        price = tk.Entry(win)
        stock = tk.Entry(win)

        pid.grid(row=0, column=1)
        name.grid(row=1, column=1)
        price.grid(row=2, column=1)
        stock.grid(row=3, column=1)

        def save():
            self.inventory[pid.get()] = {
                "name": name.get(),
                "price": float(price.get()),
                "stock": int(stock.get())
            }
            backend.save_inventory(self.inventory)
            messagebox.showinfo("Success", "Product added/updated!")
            win.destroy()

        tk.Button(win, text="Save", command=save).grid(row=4, column=0, columnspan=2, pady=10)

    def view_inventory(self):
        win = tk.Toplevel(self.root)
        win.title("Inventory")

        cols = ("ID", "Name", "Price", "Stock")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True)

        for pid, item in self.inventory.items():
            tree.insert("", "end", values=(pid, item["name"], item["price"], item["stock"]))

    def billing(self):
        win = tk.Toplevel(self.root)
        win.title("Billing")

        cart = []
        total = tk.DoubleVar(value=0.0)

        def add_to_cart():
            pid = pid_entry.get()
            qty = int(qty_entry.get())

            if pid not in self.inventory or self.inventory[pid]["stock"] < qty:
                messagebox.showerror("Error", "Invalid product or not enough stock")
                return

            subtotal = self.inventory[pid]["price"] * qty
            cart.append({"id": pid, "name": self.inventory[pid]["name"], "qty": qty,
                         "price": self.inventory[pid]["price"], "subtotal": subtotal})
            self.inventory[pid]["stock"] -= qty
            total.set(total.get() + subtotal)

            cart_list.insert("", "end", values=(self.inventory[pid]["name"], qty, subtotal))

        def finish_bill():
            discount = backend.apply_discount(total.get())
            final_total = total.get() - discount

            self.transactions.append({
                "date": backend.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "items": cart,
                "subtotal": total.get(),
                "discount": discount,
                "total": final_total
            })
            backend.save_transactions(self.transactions)
            backend.save_inventory(self.inventory)

            messagebox.showinfo("Bill", f"Subtotal: {total.get()}\nDiscount: {discount}\nFinal: {final_total}")
            win.destroy()

        tk.Label(win, text="Product ID").grid(row=0, column=0)
        pid_entry = tk.Entry(win)
        pid_entry.grid(row=0, column=1)

        tk.Label(win, text="Quantity").grid(row=1, column=0)
        qty_entry = tk.Entry(win)
        qty_entry.grid(row=1, column=1)

        tk.Button(win, text="Add to Cart", command=add_to_cart).grid(row=2, column=0, columnspan=2, pady=5)

        cols = ("Name", "Qty", "Subtotal")
        cart_list = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            cart_list.heading(col, text=col)
        cart_list.grid(row=3, column=0, columnspan=2)

        tk.Label(win, text="Total:").grid(row=4, column=0)
        tk.Label(win, textvariable=total).grid(row=4, column=1)

        tk.Button(win, text="Finish Bill", command=finish_bill).grid(row=5, column=0, columnspan=2, pady=10)

    def sales_report(self):
        win = tk.Toplevel(self.root)
        win.title("Sales Report")

        cols = ("Date", "Total")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True)

        total_sales = 0
        for tx in self.transactions:
            tree.insert("", "end", values=(tx["date"], tx["total"]))
            total_sales += tx["total"]

        tk.Label(win, text=f"Total Sales: {total_sales}", font=("Arial", 12, "bold")).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = GroceryApp(root)
    root.mainloop()
