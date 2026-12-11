import json
import logging
from timeit import default_timer
from csv import DictWriter

from django.contrib.auth.models import Group
from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.core.cache import cache
from django.core import serializers
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views import View
from django.views.generic import (
    ListView, 
    DetailView, 
    CreateView, 
    UpdateView, 
    DeleteView
    )

from django.contrib.auth.mixins import (
    LoginRequiredMixin, 
    PermissionRequiredMixin, 
    UserPassesTestMixin
    )

from rest_framework.parsers import MultiPartParser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .forms import ProductForm, OrderForm, GroupForm
from .models import Product, Order, ProductImage, User
from .serializers import ProductSerializer, OrderSerializer
from .common import save_csv_products


log = logging.getLogger(__name__)


@extend_schema(description="Product views CRUD")
class ProductViewSet(ModelViewSet):
    """
    Набор представлений для действий над Product
    Полный CRUD для сущностей товара
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,        
        OrderingFilter,
    ]
    search_fields = ["name", "description"]
    filterset_fields = [
        "name",
        "description",
        "price",
        "discount",
        "archived",
    ]
    ordering_fields = [
        "pk",
        "name",
        "price",
        "discount",
    ]
    
    @method_decorator(cache_page(60 * 2))
    def list(self, *args, **kwargs):
        print("hello products list")
        return super().list(*args, **kwargs)
    
    @action(methods=["get"], detail=False)
    def download_csv(self, request: Request):
        
        response = HttpResponse(content_type="text/csv")
        filename = "products-export.csv"
        response["Content-Disposition"] = f"attachment; filename={filename}"
        queryset = self.filter_queryset(self.get_queryset())
        fields = [
                "name",
                "description",
                "price",
                "discount",                
            ]
        queryset = queryset.only(*fields)
        writer = DictWriter(response, fieldnames=fields)
        writer.writeheader()
        
        for product in queryset:
            writer.writerow({
                field: getattr(product, field)
                for field in fields
            })
            
        return response
    
    @action(
        methods=["post"], 
        detail=False,
        parser_classes=[MultiPartParser],                
    )
    def upload_csv(self, request: Request):
        products = save_csv_products(
            request.FILES["file"].file,
            encoding=request.encoding,           
        )
        serializer = self.get.serializer(products, many=True)
        return Response(serializer.data)                
    
    @extend_schema(
        summary="Get one product by ID",
        description="Retrieves **product**, returns 404 if not found",
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(description="Empty response, product by id not found"),
        }
    )
    
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, **kwargs) 


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    filter_backends = [        
        DjangoFilterBackend,
        OrderingFilter,
    ]
    filterset_fields = [
        "delivery_address", 
        "promocode",
        "created_at",
        "user", 
        "products",
        "archived",        
    ]
    ordering_fields = [
        "created_at", 
        "delivery_address",        
    ]


class ShopIndexView(View):
    
    #@method_decorator(cache_page(60 * 2))
    def get(self, request: HttpRequest) -> HttpResponse:        
        products = [
            ('Laptop', 1999),
            ('Desktop', 2999),
            ('Smartphone', 999),
        ]
        context = {
            "time_running": default_timer(),
            "products": products,
        }
        log.debug("Products for shop index: %s", products)
        log.info("Rendering shop index")
        print("shop index context", context)
        return render(request, 'shopapp/shop-index.html', context=context)


class GroupsListView(PermissionRequiredMixin, View):
    permission_required = "auth.view_group"
    
    def get(self, request: HttpRequest) -> HttpResponse:  
        context = {
            "form": GroupForm(),
            "groups": Group.objects.prefetch_related('permissions').all(),
        }
        return render(request, 'shopapp/groups-list.html', context=context)
    def post(self, request: HttpRequest):
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
            
        return redirect(request.path)         
        

class ProductDetailsView(DetailView):
    template_name = "shopapp/products-details.html"
    # model = Product
    queryset = Product.objects.prefetch_related("images")
    context_object_name = "product"


class ProductsListView(ListView):
    template_name = "shopapp/products-list.html"
    #model = Product
    context_object_name = "products"
    queryset = Product.objects.filter(archived = False)


class ProductImagesMixin:
    def form_valid(self, form):
        response = super().form_valid(form)
        for image in form.files.getlist("images"):
            ProductImage.objects.create(product=self.object, image=image)
        return response


class ProductCreateView(PermissionRequiredMixin, ProductImagesMixin, CreateView):
    permission_required = "shopapp.add_product"
    model = Product
    template_name_suffix = "_create_form"
    form_class = ProductForm

    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            kwargs={"pk": self.object.pk},
        )

    #def form_valid(self, form):
        #response = super().form_valid(form)
        #for image in form.files.getlist("images"):
            #ProductImage.objects.create(
                #product=self.object,
                #image=image,
            #)

        #return response


class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, ProductImagesMixin, UpdateView):
    model = Product
    template_name_suffix = "_update_form"
    form_class = ProductForm
   
    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            kwargs={"pk":self.object.pk},
        )

    #def form_valid(self, form):
        #response = super().form_valid(form)
        #for image in form.files.getlist("images"):
            #ProductImage.objects.create(
                #product=self.object,
                #image=image,
            #)

        #return response

    def test_func(self):
        user = self.request.user
        product = self.get_object()

        if user.is_superuser:
            return True

        return (
            user.has_perm("shopapp.change_product")
            and product.created_by == user
        )


class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp:products_list")
    
    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)
 

class OrderListView(LoginRequiredMixin, ListView):
       
    template_name = "shopapp/order-list.html"    
    context_object_name = "orders"
    queryset = Order.objects.filter(archived = False)
    
    
class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "shopapp.view_order"
        
    template_name = "shopapp/order_detail.html"
    model = Order
    context_object_name = "order"


class OrderCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = "shopapp.add_order"
    model = Order
    form_class = OrderForm
    template_name = "shopapp/create-order.html"
    success_url = reverse_lazy("shopapp:orders_list")
    

class OrderUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "shopapp.change_order"
    model = Order
    fields = ("delivery_address", "promocode", "user", "products")
    template_name_suffix = "_update_form"
   
    def get_success_url(self):
        return reverse(
            "shopapp:order_details",
            kwargs={"pk":self.object.pk},
        )


class OrderDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "shopapp.delete_order"
    model = Order
    success_url = reverse_lazy("shopapp:orders_list")


class ProductsDataExportView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        cache_key = "products.data.export"
        products_data = cache.get(cache_key )
        if products_data is None:
            products = Product.objects.order_by('pk').all()
            products_data = [
                {
                    "pk": product.pk,
                    "name": product.name,
                    "price": product.price,
                    "archived": product.archived,
                }
                for product in products
            ]
            
            cache.set(cache_key , products_data, 300)
        return JsonResponse({"products": products_data})
        
    
class OrdersDataExportView(UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_staff

    def get(self, request: HttpRequest) -> JsonResponse:
        orders = Order.objects.order_by("pk").prefetch_related("products")
        return JsonResponse(
            {
                "orders": [
                    {
                        "pk": order.pk,
                        "delivery_address": order.delivery_address,
                        "promocode": order.promocode,
                        "user_id": order.user_id,
                        "products": [product.pk for product in order.products.all()],
                    }
                    for order in orders
                ]
            }
        )
        
        
class UserOrdersListView(LoginRequiredMixin, ListView):
    template_name = "shopapp/user_orders_list.html"
    context_object_name = "orders"

    def get_queryset(self):
        user_id = self.kwargs["user_id"]
        self.owner = get_object_or_404(User, pk=user_id)
        return (
            Order.objects
            .filter(user=self.owner)
            .select_related("user")
            .prefetch_related("products")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["owner"] = self.owner
        return context
    
    
class UserOrdersDataExportView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, user_id: int) -> HttpResponse:
        user = get_object_or_404(User, pk=user_id)

        cache_key = f"user_orders_data_export_{user.pk}"
        orders_data = cache.get(cache_key)

        if orders_data is None:
            orders = (
                Order.objects
                .filter(user=user)
                .order_by("pk")
                .select_related("user")
                .prefetch_related("products")
            )
            serialized = serializers.serialize("json", orders)
            orders_data = json.loads(serialized)
            cache.set(cache_key, orders_data, 300)

        return JsonResponse({"orders": orders_data})            