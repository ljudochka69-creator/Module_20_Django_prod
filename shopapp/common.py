from csv import DictReader
from io import TextIOWrapper

from shopapp.models import Product, Order


def save_csv_products(file, encoding):
    csv_file = TextIOWrapper(
        file,
        encoding=encoding,
    )
    reader = DictReader(csv_file)
        
    products = [
        Product(**row)
        for row in reader
    ]
    Product.objects.bulk_create(products)
    return products

def save_csv_orders(file, encoding):
    csv_file = TextIOWrapper(file, encoding=encoding)
    reader = DictReader(csv_file)

    orders = []
    for row in reader:
        fields = {
            key.strip(): value.strip().strip('"')
            for key, value in row.items()
        }

        product_ids = [
            int(pk) for pk in fields.pop("products", "").split(";") if pk
        ]

        order = Order.objects.create(**fields)
        order.products.set(Product.objects.filter(pk__in=product_ids))
        orders.append(order)

    return orders

      