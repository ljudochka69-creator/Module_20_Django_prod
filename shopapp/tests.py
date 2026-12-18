from string import ascii_letters
from random import choices

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

from shopapp.models import Product, Order, User
from shopapp.utils import add_two_numbers

User = get_user_model()

class AddTwoNumbers(TestCase):
    def test_add_two_numbers(self):
        result = add_two_numbers(2, 3)
        self.assertEqual(result, 5)


#class ProductCreateViewTestCase(TestCase):
    #def setUp(self) -> None:
       #self.product_name = "".join(choices(ascii_letters, k=10))
        #Product.objects.filter(name=self.product_name).delete()
        
    #def test_create_product(self):
        #response = self.client.post(
           # reverse("shopapp:product_create"),
            #{
                #"name": self.product_name, 
                #"price": "998.97", 
                #"description": "A good table", 
                #"discount": "10",
            #}
        #)
        #self.assertRedirects(response, reverse("shopapp:products_list"))
        #self.assertTrue(
            #Product.objects.filter(name=self.product_name).exists()
        #)


class ProductCreateViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username="test_product_user", password="qwerty123")
        cls.user.user_permissions.add(Permission.objects.get(codename="add_product"))
        cls.product_name = "Test product" 

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.user)

    def test_create_product(self):
        response = self.client.post(
            reverse("shopapp:product_create"),
            {
                "name": self.product_name, 
                "price": "998.97", 
                "description": "A good table", 
                "discount": "10",
            },
        )

        self.assertRedirects(response, reverse("shopapp:products_list"))
        self.assertTrue(Product.objects.filter(name="Test product").exists())


class ProductDetailsViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.product = Product.objects.create(name="Best Product")
    
    @classmethod
    def tearDownClass(cls):
        cls.product.delete()
        
    def test_get_product(self):
        response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk}),
        )    
        self.assertEqual(response.status_code, 200)
        
    def test_get_product_and_check_content(self):
            response = self.client.get(
                reverse("shopapp:product_details", kwargs={"pk": self.product.pk}),
            )    
            self.assertContains(response, self.product.name)    
            
            
class ProductsListViewTestVase(TestCase):
    fixtures = [
        'products-fixture.json',
    ]       
    
    def test_products(self):
        response = self.client.get(reverse('shopapp:products_list'))
        self.assertQuerySetEqual(
            qs=Product.objects.filter(archived=False).all(),
            values=(p.pk for p in response.context['products']),
            transform=lambda p: p.pk,
        )
        self.assertTemplateUsed(response, 'shopapp/products-list.html')
        
        
class OrdersListViewTestCase(TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username='bob_test', password='qwerty')

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self):
        self.client.force_login(self.user)

    def test_orders_view(self):
        response = self.client.get(reverse('shopapp:orders_list'))
        self.assertContains(response, 'Orders')

    def test_orders_view_not_authenticated(self):
        self.client.logout()
        response = self.client.get(reverse('shopapp:orders_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)


class ProductsExportViewTestCase(TestCase):
    fixtures = [
        'products-fixture.json',
    ]

    def test_get_products_view(self):
        response = self.client.get(reverse('shopapp:products-export'))
        self.assertEqual(response.status_code, 200)
        products = Product.objects.order_by('pk').all()
        expected_data = [
            {
                "pk": product.pk,
                "name": product.name,
                "price": str(product.price),
                "archived": product.archived,
            }
            for product in products
        ]
        products_data = response.json()
        self.assertEqual(
            products_data["products"],
            expected_data,
        )


# Тест с фикстурой
#class OrderDetailViewTestCase(TestCase):
    #fixtures = [
        #'shopapp/fixtures/orders-fixture.json',
        #]

    #def setUp(self):
        #self.user = User.objects.get(username="John")
        #self.client.force_login(self.user)
        #self.order = Order.objects.first()

    #def tearDown(self):
        #Order.objects.filter(pk=self.order.pk).delete()

    #def test_order_details(self):
        #response = self.client.get(
            #reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        #)

        #self.assertEqual(response.status_code, 200)

        # в теле ответа есть адрес заказа
        #self.assertContains(response, self.order.delivery_address)

        # в теле ответа есть промокод
        #self.assertContains(response, self.order.promocode)

        # в контексте тот же заказ, что создан фикстурой
        #self.assertEqual(response.context["order"].pk, self.order.pk)
        
        
class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username="test_user", password="qwerty123")
        cls.user.user_permissions.add(Permission.objects.get(codename="view_order"))

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.user)
        self.order = Order.objects.create(
            delivery_address="Ragova, 13",
            promocode="4565",
            user=self.user,
        )

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        response = self.client.get(
            reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertEqual(response.context["order"].pk, self.order.pk)       
        
    #python manage.py test shopapp.tests.OrderDetailViewTestCase
    

class OrdersExportTestCase(TestCase):
    fixtures = ["users-fixture.json", "products-fixture.json", "orders-fixture.json"]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.staff_user = User.objects.create_user(
            username="test_staff_user",
            password="qwerty123",
            is_staff=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.staff_user)

    def test_orders_export_returns_expected_data(self):
        response = self.client.get(reverse("shopapp:orders_export"))

        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertIn("orders", data)

        # заказы отсортированы по pk, берём значения из фикстуры
        orders = Order.objects.order_by("pk").prefetch_related("products")
        expected = [
            {
                "pk": order.pk,
                "delivery_address": order.delivery_address,
                "promocode": order.promocode,
                "user_id": order.user_id,
                "products": [p.pk for p in order.products.all()],
            }
            for order in orders
        ]
        self.assertEqual(data["orders"], expected)

    def test_orders_export_denied_for_non_staff(self):
        self.client.force_login(User.objects.get(username="John"))
        response = self.client.get(reverse("shopapp:orders_export"))
        self.assertEqual(response.status_code, 302)  # редирект на страницу логина
        
    #python manage.py test shopapp.tests.OrdersExportTestCase        