import os
import json
import random

DATA_FILE = "store_data.json"
ADMIN_PASSWORD = "1389"


class Product:
    def __init__(self, name, price, stock):
        self.name = name
        self.price = price
        self.stock = stock

    def final_price(self):
        return self.price

    def show_info(self):
        print("Name:", self.name)
        print("Price:", self.final_price(), " toman")
        print("Stock:", self.stock)

    def to_dict(self):
        return {
            "type": "normal",
            "name": self.name,
            "price": self.price,
            "stock": self.stock
        }


class DiscountedProduct(Product):
    def __init__(self, name, price, stock, discount):
        super().__init__(name, price, stock)
        self.discount = discount

    def final_price(self):
        return self.price - (self.price * self.discount // 100)

    def show_info(self):
        super().show_info()
        print("Discount:", str(self.discount) + "%")

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "discount"
        data["discount"] = self.discount
        return data


class Store:
    def __init__(self):
        self.products = []
        self.balance = 500000
        self.load_data()

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def pause(self):
        input("\nPress Enter to continue...")

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            self.save_data()
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.balance = data.get("balance", 500000)

            for item in data.get("products", []):
                if item["type"] == "discount":
                    product = DiscountedProduct(
                        item["name"], item["price"],
                        item["stock"], item["discount"]
                    )
                else:
                    product = Product(
                        item["name"], item["price"], item["stock"]
                    )
                self.products.append(product)

        except (json.JSONDecodeError, KeyError, TypeError):
            print("Warning: Data file is damaged. Starting with empty inventory.")
            self.products = []

    def save_data(self):
        data = {
            "balance": self.balance,
            "products": []
        }

        for product in self.products:
            data["products"].append(product.to_dict())

        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    def get_number(self, message, minimum=0):
        while True:
            value = input(message)
            try:
                value = int(value)
                if value < minimum:
                    print("Please enter a number greater than or equal to", minimum)
                else:
                    return value
            except ValueError:
                print("Please enter a valid number.")

    def find_product(self, name):
        for product in self.products:
            if product.name.lower() == name.lower():
                return product
        return None

    def show_products(self):
        self.clear_screen()
        print("=" * 35)
        print("           PRODUCT LIST")
        print("=" * 35)

        if len(self.products) == 0:
            print("No products available.")
        else:
            for number, product in enumerate(self.products, 1):
                print("\nProduct", number)
                product.show_info()
                print("-" * 25)

    def add_product(self):
        self.clear_screen()
        print("          ADD PRODUCT")
        name = input("Product name: ").strip()

        if name == "":
            print("Product name cannot be empty.")
            return

        if self.find_product(name) is not None:
            print("This product already exists.")
            return

        price = self.get_number("Price: ", 1)
        stock = self.get_number("Stock: ", 0)

        choice = input("Add a discount? (y/n): ").lower()

        if choice == "y":
            discount = self.get_number("Discount percentage (1-90): ", 1)
            while discount > 90:
                print("Discount cannot be more than 90%.")
                discount = self.get_number("Discount percentage (1-90): ", 1)
            product = DiscountedProduct(name, price, stock, discount)
        else:
            product = Product(name, price, stock)

        self.products.append(product)
        self.save_data()
        print("Product added successfully.")

    def remove_product(self):
        self.clear_screen()
        print("         REMOVE PRODUCT")
        name = input("Product name: ").strip()
        product = self.find_product(name)

        if product is None:
            print("Product not found.")
        else:
            self.products.remove(product)
            self.save_data()
            print("Product removed successfully.")

    def update_stock(self):
        self.clear_screen()
        print("          UPDATE STOCK")
        name = input("Product name: ").strip()
        product = self.find_product(name)

        if product is None:
            print("Product not found.")
            return

        print("Current stock:", product.stock)
        product.stock = self.get_number("New stock: ", 0)
        self.save_data()
        print("Stock updated successfully.")

    def buy_product(self):
        self.clear_screen()
        print("           BUY PRODUCT")
        if len(self.products) == 0:
            print("No products available.")
            return

        for number, product in enumerate(self.products, 1):
            print(number, "-", product.name, "|", product.final_price(), "toman")

        number = self.get_number("\nChoose product number: ", 1)
        if number > len(self.products):
            print("Invalid product number.")
            return

        product = self.products[number - 1]
        amount = self.get_number("Quantity: ", 1)

        if amount > product.stock:
            print("Not enough stock.")
            return

        total = product.final_price() * amount
        print("Total price:", total, "toman")
        print("Your balance:", self.balance, "toman")

        if total > self.balance:
            print("Not enough balance.")
            return

        confirm = input("Confirm purchase? (y/n): ").lower()
        if confirm == "y":
            product.stock -= amount
            self.balance -= total
            self.save_data()
            print("Purchase completed successfully.")
            print("Remaining balance:", self.balance, "toman")
        else:
            print("Purchase cancelled.")

    def admin_menu(self):
        self.clear_screen()
        print("          ADMIN LOGIN")
        password = input("Password: ")

        if password != ADMIN_PASSWORD:
            print("Wrong password.")
            return

        while True:
            self.clear_screen()
            print("=" * 35)
            print("             ADMIN PANEL")
            print("=" * 35)
            print("1. Show products")
            print("2. Add product")
            print("3. Remove product")
            print("4. Update stock")
            print("5. Show store balance")
            print("0. Back to main menu")

            choice = input("\nChoose: ")

            if choice == "1":
                self.show_products()
                self.pause()
            elif choice == "2":
                self.add_product()
                self.pause()
            elif choice == "3":
                self.remove_product()
                self.pause()
            elif choice == "4":
                self.update_stock()
                self.pause()
            elif choice == "5":
                self.clear_screen()
                print("Store balance:", self.balance, "toman")
                self.pause()
            elif choice == "0":
                break
            else:
                print("Invalid choice.")
                self.pause()

    def guessing_game(self):
        self.clear_screen()
        print("          GUESSING GAME")
        print("Guess a number between 1 and 10.")
        secret = random.randint(1, 10)
        attempts = 3

        while attempts > 0:
            guess = self.get_number("Your guess: ", 1)
            if guess > 10:
                print("Choose a number from 1 to 10.")
                continue

            if guess == secret:
                reward = 5000
                self.balance += reward
                self.save_data()
                print("Correct! You won", reward, "toman.")
                return
            elif guess < secret:
                print("Try a higher number.")
            else:
                print("Try a lower number.")

            attempts -= 1
            print("Attempts left:", attempts)

        print("Game over. The number was", secret)

    def customer_menu(self):
        while True:
            self.clear_screen()
            print("=" * 35)
            print("            CUSTOMER MENU")
            print("=" * 35)
            print("1. Show products")
            print("2. Buy product")
            print("3. Play guessing game")
            print("0. Back to main menu")

            choice = input("\nChoose: ")

            if choice == "1":
                self.show_products()
                self.pause()
            elif choice == "2":
                self.buy_product()
                self.pause()
            elif choice == "3":
                self.guessing_game()
                self.pause()
            elif choice == "0":
                break
            else:
                print("Invalid choice.")
                self.pause()

    def run(self):
        while True:
            self.clear_screen()
            print("=" * 35)
            print("          STORE MANAGEMENT")
            print("=" * 35)
            print("1. Customer section")
            print("2. Admin section")
            print("0. Exit")

            choice = input("\nChoose: ")

            if choice == "1":
                self.customer_menu()
            elif choice == "2":
                self.admin_menu()
            elif choice == "0":
                self.save_data()
                print("Goodbye!")
                break
            else:
                print("Invalid choice.")
                self.pause()


store = Store()
store.run()
