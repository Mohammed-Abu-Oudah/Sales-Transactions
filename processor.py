import json

from tabulate import tabulate

class Processor:
    def __init__(self):
        pass

    def validate_transactions(self, transactions):
        return bool(transactions.orders) and isinstance(transactions.orders, list)

    
    def clean_and_normalize_data(self, transactions):
        # Ok, now we read the raw sales data as a dictionary.
        if isinstance(transactions, dict):
            orders = transactions.get('orders', [])
        else:
            orders = transactions.orders
        # Here we will loops over every order and check the data of the each item and if it doesn't comply to constraints then the item is deleted.
        for order in orders:
            items = order.get('items',[])
            # we did this way of looping so that we create a shallow copy of the items list, as it's wrong to modify a list while iterating over it. 
            for item in items[:]:
                if item['price'] <= 0 or item['quantity'] <= 0 or not item['category']:
                #     transactions['orders'][orders.index(order)]['items'].remove(item)
                # else:
                #     continue
                    items.remove(item)
        # now we export the cleaned and normalized data to a new JSON file.
        with open("data/cleaned_sales.json", 'w') as f:
            json.dump(transactions, f)



    def summarize_sales_data(self, cleaned_sales_data):
        if isinstance(cleaned_sales_data, dict):
            orders = cleaned_sales_data.get('orders', [])
            # Now we are going to start the creation of a table layout that will hold the data
            headers = ["# of ordres", "# of customers", "Total revenue", "Average order value", "Available categories", "Payment methods"]
            num_of_orders = len(orders)
            num_of_unique_customers = self.__get_number_of_unique_customers(orders)
            total_revenue = self.__get_total_revenue(orders)

            average_order_value = total_revenue / len(orders)

            available_categories = self.__get_available_product_categories(orders)

            payment_methods = self.__get_payment_methods(orders)

            table_data = [[num_of_orders, num_of_unique_customers, total_revenue, average_order_value, available_categories, payment_methods]]

            table = tabulate(table_data, headers, tablefmt="grid")

            with open('data/sales_summary.txt', 'w') as f:
                f.write(table)

        else:
            raise TypeError("Only Json files are supported")
        
    
    
    @staticmethod
    def __get_number_of_unique_customers(orders):
        unique_customers = set()

        for order in orders:
            unique_customers.add(order['customer_id'])

        return len(unique_customers)
    
    @staticmethod
    def __get_total_revenue(orders):
        total_revenue = 0

        for order in orders:
            for item in order['items']:
                item_price = item['price'] * item['quantity']
                total_revenue += item_price
        
        return total_revenue
    
    @staticmethod
    def __get_available_product_categories(orders):
        available_categories = set()
        for order in orders:
            for item in order['items']:
                available_categories.add(item['category'])
        
        return available_categories
    
    @staticmethod
    def __get_payment_methods(orders):
        payment_methods = set()
        for order in orders:
            payment_methods.add(order['payment_method'])

        return payment_methods